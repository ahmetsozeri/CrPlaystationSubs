"""Android setup UI invokes request guard, not just a tested but unused helper.

No physical Android or ONVO behavior is claimed. The companion JVM test
actually exercises two out-of-order network completion threads.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'android-tv/app/src/main/java/com/crplaystationsubs/tv'

class TvSetupRequestIntegrationTests(unittest.TestCase):
    def test_pairing_only_writes_preferences_from_latest_ui_callback(self):
        source = (SRC / 'MainActivity.java').read_text()
        self.assertIn('final long request = requests.startPairing();', source)
        self.assertIn('if (!requests.currentPairing(request)) return;', source)
        self.assertIn('getSharedPreferences("crps_tv", MODE_PRIVATE).edit()', source)
        self.assertIn('host.equals(hostBox.getText().toString().trim())', source)
        self.assertIn('pin.equals(pinBox.getText().toString().trim())', source)
        self.assertIn('runOnUiThread(() -> {', source)
        self.assertIn('if (OverlayService.isRunning())', source)
        self.assertIn('startOverlay();', source)
        self.assertIn('pinBox.setText("");', source)

    def test_manually_entered_host_and_pin_retire_discovery_and_pairing(self):
        source = (SRC / 'MainActivity.java').read_text()
        self.assertIn('hostBox.addTextChangedListener(addressEdit);', source)
        self.assertIn('portBox.addTextChangedListener(addressEdit);', source)
        self.assertIn('pinBox.addTextChangedListener(changed(() -> requests.pinEdited()));', source)
        self.assertIn('requests.addressEdited()', source)
        self.assertIn('requests.currentDiscovery(request)', source)
        self.assertIn('requests.stop();', source)

    def test_overlay_active_state_tracks_actual_service_lifecycle(self):
        source = (SRC / 'OverlayService.java').read_text()
        self.assertIn('private static volatile boolean running;', source)
        self.assertIn('static boolean isRunning() { return running; }', source)
        self.assertIn('running = true;', source)
        self.assertIn('running = false;', source)

if __name__ == '__main__':
    unittest.main()
