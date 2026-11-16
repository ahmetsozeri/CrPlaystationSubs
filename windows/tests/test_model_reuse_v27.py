"""Reuse must be gated by real neural smoke, never by file existence alone.

Fake model artifacts are test inputs; test doubles NEVER count as actual EN→TR.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import json
import prepare_offline_model as model


def native_shape(root):
    root.mkdir(parents=True,exist_ok=True)
    for name in ('model.bin','config.json','source_config.json','tokenizer_config.json',
                 'vocab.json','source.spm','target.spm'):
        (root/name).write_text('SYNTHETIC NOT NEURAL')
    # This fixture exercises the provenance gate's metadata contract only;
    # it is never supplied to actual pretrained inference.
    (root / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
        'official_weights_sha256_verified': True,
        'source_contract': 'pinned-official-sha256-verified',
        'default_download_revision': model.SAFE_MODEL_REVISION,
        'default_download_weights_sha256': model.SAFE_MODEL_SHA256,
        'license': model.LICENSE,
    }))
    return root


class ReuseTests(unittest.TestCase):
    def test_valid_existing_model_runs_real_smoke_and_skips_network_conversion(self):
        with TemporaryDirectory() as td:
            folder = native_shape(Path(td)/'model')
            with patch.object(model,'smoke_test',return_value='Bu bir test'), \
                 patch.object(model,'acquire_model',side_effect=AssertionError('should not download')), \
                 patch.object(model,'activate_settings') as activate:
                self.assertEqual(model.install(folder, smoke=model.smoke_test), 'Bu bir test')
                activate.assert_called_once_with(folder)

    def test_missing_official_provenance_must_not_skip_reinstall(self):
        with TemporaryDirectory() as td:
            folder = native_shape(Path(td) / 'model')
            (folder / 'CRPS_MODEL_SOURCE.json').unlink()
            with patch.object(model, 'acquire_model',
                              side_effect=RuntimeError('Pinned source unavailable')) as acquire:
                with self.assertRaisesRegex(RuntimeError, 'Pinned source unavailable'):
                    model.install(folder, smoke=lambda _: 'Mock Turkish')
                acquire.assert_called_once()

    def test_invalid_existing_model_must_reinstall_instead_of_claiming_ready(self):
        with TemporaryDirectory() as td:
            folder = native_shape(Path(td)/'model')
            with patch.object(model,'acquire_model',side_effect=RuntimeError('Network inaccessible')) as acquire:
                with self.assertRaisesRegex(RuntimeError,'Network inaccessible'):
                    model.install(folder, smoke=lambda _: (_ for _ in ()).throw(RuntimeError('model broken')))
                acquire.assert_called_once()

    def test_no_smoke_result_is_not_a_success(self):
        with TemporaryDirectory() as td:
            folder=native_shape(Path(td)/'model')
            with patch.object(model,'acquire_model',side_effect=RuntimeError('Network inaccessible')):
                with self.assertRaisesRegex(RuntimeError,'Network inaccessible'):
                    model.install(folder, smoke=lambda _: '')

    def test_force_never_reuses_existing_weights(self):
        with TemporaryDirectory() as td:
            folder=native_shape(Path(td)/'model')
            with patch.object(model,'acquire_model',side_effect=RuntimeError('Forced download')):
                with self.assertRaisesRegex(RuntimeError,'Forced download'):
                    model.install(folder, smoke=lambda _: 'Deneme', force=True)

    def test_local_source_never_reuses_an_unrelated_installed_model(self):
        with TemporaryDirectory() as td:
            folder=native_shape(Path(td)/'model')
            source=Path(td)/'source';source.mkdir()
            with patch.object(model,'acquire_model',side_effect=RuntimeError('Supplied source')) as acquire:
                with self.assertRaisesRegex(RuntimeError,'Supplied source'):
                    model.install(folder, source_override=source, smoke=lambda _: 'Deneme')
                self.assertEqual(acquire.call_args.args[1],source)

    def test_incomplete_native_model_does_not_qualify_for_reuse(self):
        with TemporaryDirectory() as td:
            folder=native_shape(Path(td)/'model')
            (folder/'target.spm').unlink()
            self.assertFalse(model.installed_model_ready(folder))

    def test_unresolved_model_backup_cannot_be_bypassed_by_reuse(self):
        with TemporaryDirectory() as td:
            folder=native_shape(Path(td)/'model')
            (Path(td)/'model.previous').mkdir()
            with self.assertRaisesRegex(RuntimeError,'previous model backup'):
                model.install(folder, smoke=lambda _: 'Deneme')

    def test_verify_only_cli_requires_real_smoke_and_never_downloads(self):
        with TemporaryDirectory() as td:
            folder=native_shape(Path(td)/'model')
            with patch.object(model,'smoke_test',return_value='Nereye gidiyorsun?') as neural, \
                 patch.object(model,'acquire_model',side_effect=AssertionError('network touched')), \
                 patch.object(model,'activate_settings') as activate:
                self.assertEqual(model.main(['--out',str(folder),'--verify-existing-only']),0)
                neural.assert_called_once_with(folder)
                activate.assert_called_once_with(folder)

    def test_verify_only_cli_missing_weights_fails_without_download(self):
        with TemporaryDirectory() as td:
            folder=Path(td)/'missing'
            with patch.object(model,'acquire_model',side_effect=AssertionError('network touched')):
                self.assertEqual(model.main(['--out',str(folder),'--verify-existing-only']),1)

    def test_verify_only_invalid_neural_response_fails_no_activation(self):
        with TemporaryDirectory() as td:
            folder=native_shape(Path(td)/'model')
            with patch.object(model,'smoke_test',side_effect=RuntimeError('bad Turkish model')), \
                 patch.object(model,'activate_settings') as activate:
                self.assertEqual(model.main(['--out',str(folder),'--verify-existing-only']),1)
                activate.assert_not_called()

    def test_windows_setup_contains_force_and_skips_healthy_dependency_reinstall(self):
        script=(Path(__file__).resolve().parents[1]/'setup_model_windows.ps1').read_text()
        self.assertIn("[switch]$Force", script)
        self.assertIn("'--force'", script)
        self.assertIn('Verified model Python dependencies already installed',script)
        self.assertIn('import ctranslate2, transformers, sentencepiece', script)
        self.assertIn("prepare_offline_model.py '--verify-existing-only'", script)
        self.assertIn("pip install 'torch>=2.2'", script)


if __name__=='__main__':unittest.main()
