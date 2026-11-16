"""Live FFmpeg raw RGB => real Tesseract => actual caption engine test.

Not an actual DirectShow device or PS5; it validates the shared decoder-to-OCR
code using original synthetic text from local FFmpeg's lavfi generator.
"""
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from crps.capture import CaptureRegion, OcrMonitor
from crps.video_devices import RawRgbStream
from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.translation import MemoryTranslator


class LiveVideoOcrPipelineTest(unittest.TestCase):
    def test_live_rawvideo_reader_to_real_ocr_and_caption(self):
        if not shutil.which('ffmpeg') or not shutil.which('tesseract'):
            self.skipTest('FFmpeg and Tesseract required')
        font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
        if not Path(font).is_file(): self.skipTest('Host font missing')
        text = 'We have to leave now!'
        filt = 'drawtext=fontfile=' + font + ':text=We\\ have\\ to\\ leave\\ now!:fontcolor=white:fontsize=33:x=180:y=50'
        command=['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi',
                 '-i','color=c=black:s=900x140:r=6','-vf',filt,
                 '-pix_fmt','rgb24','-f','rawvideo','pipe:1']
        class VideoInput:
            def __init__(self): self.stream=RawRgbStream(command,900,140)
            def grab(self, region): return self.stream.read()
            def close(self): self.stream.close()
        with tempfile.TemporaryDirectory() as folder:
            memory=TranslationMemory(Path(folder)/'m.sqlite')
            memory.add(text,'Hemen gitmeliyiz!')
            events=[]
            engine=CaptionEngine(MemoryTranslator(memory), memory, events.append)
            source=VideoInput()
            monitor=OcrMonitor(CaptureRegion(0,0,900,140),
                              engine.on_text,engine.on_blank,
                              source=source,fps=6)
            try:
                monitor.start()
                deadline=time.monotonic()+4
                while time.monotonic()<deadline and not any(x.kind=='show' for x in events):
                    time.sleep(.08)
                self.assertTrue(any(e.kind=='show' and e.text=='Hemen gitmeliyiz!' for e in events),
                                f'No Turkish caption. OCR stats={monitor.stats()}')
                self.assertGreaterEqual(monitor.stats().accepted,1)
            finally:
                monitor.stop()
                engine.close()

if __name__=='__main__': unittest.main()
