"""Production provenance gate; all checkpoint data are test-only fixtures.

Never counts as authentic model inference or real Windows/ONVO acceptance.
"""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import prepare_offline_model as installer
from crps.model_bundle import (require_official_release_provenance,
                               bundle_model, verify_model_manifest)
from test_model_install_v03 import mock_source


class ReleaseSourceProvenanceTests(unittest.TestCase):
    def test_unverified_local_checkpoint_must_not_be_packaged_as_official(self):
        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / 'source'
            destination = Path(root) / 'ct2'
            mock_source(source)
            def fake_run(cmd, check):
                destination.mkdir()
                (destination / 'model.bin').write_bytes(b'FAKE-NOT-A-REAL-MODEL' + b'0' * 1_000_001)
                (destination / 'config.json').write_text('{"num_layers":6}')
                for name in installer.SOURCE_FILES[1:]:
                    (destination / name).write_bytes((source / name).read_bytes())
            with patch.object(installer.subprocess, 'run', side_effect=fake_run):
                installer.convert_model(source, destination, Path('fake-converter'))
            metadata = json.loads((destination / 'CRPS_MODEL_SOURCE.json').read_text())
            self.assertIs(metadata['official_weights_sha256_verified'], False)
            self.assertEqual(metadata['license'], 'unverified')
            self.assertFalse(installer.verified_installed_origin(destination))
            with self.assertRaisesRegex(ValueError, 'license'):
                require_official_release_provenance(destination)

    def test_old_ambiguous_bundle_is_rejected_even_if_checksums_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'source'
            destination = Path(tmp) / 'portable'
            source.mkdir()
            (source / 'model.bin').write_bytes(b'FAKE' + b'0' * 1_000_020)
            (source / 'config.json').write_text('{"num_layers":6}')
            (source / 'source_config.json').write_text('{"model_type":"marian"}')
            for name in ('tokenizer_config.json', 'vocab.json', 'source.spm', 'target.spm'):
                (source / name).write_bytes(b'fixture')
            (source / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
                'source_contract':'official-pinned-default-or-unverified-user-local',
                'license':'CC-BY-4.0','attribution':'Helsinki-NLP / OPUS-MT'}))
            bundle_model(source, destination)
            with self.assertRaisesRegex(ValueError, 'ambiguous or unverified'):
                verify_model_manifest(destination)

    def test_pinned_revision_hash_and_explicit_attestation_are_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            doc = {
                'official_weights_sha256_verified': True,
                'source_contract': 'pinned-official-sha256-verified',
                'license': installer.LICENSE,
                'default_download_revision': installer.SAFE_MODEL_REVISION,
                'default_download_weights_sha256': installer.SAFE_MODEL_SHA256,
                'attribution':'Helsinki-NLP / OPUS-MT',
            }
            (path / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps(doc))
            self.assertTrue(installer.verified_installed_origin(path))
            for key, bad in [('default_download_revision', 'main'),
                             ('default_download_weights_sha256', '0'*64),
                             ('official_weights_sha256_verified', False),
                             ('source_contract', 'user-local-license-unverified')]:
                corrupt = dict(doc, **{key:bad})
                (path / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps(corrupt))
                self.assertFalse(installer.verified_installed_origin(path))

    def test_official_source_hash_validation_never_accepts_unverified_local(self):
        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / 'source'
            mock_source(source)
            self.assertFalse(installer.official_source_verified(source))
            with patch.object(installer, 'verify_official_weights', return_value=None):
                self.assertTrue(installer.official_source_verified(source))

    def test_legacy_ambiguous_metadata_denied_by_release_cli(self):
        from bundle_model_windows import main
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / 'converted'
            source.mkdir()
            (source / 'model.bin').write_bytes(b'FAKE' + b'0' * 1_000_020)
            (source / 'config.json').write_text('{"num_layers":6}')
            (source / 'source_config.json').write_text('{"model_type":"marian"}')
            for name in ('tokenizer_config.json', 'vocab.json', 'source.spm', 'target.spm'):
                (source / name).write_bytes(b'fixture')
            (source / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
                'source_contract':'official-pinned-default-or-unverified-user-local',
                'license':'CC-BY-4.0', 'attribution':'Helsinki-NLP / OPUS-MT'}))
            self.assertEqual(main(['--app', str(root / 'app'), '--source', str(source)]), 2)
            self.assertFalse((root / 'app').exists())


if __name__ == '__main__':
    unittest.main()
