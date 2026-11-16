"""Ensure Windows user can run the neural/video acceptance without extra Python setup."""
import unittest
from pathlib import Path

class WindowsVideoLaunchContracts(unittest.TestCase):
    def test_user_facing_batch_prefers_real_binary_and_model_venv(self):
        root=Path(__file__).resolve().parents[2]
        content=(root/'RUN_REAL_VIDEO_TEST.cmd').read_text(encoding='utf-8')
        self.assertIn('CrPlaystationSubs.exe',content)
        self.assertIn('windows\\.venv\\Scripts\\python.exe',content)
        self.assertIn('--accept-video',content)
        self.assertIn('REAL_VIDEO_ACCEPTANCE.json',content)
        self.assertNotIn('echo  Model ready',content)

    def test_user_can_reuse_calibrated_roi_from_settings(self):
        root=Path(__file__).resolve().parents[2]
        content=(root/'windows/start.py').read_text(encoding='utf-8')
        self.assertIn('configured.region_left',content)
        self.assertIn('configured.region_top',content)
        self.assertIn('configured.region_width',content)
        self.assertIn('configured.region_height',content)
        self.assertIn("'product_ready'",content)

if __name__ == '__main__': unittest.main()
