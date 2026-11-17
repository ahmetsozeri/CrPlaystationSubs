"""Actual Android 9 remote navigation contract: no touch control shortcuts."""
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import android_emulator_smoke as smoke


def focus(text: str, widget: str = "android.widget.Button"):
    tree = ET.Element("hierarchy")
    ET.SubElement(tree, "node", {
        "focused": "true", "text": text, "class": widget,
    })
    return tree


class RemoteDpadRegression(unittest.TestCase):
    def test_hdmi_button_reachable_only_by_real_remote_keys(self):
        sequence = [
            focus("KUMANDA TESTİ — OK'e bas"),
            focus("6 haneli eşleştirme kodu", "android.widget.EditText"),
            focus("HDMI katman testi (60 saniye)"),
        ]
        with patch.object(smoke, "get_ui", side_effect=sequence), \
             patch.object(smoke, "adb") as device, \
             patch.object(smoke.time, "sleep"):
            trace = smoke.focus_and_click_with_tv_remote(
                "HDMI katman testi", max_moves=3
            )
        self.assertEqual(len(trace), 3)
        self.assertEqual(
            device.call_args_list,
            [
                unittest.mock.call("shell", "input", "keyevent", "20"),
                unittest.mock.call("shell", "input", "keyevent", "20"),
                unittest.mock.call("shell", "input", "keyevent", "23"),
            ]
        )

    def test_unreachable_button_fails_instead_of_simulating_touch(self):
        with patch.object(smoke, "get_ui", return_value=focus("Unknown")), \
             patch.object(smoke, "adb") as device, \
             patch.object(smoke.time, "sleep"):
            with self.assertRaisesRegex(RuntimeError, "could not focus"):
                smoke.focus_and_click_with_tv_remote("HDMI katman testi", max_moves=3)
        self.assertEqual(len(device.call_args_list), 3)
        self.assertTrue(all(c.args[-1] == "20" for c in device.call_args_list))

    def test_entering_edit_field_cannot_be_mistaken_for_button(self):
        with patch.object(smoke, "get_ui", return_value=focus(
                    "HDMI katman testi", "android.widget.EditText"
                )), patch.object(smoke, "adb") as device:
            with self.assertRaisesRegex(RuntimeError, "could not focus"):
                smoke.focus_and_click_with_tv_remote("HDMI katman testi", max_moves=0)
        device.assert_not_called()


if __name__ == "__main__":
    unittest.main()
