"""Windows ADB deployment recipe must not guess a target or claim an APK exists."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]

class TvDeploySourceTests(unittest.TestCase):
    def test_requires_real_existing_apk_before_any_adb_command(self):
        src=(ROOT/'scripts/deploy_tv_windows.ps1').read_text('utf-8')
        self.assertLess(src.index('Test-Path -LiteralPath $apk'),src.index("Get-Command 'adb.exe'"))
        self.assertIn('CrPlaystationSubs_TV_debug.apk',src)
        self.assertNotIn('curl ',src)
        self.assertNotIn('wget ',src)

    def test_never_assumes_target_if_multiple_devices(self):
        src=(ROOT/'scripts/deploy_tv_windows.ps1').read_text('utf-8')
        self.assertIn('elseif ($devices.Count -eq 1)',src)
        self.assertIn('$devices -notcontains $Serial',src)
        self.assertIn("& $adb '-s' $selected 'install' '-r' $apk",src)
        self.assertIn('Seçilen seri bağlı ve yetkili değil',src)

    def test_no_privilege_escalation_or_overlay_permission_bypass(self):
        src=(ROOT/'scripts/deploy_tv_windows.ps1').read_text('utf-8')
        self.assertNotIn('adb root',src)
        self.assertNotIn('pm grant',src)
        self.assertNotIn('appops set',src)
        self.assertIn('Android SDK platform-tools',src)

if __name__=='__main__':unittest.main()
