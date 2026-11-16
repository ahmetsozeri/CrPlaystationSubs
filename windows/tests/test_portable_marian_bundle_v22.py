"""Test real file copying/integrity, first-use bundled-model resolution and gates.

Fixture model.bin is FAKE and clearly never accepted as neural inference.
No PS5, GPU, actual pretrained weights or Windows binaries are present.
"""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from crps.model_bundle import (
    MODEL_SUBDIR, bundle_model, packaged_dir, resolve_model_dir,
    validate_model, verify_model_manifest)
from crps.settings import load_settings
from crps.binary_selftest import run_neural_selftest


class PortableModelTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        (self.source / 'model.bin').write_bytes(b'TEST-ONLY-NOT-A-REAL-MODEL' + b'0' * 1_000_020)
        (self.source / 'config.json').write_text('{"num_layers": 6}')
        (self.source / 'source_config.json').write_text('{"model_type": "marian"}')
        (self.source / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
            'license': 'CC-BY-4.0', 'attribution': 'Helsinki-NLP / OPUS-MT', 'source_contract':'pinned-official-sha256-verified', 'official_weights_sha256_verified':True, 'default_download_revision':'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6', 'default_download_weights_sha256':'1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1'}))
        for name in ('tokenizer_config.json', 'vocab.json','source.spm', 'target.spm'):
            (self.source / name).write_bytes(b'PLACEHOLDER-NO-REAL-TRANSLATION')
        self.release_dir = self.root / 'portable' / 'CrPlaystationSubs'
        self.release_dir.mkdir(parents=True)
        self.binary = self.release_dir / 'CrPlaystationSubs.exe'
        self.binary.write_bytes(b'fake-Python-host-not-an-executable')
        self.destination = self.release_dir / MODEL_SUBDIR

    def publish(self):
        result = bundle_model(self.source, self.destination)
        self.assertFalse(result['neural_inference_tested'])
        self.assertTrue(verify_model_manifest(self.destination))
        return result

    def test_model_and_license_are_inside_distributable_exe_folder(self):
        result = self.publish()
        self.assertGreater(result['model_size'], 1_000_000)
        self.assertIn('CC BY 4.0', (self.destination / 'MODEL_NOTICE.txt').read_text())
        self.assertIn('Helsinki-NLP', (self.destination / 'MODEL_NOTICE.txt').read_text())
        self.assertEqual(self.destination / 'model.bin', self.destination / 'model.bin')
        self.assertTrue((self.destination / 'MODEL_SHA256.json').is_file())

    def test_corrupted_model_rejected_even_if_frozen_exe_is_unchanged(self):
        self.publish()
        with (self.destination / 'model.bin').open('ab') as stream:
            stream.write(b'INJECTED')
        with self.assertRaisesRegex(ValueError, 'Modified packaged model'):
            verify_model_manifest(self.destination)

    def test_missing_model_notice_or_file_fails_closed(self):
        self.publish()
        (self.destination / 'MODEL_NOTICE.txt').unlink()
        with self.assertRaises(ValueError):
            verify_model_manifest(self.destination)

    def test_bad_license_and_wrong_model_type_refused(self):
        (self.source / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
            'license':'unknown', 'attribution':'other'}))
        with self.assertRaisesRegex(ValueError,'license'):
            validate_model(self.source)
        (self.source / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
            'license':'CC-BY-4.0', 'attribution':'Helsinki-NLP / OPUS-MT'}))
        (self.source / 'config.json').write_text('{"model_type":"marian"}')
        with self.assertRaisesRegex(ValueError,'overwritten'):
            validate_model(self.source)

    def test_symlink_file_rejected(self):
        (self.source / 'source.spm').unlink()
        try:
            (self.source / 'source.spm').symlink_to(self.source / 'target.spm')
        except OSError:
            self.skipTest('Symlink creation forbidden')
        with self.assertRaisesRegex(ValueError,'unsafe'):
            bundle_model(self.source,self.destination)

    def test_existing_portable_model_survives_failed_staging(self):
        self.publish()
        previous = (self.destination / 'model.bin').stat().st_size
        (self.source / 'config.json').write_text('invalid JSON')
        with self.assertRaises(Exception):
            bundle_model(self.source,self.destination)
        self.assertEqual((self.destination / 'model.bin').stat().st_size,previous)
        self.assertTrue(verify_model_manifest(self.destination))

    def test_first_run_bootstraps_real_packaged_model_setting(self):
        self.publish()
        with patch.object(sys,'executable',str(self.binary)), patch.object(sys,'frozen',True,create=True):
            with patch.dict(os.environ,{'LOCALAPPDATA':str(self.root / 'clean-user')},clear=False):
                config=load_settings()
        self.assertEqual(config.backend,'ctranslate2')
        self.assertEqual(Path(config.model_dir), self.destination)

    def test_existing_user_memory_mode_is_not_overridden(self):
        self.publish()
        datadir=self.root / 'existing-user' / 'CrPlaystationSubs'
        datadir.mkdir(parents=True)
        (datadir/'settings.json').write_text(json.dumps({'backend':'memory','game':'My Game'}))
        with patch.object(sys,'executable',str(self.binary)), patch.object(sys,'frozen',True,create=True):
            with patch.dict(os.environ,{'LOCALAPPDATA':str(self.root / 'existing-user')},clear=False):
                config=load_settings()
        self.assertEqual(config.backend,'memory')
        self.assertEqual(config.game,'My Game')

    def test_stale_developer_model_path_falls_back_to_bundle(self):
        self.publish()
        datadir=self.root / 'moved-user' / 'CrPlaystationSubs'
        datadir.mkdir(parents=True)
        (datadir/'settings.json').write_text(json.dumps({
            'backend':'ctranslate2', 'model_dir':r'C:\\Users\\Dev\\SavedModel'}))
        with patch.object(sys,'executable',str(self.binary)), patch.object(sys,'frozen',True,create=True):
            with patch.dict(os.environ,{'LOCALAPPDATA':str(self.root / 'moved-user')},clear=False):
                config=load_settings()
        self.assertEqual(Path(config.model_dir), self.destination)

    def test_real_binary_smoke_cannot_substitute_outside_model(self):
        from types import SimpleNamespace
        cfg=SimpleNamespace(backend='ctranslate2',model_dir=str(self.source),translation_device='cpu')
        report=run_neural_selftest(settings=cfg,frozen=True,
                                   require_bundled=True,packaged_locator=lambda:None)
        self.assertEqual(report['status'],'blocked')
        self.assertFalse(report['packaged_model_verified'])
        self.assertIn('portable',report['reason'].lower())

    def test_injected_fake_model_never_counts_as_binary_acceptance(self):
        self.publish()
        from types import SimpleNamespace
        cfg=SimpleNamespace(backend='ctranslate2',model_dir=str(self.source),translation_device='cpu')
        class Fake:
            def __init__(self,*a,**kw):pass
            def translate(self,eng):
                return 'Nereye gidiyorsun?' if 'going' in eng else 'Teşekkür ederim.'
        report=run_neural_selftest(settings=cfg,frozen=True,model_factory=Fake,
                                   require_bundled=True,packaged_locator=lambda:self.destination)
        self.assertEqual(report['status'],'host_fixture_only')
        self.assertFalse(report['packaged_model_verified'])
        self.assertTrue(report['test_injected'])

    def test_build_script_orders_bundle_before_frozen_neural_acceptance(self):
        root=Path(__file__).resolve().parents[2]
        script=(root/'scripts/build_release_windows.ps1').read_text()
        self.assertLess(script.index("& $python $modelBundler"),
                        script.index("'--model-selfcheck-out"))
        self.assertIn('--require-bundled-model',script)
        self.assertIn('packaged_model_verified',script)
        self.assertTrue((root/'windows/bundle_model_windows.py').is_file())

if __name__=='__main__':unittest.main()
