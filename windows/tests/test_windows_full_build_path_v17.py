"""Source audit for genuine Windows + Android build path (not runtime proof)."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]

class WindowsFullBuildContracts(unittest.TestCase):
    def test_google_sdk_binary_url_and_sha256_pinned(self):
        script=(ROOT/'scripts/prepare_android_sdk_windows.ps1').read_text()
        self.assertIn('commandlinetools-win-15859902_latest.zip', script)
        self.assertIn('90ae805d20434428bffcb699c290860f19bb5f66a67e6b330067e3de801fb04a',script)
        self.assertLess(script.index('Get-FileHash'), script.index('Expand-Archive'))
        self.assertIn('if ($actualSha -ne $expectedSha)',script)

    def test_android_license_is_user_choice_not_automatic_acceptance(self):
        script=(ROOT/'scripts/prepare_android_sdk_windows.ps1').read_text()
        self.assertIn('sdkmanager.bat',script)
        self.assertIn("'platforms;android-35' 'build-tools;35.0.0' 'platform-tools'",script)
        self.assertNotIn('| yes',script)
        self.assertNotIn('echo y |',script)
        self.assertIn('SDK kurulumu başarısız veya lisanslar kabul edilmedi',script)

    def test_android_build_bootstraps_sdk_before_gradle(self):
        script=(ROOT/'scripts/build_tv_windows.ps1').read_text()
        self.assertIn('prepare_android_sdk_windows.ps1',script)
        self.assertLess(script.index('prepare_android_sdk_windows.ps1'),
                        script.index("& $gradle ':app:assembleDebug'"))
        self.assertIn('Test-Path (Join-Path $sdk',script)

    def test_one_click_build_requires_real_model_and_native_outputs(self):
        script=(ROOT/'scripts/prepare_and_build_windows.ps1').read_text()
        for value in ('setup_model_windows.ps1','build_release_windows.ps1',
                      'build_tv_windows.ps1','windows_exe_sha256','android_tv_apk_sha256'):
            self.assertIn(value,script)
        self.assertIn('product_ready = $false',script)
        self.assertIn('onvo_android_9_hdmi_overlay_verified = $false',script)
        self.assertIn('real_ps5_video_session_verified = $false',script)
        self.assertLess(script.index('build_release_windows.ps1'),script.index('build_tv_windows.ps1'))

    def test_double_click_launcher_uses_local_windows_script(self):
        script=(ROOT/'BUILD_WINDOWS.cmd').read_text()
        self.assertIn('prepare_and_build_windows.ps1',script)
        self.assertIn('if errorlevel 1',script)
        self.assertIn('pause',script)

if __name__=='__main__':unittest.main()
