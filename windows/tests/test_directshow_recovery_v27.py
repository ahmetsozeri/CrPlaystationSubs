"""Real subprocess timeout/EOF tests and production OCR restart behavior.

No native DirectShow, PS5, Windows executable or physical TV is being tested.
"""
import subprocess
import sys
import threading
import time
import unittest

from PIL import Image

from crps.capture import CaptureRegion, OcrMonitor
from crps.video_devices import RawRgbStream, FFmpegDirectShowSource


class RawPipeTimeoutTests(unittest.TestCase):
    def test_real_subprocess_hang_returns_error_instead_of_blocking_forever(self):
        # Python child deliberately produces NO pixels, mirroring a device
        # that connected but stopped delivering frames. The production reader
        # must time out and close the process without leaving it running.
        cmd = [sys.executable, '-u', '-c', 'import time; time.sleep(60)']
        stream = RawRgbStream(cmd, 32, 32, frame_timeout_s=.22)
        try:
            started = time.monotonic()
            with self.assertRaisesRegex(RuntimeError, 'timeout'):
                stream.read()
            self.assertLess(time.monotonic() - started, 1.2)
        finally:
            stream.close()
            self.assertIsNotNone(stream._process.poll())

    def test_last_complete_frame_retained_after_subprocess_exit(self):
        cmd = [sys.executable, '-u', '-c',
               'import sys; sys.stdout.buffer.write(bytes([10,40,220])*16); '
               'sys.stdout.buffer.flush()']
        stream = RawRgbStream(cmd, 4, 4, frame_timeout_s=2.5)
        try:
            img = stream.read()
            self.assertEqual(img.getpixel((0, 0)), (10, 40, 220))
            with self.assertRaisesRegex(RuntimeError, 'ended|disconnected'):
                stream.read()
        finally: stream.close()

    def test_queue_remains_bounded_when_video_faster_than_consumer(self):
        cmd = [sys.executable, '-u', '-c',
               'import sys; sys.stdout.buffer.write(bytes([30,50,70])*16*900); '
               'sys.stdout.buffer.flush()']
        stream = RawRgbStream(cmd, 4, 4, frame_timeout_s=1)
        try:
            time.sleep(.1)
            self.assertLessEqual(stream._frames.qsize(), 1)
            self.assertEqual(stream.read().size, (4, 4))
        finally: stream.close()

    def test_reject_unbounded_timeout(self):
        with self.assertRaises(ValueError):
            RawRgbStream(['ffmpeg'], 10, 10, frame_timeout_s=0)


class StagedVideoSource:
    def __init__(self, *, failures=1, repeats=False):
        self.failures = failures
        self.repeats = repeats
        self.reopened = 0
        self.reads = 0
        self.closed = False
        self.first_read = threading.Event()
    def grab(self, region):
        self.reads += 1
        if self.repeats and self.reads % 2 == 1:
            raise RuntimeError('camera disconnected again')
        if self.reopened < self.failures:
            raise RuntimeError('ffmpeg frame timeout')
        self.first_read.set()
        return Image.new('RGB', (region.width, region.height), 'white')
    def reopen(self): self.reopened += 1
    def close(self): self.closed = True


class ImmediateOcr:
    def read(self, frame): return 'Run!', .99


class MonitorRestartTests(unittest.TestCase):
    def test_transient_directshow_failure_reopens_and_recovers(self):
        cam = StagedVideoSource()
        messages = []
        subtitles = []
        monitor = OcrMonitor(CaptureRegion(0, 0, 180, 70),
                             lambda text, stamp: subtitles.append(text), lambda: None,
                             on_status=messages.append, source=cam, ocr=ImmediateOcr(), fps=20)
        try:
            monitor.start()
            cutoff = time.monotonic()+2
            while not subtitles and time.monotonic()<cutoff: time.sleep(.02)
            self.assertEqual(subtitles, ['Run!'])
            self.assertEqual(monitor.stats().reconnects, 1)
            self.assertGreaterEqual(monitor.stats().capture_errors, 1)
            self.assertTrue(any('yeniden başladı' in msg for msg in messages))
        finally: monitor.stop()
        self.assertTrue(cam.closed)

    def test_repeated_reconnects_are_bounded_even_between_successes(self):
        cam = StagedVideoSource(failures=0, repeats=True)
        messages=[]
        monitor=OcrMonitor(CaptureRegion(0, 0, 180, 70),
                           lambda *_: None, lambda: None,
                           on_status=messages.append, source=cam, ocr=ImmediateOcr(), fps=20)
        try:
            monitor.start()
            self.assertTrue(monitor._stop.wait(7), 'Recurring source never stopped')
            self.assertEqual(monitor.stats().reconnects, 5)
            self.assertTrue(any('OCR capture failed' in msg for msg in messages))
        finally: monitor.stop()

    def test_old_ocr_completing_after_reconnect_never_reaches_tv(self):
        reading_old = threading.Event()
        reconnected = threading.Event()
        unblock = threading.Event()
        class Source:
            calls = 0
            def grab(self, region):
                self.calls += 1
                if self.calls == 2:
                    self.assertion = reading_old.wait(2)
                    raise RuntimeError('virtual camera unplugged')
                return Image.new('RGB', (region.width, region.height),
                                 'red' if self.calls == 1 else 'green')
            def reopen(self): reconnected.set()
            def close(self): pass
        class SlowFirstOcr:
            calls = 0
            def read(self, image):
                self.calls += 1
                if self.calls == 1:
                    reading_old.set()
                    unblock.wait(2)
                    return ('Old line is no longer on screen!', .99)
                return ('Run!', .99)
        captions=[]
        source=Source()
        monitor=OcrMonitor(CaptureRegion(0,0,160,70),
                           lambda text, stamp: captions.append(text), lambda: None,
                           source=source, ocr=SlowFirstOcr(), fps=20)
        try:
            monitor.start()
            self.assertTrue(reconnected.wait(2))
            unblock.set()
            deadline=time.monotonic()+2
            while not captions and time.monotonic()<deadline:
                time.sleep(.01)
            self.assertIn('Run!', captions)
            self.assertNotIn('Old line is no longer on screen!', captions)
            self.assertGreaterEqual(monitor.stats().stale, 1)
        finally:
            unblock.set()
            monitor.stop()

    def test_user_stop_does_not_trigger_reopen(self):
        cam = StagedVideoSource(failures=0)
        monitor = OcrMonitor(CaptureRegion(0, 0, 180, 70),
                             lambda *_: None, lambda: None, source=cam, ocr=ImmediateOcr())
        monitor.start()
        monitor.stop()
        self.assertEqual(cam.reopened, 0)

    def test_directshow_reopen_disposes_stale_stream_but_not_user_stop(self):
        device = FFmpegDirectShowSource('Virtual HDMI input', platform='nt')
        class Reader:
            was_closed = False
            def close(self): self.was_closed=True
        old = Reader()
        device._reader = old
        device.reopen()
        self.assertTrue(old.was_closed)
        self.assertIsNone(device._reader)
        self.assertEqual(device.reconnects,1)
        device.close()
        with self.assertRaisesRegex(RuntimeError, 'closed'):
            device.reopen()


if __name__ == '__main__': unittest.main()
