"""Fast complete one-word dialogue is not forced to wait for a second frame."""
import unittest
from crps.capture import SubtitleDebouncer

class ShortDialogueTests(unittest.TestCase):
    def test_high_confidence_one_word_exclamation_passes_first_frame(self):
        detector=SubtitleDebouncer(stable_reads=2)
        self.assertEqual(detector.observe('Run!', .96, 12.0), ('text','Run!',12.0))
        self.assertEqual(detector.observe('Stop!', .96, 12.25), ('text','Stop!',12.25))

    def test_hud_label_and_uncertain_ocr_do_not_use_short_fast_path(self):
        detector=SubtitleDebouncer(stable_reads=2)
        self.assertIsNone(detector.observe('Ammo', .99, 12.0))
        self.assertIsNone(detector.observe('Run!', .81, 12.1))
        self.assertEqual(detector.observe('Run!', .81, 12.2), ('text','Run!',12.1))

if __name__=='__main__':unittest.main()
