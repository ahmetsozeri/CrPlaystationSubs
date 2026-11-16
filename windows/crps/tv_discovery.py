"""Opt-in, local-only, PIN-preserving Windows server discovery for Android TV.

The discovery packet advertises only the TCP subtitle API's port. It never
contains user information, model text, pairing PINs, or authentication tokens.
The TV MUST still pair through its existing short-lived PIN flow.

UDP broadcast does not work on every access point (client isolation/guest WiFi)
and a configured Windows Private-LAN firewall rule may be required. Manual
host entry remains fully functional when discovery is unavailable.
"""
from __future__ import annotations

import ipaddress
import re
import socket
from threading import Event, Thread

DISCOVERY_PORT = 8788
PREFIX_FIND = 'CRPS_FIND_V1'
PREFIX_OFFER = 'CRPS_HERE_V1'
_NONCE = re.compile(r'^[a-f0-9]{16}$')


def discovery_offer(data: bytes, sender: str, api_port: int) -> bytes | None:
    """Pure parser; rate limiter is the socket receive-loop timeout.

    A third-party same-LAN responder could spoof a result, so no packet is
    treated as authenticated. The existing PIN is *always* needed afterwards.
    """
    if not isinstance(data, bytes) or len(data) > 96 or not 1 <= api_port <= 65535:
        return None
    try:
        ip = ipaddress.ip_address(sender)
        if ip.version != 4 or not (ip.is_private or ip.is_loopback):
            return None
        body = data.decode('ascii')
        words = body.split(' ')
        if len(words) != 2 or words[0] != PREFIX_FIND or not _NONCE.fullmatch(words[1]):
            return None
        return f'{PREFIX_OFFER} {words[1]} {api_port}'.encode('ascii')
    except (UnicodeDecodeError, ValueError):
        return None


class TvDiscoveryResponder:
    """Optional UDP listener attached to the Windows LAN server lifecycle.

    Fails closed on socket errors, uses no authentication secrets, and never
    prevents the regular TCP subtitle service from running.
    """
    def __init__(self, api_port: int, listen_port: int = DISCOVERY_PORT,
                 host: str = '0.0.0.0'):
        if not (1 <= api_port <= 65535 and 0 <= listen_port <= 65535):
            raise ValueError('Invalid discovery ports')
        self.api_port = api_port
        self.listen_port = listen_port
        self.host = host
        self._quit = Event()
        self._thread: Thread | None = None
        self._socket: socket.socket | None = None
        self.error: str = ''

    @property
    def address(self) -> tuple[str, int] | None:
        return self._socket.getsockname() if self._socket else None

    @property
    def active(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def start(self) -> bool:
        if self.active:
            return True
        self._quit.clear()
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # One owner per machine; don't accidentally respond as two servers.
            sock.bind((self.host, self.listen_port))
            sock.settimeout(0.25)
        except OSError as exc:
            self.error = f'{type(exc).__name__}: {str(exc)[:100]}'
            sock.close()
            return False
        self._socket = sock
        self._thread = Thread(target=self._serve, daemon=True, name='crps-tv-discovery')
        self._thread.start()
        return True

    def _serve(self) -> None:
        sock = self._socket
        if sock is None:
            return
        try:
            while not self._quit.is_set():
                try:
                    data, (addr, port) = sock.recvfrom(128)
                except socket.timeout:
                    continue
                except OSError:
                    break
                reply = discovery_offer(data, addr, self.api_port)
                if reply is not None:
                    try:
                        sock.sendto(reply, (addr, port))
                    except OSError:
                        continue
        finally:
            sock.close()

    def stop(self) -> None:
        self._quit.set()
        sock = self._socket
        self._socket = None
        if sock:
            try: sock.close()
            except OSError: pass
        if self._thread:
            self._thread.join(timeout=1.0)
        self._thread = None
