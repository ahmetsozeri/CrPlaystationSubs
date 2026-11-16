"""PowerShell static checks (Windows runtime/Gradle downloads cannot be tested here)."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[2]

class AndroidBuildBootstrapTests(unittest.TestCase):
    def test_pinned_gradle_distribution_is_sha256_verified_before_extract(self):
        source=(ROOT/'scripts/build_tv_windows.ps1').read_text('utf-8')
        self.assertIn("$gradleVersion = '8.7'",source)
        self.assertIn('services.gradle.org/distributions/gradle-',source)
        self.assertIn('Get-FileHash -Algorithm SHA256',source)
        self.assertLess(source.index("if ($actual -ne $expected)"),source.index('Expand-Archive'))
        self.assertIn('Geçerli resmi Gradle SHA-256',source)

    def test_android_platform_and_jdk_checks_precede_download(self):
        source=(ROOT/'scripts/build_tv_windows.ps1').read_text('utf-8')
        self.assertLess(source.index('platforms\\android-35\\android.jar'),source.index('Invoke-WebRequest'))
        self.assertLess(source.index("Get-Command java"),source.index('Invoke-WebRequest'))
        self.assertIn('Debug',source)

if __name__=='__main__':unittest.main()
