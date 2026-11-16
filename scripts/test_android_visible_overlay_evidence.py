"""Host-only guards: fixture screenshots are never Android or HDMI proof."""
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from android_visible_overlay_evidence import (
    normalized_text, matching_terms, capture_visible_text,
    foreground_changed_from_tv, PNG_SIGNATURE)

class VisibleAndroidScreenshotTests(unittest.TestCase):
    def test_diatrics_and_expected_words(self):
        self.assertIn("HDMI", normalized_text("HDMI KATMAN TESTİ").split())
        self.assertEqual(matching_terms("CI TURKCE ALTYAZI DOGRULAMA",
                         ("TURKCE","ALTYAZI","DOGRULAMA")),
                         ["TURKCE","ALTYAZI","DOGRULAMA"])

    def test_partial_words_are_not_evidence(self):
        self.assertEqual(matching_terms("NOTHDMI ALTYAZILAR",("HDMI","ALTYAZI")), [])

    def test_different_foreground_activity_required(self):
        other="mResumedActivity: ActivityRecord{a u0 com.google.android.apps.nexuslauncher/.NexusLauncherActivity t1}"
        self.assertTrue(foreground_changed_from_tv(other, "com.crplaystationsubs.tv"))
        self.assertFalse(foreground_changed_from_tv(other.replace(
            "com.google.android.apps.nexuslauncher","com.crplaystationsubs.tv"),
            "com.crplaystationsubs.tv"))
        self.assertFalse(foreground_changed_from_tv("unknown state","com.crplaystationsubs.tv"))

    def test_non_png_cannot_be_passed_off_as_real_pixels(self):
        fake = subprocess.CompletedProcess([],0,stdout=b"not a real screenshot")
        with tempfile.TemporaryDirectory() as temp, patch(
                "android_visible_overlay_evidence.subprocess.run", return_value=fake):
            with self.assertRaisesRegex(RuntimeError,"invalid"):
                capture_visible_text(Path(temp),"invalid",expected=("HDMI",),minimum=1)

    def test_capture_and_ocr_are_both_required(self):
        img=subprocess.CompletedProcess([],0,stdout=PNG_SIGNATURE+b"x"*7000)
        txt=subprocess.CompletedProcess([],0,stdout="CI TURKCE ALTYAZI DOGRULAMA")
        with tempfile.TemporaryDirectory() as temp, patch(
                "android_visible_overlay_evidence.subprocess.run", side_effect=[img,txt]) as runner:
            report=capture_visible_text(Path(temp),"caption-visible",
                         expected=("TURKCE","ALTYAZI","DOGRULAMA"))
            self.assertEqual(runner.call_count,2)
            self.assertTrue(report["visible_text_confirmed"])
            self.assertFalse(report["external_hdmi_compositor_tested"])
            self.assertTrue((Path(temp)/"caption-visible.png").is_file())

    def test_no_recognized_words_means_no_visible_proof(self):
        img=subprocess.CompletedProcess([],0,stdout=PNG_SIGNATURE+b"x"*7000)
        txt=subprocess.CompletedProcess([],0,stdout="Settings Launcher")
        with tempfile.TemporaryDirectory() as temp, patch(
                "android_visible_overlay_evidence.subprocess.run",side_effect=[img,txt]):
            result=capture_visible_text(Path(temp),"empty",expected=("HDMI","KATMAN"))
            self.assertFalse(result["visible_text_confirmed"])

    def test_unsafe_name_and_bad_threshold_refused(self):
        with self.assertRaises(ValueError):
            capture_visible_text(Path("."),"../escape",expected=("HDMI",))
        with self.assertRaises(ValueError):
            capture_visible_text(Path("."),"good",expected=("HDMI",),minimum=2)

if __name__=="__main__": unittest.main()
