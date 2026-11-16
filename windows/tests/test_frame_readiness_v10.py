import unittest
from PIL import Image, ImageDraw
from crps.frame_readiness import inspect_frame

class FrameReadinessTests(unittest.TestCase):
    def test_blank_black_window_will_warn(self):
        check = inspect_frame(Image.new('RGB',(1280,720),(0,0,0)))
        self.assertEqual(check.status,'blank_sample')
        self.assertEqual(check.luma_stddev,0)

    def test_unmoving_white_splash_is_not_claimed_as_valid_video(self):
        self.assertEqual(inspect_frame(Image.new('RGB',(320,100),'white')).status,'blank_sample')

    def test_colored_game_like_frame_is_readable(self):
        image = Image.new('RGB',(1280,720),'#18294d')
        d = ImageDraw.Draw(image)
        d.rectangle((100,80,760,520),fill='#d0e1b2')
        d.text((240,560),'We are leaving now!', fill='white')
        check = inspect_frame(image)
        self.assertEqual(check.status,'usable_sample')
        self.assertGreater(check.luma_stddev,10)

    def test_too_small_image_rejected(self):
        with self.assertRaises(ValueError): inspect_frame(Image.new('RGB',(16,16)))

if __name__=='__main__': unittest.main()
