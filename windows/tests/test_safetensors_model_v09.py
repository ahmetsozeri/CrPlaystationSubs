"""Installer rejects pickle-disguised weights; tests contain no neural weights."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import prepare_offline_model as model
from test_model_install_v03 import mock_source


class SafeSourceTests(unittest.TestCase):
    def test_only_safetensors_is_an_accepted_source(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mock_source(root)
            model.check_source(root)
            (root/'model.safetensors').unlink()
            with (root/'pytorch_model.bin').open('wb') as stream:
                stream.truncate(10_000_001)
            with self.assertRaisesRegex(RuntimeError, 'model.safetensors'):
                model.check_source(root)

    def test_header_length_and_tensor_metadata_are_checked(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mock_source(root)
            safe = root/'model.safetensors'
            with safe.open('r+b') as stream:
                stream.write(b'PKL-FAIL')
            with self.assertRaisesRegex(RuntimeError, 'SafeTensors header length'):
                model.check_source(root)
            with safe.open('r+b') as stream:
                stream.write((2).to_bytes(8,'little'))
                stream.write(b'{}')
            with self.assertRaisesRegex(RuntimeError, 'No tensor metadata'):
                model.check_source(root)

    def test_official_download_is_pinned_and_never_fetches_pickle_weights(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            def downloader(**kw):
                self.assertIn('model.safetensors', kw['allow_patterns'])
                self.assertEqual(kw['revision'], model.SAFE_MODEL_REVISION)
                self.assertNotIn('pytorch_model.bin', kw['allow_patterns'])
                self.assertIn('pytorch_model.bin', kw['ignore_patterns'])
                mock_source(root)
                return str(root)
            import sys, types
            fake = types.SimpleNamespace(snapshot_download=downloader)
            with patch.dict(sys.modules, {'huggingface_hub': fake}), \
                    patch.object(model, 'verify_official_weights') as verified:
                self.assertEqual(model.acquire_model(root), root)
                verified.assert_called_once_with(root / 'model.safetensors')

if __name__ == '__main__': unittest.main()
