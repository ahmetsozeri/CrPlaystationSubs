"""Interrupted on-disk MarianMT replacement, using synthetic FILES and injected smokes.

These do NOT prove any real MarianMT inference. The production code always
runs the real pretrained model before accepting a restored backup.
"""
import tempfile
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import prepare_offline_model as model


def shape(folder: Path):
    folder.mkdir()
    for name in ('model.bin', 'config.json', 'source_config.json',
                 'tokenizer_config.json', 'vocab.json', 'source.spm', 'target.spm'):
        (folder / name).write_text('synthetic host data; no neural model')
    (folder / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
        'official_weights_sha256_verified': True,
        'source_contract': 'pinned-official-sha256-verified',
        'default_download_revision': model.SAFE_MODEL_REVISION,
        'default_download_weights_sha256': model.SAFE_MODEL_SHA256,
        'license': model.LICENSE,
    }))
    return folder


class ModelRecoveryTests(unittest.TestCase):
    def test_recover_power_loss_before_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'marian'
            backup = shape(Path(tmp) / 'marian.previous')
            with patch.object(model, 'activate_settings') as activate, \
                 patch.object(model, 'acquire_model', side_effect=AssertionError('should not download')):
                value = model.install(target, smoke=lambda path: 'Türkçe' if path == backup else '')
            self.assertEqual(value, 'Türkçe')
            self.assertTrue(target.is_dir())
            self.assertFalse(backup.exists())
            activate.assert_called_once_with(target)

    def test_ambiguous_recovered_backup_does_not_skip_official_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'marian'
            backup = shape(Path(tmp) / 'marian.previous')
            (backup / 'CRPS_MODEL_SOURCE.json').unlink()
            with patch.object(model, 'activate_settings'), \
                 patch.object(model, 'acquire_model',
                              side_effect=RuntimeError('pinned download unavailable')) as acquire:
                with self.assertRaisesRegex(RuntimeError, 'pinned download unavailable'):
                    model.install(target, smoke=lambda _: 'Türkçe')
            self.assertTrue(target.exists())  # recovery preserved the working model
            acquire.assert_called_once()

    def test_failed_smoke_never_moves_or_deletes_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'marian'
            backup = shape(Path(tmp) / 'marian.previous')
            with patch.object(model, 'activate_settings') as activate, \
                 patch.object(model, 'acquire_model', side_effect=AssertionError('should not download')):
                with self.assertRaisesRegex(RuntimeError, 'neural failed'):
                    model.install(target, smoke=lambda _: (_ for _ in ()).throw(RuntimeError('neural failed')))
            self.assertTrue(backup.is_dir())
            self.assertFalse(target.exists())
            activate.assert_not_called()

    def test_settings_activation_failure_rolls_back_restored_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'marian'
            backup = shape(Path(tmp) / 'marian.previous')
            with patch.object(model, 'activate_settings', side_effect=OSError('settings disk full')):
                with self.assertRaisesRegex(OSError, 'disk full'):
                    model.install(target, smoke=lambda _: 'Türkçe')
            self.assertTrue(backup.is_dir())
            self.assertFalse(target.exists())

    def test_unresolved_two_directories_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = shape(Path(tmp) / 'marian')
            backup = shape(Path(tmp) / 'marian.previous')
            with self.assertRaisesRegex(RuntimeError, 'previous model backup'):
                model.install(target, smoke=lambda _: 'Türkçe')
            self.assertTrue(backup.exists())
            self.assertTrue(target.exists())

    def test_verify_only_restores_without_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'marian'
            backup = shape(Path(tmp) / 'marian.previous')
            with patch.object(model, 'smoke_test', return_value='Türkçe'), \
                 patch.object(model, 'activate_settings') as activate, \
                 patch.object(model, 'acquire_model', side_effect=AssertionError('network')):
                self.assertEqual(model.main(['--out', str(target), '--verify-existing-only']), 0)
            activate.assert_called_once_with(target)
            self.assertTrue(target.exists())
            self.assertFalse(backup.exists())


if __name__ == '__main__':
    unittest.main()
