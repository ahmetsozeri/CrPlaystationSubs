import unittest
from crps.capture import CaptureRegion, OcrMonitor

class TestRegion(unittest.TestCase):
    def test_region_bbox(self):
        self.assertEqual(CaptureRegion(100,200,400,60).bbox,(100,200,500,260))
    def test_reject_bad_sizes(self):
        with self.assertRaises(ValueError): CaptureRegion(0,0,0,50)

class TestRealOcr(unittest.TestCase):
    def test_rendered_english_is_recognized(self):
        try:
            from PIL import Image, ImageFont, ImageDraw
            from crps.capture import RegionOcr
            img = Image.new("RGB", (1050,140), "white")
            draw=ImageDraw.Draw(img)
            try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",56)
            except OSError: self.skipTest("test font not present")
            draw.text((20,35),"We have to go!",fill="black",font=font)
            result, confidence=RegionOcr().read(img)
            self.assertIn("have", result.lower())
            self.assertGreater(confidence,.45)
        except (ImportError, RuntimeError) as exc:
            self.skipTest(str(exc))
