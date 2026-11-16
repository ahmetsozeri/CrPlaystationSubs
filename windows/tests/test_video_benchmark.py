"""Real FFmpeg -> real Tesseract -> original OCR change detector test."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from crps.capture import CaptureRegion
from crps.video_benchmark import benchmark


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("tesseract"),
                     "Requires FFmpeg and Tesseract CLI")
class TestVideoBenchmark(unittest.TestCase):
    def test_short_video_transitions_are_detected_by_real_ocr(self):
        from PIL import Image, ImageDraw, ImageFont
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if not Path(font_path).exists():
                self.skipTest("No reference font on this host")
            font = ImageFont.truetype(font_path, 38)
            lines = ["We must leave now!", "They are coming!", "Wait for me!"]
            for i in range(12):
                img = Image.new("RGB", (760, 140), (6, 13, 23))
                drawer = ImageDraw.Draw(img)
                drawer.text((32, 40), lines[i // 4], font=font, fill=(250, 250, 250))
                img.save(root / f"frame_{i:03d}.png")
            video = root / "dialogue.mp4"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                            "-framerate", "8", "-i", str(root / "frame_%03d.png"),
                            "-c:v", "mpeg4", "-q:v", "2", str(video)], check=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            result = benchmark(video, CaptureRegion(0, 0, 760, 140), 8)
            seen = [v["text"] for v in result.observations if v["kind"] == "text"]
            self.assertEqual(result.frame_count, 12)
            self.assertEqual(seen, lines)
            self.assertEqual(result.accepted_count, 3)
            self.assertGreater(result.average_ocr_ms, 0)
