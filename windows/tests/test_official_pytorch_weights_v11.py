"""Regression for real public model packaging (the upstream repo has no safetensors).

Uses >10MB of synthetic tensor bytes with torch weights-only loading. No neural
inference, actual downloaded model or remote connection is involved.
"""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import prepare_offline_model as installer


class PublishedModelTests(unittest.TestCase):
    def raw_source(self, root):
        import torch
        root.mkdir(parents=True, exist_ok=True)
        (root/'config.json').write_text('{"model_type":"marian"}')
        (root/'tokenizer_config.json').write_text('{"source_lang":"en","target_lang":"tr"}')
        for name in installer.SOURCE_FILES:
            if not (root/name).exists(): (root/name).write_text('synthetic test only')
        # A tiny fake checkpoint would not pass the real minimum file guard.
        torch.save({'encoder.layer.weight': torch.ones(5_300_000, dtype=torch.float16)},
                   root/'pytorch_model.bin')
        return root

    def test_official_format_can_be_loaded_as_tensors_only_and_converted(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            raw=self.raw_source(root/'published')
            installer.check_published_source(raw)
            self.assertFalse((raw/'model.safetensors').exists())
            safe=installer.prepare_safe_source(raw, root/'conversion')
            installer.check_source(safe)
            self.assertTrue((safe/'model.safetensors').exists())
            self.assertFalse((safe/'pytorch_model.bin').exists())
            self.assertFalse((raw/'model.safetensors').exists())
            self.assertEqual((safe/'config.json').read_bytes(), (raw/'config.json').read_bytes())
            from safetensors import safe_open
            with safe_open(str(safe/'model.safetensors'), framework='pt') as handle:
                self.assertEqual(handle.get_tensor('encoder.layer.weight').shape, (5_300_000,))

    def test_disallows_general_unpickling_of_untrusted_payload(self):
        import torch
        class Unsafe:
            def __reduce__(self):
                return (print, ('SHOULD NEVER EXECUTE',))
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            raw=self.raw_source(root/'published')
            torch.save({'encoder.layer.weight': torch.ones(5_300_000, dtype=torch.float16),
                        'unsafe': Unsafe()}, raw/'pytorch_model.bin')
            # Ensure no unsafe fallback is ever taken.
            with self.assertRaisesRegex(RuntimeError, 'Tensor-only weight loading failed'):
                installer.prepare_safe_source(raw, root/'conversion')

    def test_safe_format_is_preferred_if_available(self):
        from test_model_install_v03 import mock_source
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            safe=mock_source(root/'safe')
            with patch('torch.load', side_effect=AssertionError('No pickle')):
                self.assertEqual(installer.prepare_safe_source(root/'safe', root/'tmp'), root/'safe')

    def test_missing_upstream_weights_report_correct_blocker(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            self.raw_source(root/'raw')
            (root/'raw/pytorch_model.bin').unlink()
            with self.assertRaisesRegex(RuntimeError, 'pytorch_model.bin'):
                installer.check_published_source(root/'raw')
