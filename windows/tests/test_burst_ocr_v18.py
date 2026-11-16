"""Production OCR monitor: do not lose an entire short dialogue while busy.

Frames are generated locally; mocked OCR isolates frame scheduling behavior.
This cannot establish recognition accuracy, PS5 input or ONVO latency.
"""
import threading
import time
import unittest
from unittest.mock import patch
from PIL import Image

from crps.capture import CaptureRegion, OcrMonitor, RegionOcr


class ScriptedFrames:
    def __init__(self, sequence):
        self.sequence=sequence
        self.count=0
        self._lock=threading.Lock()
    def grab(self, region):
        with self._lock:
            n=self.count
            self.count += 1
        code=self.sequence[min(n,len(self.sequence)-1)]
        return Image.new('L',(120,48),color=code)


class BlockFirstOcr:
    def __init__(self):
        self.first_started=threading.Event()
        self.release=threading.Event()
        self.calls=[]
    def read(self,image):
        code=image.getpixel((0,0))
        self.calls.append(code)
        if len(self.calls)==1:
            self.first_started.set()
            self.release.wait(2)
        return (f'Get out now {code}!', .99)


class TestBurstPreservation(unittest.TestCase):
    def test_new_dialogues_remain_queued_during_slow_ocr(self):
        source=ScriptedFrames([1]*2+[2]*3+[3]*3)
        reader=BlockFirstOcr()
        lines=[]
        monitor=OcrMonitor(CaptureRegion(0,0,120,48),
                            lambda en,ts: lines.append(en),lambda:None,
                            source=source,ocr=reader,fps=20,max_frame_age_s=1.8)
        try:
            monitor.start()
            self.assertTrue(reader.first_started.wait(.7))
            deadline=time.monotonic()+1.0
            while source.count<10 and time.monotonic()<deadline:
                time.sleep(.01)
            self.assertGreaterEqual(source.count,10)
            self.assertLessEqual(len(monitor._pending),3)
            reader.release.set()
            deadline=time.monotonic()+1.3
            while len(lines)<3 and time.monotonic()<deadline:
                time.sleep(.01)
            self.assertIn('Get out now 1!',lines)
            self.assertIn('Get out now 2!',lines)
            self.assertIn('Get out now 3!',lines)
            self.assertLess(lines.index('Get out now 2!'),lines.index('Get out now 3!'))
        finally:
            reader.release.set()
            monitor.stop()

    def test_flood_discards_oldest_pending_without_unbounded_growth(self):
        source=ScriptedFrames(list(range(1,25)))
        reader=BlockFirstOcr()
        monitor=OcrMonitor(CaptureRegion(0,0,120,48),lambda *_:None,
                           lambda:None,source=source,ocr=reader,
                           fps=20,max_frame_age_s=1.8)
        try:
            monitor.start()
            self.assertTrue(reader.first_started.wait(.7))
            deadline=time.monotonic()+1.3
            while source.count<22 and time.monotonic()<deadline:
                time.sleep(.01)
            self.assertLessEqual(len(monitor._pending),3)
            self.assertGreater(monitor.stats().overwritten,10)
        finally:
            reader.release.set()
            monitor.stop()

    def test_identical_pending_images_compress_to_single_ocr_batch(self):
        source=ScriptedFrames([7]*50)
        reader=BlockFirstOcr()
        monitor=OcrMonitor(CaptureRegion(0,0,120,48),lambda *_: None,
                           lambda:None,source=source,ocr=reader,fps=20)
        try:
            monitor.start()
            self.assertTrue(reader.first_started.wait(.7))
            deadline=time.monotonic()+.4
            while source.count<5 and time.monotonic()<deadline:
                time.sleep(.01)
            self.assertEqual(len(monitor._pending),1)
            self.assertGreaterEqual(monitor._pending[-1].repeats,3)
            reader.release.set()
            time.sleep(.13)
            self.assertGreaterEqual(monitor.stats().reused,2)
        finally:
            reader.release.set()
            monitor.stop()


class TestDirectShowFastMode(unittest.TestCase):
    def test_20fps_virtual_camera_matches_windows_gui_setting(self):
        from crps.video_devices import FFmpegDirectShowSource
        source = FFmpegDirectShowSource('Local virtual camera', fps=20, platform='nt')
        command = source.command(CaptureRegion(10,20,640,120))
        self.assertIn('crop=640:120:10:20:exact=1,fps=20', command)


class TestOcrAdaptivePreprocessing(unittest.TestCase):
    def _data(self,conf):
        return {'text':['We','must','leave','now!'],'conf':[str(conf)]*4}

    def test_readable_full_size_captions_skip_unnecessary_upscaling(self):
        ocr=RegionOcr()
        image=Image.new('RGB',(880,110),'white')
        widths=[]
        def fake(image,**kwargs):
            widths.append(image.width)
            return self._data(96)
        with patch.object(ocr.pt,'image_to_data',fake):
            out=ocr.read(image)
        self.assertEqual(widths,[880])
        self.assertEqual(out[0],'We must leave now!')

    def test_uncertain_full_size_ocr_falls_back_to_2x(self):
        ocr=RegionOcr()
        widths=[]
        def fake(image,**kwargs):
            widths.append(image.width)
            return self._data(49 if image.width==880 else 91)
        with patch.object(ocr.pt,'image_to_data',fake):
            text,confidence=ocr.read(Image.new('RGB',(880,110),'white'))
        self.assertEqual(widths,[880,1760])
        self.assertGreater(confidence,.9)

    def test_small_region_uses_original_enlargement_only(self):
        ocr=RegionOcr()
        widths=[]
        with patch.object(ocr.pt,'image_to_data',side_effect=lambda image,**kwargs:
                          (widths.append(image.width) or self._data(92))):
            ocr.read(Image.new('RGB',(220,45),'white'))
        self.assertEqual(widths,[440])

if __name__=='__main__':unittest.main()
