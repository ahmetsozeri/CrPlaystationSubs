"""Check exact Windows deployment rule contract without changing host firewall."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]

class PrivateLanFirewallTests(unittest.TestCase):
    def test_only_private_ipv4_local_subnet_and_exact_executable(self):
        text=(ROOT/'scripts/configure_tv_firewall_windows.ps1').read_text()
        for needed in ('New-NetFirewallRule','-Profile Private','-RemoteAddress LocalSubnet4',
                       '-Protocol TCP','-LocalPort $Port','-Program $exe','-Direction Inbound',
                       '-Action Allow','CrPlaystationSubs.exe'):
            self.assertIn(needed,text)
        self.assertNotIn('-Profile Public',text)
        self.assertNotIn('-RemoteAddress Any',text)
        self.assertNotIn('Set-NetConnectionProfile',text)

    def test_rule_is_reversible_without_touching_other_rules(self):
        text=(ROOT/'scripts/configure_tv_firewall_windows.ps1').read_text()
        self.assertIn("[ValidateSet('Enable','Disable')]",text)
        self.assertIn('Get-NetFirewallRule -Name $ruleName',text)
        self.assertIn('Remove-NetFirewallRule',text)
        self.assertIn('IsInRole',text)

    def test_firewall_is_not_automatically_modified_by_builder(self):
        script=(ROOT/'scripts/build_release_windows.ps1').read_text()
        self.assertIn("TV_LAN_SETUP.cmd",script)
        self.assertIn('configure_tv_firewall_windows.ps1',script)
        self.assertNotIn('New-NetFirewallRule',script)
        self.assertNotIn('Remove-NetFirewallRule',script)

    def test_user_opt_in_is_required(self):
        text=(ROOT/'TV_LAN_SETUP.cmd').read_text()
        self.assertIn('choice /C ESK',text)
        self.assertIn("Start-Process -FilePath 'powershell.exe' -Verb RunAs", (ROOT/'scripts/configure_tv_firewall_windows.ps1').read_text())
        self.assertIn('CrPlaystationSubs.exe',text)

if __name__=='__main__': unittest.main()
