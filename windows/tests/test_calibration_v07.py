import unittest
from PIL import Image, ImageDraw, ImageFont
from crps.calibration import (region_from_fraction, clamp_region, suggested_regions,
                              CAPTION_BANDS)


class RegionCalibrationTests(unittest.TestCase):
    def test_fractional_region(self):
        roi = region_from_fraction((1920, 1080), .1, .75, .9, .95)
        self.assertEqual((roi.left, roi.top, roi.width, roi.height), (192, 810, 1536, 216))

    def test_bad_fraction_coordinates(self):
        for box in ((-.1, 0, .9, .8), (.9, .1, .1, .8), (0, 0, 1, 2)):
            with self.subTest(box=box), self.assertRaises(ValueError):
                region_from_fraction((100, 100), *box)

    def test_reverse_mouse_drag_and_clip(self):
        region = clamp_region((200,100), (190,90,-40,-20))
        self.assertEqual((region.left,region.top,region.width,region.height),(0,0,190,90))

    def test_too_small_drag_is_rejected(self):
        with self.assertRaises(ValueError): clamp_region((200,100),(10,10,11,11))

    def test_blank_ocr_candidates_rejected(self):
        class Blank:
            def read(self, img): return "", 0.0
        image=Image.new('RGB',(1280,720))
        self.assertEqual(suggested_regions(image,Blank()),[])

    def test_fuzzy_hud_text_rejected(self):
        class Bad:
            def read(self,img):return "HP 50", .95
        self.assertEqual(suggested_regions(Image.new('RGB',(1280,720)),Bad()),[])

    def test_suggestion_is_bounded(self):
        class Fake:
            def read(self,img):return "Where are we going today?", .97
        hits=suggested_regions(Image.new('RGB',(1280,720)),Fake())
        self.assertEqual(len(hits),len(CAPTION_BANDS))
        self.assertGreaterEqual(hits[0].confidence, .9)
        for hit in hits:
            self.assertTrue(0 <= hit.region.left < 1280)
            self.assertLessEqual(hit.region.left+hit.region.width,1280)
            self.assertLessEqual(hit.region.top+hit.region.height,720)

    def test_real_tesseract_subtitle_suggestion(self):
        import shutil
        if not shutil.which('tesseract'): self.skipTest('Tesseract not installed')
        image=Image.new('RGB',(1280,720),(25,28,42))
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
        ImageDraw.Draw(image).text((330,590),'We must leave this place now!',font=font,
                                   fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
        regions=suggested_regions(image)
        self.assertTrue(regions)
        self.assertIn('must leave',regions[0].english)
        self.assertLessEqual(regions[0].region.top,590)
        self.assertGreater(regions[0].region.top+regions[0].region.height,590)

if __name__ == '__main__':unittest.main()
