"""Never present missing 250ms OCR captions as a full in-order result."""
import unittest
from rapid_scene_benchmark import is_ordered_subsequence

class RapidRecallReportingTests(unittest.TestCase):
    def test_ordered_missing_line_is_not_a_reordered_caption(self):
        expected=['a','b','c','d','e']
        self.assertTrue(is_ordered_subsequence(['a','c','d','e'],expected))
        self.assertFalse(is_ordered_subsequence(['a','d','c','e'],expected))

    def test_duplicates_and_unknown_outputs_cannot_falsely_pass(self):
        expected=['a','b','c']
        self.assertFalse(is_ordered_subsequence(['a','a','c'],expected))
        self.assertFalse(is_ordered_subsequence(['a','invented'],expected))
        self.assertTrue(is_ordered_subsequence(['a','b','c'],expected))

    def test_empty_observed_only_says_no_order_violation(self):
        self.assertTrue(is_ordered_subsequence([],['a','b']))
        # This must NEVER be interpreted as 'all captions captured'; callers
        # independently report shown/expected and missed_lines.

if __name__=='__main__':unittest.main()
