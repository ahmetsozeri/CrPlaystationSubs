"""Prevent using another window's pixels under identical/partial titles."""
import unittest
from crps.capture import resolve_visible_window


class VisibleWindowIdentityTests(unittest.TestCase):
    def test_exact_title_beats_partial_search(self):
        windows = [(1, 'PS Remote Play Help'), (2, 'PS Remote Play'),
                   (3, 'PS Remote Play - Old Session')]
        self.assertEqual(resolve_visible_window(windows, 'PS Remote Play'), 2)

    def test_partial_match_is_permitted_when_unambiguous(self):
        self.assertEqual(resolve_visible_window([(5,'PS Remote Play - Game')],
                                                'remote play'), 5)

    def test_duplicate_titles_rejected(self):
        with self.assertRaisesRegex(RuntimeError,'Birden fazla'):
            resolve_visible_window([(1, 'PS Remote Play'),(2, 'PS Remote Play')],
                                   'PS Remote Play')

    def test_ambiguous_partial_match_rejected(self):
        with self.assertRaisesRegex(RuntimeError,'Birden fazla'):
            resolve_visible_window([(1, 'PS Remote Play'), (2,'Remote Play Test')],
                                   'remote play')

    def test_no_window_rejected(self):
        with self.assertRaisesRegex(RuntimeError,'bulunamadı'):
            resolve_visible_window([(1, 'Notepad')], 'PS Remote Play')

    def test_empty_title_rejected(self):
        with self.assertRaises(ValueError): resolve_visible_window([], '   ')

    def test_unicode_turkish_casefold(self):
        self.assertEqual(resolve_visible_window([(32,'Uzaktan Oynama')],
                                                'uzaktan oynama'),32)

if __name__ == '__main__': unittest.main()
