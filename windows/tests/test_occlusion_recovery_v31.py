"""A temporarily foreground app must pause OCR then resume without user restart."""
import threading
import time
import unittest
from PIL import Image
from crps.capture import CaptureOccluded, CaptureRegion, OcrMonitor


class TestOcr:
    def read(self, image):
        return ('Back to the game!', .99)


class CoveredSource:
    def __init__(self):
        self.uncover=threading.Event()
        self.first_call=threading.Event()
        self.calls=0
    def grab(self,region):
        self.calls+=1
        self.first_call.set()
        if not self.uncover.is_set(): raise CaptureOccluded('other window')
        return Image.new('RGB',(region.width,region.height),'white')


class OcclusionRecoveryTests(unittest.TestCase):
    def test_five_seconds_occluded_does_not_kill_monitor_and_resumes(self):
        source=CoveredSource();messages=[];translated=[];clears=[]
        monitor=OcrMonitor(CaptureRegion(0,0,300,80),lambda text,stamp:translated.append(text),
                           lambda: clears.append('cleared'),messages.append,source=source,
                           ocr=TestOcr(),fps=20)
        try:
            monitor.start()
            self.assertTrue(source.first_call.wait(1))
            time.sleep(1.65)
            self.assertFalse(monitor._stop.is_set())
            self.assertEqual(clears,['cleared'])
            self.assertEqual(translated,[])
            self.assertEqual(monitor.stats().occlusion_pauses,1)
            self.assertEqual(monitor.stats().captured,0)
            source.uncover.set()
            until=time.monotonic()+2
            while time.monotonic()<until and not translated:time.sleep(.02)
            self.assertEqual(translated,['Back to the game!'])
            self.assertTrue(any('otomatik devam' in status for status in messages))
            self.assertEqual(monitor.stats().occlusion_pauses,1)
        finally:
            monitor.stop()

    def test_user_can_stop_while_window_remains_covered(self):
        source=CoveredSource()
        monitor=OcrMonitor(CaptureRegion(0,0,300,80),lambda *_:None,
                           lambda:None,source=source,ocr=TestOcr())
        try:
            monitor.start()
            self.assertTrue(source.first_call.wait(1))
            monitor.stop()
            self.assertTrue(monitor._stop.is_set())
            self.assertFalse(any(t.is_alive() for t in monitor._threads))
        finally:
            monitor.stop()

    def test_unrelated_permanent_video_failure_still_terminates(self):
        class Broken:
            def grab(self,region): raise OSError('camera disconnected')
        monitor=OcrMonitor(CaptureRegion(0,0,300,80),lambda *_:None,
                           lambda:None,source=Broken(),ocr=TestOcr(),fps=20)
        try:
            monitor.start()
            self.assertTrue(monitor._stop.wait(4))
            self.assertEqual(monitor.stats().occlusion_pauses,0)
            self.assertEqual(monitor.stats().capture_errors,5)
        finally:
            monitor.stop()

if __name__=='__main__':unittest.main()
