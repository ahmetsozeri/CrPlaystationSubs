"""Oversized OCR/HUD garbage must not monopolize neural subtitle workers."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from crps.contracts import MAX_SOURCE_CHARACTERS
from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.translation import CTranslate2Translator, LocalOllamaTranslator, TranslationUnavailable


class LimitedSubtitleTests(unittest.TestCase):
    def test_engine_rejects_hud_dump_before_cache_or_model(self):
        with tempfile.TemporaryDirectory() as root:
            memory = TranslationMemory(Path(root) / 'memory.sqlite')
            worker = Mock()
            worker.translate = Mock(return_value='Yanıt')
            worker.find_cached = Mock(return_value=None)
            worker.find_hot = Mock(return_value=None)
            events = []
            engine = CaptionEngine(worker, memory, events.append)
            try:
                self.assertIsNone(engine.on_text('X' * (MAX_SOURCE_CHARACTERS + 1)))
                self.assertEqual(engine.stats().oversized, 1)
                self.assertEqual(engine.stats().source_count, 0)
                worker.translate.assert_not_called()
                self.assertFalse(events)
                # An ordinary short dialogue still enters the real queue.
                self.assertIsNotNone(engine.on_text('Move!'))
            finally:
                engine.close()

    def test_local_ollama_rejects_oversized_without_http(self):
        provider = LocalOllamaTranslator()
        provider._query = Mock(return_value='Türkçe')
        with self.assertRaises(TranslationUnavailable):
            provider.translate('A' * (MAX_SOURCE_CHARACTERS + 5))
        provider._query.assert_not_called()

    def test_marian_refuses_long_tokenization_before_inference(self):
        provider = object.__new__(CTranslate2Translator)
        provider.tokenizer = Mock()
        provider.tokenizer.encode.return_value = list(range(257))
        provider.engine = Mock()
        with self.assertRaisesRegex(TranslationUnavailable, 'too long'):
            provider.translate('One short line')
        provider.engine.translate_batch.assert_not_called()

    def test_marian_refuses_large_character_input_before_tokenizer(self):
        provider = object.__new__(CTranslate2Translator)
        provider.tokenizer = Mock()
        provider.engine = Mock()
        with self.assertRaises(TranslationUnavailable):
            provider.translate('W' * (MAX_SOURCE_CHARACTERS + 1))
        provider.tokenizer.encode.assert_not_called()


if __name__ == '__main__':
    unittest.main()
