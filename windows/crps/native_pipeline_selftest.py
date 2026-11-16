"""Native offline MarianMT -> CaptionEngine -> authenticated loopback TV protocol.

This *production-path* release gate runs inside the built Windows executable
AFTER its verified real weights have been bundled. It tests actual Tesseract
OCR of an independently drawn sample -> CT2 -> CaptionEngine -> localhost
PIN-paired HTTP poll/ACK. It does not assert real PlayStation streaming or
physical HDMI compositor output.

The injected model_factory is restricted to host tests. A positive host-fixture
report can never pass the native Windows distribution gate.
"""
from __future__ import annotations

from pathlib import Path
import json
import os
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request, build_opener, ProxyHandler
from dataclasses import dataclass, asdict
from threading import Condition

from .engine import CaptionEngine
from .lan import EventBus, LanServer
from .model_bundle import packaged_dir, verify_model_manifest
from .translation import CTranslate2Translator


class _NoMemory:
    """No stored translations: any SHOW must come from the selected backend."""
    @staticmethod
    def find(_line, _game='default'):
        return None

    @staticmethod
    def find_hot(_line, _game='default'):
        return None

    @staticmethod
    def log(*_args):
        pass


_TEST_LINES = ('Where are you going?', 'Thank you.')


def _real_ocr_sample() -> tuple[str, int]:
    """Read an original sample through the exact production OCR adapter.

    Unlike the stand-alone OCR and separate model checks, this result becomes
    CaptionEngine input inside the *actual frozen* Windows release. There is no
    source-text fallback if the binary lacks Tesseract or English tessdata.
    This is a synthetic local image, never PS5 capture or HDMI proof.
    """
    from PIL import Image, ImageDraw, ImageFont
    from .capture import RegionOcr
    candidates = (
        Path('C:/Windows/Fonts/arialbd.ttf'),
        Path('C:/Windows/Fonts/segoeuib.ttf'),
        Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
        Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
    )
    chosen = next((path for path in candidates if path.is_file()), None)
    if chosen is None:
        raise RuntimeError('Native OCR pipeline has no font for its local acceptance image')
    image = Image.new('RGB', (900, 150), (14, 20, 33))
    font = ImageFont.truetype(str(chosen), 34)
    ImageDraw.Draw(image).text((85, 41), 'We must leave now!', font=font,
                               fill='white', stroke_width=2, stroke_fill='black')
    started = time.monotonic()
    observed, confidence = RegionOcr().read(image)
    elapsed_ms = max(0, round((time.monotonic() - started) * 1000))
    if not all(word in observed.casefold() for word in ('must', 'leave', 'now')) or confidence < .55:
        raise RuntimeError('Real Tesseract could not read the local pipeline sample')
    return observed, elapsed_ms


@dataclass(frozen=True)
class NativePipelineEvidence:
    schema: int
    status: str
    native_windows_binary: bool
    model_injected: bool
    packaged_model_verified: bool
    authenticated_http_pairing: bool
    translated_show_events: int
    accepted_tv_receipts: int
    native_ocr_read_confirmed: bool
    ocr_to_neural_show_events: int
    ocr_elapsed_ms: int
    elapsed_ms: int
    realtime_deadline_ms: int = 1600
    realtime_trials: int = 0
    realtime_shown: int = 0
    realtime_latencies_ms: tuple[int, ...] = ()
    realtime_engine_candidate: bool = False
    real_ps5_video_tested: bool = False
    physical_onvo_hdmi_tested: bool = False
    product_ready: bool = False
    error: str = ''

    def as_dict(self):
        return asdict(self)


def _http(opener, base: str, path: str, *, token: str = '', payload=None, timeout=16):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    request = Request(base + path, data=data, headers={
        'Content-Type': 'application/json',
        'X-CRPS-Token': token}, method='POST' if data is not None else 'GET')
    with opener.open(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError('Local TV protocol returned HTTP error')
        # The loopback endpoint never returns more than a short JSON document.
        value = json.loads(response.read(16384))
        if not isinstance(value, dict):
            raise RuntimeError('Malformed local LAN JSON response')
        return value



def probe_production_deadline(backend, *, deadline_ms: int = 1600,
                              lines: tuple[str, ...] = (
                                  'Open the door.', 'We have to leave now.',
                                  'I will find you.')) -> dict:
    """Measure REAL CaptionEngine freshness on the installed CPU backend.

    The functional acceptance above intentionally permits slow cold-start
    inference (16 seconds) to diagnose model DLL/tokenizer failures. That must
    never be confused with real gameplay, where the default CaptionEngine
    expires a line after 1600 ms. This independent warm-model probe uses the
    SAME model instance and genuine production deadline. It neither invents
    Turkish output nor converts a slow model into a positive product result.

    This is still synthetic English input, not PS5 OCR or ONVO HDMI proof.
    """
    if not 50 <= deadline_ms <= 5000 or not 1 <= len(lines) <= 10:
        raise ValueError('Invalid production real-time acceptance window')
    cv = Condition()
    shows: dict[int, float] = {}

    def observed(evt):
        if evt.kind == 'show':
            with cv:
                shows[evt.source_seq] = time.monotonic()
                cv.notify_all()

    engine = CaptionEngine(backend, _NoMemory(), observed,
                           max_age_ms=deadline_ms, hold_ms=2300,
                           worker_count=1)
    measured = []
    successful = 0
    try:
        for line in lines:
            start = time.monotonic()
            source_seq = engine.on_text(line, captured_mono=start)
            if source_seq is None:
                measured.append(None)
                continue
            end = start + deadline_ms / 1000.0
            with cv:
                while source_seq not in shows:
                    wait = end - time.monotonic()
                    if wait <= 0:
                        break
                    cv.wait(wait)
                displayed_at = shows.get(source_seq)
            if displayed_at is not None and displayed_at <= end:
                successful += 1
                measured.append(max(0, round((displayed_at-start)*1000)))
            else:
                # The next source_seq supersedes late inference. Never count
                # a result that arrives after its subtitle deadline.
                measured.append(None)
    finally:
        engine.close()
    return {'deadline_ms': deadline_ms, 'trials': len(lines),
            'shown': successful, 'latencies_ms': measured,
            'all_within_deadline': successful == len(lines)}


def run_native_pipeline(*, model_factory=None, model_locator=packaged_dir,
                        native_override: bool | None = None) -> dict:
    """Run genuine network and caption engine operations, not a fake protocol.

    A test model_factory is explicitly marked and can never authorize release.
    The actual default always validates and invokes bundled CTranslate2.
    """
    native = (bool(getattr(sys, 'frozen', False) and sys.platform == 'win32')
              if native_override is None else bool(native_override))
    injected = model_factory is not None
    started = time.monotonic()
    evidence = {'schema': 1, 'status': 'blocked',
                'native_windows_binary': native, 'model_injected': injected,
                'packaged_model_verified': False, 'authenticated_http_pairing': False,
                'translated_show_events': 0, 'accepted_tv_receipts': 0,
                'native_ocr_read_confirmed': False,
                'ocr_to_neural_show_events': 0, 'ocr_elapsed_ms': 0,
                'elapsed_ms': 0, 'realtime_deadline_ms': 1600,
                'realtime_trials': 0, 'realtime_shown': 0,
                'realtime_latencies_ms': [], 'realtime_engine_candidate': False,
                'real_ps5_video_tested': False,
                'physical_onvo_hdmi_tested': False, 'product_ready': False}
    server = None
    engine = None
    try:
        if injected:
            # The real LAN and CaptionEngine are exercised in host tests, but
            # a fixture translator cannot masquerade as licensed neural proof.
            backend = model_factory()
        else:
            if not native:
                raise RuntimeError('Pipeline release proof must run in native Windows EXE')
            path = model_locator()
            if path is None:
                raise RuntimeError('EXE has no bundled MarianMT model')
            verify_model_manifest(path)
            evidence['packaged_model_verified'] = True
            backend = CTranslate2Translator(path, device='cpu')
        bus = EventBus()
        engine = CaptionEngine(backend, _NoMemory(), bus.send,
                               max_age_ms=16000, hold_ms=12000,
                               worker_count=1)
        bus.reset_session(engine.session)
        # Bind loopback only; this cannot contact a cloud endpoint or expose
        # test captions to an untrusted local network.
        server = LanServer(bus, host='127.0.0.1', port=0)
        server.start()
        base = 'http://127.0.0.1:' + str(server.address[1])
        opener = build_opener(ProxyHandler({}))
        pin = server.gate.open()
        auth = _http(opener, base, '/api/v1/pair', payload={'pin': pin}, timeout=3)
        token = auth.get('token')
        if not isinstance(token, str) or len(token) < 16:
            raise RuntimeError('Real loopback PIN pairing did not yield a token')
        evidence['authenticated_http_pairing'] = True
        cursor = 0
        session = ''
        # Host translator fixtures exercise the network only and are NEVER
        # native acceptance. The real executable has an extra mandatory step:
        # actual Tesseract text, not a provided English literal, must traverse
        # the exact same CT2/engine/HTTP/ACK path and arrive before expiry.
        lines = list(_TEST_LINES)
        ocr_line = None
        if not injected:
            ocr_line, evidence['ocr_elapsed_ms'] = _real_ocr_sample()
            evidence['native_ocr_read_confirmed'] = True
            lines.append(ocr_line)
        for english in lines:
            src_seq = engine.on_text(english)
            if src_seq is None:
                raise RuntimeError('Caption engine rejected local neural probe')
            deadline = time.monotonic() + 17.0
            show = None
            while time.monotonic() < deadline:
                # EventBus uses actual long-poll, not an in-memory substitute.
                path = '/api/v1/events?' + urlencode({'after': cursor, 'session': session})
                packet = _http(opener, base, path, token=token, timeout=16)
                category = packet.get('type')
                if category == 'reset':
                    cursor = 0
                    session = packet.get('session', '')
                elif category == 'event':
                    evt = packet.get('event') or {}
                    cursor = evt.get('seq', cursor)
                    session = evt.get('session', session)
                    if (evt.get('kind') == 'show' and evt.get('source_seq') == src_seq
                            and evt.get('text') and evt.get('remaining_ms', 0) > 0):
                        show = evt
                        break
                elif category == 'heartbeat':
                    cursor = packet.get('seq', cursor)
                    session = packet.get('session', session)
                else:
                    raise RuntimeError('Unknown TV protocol response')
            if show is None:
                raise RuntimeError('Real neural subtitle did not reach HTTP TV poll within deadline')
            # No translation text is included in the evidence report.
            evidence['translated_show_events'] += 1
            ack = _http(opener, base, '/api/v1/ack', token=token,
                        payload={'session': show['session'], 'seq': show['seq']}, timeout=3)
            if ack.get('accepted') is not True:
                raise RuntimeError('Real LAN acknowledgement failed or subtitle expired')
            evidence['accepted_tv_receipts'] += 1
            if ocr_line is not None and english == ocr_line:
                evidence['ocr_to_neural_show_events'] += 1
        if bus.delivery_stats().acknowledged != len(lines):
            raise RuntimeError('LAN receipt statistics do not match actual HTTP ACKs')
        # The slow functional pipeline proves dependency wiring, NOT that a
        # consumer CPU can produce subtitles before the actual 1.6 s expiry.
        # This second real CPU/model probe is deliberately non-blocking for
        # build success: report a performance blocker separately, never
        # mislabel it as HDMI/PS5 acceptance. No fixture gets native evidence.
        if not injected:
            try:
                realtime = probe_production_deadline(backend)
                evidence['realtime_deadline_ms'] = realtime['deadline_ms']
                evidence['realtime_trials'] = realtime['trials']
                evidence['realtime_shown'] = realtime['shown']
                evidence['realtime_latencies_ms'] = realtime['latencies_ms']
                evidence['realtime_engine_candidate'] = bool(native and
                    realtime['all_within_deadline'])
            except Exception as real_time_exc:
                evidence['realtime_blocker'] = (type(real_time_exc).__name__
                    + ': ' + str(real_time_exc)[:180])
        evidence['status'] = ('passed' if native and not injected and
                              evidence['packaged_model_verified'] and
                              evidence['native_ocr_read_confirmed'] and
                              evidence['ocr_to_neural_show_events'] >= 1
                              else 'host_fixture_only')
    except Exception as exc:
        evidence['error'] = type(exc).__name__ + ': ' + str(exc)[:220]
    finally:
        if engine is not None:
            engine.close()
        if server is not None:
            server.stop()
        evidence['elapsed_ms'] = max(0, round((time.monotonic()-started)*1000))
    return evidence


def write_native_pipeline_report(destination: str | Path, *, runner=None) -> int:
    """Native PyInstaller --windowed EXE must always emit failure evidence."""
    target = Path(destination).expanduser().resolve()
    try:
        report = (runner or run_native_pipeline)()
    except Exception as exc:
        report = {'schema': 1, 'status': 'blocked',
                  'error': type(exc).__name__ + ': ' + str(exc)[:220],
                  'product_ready': False}
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + '.tmp')
    temp.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf8')
    os.replace(temp, target)
    return 0 if report.get('status') == 'passed' else 2
