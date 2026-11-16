"""Independent window ROI scaling + game profile tests; no real Windows session."""
import tempfile
import unittest
from pathlib import Path
from crps.capture import CaptureRegion, scaled_window_region, WindowScreenSource
from crps.game_profiles import GameProfileStore
from crps.settings import AppSettings


class WindowScaleTests(unittest.TestCase):
    def test_full_hd_to_half_resolution_preserves_relative_caption_position(self):
        initial = CaptureRegion(280, 850, 1350, 160)
        scaled = scaled_window_region(initial, (1920, 1080), (1280, 720))
        self.assertEqual(scaled, CaptureRegion(187, 567, 900, 106))

    def test_same_size_is_identity(self):
        region = CaptureRegion(180, 510, 800, 120)
        self.assertEqual(scaled_window_region(region, (1200, 700), (1200, 700)), region)

    def test_resize_keeps_right_and_lower_edges_within_window(self):
        scaled = scaled_window_region(CaptureRegion(150, 750, 1760, 320),
                                      (1920, 1080), (720, 405))
        self.assertLessEqual(scaled.left + scaled.width, 720)
        self.assertLessEqual(scaled.top + scaled.height, 405)

    def test_invalid_region_and_reference_rejected(self):
        for base in ((0, 0), (1920, -1)):
            with self.assertRaises(ValueError):
                scaled_window_region(CaptureRegion(10, 10, 50, 20), base, (1280, 720))
        with self.assertRaises(ValueError):
            scaled_window_region(CaptureRegion(1900, 10, 50, 20), (1920,1080), (1280,720))
        with self.assertRaises(ValueError):
            WindowScreenSource('PS Remote Play', (0, 0))

    def test_profile_20_fps_and_reference_saved_without_losing_roi(self):
        with tempfile.TemporaryDirectory() as root:
            store = GameProfileStore(Path(root))
            cfg = AppSettings(game='Game A', capture_window_title='PS Remote Play',
                              capture_fps=20, window_reference_width=1920,
                              window_reference_height=1080, region_left=200,
                              region_top=800, region_width=1400, region_height=150)
            store.save(cfg)
            saved = store.load('Game A')
            self.assertEqual(saved.capture_fps, 20)
            self.assertEqual(saved.window_reference_width, 1920)
            self.assertEqual(saved.region_top, 800)

    def test_partial_calibration_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            store = GameProfileStore(Path(root))
            with self.assertRaises(ValueError):
                store.save(AppSettings(game='Game A', window_reference_width=1280))


if __name__ == '__main__': unittest.main()
