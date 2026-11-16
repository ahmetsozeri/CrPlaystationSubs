"""Real production monitor tests: generated pixel data, no mocked PS5 video."""
import threading
import time
import unittest
from PIL import Image
from crps.capture import CaptureRegion, FrameOcrCache, OcrMonitor


class CountingOcr:
    def __init__(self, delay=0.0):
        self.calls = 0
        self.delay = delay
        self.entered = threading.Event()

    def read(self, image):
        self.entered.set()
        time.sleep(self.delay)
        self.calls += 1
        return (f"We should move now {image.getpixel((0, 0))}", 0.98)


class ChangingFrames:
    def __init__(self, change_every=1):
        self.n = 0
        self.change_every = change_every

    def grab(self, region):
        self.n += 1
        return Image.new("L", (80, 24), self.n // self.change_every % 256)


class TestFrameOcrCache(unittest.TestCase):
    def test_same_exact_image_reuses_recognition_but_one_pixel_forces_new_ocr(self):
        ocr = CountingOcr()
        cache = FrameOcrCache()
        img = Image.new('L', (120, 25), 244)
        a, hit = cache.read(img, ocr)
        self.assertFalse(hit)
        b, hit = cache.read(img.copy(), ocr)
        self.assertTrue(hit)
        self.assertEqual(a, b)
        img.putpixel((11, 3), 0)
        _, hit = cache.read(img, ocr)
        self.assertFalse(hit)
        self.assertEqual(ocr.calls, 2)

    def test_large_image_disables_reuse_to_bound_memory(self):
        ocr = CountingOcr()
        cache = FrameOcrCache(max_bytes=10)
        img = Image.new('RGB', (50, 20), 'white')
        self.assertFalse(cache.read(img, ocr)[1])
        self.assertFalse(cache.read(img, ocr)[1])
        self.assertEqual(ocr.calls, 2)


class TestLatestOnlyOcr(unittest.TestCase):
    def test_slow_ocr_never_stops_frame_capture_and_coalesces_backlog(self):
        source = ChangingFrames()
        ocr = CountingOcr(delay=.23)
        output = []
        monitor = OcrMonitor(CaptureRegion(0,0,80,24), lambda txt,stamp: output.append(txt),
                             lambda: None, fps=12, source=source, ocr=ocr,
                             max_frame_age_s=1.0)
        try:
            monitor.start()
            self.assertTrue(ocr.entered.wait(1))
            time.sleep(.79)
        finally:
            monitor.stop()
        data = monitor.stats()
        self.assertGreaterEqual(data.captured, 6)
        self.assertGreater(data.captured, data.recognized)
        self.assertGreater(data.overwritten, 0)
        self.assertGreaterEqual(data.accepted, 1)
        self.assertGreaterEqual(len(output), 1)

    def test_bounded_age_drops_slow_result_and_never_sends_stale_text(self):
        ocr = CountingOcr(delay=.20)
        output = []
        monitor = OcrMonitor(CaptureRegion(0,0,80,24), lambda txt,stamp: output.append(txt),
                             lambda: None, fps=6, source=ChangingFrames(), ocr=ocr,
                             max_frame_age_s=.10)
        try:
            monitor.start()
            self.assertTrue(ocr.entered.wait(1))
            time.sleep(.37)
        finally:
            monitor.stop()
        self.assertEqual(output, [])
        self.assertGreaterEqual(monitor.stats().stale, 1)

    def test_identical_frames_advance_stability_without_repeating_ocr(self):
        source = ChangingFrames(change_every=1000)
        ocr = CountingOcr(delay=.0)
        output = []
        monitor = OcrMonitor(CaptureRegion(0,0,80,24), lambda txt,stamp: output.append(txt),
                             lambda: None, fps=12, source=source, ocr=ocr,
                             strong_confidence=1.0, stable_reads=2)
        try:
            monitor.start()
            time.sleep(.40)
        finally:
            monitor.stop()
        self.assertEqual(len(output), 1)
        self.assertEqual(ocr.calls, 1)
        self.assertGreaterEqual(monitor.stats().reused, 2)

    def test_stop_does_not_publish_callback_late(self):
        ocr = CountingOcr(delay=.32)
        output = []
        monitor = OcrMonitor(CaptureRegion(0,0,80,24), lambda txt,stamp: output.append(txt),
                             lambda: None, fps=10, source=ChangingFrames(), ocr=ocr)
        monitor.start()
        self.assertTrue(ocr.entered.wait(1))
        monitor.stop()
        self.assertEqual(output, [])
        self.assertFalse(any(thread.is_alive() for thread in monitor._threads))


if __name__ == '__main__': unittest.main()
