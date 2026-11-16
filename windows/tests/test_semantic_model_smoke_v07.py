"""Real smoke activation checks use a fake translator here: model not bundled."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import prepare_offline_model as setup

class ModelSemanticSmokeTests(unittest.TestCase):
    def test_two_semantically_grounded_turkish_outputs(self):
        class Translator:
            def __init__(self, folder): pass
            def translate(self, english):
                return {"Where are you going?":"Nereye gidiyorsun?",
                        "Thank you.":"Teşekkür ederim."}[english]
        with patch("crps.translation.CTranslate2Translator", Translator):
            self.assertEqual(setup.smoke_test(Path("unavailable-model")), "Nereye gidiyorsun?")

    def test_model_that_only_echoes_english_must_fail(self):
        class Translator:
            def __init__(self, folder): pass
            def translate(self, english): return english
        with patch("crps.translation.CTranslate2Translator", Translator):
            with self.assertRaisesRegex(RuntimeError, "English"):
                setup.smoke_test(Path("unavailable-model"))

    def test_non_turkish_output_is_not_accepted(self):
        class Translator:
            def __init__(self, folder): pass
            def translate(self, english): return "Hello friend!" if english.startswith("Where") else "Good bye"
        with patch("crps.translation.CTranslate2Translator", Translator):
            with self.assertRaisesRegex(RuntimeError,"semantic Turkish"):
                setup.smoke_test(Path("unavailable-model"))

    def test_second_sentence_failure_blocks_activation(self):
        class Translator:
            def __init__(self, folder): pass
            def translate(self, english):
                return "Nereye gidiyorsun?" if english.startswith("Where") else "You are welcome"
        with patch("crps.translation.CTranslate2Translator", Translator):
            with self.assertRaisesRegex(RuntimeError,"semantic Turkish"):
                setup.smoke_test(Path("unavailable-model"))
