"""Code-level evidence contract only: no Android SDK or physical HDMI is used."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
TV=ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv'


class HdmiServiceAcceptanceTests(unittest.TestCase):
    def test_activity_request_does_not_masquerade_as_drawn_overlay(self):
        activity=(TV/'MainActivity.java').read_text(encoding='utf-8')
        service=(TV/'OverlayService.java').read_text(encoding='utf-8')
        request=activity[activity.index('    private void startHdmiTest() {'):]
        self.assertIn('.remove("hdmi_probe_started_epoch")', request)
        self.assertLess(request.index('.remove("hdmi_probe_started_epoch")'),
                        request.index('!Settings.canDrawOverlays(this)'))
        self.assertIn('.putLong("hdmi_probe_requested_epoch",', request)
        self.assertNotIn('.putLong("hdmi_probe_started_epoch",', request)
        self.assertIn('caption.setVisibility(TextView.VISIBLE);', service)
        visible=service.index('caption.setVisibility(TextView.VISIBLE);',
                              service.index('    private void startHdmiTest() {'))
        recorded=service.index('.putLong("hdmi_probe_started_epoch",', visible)
        self.assertGreater(recorded, visible)
        self.assertIn('if (overlayAttached && requestedEpoch > 0L)', service)
        self.assertIn('HdmiEvidence.mayConfirm(', activity)


if __name__ == '__main__':
    unittest.main()
