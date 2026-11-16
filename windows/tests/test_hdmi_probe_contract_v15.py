"""Source integration contract. Not a physical Android or HDMI acceptance test."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
UI=ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv/MainActivity.java'
SERVICE=ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv/OverlayService.java'


class HdmiProbeContractTests(unittest.TestCase):
    def test_test_button_does_not_demand_windows_pairing(self):
        ui=UI.read_text(encoding='utf-8')
        start=ui[ui.index('    private void startHdmiTest() {'):ui.index('    private void startOverlay() {')]
        self.assertIn('ACTION_HDMI_TEST',start)
        self.assertIn('startForegroundService(test)',start)
        self.assertNotIn('token',start)
        self.assertIn('HDMI katman testi (60 saniye)',ui)
        self.assertIn('HDMI girişine geç',ui)

    def test_android_service_has_separate_no_network_test_mode(self):
        service=SERVICE.read_text(encoding='utf-8')
        start=service[service.index('    @Override public int onStartCommand'):service.index('    private boolean createOverlay()')]
        self.assertIn('ACTION_HDMI_TEST.equals(intent.getAction())',start)
        self.assertIn('return START_NOT_STICKY;',start)
        self.assertIn('new HdmiOverlayProbe(',start)
        # Standalone HDMI tests expire and stop.  When the overlay was
        # already streaming from a paired Windows host, the test must expire
        # without shutting down the normal subtitle listener.
        self.assertIn('if (!listener.isActive()) stopSelf();',start)
        self.assertLess(start.index('if (intent != null && ACTION_HDMI_TEST'),start.index('listener.startForConnection(identity,'))
        self.assertIn('previewMode = false;',service)
        self.assertIn('ui.removeCallbacks(previewTick)',service)

    def test_other_network_events_cannot_hide_test_caption(self):
        service=SERVICE.read_text(encoding='utf-8')
        self.assertIn('if (!alive || !listener.isCurrent(owner) || previewMode || latest == null',service)
        self.assertIn('queueLatestCaption(event, client, owner, thisConnectionQueue);',service)
        self.assertIn('orderGuard.resetTo(nextSession) && !previewMode',service)
        self.assertIn('if (!previewMode) alive = false;',service)


if __name__=='__main__':unittest.main()
