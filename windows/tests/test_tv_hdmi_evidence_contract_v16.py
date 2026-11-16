"""Source integration checks for MANUAL user-reported HDMI behavior (not a TV test)."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
TV=ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv'

class EvidenceIntegrationTests(unittest.TestCase):
    def test_hdmi_result_is_recorded_only_on_explicit_user_action(self):
        ui=(TV/'MainActivity.java').read_text(encoding='utf-8')
        evidence=(TV/'HdmiEvidence.java').read_text(encoding='utf-8')
        self.assertIn('HDMI\'da TEST yazısını GÖRDÜM',ui)
        self.assertIn('HDMI\'da TEST yazısını GÖRMEDİM',ui)
        self.assertIn('HdmiEvidence.mayConfirm(',ui)
        self.assertIn('putLong("hdmi_confirmed_epoch", now)',ui)
        self.assertIn('"hdmi_probe_started_epoch"',ui)
        self.assertIn('Kullanıcı gözlemi:',evidence)
        self.assertIn('HDMI katman desteği: fiziksel cihazda doğrulanmadı',evidence)

    def test_pairing_revocation_is_explained_on_tv_without_unsafe_auto_reconnect(self):
        ui=(TV/'MainActivity.java').read_text('utf-8')
        service=(TV/'OverlayService.java').read_text('utf-8')
        self.assertIn('putBoolean("pairing_expired", true)',service)
        self.assertIn('putBoolean("pairing_expired", false)',ui)
        self.assertIn('Eşleştirme süresi doldu',ui)
        self.assertIn('listener.startForConnection(identity,',service)
        self.assertIn('listener.stop();',service)

if __name__=='__main__':unittest.main()
