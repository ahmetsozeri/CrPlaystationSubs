"""v0.41: cold native inference is completed outside capture and Tk threads."""
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from crps.gui import Application
from crps.translation import CTranslate2Translator


class FakeModel:
    calls = []
    def __init__(self, model_dir, device='cpu'):
        self.model_dir = model_dir
        self.device = device
        self.warmed = False
        self.calls.append('created')
    def warm_up(self):
        self.warmed = True
        self.calls.append('warmed')
        return 1


class WarmupTests(unittest.TestCase):
    def setUp(self):
        FakeModel.calls = []

    def test_native_model_is_warmed_before_exposed_to_live_gui(self):
        settings = SimpleNamespace(backend='ctranslate2', model_dir='offline-ct2',
                                   translation_device='cpu')
        with patch('crps.gui.CTranslate2Translator', FakeModel):
            model = Application._load_backend(settings, object(), lambda msg:None)
        self.assertTrue(model.warmed)
        self.assertEqual(model.calls, ['created', 'warmed'])

    def test_hybrid_model_is_also_warmed_before_quality_worker_starts(self):
        settings = SimpleNamespace(backend='hybrid', model_dir='offline-ct2',
                                   translation_device='cpu', ollama_model='fake-local')
        with patch('crps.gui.CTranslate2Translator', FakeModel), \
             patch('crps.gui.LocalOllamaTranslator') as ollama, \
             patch('crps.gui.QuietHybridTranslator') as hybrid:
            Application._load_backend(settings, object(), lambda msg:None)
            self.assertEqual(FakeModel.calls, ['created', 'warmed'])
            hybrid.assert_called_once()
            self.assertTrue(hybrid.call_args.args[0].warmed)

    def test_failed_warmup_blocks_live_model_instead_of_dropping_first_line(self):
        class BadModel(FakeModel):
            def warm_up(self):
                raise RuntimeError('native CPU inference unavailable')
        settings = SimpleNamespace(backend='ctranslate2', model_dir='offline-ct2',
                                   translation_device='cpu')
        with patch('crps.gui.CTranslate2Translator', BadModel):
            with self.assertRaisesRegex(RuntimeError, 'native CPU'):
                Application._load_backend(settings, object(), lambda msg:None)

    def test_native_translation_warmup_executes_actual_local_translate(self):
        calls=[]
        dummy=CTranslate2Translator.__new__(CTranslate2Translator)
        dummy.translate=lambda text: calls.append(text) or 'Teşekkür ederim.'
        self.assertGreaterEqual(dummy.warm_up(),0)
        self.assertEqual(calls,['Thank you.'])


if __name__=='__main__':
    unittest.main()
