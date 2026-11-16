"""Static-only native Windows JDK bootstrap contracts (not Windows execution)."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[2]
class WindowsJdkBootstrapTests(unittest.TestCase):
    def test_java17_21_required_and_preferred_existing_jdk(self):
        text=(ROOT/'scripts/ensure_jdk_windows.ps1').read_text()
        self.assertIn('function Find-CrpsJdk',text)
        self.assertIn('function Test-CrpsJdk',text)
        self.assertIn(r'bin\javac.exe',text)
        self.assertIn('JAVA_HOME',text)
        self.assertIn('^(?i:e|evet|y|yes)$',text)
        self.assertIn('EclipseAdoptium.Temurin.17.JDK',text)
        self.assertIn('Read-Host',text)
        self.assertIn('if ($Offline)',text)
        self.assertNotIn('--accept-package-agreements',text)
        self.assertNotIn('--silent',text)
    def test_sdk_and_apk_builder_share_jdk_prep(self):
        for file in ('prepare_android_sdk_windows.ps1','build_tv_windows.ps1'):
            text=(ROOT/'scripts'/file).read_text()
            self.assertIn("'ensure_jdk_windows.ps1'",text)
            self.assertIn('ANDROID',text.upper())

if __name__=='__main__': unittest.main()
