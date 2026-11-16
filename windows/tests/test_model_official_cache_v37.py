"""Pinned source-cache recovery using synthetic bytes (NOT real Marian inference)."""
import hashlib
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch
import prepare_offline_model as installer


def fake_snapshot(directory: Path):
    directory.mkdir(parents=True, exist_ok=True)
    for name in installer.SOURCE_FILES:
        (directory / name).write_bytes(b'model source stub')
    (directory / 'config.json').write_text('{"model_type":"marian"}')
    (directory / 'tokenizer_config.json').write_text('{"source_lang":"en","target_lang":"tr"}')
    header = json.dumps({'w': {'dtype':'F32','shape':[1], 'data_offsets':[0,4]}}).encode()
    body = len(header).to_bytes(8, 'little') + header + b'\0' * 10_100_000
    (directory / installer.WEIGHTS_FILE).write_bytes(body)
    return hashlib.sha256(body).hexdigest()


class PinnedCacheTests(unittest.TestCase):
    def test_second_attempt_reuses_verified_checkpoint_without_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / 'download'
            expected = fake_snapshot(cache)
            real_verify = installer.verify_official_weights
            with patch.object(installer, 'verify_official_weights',
                              side_effect=lambda path: real_verify(path, expected)), patch.dict(sys.modules, {
                'huggingface_hub': types.SimpleNamespace(snapshot_download=lambda **_: self.fail('Redownloaded valid cache'))
            }):
                self.assertEqual(installer.acquire_model(cache), cache)
                self.assertTrue(installer.verified_official_cache(cache))

    def test_corrupted_cached_weights_are_refetched_and_revalidated(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / 'download'
            expected = fake_snapshot(cache)
            (cache / installer.WEIGHTS_FILE).write_bytes(b'invalid checkpoint')
            called = []
            def download(**kwargs):
                self.assertEqual(kwargs['revision'], installer.SAFE_MODEL_REVISION)
                self.assertEqual(kwargs['local_dir'], str(cache))
                called.append(True)
                fake_snapshot(cache)
                return str(cache)
            real_verify = installer.verify_official_weights
            with patch.object(installer, 'verify_official_weights',
                              side_effect=lambda path: real_verify(path, expected)), patch.dict(sys.modules, {
                'huggingface_hub': types.SimpleNamespace(snapshot_download=download)
            }):
                self.assertEqual(installer.acquire_model(cache), cache)
            self.assertEqual(called, [True])
            self.assertTrue((cache / installer.WEIGHTS_FILE).is_file())

    def test_cache_symlink_is_rejected_and_user_source_is_never_mutated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / 'user-model'
            expected = fake_snapshot(original)
            alias = root / 'link'
            alias.symlink_to(original, target_is_directory=True)
            with self.assertRaisesRegex(RuntimeError, 'symbolic link'):
                installer.acquire_model(alias)
            # Locally supplied --source intentionally has a different trust
            # contract; it is never deleted or replaced by the cache manager.
            self.assertEqual(installer.acquire_model(root / 'unused', original), original)
            self.assertFalse((root / 'unused').exists())
            self.assertTrue((original / installer.WEIGHTS_FILE).exists())

    def test_metadata_symlink_in_managed_cache_never_triggers_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / 'cache'
            cache.mkdir()
            (root / 'outside').write_text('do-not-overwrite')
            (cache / 'config.json').symlink_to(root / 'outside')
            with patch.dict(sys.modules, {
                'huggingface_hub': types.SimpleNamespace(snapshot_download=lambda **_: self.fail('network'))
            }):
                with self.assertRaisesRegex(RuntimeError, 'unsafe symbolic link'):
                    installer.acquire_model(cache)
            self.assertEqual((root / 'outside').read_text(), 'do-not-overwrite')


if __name__ == '__main__':
    unittest.main()
