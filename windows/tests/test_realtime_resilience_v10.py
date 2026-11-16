"""Actual production CaptionEngine/OcrMonitor tested with controlled faults.

No assertions about PS5, natively running Windows, a neural translator or TV hardware.
"""
import threading
import time
import unittest

from PIL import Image

from crps.capture import CaptureRegion, OcrMonitor
from crps.engine import CaptionEngine
from crps.lan import EventBus


class SlowHistory:
    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
    def log(self, *args):
        self.entered.set()
        self.release.wait(2)


class BrokenHistory:
    def log(self, *args):
        raise OSError('disk error')


class FastTranslator:
    def translate(self, english, game='default'):
        return {'One': 'Bir', 'Two': 'İki'}.get(english, 'Hazır')


class UncachedMemory:
    def find(self, english, game):
        return None


class RealTimeOrderingTests(unittest.TestCase):
    def test_subtitle_published_before_slow_history_write(self):
        history = SlowHistory()
        bus = EventBus()
        engine = CaptionEngine(FastTranslator(), UncachedMemory(), bus.send,
                               history=history)
        try:
            seq = engine.on_text('One')
            end = time.monotonic() + .65
            seen = None
            while time.monotonic() < end:
                with bus._condition:
                    evt = bus._latest
                if evt is not None and evt.kind == 'show' and evt.source_seq == seq:
                    seen = evt
                    break
                time.sleep(.005)
            self.assertIsNotNone(seen, 'A blocking SQLite write delayed live TV publication')
            self.assertEqual(seen.text, 'Bir')
            self.assertTrue(history.entered.wait(.3))
        finally:
            history.release.set()
            engine.close()

    def test_broken_history_does_not_kill_translation_workers(self):
        bus = EventBus()
        messages = []
        engine = CaptionEngine(FastTranslator(), UncachedMemory(), bus.send,
                               history=BrokenHistory(), on_status=messages.append)
        try:
            engine.on_text('One')
            engine.on_blank()
            last_seq = engine.on_text('Two')
            end = time.monotonic() + .65
            while time.monotonic() < end:
                with bus._condition:
                    event = bus._latest
                if event and event.kind == 'show' and event.source_seq == last_seq:
                    self.assertEqual(event.text, 'İki')
                    break
                time.sleep(.01)
            else:
                self.fail('Broken history stopped caption processing')
            self.assertTrue(any('geçmişi' in status for status in messages))
        finally:
            engine.close()


class OCRStub:
    def read(self, frame):
        return ('Run!', .99)


class TransientCapture:
    def __init__(self, failures):
        self.failures = failures
        self.reads = 0
    def grab(self, region):
        self.reads += 1
        if self.reads <= self.failures:
            raise OSError('presentation changed')
        return Image.new('RGB', (region.width, region.height), 'white')


class PersistentExternalCapture(TransientCapture):
    def close(self):
        pass


class CaptureRecoveryTests(unittest.TestCase):
    def test_recovers_after_temporary_grab_errors_without_stale_frame(self):
        lines = []
        status = []
        source = TransientCapture(2)
        monitor = OcrMonitor(CaptureRegion(0, 0, 240, 55),
                             lambda text, stamp: lines.append((text, stamp)),
                             lambda: None, status.append,
                             fps=20, source=source, ocr=OCRStub())
        try:
            monitor.start()
            end = time.monotonic() + 2
            while time.monotonic() < end and not lines:
                time.sleep(.02)
            self.assertTrue(lines)
            self.assertEqual(lines[0][0], 'Run!')
            self.assertGreaterEqual(source.reads, 3)
            self.assertTrue(any('yeniden başladı' in item for item in status))
        finally:
            monitor.stop()

    def test_permanent_grab_failure_stops_after_bounded_retries(self):
        status = []
        source = TransientCapture(100)
        monitor = OcrMonitor(CaptureRegion(0, 0, 240, 55),
                             lambda *_: None, lambda: None, status.append,
                             fps=20, source=source, ocr=OCRStub())
        try:
            monitor.start()
            self.assertTrue(monitor._stop.wait(4))
            self.assertEqual(source.reads, 5)
            self.assertTrue(any('OCR capture failed' in item for item in status))
        finally:
            monitor.stop()

    def test_external_ffmpeg_reader_requires_reinitialization(self):
        source = PersistentExternalCapture(100)
        monitor = OcrMonitor(CaptureRegion(0, 0, 240, 55),
                             lambda *_: None, lambda: None,
                             fps=20, source=source, ocr=OCRStub())
        try:
            monitor.start()
            self.assertTrue(monitor._stop.wait(1))
            self.assertEqual(source.reads, 1)
        finally:
            monitor.stop()

if __name__ == '__main__':
    unittest.main()
