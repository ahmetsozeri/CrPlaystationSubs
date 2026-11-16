"""Authenticated local-network long polling, optimized for fresh subtitle delivery.

The transport is plain HTTP over a trusted LAN, not encrypted. No port
forwarding or WAN use. Pairing requires a short-lived manual PIN.
"""
from __future__ import annotations

from collections import deque, OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore, Condition, Lock, Thread
from dataclasses import dataclass
from urllib.parse import urlparse, parse_qs
import ipaddress
import json
import secrets
import time

from .contracts import TvEvent, new_session
from .tv_discovery import TvDiscoveryResponder, DISCOVERY_PORT

@dataclass(frozen=True)
class DeliveryStats:
    acknowledged: int = 0
    p95_ms: int = 0
    mean_ms: int = 0
    last_ms: int = 0


class EventBus:
    def __init__(self):
        self.session = new_session()
        self._condition = Condition()
        self._latest: TvEvent | None = None
        self._last_event_id = 0
        self._last_source_seq = 0
        # Engine event sequence is independent of the public LAN event ID.
        # A fast worker can publish SHOW before on_text publishes its older
        # CLEAR. Both have the same source_seq; order by original event seq.
        self._last_origin_event_seq = 0
        self._origin_session: str | None = None
        self._latest_monotonic = 0.0
        self._listeners = []
        self._pending_show_acks = OrderedDict()
        # Session-scoped source seq receipts let the UI report the specific
        # LAN probe rather than mistakenly treating any other caption ACK as
        # proof its test caption reached the TV client.
        self._recent_source_acks = OrderedDict()
        self._delivery_latencies = deque(maxlen=200)
        self._acked_count = 0

    def subscribe(self, listener):
        self._listeners.append(listener)

    def reset_session(self, origin_session: str | None = None) -> None:
        """Start a fresh engine generation, preserving the same UI EventBus.

        Without this, the previous generation's source_seq silently rejects
        every fresh show after the Windows user presses Stop -> Start.
        Client cursors from the previous generation receive a reset packet.
        """
        with self._condition:
            self.session = new_session()
            self._latest = None
            self._last_event_id = 0
            self._last_source_seq = 0
            self._last_origin_event_seq = 0
            self._origin_session = origin_session
            self._latest_monotonic = 0.0
            self._pending_show_acks.clear()
            self._recent_source_acks.clear()
            self._condition.notify_all()

    def send(self, event: TvEvent) -> None:
        with self._condition:
            # Reject late callbacks from old source sequences. This is the last
            # safety boundary even if workers finish out of order.
            if self._origin_session is None:
                self._origin_session = event.session
            if event.session != self._origin_session:
                return  # callback from a retired Windows engine generation
            if event.seq <= self._last_origin_event_seq:
                return  # delayed CLEAR after a newer SHOW from the same line
            if event.source_seq < self._last_source_seq:
                return
            self._last_origin_event_seq = event.seq
            self._last_source_seq = max(event.source_seq, self._last_source_seq)
            self._last_event_id += 1
            # The television only receives the newest subtitle (coalesced
            # long-poll).  A newer SHOW or CLEAR retires every pending older
            # SHOW receipt, even if its original TTL has not elapsed.
            # Otherwise an ACK arriving *after* CLEAR falsely advertises
            # success for a subtitle no longer eligible for display.
            self._pending_show_acks.clear()
            self._latest = TvEvent(self._last_event_id, self.session, event.kind,
                                   event.text, event.source_seq, event.hold_ms,
                                   event.created_epoch_ms)
            self._latest_monotonic = time.monotonic()
            if self._latest.kind == "show":
                self._pending_show_acks[self._last_event_id] = (
                    self._latest_monotonic, self._latest.source_seq,
                    max(0, self._latest.hold_ms) / 1000.0)
                while len(self._pending_show_acks) > 128:
                    self._pending_show_acks.popitem(last=False)
            self._condition.notify_all()
            final_event = self._latest
        for listener in tuple(self._listeners):
            try: listener(final_event)
            except Exception: pass  # UI observers must not break transport

    def acknowledge(self, session: str, event_id: int) -> bool:
        """Track TV client acceptance, NOT verified HDMI compositor display.

        Acknowledgments are optional, authenticated at the HTTP boundary,
        monotonic and single-use. A delayed response from an earlier session
        cannot contaminate the delivery latency metric.
        """
        with self._condition:
            if session != self.session or not isinstance(event_id, int) or isinstance(event_id, bool):
                return False
            if (event_id != self._last_event_id or self._latest is None
                    or self._latest.kind != "show"):
                return False
            found = self._pending_show_acks.pop(event_id, None)
            if found is None:
                return False
            started, source_seq, lifetime_s = found
            elapsed_s = time.monotonic() - started
            # Do not report delivery success after the subtitle's own lifetime.
            # A delayed ACK is *not* evidence that an expired caption was
            # available on the TV while it was meant to be shown.
            if elapsed_s > lifetime_s:
                return False
            measured_ms = max(0, round(elapsed_s * 1000))
            self._recent_source_acks[source_seq] = event_id
            while len(self._recent_source_acks) > 128:
                self._recent_source_acks.popitem(last=False)
            self._delivery_latencies.append(measured_ms)
            self._acked_count += 1
            return True

    def source_acknowledged(self, session: str, source_seq: int) -> bool:
        """Exact source receipt; says nothing about real HDMI compositing."""
        with self._condition:
            return (session == self.session and type(source_seq) is int
                    and source_seq in self._recent_source_acks)

    def delivery_stats(self) -> DeliveryStats:
        with self._condition:
            if not self._delivery_latencies:
                return DeliveryStats()
            values = sorted(self._delivery_latencies)
            p95 = values[max(0, (len(values) * 95 + 99) // 100 - 1)]
            return DeliveryStats(self._acked_count, p95,
                                 round(sum(values) / len(values)),
                                 self._delivery_latencies[-1])

    def poll(self, after: int, timeout_s: float = 14.0,
             client_session: str = "") -> dict:
        timeout_s = min(max(0.0, timeout_s), 20.0)
        with self._condition:
            if client_session and client_session != self.session:
                return {"v": 1, "type": "reset", "session": self.session, "seq": self._last_event_id}
            end = time.monotonic() + timeout_s
            started_session = self.session
            while self._last_event_id == after and self.session == started_session:
                remaining = end - time.monotonic()
                if remaining <= 0: break
                self._condition.wait(remaining)
            if self.session != started_session:
                return {"v": 1, "type": "reset", "session": self.session, "seq": self._last_event_id}
            if after > self._last_event_id:
                return {"v": 1, "type": "reset", "session": self.session, "seq": self._last_event_id}
            if self._latest is None or self._last_event_id <= after:
                return {"v": 1, "type": "heartbeat", "session": self.session, "seq": self._last_event_id}
            evt = self._latest
            remain_ms = max(0, evt.hold_ms - int((time.monotonic() - self._latest_monotonic) * 1000))
            if evt.kind == "show" and remain_ms <= 0:
                return {"v": 1, "type": "event", "event": TvEvent(evt.seq, evt.session, "clear", "", evt.source_seq).as_dict()}
            return {"v": 1, "type": "event", "event": evt.as_dict(remain_ms)}

class PairingGate:
    """Bounded, expiring credentials for the local Windows-to-TV session.

    Pairing tokens live only in memory. A Windows application restart or a
    deliberate reset requires a new PIN; a temporary Start/Stop within one
    process keeps the existing TV pairing. Expiration prevents forgotten TV
    devices from retaining indefinite LAN access after long-running sessions.
    """

    MAX_TOKENS = 4
    TOKEN_LIFETIME_S = 24 * 3600
    MAX_RATE_LIMIT_HOSTS = 128

    def __init__(self, *, clock=None):
        self._lock = Lock()
        self._clock = clock or time.monotonic
        self._pin = None
        self._expires = 0.0
        # Insertion-ordered credentials, oldest evicted after four re-pairs.
        self._tokens: OrderedDict[str, float] = OrderedDict()
        self._attempts: dict[str, deque[float]] = {}

    def _prune(self, now: float) -> None:
        for token, expires in tuple(self._tokens.items()):
            if now >= expires:
                self._tokens.pop(token, None)
        for ip, history in tuple(self._attempts.items()):
            while history and now - history[0] > 60:
                history.popleft()
            if not history:
                self._attempts.pop(ip, None)

    def open(self, seconds: int = 120) -> str:
        with self._lock:
            now = self._clock()
            self._prune(now)
            self._pin = f"{secrets.randbelow(1_000_000):06d}"
            self._expires = now + min(max(10, seconds), 600)
            return self._pin

    def pair(self, pin: str, ip: str) -> str | None:
        with self._lock:
            now = self._clock()
            self._prune(now)
            # A malicious LAN requester must not grow the per-IP dictionary
            # without bounds. Already tracked IPs retain their rate history.
            if ip not in self._attempts and len(self._attempts) >= self.MAX_RATE_LIMIT_HOSTS:
                return None
            history = self._attempts.setdefault(ip, deque())
            if len(history) >= 5:
                return None
            history.append(now)
            if (self._pin is None or now >= self._expires or
                    not isinstance(pin, str) or
                    not secrets.compare_digest(pin, self._pin)):
                return None
            token = secrets.token_urlsafe(32)
            self._tokens[token] = now + self.TOKEN_LIFETIME_S
            while len(self._tokens) > self.MAX_TOKENS:
                self._tokens.popitem(last=False)
            self._pin = None
            return token

    def authorized(self, token: str) -> bool:
        with self._lock:
            self._prune(self._clock())
            if not isinstance(token, str) or not token:
                return False
            # Constant-time comparisons avoid short-circuiting on guessed
            # prefix. Token expiry does not depend on each read request.
            return any(secrets.compare_digest(token, value) for value in self._tokens)

    def reset(self) -> None:
        with self._lock:
            self._tokens.clear()
            self._attempts.clear()
            self._pin = None

class LanServer:
    def __init__(self, bus: EventBus, host: str = "0.0.0.0", port: int = 8787,
                 gate: PairingGate | None = None, history_provider=None,
                 discovery_port: int | None = DISCOVERY_PORT):
        self.bus = bus
        # Preserve pairing within the Windows application process on Stop/Start.
        # Tokens are never written to disk; restarting the app needs fresh PIN.
        self.gate = gate if gate is not None else PairingGate()
        self.history_provider = history_provider
        # Never expose discovery for loopback-only test servers unless it was
        # explicitly requested through the standalone responder. Default app
        # servers listening on 0.0.0.0 offer a one-click LAN discovery.
        self.discovery = (TvDiscoveryResponder(port, discovery_port)
                          if host == '0.0.0.0' and port > 0 and discovery_port is not None
                          else None)
        # Each idle /events long poll can occupy a handler thread for up to
        # twenty seconds. Bound simultaneous polls so a broken LAN client or
        # malicious local device cannot exhaust process threads indefinitely.
        self._poll_slots = BoundedSemaphore(8)
        parent = self

        class Handler(BaseHTTPRequestHandler):
            server_version = "CrPlaystationSubs/0.1"
            def log_message(self, format, *args):
                return
            def _local(self):
                try:
                    address = ipaddress.ip_address(self.client_address[0])
                    return address.is_private or address.is_loopback
                except ValueError:
                    return False
            def _send(self, status: int, obj: dict):
                body = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                try: self.wfile.write(body)
                except OSError: pass  # A disconnected/slow TV must not kill the API handler
            def _authorized(self):
                return parent.gate.authorized(self.headers.get("X-CRPS-Token", ""))
            def do_GET(self):
                if not self._local(): return self._send(403, {"error": "private_network_only"})
                path = urlparse(self.path)
                if path.path == "/api/v1/health":
                    return self._send(200, {"name": "CrPlaystationSubs", "status": "ready", "v": 1})
                if not self._authorized(): return self._send(401, {"error": "pairing_required"})
                if path.path == "/api/v1/history":
                    try:
                        limit = int(parse_qs(path.query).get("limit", ["30"])[0])
                        if not 1 <= limit <= 50:
                            raise ValueError()
                    except (TypeError, ValueError):
                        return self._send(400, {"error": "bad_limit"})
                    if parent.history_provider is None:
                        return self._send(200, {"v": 1, "entries": []})
                    try:
                        raw = parent.history_provider(limit)
                        if not isinstance(raw, list):
                            raise ValueError("history response must be a list")
                        entries = []
                        for item in raw[:limit]:
                            if not isinstance(item, dict): continue
                            entries.append({"english": str(item.get("english", ""))[:1200],
                                            "turkish": str(item.get("turkish") or "")[:1200],
                                            "status": str(item.get("status", ""))[:50],
                                            "at": str(item.get("at", ""))[:40]})
                        return self._send(200, {"v": 1, "entries": entries})
                    except Exception:
                        # SQLite may raise DatabaseError/OperationalError, or a
                        # history adapter may fail unexpectedly. Never tear down
                        # the HTTP connection or leak local filesystem paths.
                        return self._send(503, {"error": "history_unavailable"})
                if path.path == "/api/v1/events":
                    try: after = max(0, int(parse_qs(path.query).get("after", ["0"])[0]))
                    except (TypeError, ValueError): return self._send(400, {"error": "bad_after"})
                    client_session = parse_qs(path.query).get("session", [""])[0]
                    if len(client_session) > 100:
                        return self._send(400, {"error": "bad_session"})
                    if not parent._poll_slots.acquire(blocking=False):
                        return self._send(503, {"error": "too_many_poll_clients"})
                    try:
                        reply = parent.bus.poll(after, client_session=client_session)
                    finally:
                        parent._poll_slots.release()
                    return self._send(200, reply)
                return self._send(404, {"error": "not_found"})
            def do_POST(self):
                # Malformed local requests must not occupy the Windows server
                # indefinitely while it serves real-time TV polling clients.
                self.connection.settimeout(5)
                if not self._local(): return self._send(403, {"error": "private_network_only"})
                route = urlparse(self.path).path
                if route not in ("/api/v1/pair", "/api/v1/ack"):
                    return self._send(404, {"error": "not_found"})
                if route == "/api/v1/ack" and not self._authorized():
                    return self._send(401, {"error": "pairing_required"})
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= 1024: raise ValueError()
                    body = self.rfile.read(size)
                    if len(body) != size: raise ValueError('truncated body')
                    payload = json.loads(body)
                    if not isinstance(payload, dict): raise ValueError()
                    if route == "/api/v1/ack":
                        session, sequence = payload["session"], payload["seq"]
                        if (not isinstance(session, str) or len(session) != 32 or
                                any(ch not in "0123456789abcdef" for ch in session) or
                                type(sequence) is not int or not 1 <= sequence <= 2**63 - 1):
                            raise ValueError()
                    else:
                        pin = payload["pin"]
                        if not isinstance(pin, str) or len(pin) != 6: raise ValueError()
                except (ValueError, KeyError, TypeError, OSError):
                    return self._send(400, {"error": "invalid_payload"})
                if route == "/api/v1/ack":
                    return self._send(200, {"v": 1, "accepted": parent.bus.acknowledge(session, sequence)})
                token = parent.gate.pair(pin, self.client_address[0])
                if token is None: return self._send(403, {"error": "invalid_or_expired_pin"})
                return self._send(200, {"v": 1, "token": token})

        self.http = ThreadingHTTPServer((host, port), Handler)
        self.http.daemon_threads = True
        self.http.block_on_close = False
        self.thread: Thread | None = None

    @property
    def address(self):
        return self.http.server_address

    def start(self):
        self.thread = Thread(target=self.http.serve_forever, name="crps-tv-api", daemon=True)
        self.thread.start()
        # Discovery failure (port occupied, blocked by firewall) must never
        # disable manual IP+PIN connectivity to the subtitle API.
        if self.discovery is not None:
            self.discovery.start()

    def stop(self):
        if self.discovery is not None:
            self.discovery.stop()
        self.http.shutdown()
        self.http.server_close()
        if self.thread: self.thread.join(timeout=3)
