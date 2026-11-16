import tempfile
import unittest
from pathlib import Path
from crps.memory import TranslationMemory
from crps.translation import MemoryTranslator, PrioritizedTranslator, TranslationUnavailable

class TestMemory(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.memory = TranslationMemory(Path(self.temp.name) / "subtitles.db")

    def tearDown(self): self.temp.cleanup()

    def test_exact_and_casefold(self):
        self.memory.add("  WAIT   for   ME! ", "Beni bekle!", "rpg")
        self.assertEqual(self.memory.find("wait for me!", "rpg"), "Beni bekle!")
        self.assertIsNone(self.memory.find("Wait for me?", "rpg"))

    def test_game_overrides_default(self):
        self.memory.add("Go!", "Git!")
        self.memory.add("Go!", "Koş!", "race")
        self.assertEqual(self.memory.find("Go!", "race"), "Koş!")
        self.assertEqual(self.memory.find("Go!", "adventure"), "Git!")

    def test_reopen(self):
        self.memory.add("Run!", "Kaç!")
        other = TranslationMemory(self.memory.path)
        self.assertEqual(other.find("Run!"), "Kaç!")

    def test_untranslated_never_faked(self):
        x = PrioritizedTranslator(self.memory, None)
        with self.assertRaises(TranslationUnavailable): x.translate("A new voice line")

    def test_log(self):
        self.memory.log("abc", 7, "Go!", "Git!", "shown")
        self.assertEqual(self.memory.recent()[0]["status"], "shown")

    def test_reject_empty(self):
        with self.assertRaises(ValueError): self.memory.add("", "Çeviri")
