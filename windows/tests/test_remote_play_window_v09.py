"""Use a generic external visible-stream window, not a copied client library."""
import unittest
from crps.remote_play_window import candidates, sole_strong_match

class WindowDiscoveryTests(unittest.TestCase):
    def test_only_a_visible_game_window_title_matches(self):
        windows=['Notes','CrPlaystationSubs v0.9','PS Remote Play','File Explorer']
        self.assertEqual(candidates(windows), ['PS Remote Play'])
        self.assertEqual(sole_strong_match(windows), 'PS Remote Play')

    def test_ambiguous_viewers_are_never_automatically_guessed(self):
        windows=['Remote Play', 'PS Remote Play']
        self.assertEqual(candidates(windows), ['PS Remote Play','Remote Play'])
        self.assertIsNone(sole_strong_match(windows))

    def test_locale_and_no_match(self):
        self.assertEqual(candidates(['Uzaktan Oynama', 'other']), ['Uzaktan Oynama'])
        self.assertEqual(candidates(['Window 1','CrPlaystationSubs']), [])
        self.assertIsNone(sole_strong_match(['Window 1']))

    def test_malformed_titles_do_not_trigger_capture(self):
        self.assertEqual(candidates([None, '', '  ', 8, 'Game Video', 'PS5 video']), ['PS5 video'])

if __name__=='__main__':unittest.main()
