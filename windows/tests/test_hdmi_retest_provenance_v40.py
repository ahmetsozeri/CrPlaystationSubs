"""Host-source invariant only; actual HDMI compositing requires ONVO hardware."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
class HdmiRetestProvenanceTests(unittest.TestCase):
    def test_restart_invalidates_old_success_and_visible_status(self):
        source=(ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv/MainActivity.java').read_text()
        method=source.split('private void startHdmiTest() {',1)[1].split('private void startOverlay()',1)[0]
        for key in ('hdmi_probe_started_epoch', 'hdmi_probe_requested_epoch',
                    'hdmi_confirmed_epoch', 'hdmi_saw_caption', 'hdmi_report_model'):
            self.assertIn('.remove("'+key+'")',method)
        self.assertLess(method.index('.remove("hdmi_confirmed_epoch")'),
                        method.index('refreshHdmiEvidence();'))
        self.assertLess(method.index('refreshHdmiEvidence();'),
                        method.index('Settings.canDrawOverlays'))

if __name__ == '__main__': unittest.main()
