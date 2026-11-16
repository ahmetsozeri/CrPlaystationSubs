import json
import tempfile
import unittest
from pathlib import Path
from crps.settings import AppSettings
from crps.diagnostics import Probe, check_model_assets, evaluate, to_report


class DiagnosticsTests(unittest.TestCase):
    def test_memory_mode_does_not_claim_neural(self):
        checks=evaluate(AppSettings(),platform='win32',
            module_available=lambda x:True,executable_available=lambda x:True)
        self.assertIn('Çeviri modu',[p.item for p in checks])
        self.assertEqual(next(p.status for p in checks if p.item=='PS5 Remote Play video'),'blocked')

    def test_missing_model_fails_closed(self):
        self.assertEqual(check_model_assets('').status,'blocked')
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(check_model_assets(root).status,'blocked')

    def test_malformed_model_is_blocked(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)
            for item in ('model.bin','config.json','tokenizer_config.json','source.spm','target.spm','vocab.json'):
                (path/item).write_bytes(b'x')
            self.assertEqual(check_model_assets(str(path)).status,'blocked')

    def test_valid_structure_not_claimed_as_inference(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)
            for item in ('model.bin','tokenizer_config.json','source.spm','target.spm','vocab.json'):
                (path/item).write_bytes(b'x'*(1_000_001 if item=='model.bin' else 30))
            (path/'config.json').write_text('{"d_model":512,"num_heads":8}')
            (path/'source_config.json').write_text('{"model_type":"marian"}')
            result=check_model_assets(str(path))
            self.assertEqual(result.status,'ready')
            self.assertIn('ayrıca sınanmalı',result.detail)

    def test_selected_hybrid_without_model_is_blocked(self):
        checks=evaluate(AppSettings(backend='hybrid',model_dir='',ollama_model='qwen3:1.7b'),
                        platform='win32',module_available=lambda p:False,
                        executable_available=lambda p:False,
                        ollama_probe=lambda p:Probe('Yerel Qwen / Ollama','blocked','No model'))
        blocked=to_report(checks)['blocking_components']
        self.assertIn('MarianMT modeli',blocked)
        self.assertIn('Yerel Qwen / Ollama',blocked)
        self.assertIn('Tesseract OCR',blocked)
        self.assertIn('PS5 Remote Play video',blocked)

if __name__ == '__main__': unittest.main()
