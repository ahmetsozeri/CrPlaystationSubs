"""Token-contract tests: fake dependencies; not a real translation test."""
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch
from crps.translation import CTranslate2Translator, TranslationUnavailable


class TestConvertedMarianTokenContract(unittest.TestCase):
    def test_marian_eos_and_tokenizer_decode_used(self):
        source_seen = []
        class FakeTokenizer:
            def encode(self, text, add_special_tokens=False):
                self_text = text
                self.assert_dummy = self_text
                if not add_special_tokens:
                    raise AssertionError("Marian special EOS must be included")
                return [1, 2, 3]
            def convert_ids_to_tokens(self, ids):
                return ["▁Hello", "!", "</s>"]
            def convert_tokens_to_ids(self, tokens):
                self.tokens = tokens
                return [22, 99]
            def decode(self, ids, skip_special_tokens=False):
                if not skip_special_tokens or ids != [22, 99]:
                    raise AssertionError("Must decode using original tokenizer")
                return "Merhaba!"
        class FakeMarianTokenizer:
            @staticmethod
            def from_pretrained(path, local_files_only=False):
                if not local_files_only:
                    raise AssertionError("Offline Marian tokenizer required")
                return FakeTokenizer()
        class FakeCT2:
            def __init__(self, *args, **kwargs): pass
            def translate_batch(self, batch, **kwargs):
                source_seen.extend(batch[0])
                return [types.SimpleNamespace(hypotheses=[["▁Merhaba", "!"]])]
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            (folder / "model.bin").write_bytes(b"123")
            (folder / "tokenizer_config.json").write_text("{}")
            with patch.dict(sys.modules, {
                "ctranslate2": types.SimpleNamespace(Translator=FakeCT2),
                "transformers": types.SimpleNamespace(MarianTokenizer=FakeMarianTokenizer)
            }):
                model = CTranslate2Translator(folder)
                self.assertEqual(model.translate("Hello!"), "Merhaba!")
        self.assertEqual(source_seen, ["▁Hello", "!", "</s>"])

    def test_missing_tokenizer_refuses_real_model_rather_than_guessing(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            (folder / "model.bin").write_bytes(b"123")
            with patch.dict(sys.modules, {
                "ctranslate2": types.SimpleNamespace(),
                "transformers": types.SimpleNamespace(MarianTokenizer=object)
            }):
                with self.assertRaisesRegex(TranslationUnavailable, "tokenizer"):
                    CTranslate2Translator(folder)


if __name__ == '__main__': unittest.main()
