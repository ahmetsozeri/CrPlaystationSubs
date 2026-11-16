"""Hard release blockers from the Windows deliverability audit.

Only synthetic host artefacts are used. These tests cannot prove PS5/ONVO
hardware support, real inference or native binary compilation.
"""
from pathlib import Path
import json
import re
import tempfile
import unittest

from crps import __version__
from crps.model_bundle import bundle_model, verify_model_manifest
from crps.release_bundle import create_bundle_report, save_bundle_report, verify_bundle_report
import test_release_integrity_v21 as release_fixtures


class CloseoutVersionTests(unittest.TestCase):
    def test_release_manifest_has_current_version_not_stale_literal(self):
        fixture = release_fixtures.BuildDistributionTests('test_manifest_hashes_all_portable_dependency_files_and_apk')
        fixture.setUp()
        try:
            report = create_bundle_report(fixture.release, android_signature_verified=True)
            self.assertEqual(report['version'], __version__)
            save_bundle_report(fixture.release / 'DELIVERY_BUNDLE.json',report)
            self.assertTrue(verify_bundle_report(fixture.release))
            doc = json.loads((fixture.release / 'DELIVERY_BUNDLE.json').read_text())
            doc['version'] = '0.24.0-dev'
            save_bundle_report(fixture.release / 'DELIVERY_BUNDLE.json',doc)
            with self.assertRaisesRegex(ValueError, 'metadata'):
                verify_bundle_report(fixture.release)
        finally:
            fixture.doCleanups()

    def test_windows_build_report_uses_same_python_package_version(self):
        root=Path(__file__).resolve().parents[2]
        script=(root/'scripts/prepare_and_build_windows.ps1').read_text()
        self.assertIn('from crps import __version__',script)
        self.assertIn('version = $actualVersion',script)
        self.assertNotIn("version = '0.24.0-dev'",script)
        self.assertIn('ensure_tesseract_windows.ps1',script)

    def test_tesseract_bootstrap_is_opt_in_never_silent_or_automatic_terms(self):
        root=Path(__file__).resolve().parents[2]
        script=(root/'scripts/ensure_tesseract_windows.ps1').read_text()
        self.assertIn('UB-Mannheim.TesseractOCR',script)
        self.assertIn('Read-Host',script)
        self.assertNotIn("'--silent'",script)
        self.assertNotIn("'--accept-package-agreements'",script)
        self.assertNotIn("'--accept-source-agreements'",script)
        self.assertIn('eng.traineddata',script)

    def test_windows_builder_can_find_nondefault_tesseract_location(self):
        root=Path(__file__).resolve().parents[2]
        script=(root/'scripts/build_release_windows.ps1').read_text()
        self.assertIn("Get-Command 'tesseract.exe'",script)
        self.assertIn('eng.traineddata',script)
        self.assertIn('MODEL_SHA256.json',script)


class OptionalModelSymlinkTests(unittest.TestCase):
    def test_manifest_rejects_symlinked_optional_model_asset(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            source=root/'source'
            source.mkdir()
            (source/'model.bin').write_bytes(b'NOT-A-REAL-MODEL'+b'0'*1_000_100)
            (source/'config.json').write_text('{"native_test_only": true}')
            (source/'source_config.json').write_text('{"model_type":"marian"}')
            (source/'CRPS_MODEL_SOURCE.json').write_text(json.dumps({'license':'CC-BY-4.0','attribution':'Helsinki-NLP / OPUS-MT', 'source_contract':'pinned-official-sha256-verified', 'official_weights_sha256_verified':True, 'default_download_revision':'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6', 'default_download_weights_sha256':'1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1'}))
            for name in ('source.spm','target.spm','tokenizer_config.json','vocab.json'):
                (source/name).write_text('fake source fixture')
            (source/'README.md').write_text('Model license information for test fixture')
            dest=root/'released'
            bundle_model(source,dest)
            self.assertTrue(verify_model_manifest(dest))
            readme=dest/'README.md'
            readme.unlink()
            try:
                readme.symlink_to(source/'README.md')
            except OSError:
                self.skipTest('This filesystem forbids links')
            with self.assertRaisesRegex(ValueError, 'Unsafe bundled model file'):
                verify_model_manifest(dest)

if __name__=='__main__': unittest.main()
