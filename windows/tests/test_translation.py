import tempfile
import unittest
from pathlib import Path
from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator, TranslationUnavailable

class TestTranslator(unittest.TestCase):
    def test_memory_is_used_before_model(self):
        with tempfile.TemporaryDirectory() as root:
            mem=TranslationMemory(Path(root)/"db")
            mem.add("Get down!", "Eğil!")
            class FailingBackend:
                def translate(self, text, game="default"):
                    raise AssertionError("Should not run")
            engine=PrioritizedTranslator(mem,FailingBackend())
            self.assertEqual(engine.translate("Get down!"),"Eğil!")

    def test_no_model_does_not_echo_english_as_turkish(self):
        with tempfile.TemporaryDirectory() as root:
            engine=PrioritizedTranslator(TranslationMemory(Path(root)/"db"),None)
            with self.assertRaises(TranslationUnavailable): engine.translate("Hello")
