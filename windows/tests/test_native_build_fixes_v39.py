"""v0.39 release fixes: host contracts only; no Windows or neural claim.

The model fixtures are intentionally fake and must never be described as
actual MarianMT inference, signed APKs or Windows executables.
"""
from pathlib import Path
import json
import tempfile
import unittest

from crps.model_bundle import bundle_model, verify_model_manifest


ROOT = Path(__file__).resolve().parents[2]
OFFICIAL = {
    'license': 'CC-BY-4.0',
    'attribution': 'Helsinki-NLP / OPUS-MT',
    'source_contract': 'pinned-official-sha256-verified',
    'official_weights_sha256_verified': True,
    'default_download_revision': 'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6',
    'default_download_weights_sha256': '1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1',
}


class NativeBuildFixTests(unittest.TestCase):
    def stage_fake_model(self, root: Path, origin: dict) -> Path:
        source = root / 'fake-source'
        source.mkdir()
        (source / 'model.bin').write_bytes(b'NOT-A-REAL-MODEL' + b'0' * 1_000_100)
        (source / 'config.json').write_text('{"native_ct2_fixture":true}')
        (source / 'source_config.json').write_text('{"model_type":"marian"}')
        (source / 'CRPS_MODEL_SOURCE.json').write_text(json.dumps(origin))
        for name in ('source.spm', 'target.spm', 'vocab.json', 'tokenizer_config.json'):
            (source / name).write_text('fixture only')
        target = root / 'portable' / 'models' / 'marian-ct2'
        bundle_model(source, target)
        return target

    def test_old_no_source_contract_bundle_fails_even_with_valid_sha_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            model = self.stage_fake_model(Path(td), {
                'license': 'CC-BY-4.0', 'attribution': 'Helsinki-NLP / OPUS-MT'})
            with self.assertRaisesRegex(ValueError, 'unverified official source'):
                verify_model_manifest(model)

    def test_wrong_revision_and_sha_are_blocked_before_inference(self):
        for key, bad in [('default_download_revision', 'main'),
                         ('default_download_weights_sha256', '0' * 64),
                         ('official_weights_sha256_verified', False)]:
            with self.subTest(field=key), tempfile.TemporaryDirectory() as td:
                model = self.stage_fake_model(Path(td), dict(OFFICIAL, **{key: bad}))
                with self.assertRaisesRegex(ValueError, 'unverified official source'):
                    verify_model_manifest(model)

    def test_full_attestation_allows_only_structural_manifest_validation(self):
        with tempfile.TemporaryDirectory() as td:
            model = self.stage_fake_model(Path(td), OFFICIAL)
            self.assertTrue(verify_model_manifest(model))
            # The fake bytes are NOT valid CTranslate2 and are not used as model
            # or release smoke proof in this test.

    def test_native_builder_reuses_single_verified_python_env(self):
        script = (ROOT / 'scripts' / 'build_release_windows.ps1').read_text('utf8')
        self.assertIn("'.venv\\Scripts\\python.exe'", script)
        self.assertIn('$useModelVenv', script)
        self.assertIn('CRPS_RELEASE_BUILD_PYTHON = $python', script)
        self.assertIn('64-bit Python 3.11/3.12', script)
        self.assertIn("'.build-venv\\Scripts\\python.exe'", script)
        self.assertIn('requirements-ocr.txt -r requirements-model.txt -r requirements-build.txt', script)

    def test_combined_release_audit_uses_exact_exe_build_interpreter(self):
        script = (ROOT / 'scripts' / 'prepare_and_build_windows.ps1').read_text('utf8')
        self.assertIn('Remove-Item Env:CRPS_RELEASE_BUILD_PYTHON', script)
        self.assertIn('$python = $env:CRPS_RELEASE_BUILD_PYTHON', script)
        self.assertIn("Test-Path -LiteralPath $python -PathType Leaf", script)
        self.assertNotIn("$python = Join-Path $root 'windows\\.build-venv\\Scripts\\python.exe'", script)


if __name__ == '__main__':
    unittest.main()
