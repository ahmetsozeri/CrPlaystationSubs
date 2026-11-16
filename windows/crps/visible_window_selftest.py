"""Native Win32 desktop pixels -> OCR -> bundled MarianMT -> CaptionEngine proof.

Creates an ORIGINAL local Tk test window. Not a PS5 receiver, ONVO HDMI
compositor test, nor a claim about the user's gameplay performance.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import tempfile
import time

from .capture import CaptureRegion, CaptureOccluded, RegionOcr, WindowScreenSource
from .contracts import normalized

TITLE = "CrPS Native Window Capture Proof"
EXAMPLES = ("Where are you going?", "We must leave now!")
REGION = CaptureRegion(58, 390, 900, 108)
MAX_AGE_MS = 1600


def words(text: str) -> tuple[str, ...]:
    return tuple(re.findall(r"[a-z]+", normalized(text).casefold()))


def matches_ocr(observed: str, expected: str) -> bool:
    return words(observed) == words(expected) and len(words(expected)) >= 3


def accepted_translation(english: str, turkish: str) -> bool:
    value = normalized(turkish)
    return 3 <= len(value) <= 240 and value.casefold() != normalized(english).casefold()


def failure_report(error: BaseException) -> dict:
    return {
        'schema': 1, 'status': 'blocked',
        'reason': type(error).__name__ + ': ' + str(error)[:260],
        'real_visible_windows_pixels_tested': False,
        'real_win32_occlusion_rejection': False,
        'real_bundled_neural_translation': False,
        'real_ps5_tested': False, 'remote_play_video_verified': False,
        'onvo_external_hdmi_tested': False, 'product_ready': False,
    }


def _draw(root, canvas, text: str):
    canvas.delete('all')
    canvas.create_rectangle(0, 0, 1040, 580, fill='#10243B', outline='')
    canvas.create_rectangle(20, 365, 1020, 525, fill='#060B12', outline='')
    canvas.create_text(520, 445, text=text, fill='#FFFFFF',
                       font=('Arial', 39, 'bold'), anchor='center')
    root.update_idletasks()
    root.update()


def _read_actual_pixels(root, source, ocr, english: str):
    last = None
    for _ in range(5):
        root.update()
        captured = time.monotonic()
        image = source.grab(REGION)
        recognized, confidence = ocr.read(image)
        last = (recognized, confidence, captured, round((time.monotonic()-captured)*1000))
        if matches_ocr(recognized, english):
            return last
        time.sleep(.15)  # composition can briefly show previous frame
    raise RuntimeError('Wrong real Windows OCR pixels: expected ' + repr(english)
                       + ', observed ' + repr(last[0] if last else None))


def _await_show(root, events, sequence, timeout=2.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        root.update()
        found = [event for event in events
                 if event.kind == 'show' and event.source_seq == sequence]
        if found:
            return found[-1]
        time.sleep(.025)
    raise RuntimeError('Real OCR+MarianMT missed CaptionEngine freshness deadline')


def _occlusion_test(root, tk, source):
    """Top-level HWND of unrelated window must be denied, never OCRed."""
    cover = tk.Toplevel(root)
    try:
        cover.title('Unrelated window: must NEVER OCR')
        cover.geometry('1050x590+55+55')
        cover.configure(background='#FE5500')
        cover.attributes('-topmost', True)
        cover.lift()
        cover.update_idletasks()
        cover.update()
        time.sleep(.25)
        try:
            source.grab(REGION)
        except CaptureOccluded:
            pass
        else:
            raise RuntimeError('Privacy failure: unrelated foreground window was captured')
    finally:
        cover.destroy()
        root.lift()
        root.update_idletasks()
        root.update()
        time.sleep(.15)
    source.grab(REGION)
    return True


def run_visible_native_window_selftest() -> dict:
    if os.name != 'nt':
        raise RuntimeError('Real visible-window selftest requires an interactive Windows desktop')
    import tkinter as tk
    from .model_bundle import packaged_dir, verify_model_manifest
    from .translation import CTranslate2Translator
    from .engine import CaptionEngine
    from .memory import TranslationMemory
    path = packaged_dir()
    if path is None or not verify_model_manifest(path):
        raise RuntimeError('Official bundled MarianMT model missing or corrupted')
    translator = CTranslate2Translator(path)
    warmed = translator.warm_up()
    ocr = RegionOcr()
    root = tk.Tk()
    try:
        root.title(TITLE)
        root.geometry('1040x580+55+55')
        root.resizable(False, False)
        canvas = tk.Canvas(root, width=1040, height=580,
                           highlightthickness=0, borderwidth=0, background='#10243B')
        canvas.pack(fill=tk.BOTH, expand=True)
        root.lift()
        root.update()
        source = WindowScreenSource(TITLE)
        samples = []
        with tempfile.TemporaryDirectory(prefix='crps-real-window-') as temp:
            memory = TranslationMemory(Path(temp)/'history.sqlite')
            events = []
            engine = CaptionEngine(translator, memory, events.append,
                                   max_age_ms=MAX_AGE_MS, worker_count=1,
                                   game='original-window-proof')
            try:
                for english in EXAMPLES:
                    _draw(root, canvas, english)
                    recognized, confidence, captured, ocr_ms = _read_actual_pixels(
                        root, source, ocr, english)
                    if not 0 <= confidence <= 1:
                        raise RuntimeError('Tesseract confidence invalid')
                    seq = engine.on_text(recognized, captured)
                    if seq is None:
                        raise RuntimeError('Real OCR frame declined by freshness engine')
                    event = _await_show(root, events, seq)
                    if not accepted_translation(recognized, event.text):
                        raise RuntimeError('Neural translation was empty or echoed English')
                    samples.append({'english': english, 'ocr': recognized,
                                    'ocr_confidence': round(confidence, 3),
                                    'ocr_elapsed_ms': ocr_ms, 'turkish': event.text,
                                    'engine_source_sequence': seq,
                                    'show_event_observed': True})
                    engine.on_blank()
                    time.sleep(.20)
                occlusion = _occlusion_test(root, tk, source)
                if engine.stats().shown != len(EXAMPLES):
                    raise RuntimeError('CaptionEngine SHOW event count incomplete')
            finally:
                engine.close()
    finally:
        root.destroy()
    return {
        'schema': 1, 'status': 'passed', 'host': 'real-windows-visible-desktop',
        'real_visible_windows_pixels_tested': True,
        'real_win32_occlusion_rejection': occlusion,
        'real_bundled_neural_translation': True,
        'warmup_ms': warmed, 'sample_count': len(samples), 'samples': samples,
        'real_ps5_tested': False, 'remote_play_video_verified': False,
        'onvo_external_hdmi_tested': False, 'product_ready': False,
    }


def write_visible_window_report(destination: str | Path, *, runner=None) -> int:
    """Atomic and fail-closed; synthetic fixture alone is not Windows proof."""
    target = Path(destination).expanduser().resolve()
    try:
        report = (runner or run_visible_native_window_selftest)()
        samples = report.get('samples', [])
        valid = (
            report.get('status') == 'passed' and
            report.get('host') == 'real-windows-visible-desktop' and
            report.get('real_visible_windows_pixels_tested') is True and
            report.get('real_win32_occlusion_rejection') is True and
            report.get('real_bundled_neural_translation') is True and
            report.get('sample_count') == len(EXAMPLES) and
            isinstance(samples, list) and len(samples) == len(EXAMPLES) and
            all(isinstance(row, dict) and
                row.get('show_event_observed') is True and
                matches_ocr(row.get('ocr', ''), EXAMPLES[i]) and
                accepted_translation(row.get('ocr', ''), row.get('turkish', ''))
                for i, row in enumerate(samples)) and
            report.get('real_ps5_tested') is False and
            report.get('remote_play_video_verified') is False and
            report.get('onvo_external_hdmi_tested') is False and
            report.get('product_ready') is False
        )
        if not valid:
            raise RuntimeError('Visible Windows OCR, CT2 or occlusion evidence incomplete')
    except Exception as error:
        report = failure_report(error)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + '.tmp')
    try:
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return 0 if report.get('status') == 'passed' else 2
