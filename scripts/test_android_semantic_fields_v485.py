"""Focused real Android 9 text-entry helper regressions (no device required)."""
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch, call

sys.path.insert(0, str(Path(__file__).resolve().parent))
import android_emulator_lan_smoke as smoke


def hierarchy(*, focused=None, host="", port="8787", pin=""):
    root = ET.Element("hierarchy")
    for label, value in [
        (smoke.FIELD_NAMES["host"], host),
        (smoke.FIELD_NAMES["port"], port),
        (smoke.FIELD_NAMES["pin"], pin),
    ]:
        ET.SubElement(root, "node", {
            "class": "android.widget.EditText",
            "content-desc": label,
            "text": value,
            "focused": str(label == focused).lower(),
            "bounds": "[100,200][600,280]",
        })
    return root


class RealAndroidInputTests(unittest.TestCase):
    def test_stable_accessibility_identity_survives_field_reorder(self):
        root = hierarchy(host="10.0.2.2", pin="123456")
        root[:] = list(reversed(root[:]))
        self.assertEqual(smoke.find_labeled_field(
            root, smoke.FIELD_NAMES["host"]).attrib["text"], "10.0.2.2")

    def test_redacted_field_summary_never_logs_pin_or_host(self):
        report = str(smoke.field_summary(hierarchy(
            host="192.0.2.55", pin="847362")))
        self.assertNotIn("192.0.2.55", report)
        self.assertNotIn("847362", report)
        self.assertIn("'length': 6", report)
        self.assertIn("CRPS pairing PIN", str(smoke.FIELD_NAMES))

    def test_successful_real_ui_entry_requires_actual_focus_and_value(self):
        name = smoke.FIELD_NAMES["host"]
        views = [hierarchy(),
                 hierarchy(focused=name),
                 hierarchy(host="10.0.2.2", focused=name)]
        with patch.object(smoke,"get_ui",side_effect=views), \
             patch.object(smoke,"adb") as adb, \
             patch.object(smoke.time,"sleep"):
            self.assertTrue(smoke.enter_labeled_field(name,"10.0.2.2",max_tries=1))
        self.assertIn(call("shell","input","text","10.0.2.2"),adb.call_args_list)

    def test_wrong_focused_control_does_not_receive_host_text(self):
        name = smoke.FIELD_NAMES["host"]
        views=[hierarchy(), hierarchy(focused=smoke.FIELD_NAMES["pin"])]
        with patch.object(smoke,"get_ui",side_effect=views), \
             patch.object(smoke,"adb") as adb, \
             patch.object(smoke.time,"sleep"):
            self.assertFalse(smoke.enter_labeled_field(name,"10.0.2.2",max_tries=1))
        self.assertFalse(any(args.args[:3]==("shell","input","text")
                             for args in adb.call_args_list))

    def test_secret_pin_remains_outside_error_summary(self):
        name = smoke.FIELD_NAMES["pin"]
        with patch.object(smoke,"get_ui",return_value=hierarchy()), \
             patch.object(smoke,"adb"), \
             patch.object(smoke.time,"sleep"):
            self.assertFalse(smoke.enter_labeled_field(
                name,"847362",secret=True,max_tries=1))
        self.assertNotIn("847362",str(smoke.field_summary(hierarchy(pin="847362"))))

    def test_unknown_id_is_rejected(self):
        with patch.object(smoke,"get_ui",return_value=hierarchy()):
            with self.assertRaisesRegex(RuntimeError,"not exposed"):
                smoke.enter_labeled_field("unknown","abc",max_tries=1)


if __name__=="__main__":
    unittest.main()
