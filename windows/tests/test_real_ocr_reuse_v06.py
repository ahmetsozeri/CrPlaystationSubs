import time
import unittest
from PIL import Image, ImageFont, ImageDraw
from crps.capture import CaptureRegion, OcrMonitor, RegionOcr

class ConstantImageSource:
    def __init__(self, image): self.image = image
    def grab(self, region): return self.image.copy()

class TestRealTesseractReuse(unittest.TestCase):
    def test_real_tesseract_one_inference_reused_on_identical_frames(self):
        from pathlib import Path
        font_path = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
        if not font_path.is_file(): self.skipTest('Test font unavailable')
        image=Image.new('RGB',(700,105),'white')
        ImageDraw.Draw(image).text((20,18),'We need to leave now!',fill='black',
                                   font=ImageFont.truetype(str(font_path),42))
        lines=[]
        try:
            runner=OcrMonitor(CaptureRegion(0,0,700,105),lambda en,ts:lines.append((en,ts)),
                              lambda:None,fps=10,source=ConstantImageSource(image),ocr=RegionOcr())
        except (ImportError, RuntimeError) as exc: self.skipTest(str(exc))
        runner.start()
        time.sleep(.67)
        runner.stop()
        stats=runner.stats()
        self.assertGreaterEqual(stats.captured,4)
        self.assertEqual(stats.recognized,1)
        self.assertGreaterEqual(stats.reused,2)
        self.assertEqual(len(lines),1)
        self.assertIn('leave',lines[0][0].lower())

if __name__ == '__main__': unittest.main()
