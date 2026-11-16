"""Source contracts for Android SDK native verification, NOT an APK build."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class NativeApkVerifierTests(unittest.TestCase):
    def test_native_validation_before_copy_to_release(self):
        source = (ROOT / 'scripts/build_tv_windows.ps1').read_text('utf-8')
        for requirement in ('javacVersion', 'apksigner.bat', 'aapt2.exe',
                            'versionCode', 'versionName', 'sdkVersion:\'26\'',
                            'targetSdkVersion:\'32\'', 'com[.]crplaystationsubs[.]tv'):
            self.assertIn(requirement, source)
        self.assertLess(source.index("& $gradle ':app:assembleDebug'"),
                        source.index("& $apksigner 'verify'"))
        self.assertLess(source.index("& $apksigner 'verify'"),
                        source.index('Copy-Item $apk $target'))
        self.assertLess(source.index("$badging = (& $aapt2 'dump' 'badging'"),
                        source.index('Copy-Item $apk $target'))
        self.assertIn('JDK 17/21', source)

    def test_build_source_and_package_identity_match(self):
        code = (ROOT / 'android-tv/app/build.gradle').read_text('utf-8')
        self.assertIn("applicationId 'com.crplaystationsubs.tv'", code)
        self.assertIn('minSdk 26', code)
        self.assertIn('targetSdk 32', code)
        self.assertIn('compileSdk 35', code)


if __name__ == '__main__':
    unittest.main()
