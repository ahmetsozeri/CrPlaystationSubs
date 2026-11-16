"""Pinned official SafeTensors path: no downloads or neural model fixtures."""
from pathlib import Path
import hashlib
import tempfile
import unittest
from unittest.mock import patch
import sys, types

import prepare_offline_model as installer
from test_model_install_v03 import mock_source


class PinnedSnapshotTests(unittest.TestCase):
    def test_fixed_official_revision_and_published_sha_are_immutable(self):
        self.assertEqual(len(installer.SAFE_MODEL_REVISION),40)
        self.assertEqual(installer.SAFE_MODEL_SHA256,
            '1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1')

    def test_streaming_hash_mismatch_blocks_even_a_syntactically_safe_file(self):
        with tempfile.TemporaryDirectory() as root:
            fake=Path(root); mock_source(fake)
            with self.assertRaisesRegex(RuntimeError, 'SHA-256 mismatch'):
                installer.verify_official_weights(fake/'model.safetensors')

    def test_streaming_hash_accepts_exact_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'model.safetensors'
            f.write_bytes(b'synthetic bytes only')
            installer.verify_official_weights(f,hashlib.sha256(f.read_bytes()).hexdigest())

    def test_official_downloader_never_requests_pickle(self):
        with tempfile.TemporaryDirectory() as td:
            source=Path(td); mock_source(source)
            def fake_download(**kwargs):
                self.assertEqual(kwargs['repo_id'],installer.MODEL_ID)
                self.assertEqual(kwargs['revision'],installer.SAFE_MODEL_REVISION)
                self.assertIn('model.safetensors',kwargs['allow_patterns'])
                self.assertNotIn('pytorch_model.bin',kwargs['allow_patterns'])
                return str(source)
            with patch.dict(sys.modules,{'huggingface_hub':types.SimpleNamespace(snapshot_download=fake_download)}), \
                 patch.object(installer,'verify_official_weights') as check:
                self.assertEqual(installer.acquire_model(Path(td)/'dl'),source)
                check.assert_called_once_with(source/'model.safetensors')

    def test_local_override_does_not_automatically_claim_official_hash(self):
        with tempfile.TemporaryDirectory() as td:
            source=Path(td); mock_source(source)
            with patch.object(installer,'verify_official_weights',side_effect=AssertionError('local source need not match pinned')):
                self.assertEqual(installer.acquire_model(Path(td)/'dl',source),source)

if __name__=='__main__': unittest.main()
