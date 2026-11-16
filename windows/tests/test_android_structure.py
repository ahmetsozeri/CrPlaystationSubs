"""Static project checks (NOT an Android compilation)."""
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2] / "android-tv"

class AndroidStructure(unittest.TestCase):
    def test_android_manifest_is_valid_xml_with_overlay_permission(self):
        manifest = ElementTree.parse(ROOT/"app/src/main/AndroidManifest.xml")
        android="{http://schemas.android.com/apk/res/android}"
        permissions={node.attrib.get(android+"name") for node in manifest.getroot().findall("uses-permission")}
        self.assertIn("android.permission.SYSTEM_ALERT_WINDOW",permissions)
        self.assertIn("android.permission.INTERNET",permissions)

    def test_tv_receiver_does_not_need_external_java_libraries(self):
        java = (ROOT/"app/src/main/java/com/crplaystationsubs/tv/OverlayService.java").read_text()
        self.assertIn("TYPE_APPLICATION_OVERLAY", java)
        self.assertIn("getSharedPreferences",java)
        self.assertIn("remaining_ms",java)
        self.assertIn("CaptionOrderGuard orderGuard", java)
        self.assertIn("orderGuard.accept(nextSession, nextSource, nextEvent)", java)
        guard = (ROOT / "app/src/main/java/com/crplaystationsubs/tv/CaptionOrderGuard.java").read_text(encoding="utf-8")
        self.assertIn("eventSeq <= latestEvent", guard)
        self.assertIn("retiredSessions.contains", guard)

    def test_tv_minimum_version_is_android_8(self):
        gradle=(ROOT/"app/build.gradle").read_text()
        self.assertIn("minSdk 26", gradle)
        self.assertIn("targetSdk 32", gradle)
