import unittest
from crps.capture import SubtitleDebouncer


class OpticalJitterTests(unittest.TestCase):
    def test_first_good_multiword_line_immediate(self):
        d=SubtitleDebouncer()
        self.assertEqual(d.observe('We should leave now!',.98,1.0)[0],'text')

    def test_punctuation_flicker_needs_confirmation(self):
        d=SubtitleDebouncer()
        d.observe('We should leave now!',.96,1.0)
        self.assertIsNone(d.observe('We should leave now.',.97,1.1))
        self.assertEqual(d.observe('We should leave now.',.97,1.2)[0],'text')

    def test_genuine_new_dialogue_passes_immediately(self):
        d=SubtitleDebouncer()
        d.observe('We should leave now!',.96,1.0)
        value=d.observe('The enemy is coming!',.97,1.1)
        self.assertIsNotNone(value)
        self.assertEqual(value[1],'The enemy is coming!')

    def test_transient_typo_does_not_clear_current_line(self):
        d=SubtitleDebouncer()
        d.observe('You have to go quickly!',.99,1.0)
        self.assertIsNone(d.observe('You have to go quick1y!',.96,1.1))
        self.assertIsNone(d.observe('You have to go quickly!',.99,1.2))

    def test_confirmed_minor_change_is_allowed(self):
        d=SubtitleDebouncer()
        d.observe('We should leave now!',.96,1.0)
        self.assertIsNone(d.observe('We should leave not!',.96,1.1))
        self.assertEqual(d.observe('We should leave not!',.96,1.2)[0],'text')

if __name__ == '__main__': unittest.main()
