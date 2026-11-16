"""Runs the TV event ordering logic using a real Java compiler (when installed)."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "android-tv"
SRC = ROOT / "app/src/main/java/com/crplaystationsubs/tv/CaptionOrderGuard.java"
TEST = ROOT / "tests/jvm/CaptionOrderGuardTest.java"


class AndroidJdkTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("javac") and shutil.which("java"),
                         "JDK not available; static tests still run")
    def test_real_java_caption_guard(self):
        with tempfile.TemporaryDirectory() as td:
            compile_result = subprocess.run(
                ["javac", "-encoding", "UTF-8", "-d", td, str(SRC), str(TEST)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=20
            )
            self.assertEqual(compile_result.returncode, 0, compile_result.stderr)
            run = subprocess.run(
                ["java", "-cp", td, "com.crplaystationsubs.tv.CaptionOrderGuardTest"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("16 assertions passed", run.stdout)
