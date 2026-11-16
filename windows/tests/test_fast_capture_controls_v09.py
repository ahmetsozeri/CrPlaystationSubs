"""Fast dialogue sampling controls: source only, not an ONVO/PS5 test."""
from pathlib import Path
import unittest
from crps.capture import OcrMonitor, CaptureRegion
from crps.settings import AppSettings

ROOT = Path(__file__).resolve().parents[2]

class FastCaptureTests(unittest.TestCase):
    def test_default_sampling_at_least_12_fps_for_250ms_captions(self):
        self.assertGreaterEqual(AppSettings().capture_fps, 12)
        self.assertLessEqual(AppSettings().capture_fps, 20)

    def test_monitor_caps_extreme_sampling_requests_to_protect_cpu(self):
        monitor = OcrMonitor(CaptureRegion(0,0,50,20), lambda *_: None,
                             lambda: None, fps=800,
                             source=object(), ocr=object())
        self.assertEqual(monitor.fps, 20)
        slow = OcrMonitor(CaptureRegion(0,0,50,20), lambda *_: None,
                          lambda: None, fps=-20, source=object(), ocr=object())
        self.assertEqual(slow.fps, 1)

    def test_ui_persists_capture_rate_instead_of_discarding_user_choice(self):
        source = (ROOT/'windows/crps/gui.py').read_text(encoding='utf-8')
        self.assertIn('capture_fps=float(self.fps_var.get())', source)
        self.assertIn('self.fps_var.set(str(int(cfg.capture_fps)))', source)
        self.assertIn('"15", "20"', source)

if __name__ == '__main__': unittest.main()
