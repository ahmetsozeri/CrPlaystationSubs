"""Checks the actual original-video generator without claiming pretrained inference."""
import tempfile
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from generate_original_video_smoke import generate


class OriginalVideoSmokeTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('tesseract'),
                         'FFmpeg + real Tesseract not installed on test machine')
    def test_original_video_has_real_readable_subtitle_frames(self):
        root = Path(__file__).resolve().parents[1]
        sys.path.insert(0,str(root/'windows'))
        from crps.video_benchmark import benchmark
        from crps.capture import CaptureRegion
        with tempfile.TemporaryDirectory() as td:
            video=Path(td)/'original.mp4'
            proof=generate(video)
            self.assertEqual(proof['frames'],72)
            self.assertFalse(proof['real_ps5_source'])
            self.assertFalse(proof['physical_onvo_hdmi_tested'])
            result=benchmark(video,CaptureRegion(0,0,850,125),fps=8)
            self.assertGreater(result.frame_count,45)
            self.assertGreaterEqual(result.accepted_count,2)
            self.assertFalse(any('torch' in word.lower() for word in (x['text'] for x in result.observations)))

    def test_generator_is_offline_and_original(self):
        from generate_original_video_smoke import LINES
        self.assertEqual(LINES,('Where are you going?','Thank you.','We must leave now!'))
        root=Path(__file__).resolve().parents[1]
        src=(root/'scripts/generate_original_video_smoke.py').read_text()
        self.assertNotIn('requests.get(',src)
        self.assertNotIn('urlopen(',src)
        self.assertIn('real_ps5_source',src)

if __name__ == '__main__':unittest.main()
