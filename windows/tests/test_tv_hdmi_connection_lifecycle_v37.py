"""Android source lifecycle checks, not actual ONVO hardware tests."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SERVICE = ROOT / "android-tv/app/src/main/java/com/crplaystationsubs/tv/OverlayService.java"


class TvConnectionAndHdmiLifecycleTests(unittest.TestCase):
    def test_expiring_hdmi_probe_preserves_preexisting_network_listener(self):
        source = SERVICE.read_text(encoding="utf-8")
        start = source.index("private void startHdmiTest()")
        end = source.index("private boolean createOverlay()", start)
        preview = source[start:end]
        self.assertIn("if (!listener.isActive()) stopSelf();", preview)
        self.assertIn("previewMode = false;", preview)
        self.assertNotIn("stopSelf(); // The test ALWAYS expires", preview)

    def test_connection_switch_resets_retired_session_guard_only_on_replacement(self):
        source = SERVICE.read_text(encoding="utf-8")
        start = source.index("if (listener.startForConnection(")
        end = source.index("return START_STICKY;", start)
        replaced = source[start:end]
        self.assertIn("orderGuard = new CaptionOrderGuard();", replaced)
        self.assertLess(replaced.index("orderGuard = new CaptionOrderGuard();"),
                        replaced.index("ackPool.getQueue().clear();"))
        self.assertEqual(source.count("orderGuard = new CaptionOrderGuard();"), 2)
        self.assertIn("if (!listener.isCurrent(owner)) return;", source)


if __name__ == "__main__":
    unittest.main()
