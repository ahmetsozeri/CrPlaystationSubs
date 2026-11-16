"""Native deliverable packaging controls; fixture binaries NEVER claim device proof."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts' / 'package_verified_native.py'
spec = importlib.util.spec_from_file_location('crps_verified_native_script', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class VerifiedNativePackagerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.release = self.root / 'release'
        self.release.mkdir()
        self.exe = self.release / 'CrPlaystationSubs' / 'CrPlaystationSubs.exe'
        self.exe.parent.mkdir()
        self.exe.write_bytes(b'NOT A REAL EXE - packaging fixture')
        self.apk = self.release / 'CrPlaystationSubs_TV_debug.apk'
        self.apk.write_bytes(b'NOT AN APK - packaging fixture')
        self.files = []
        for path in (self.exe, self.apk):
            self.files.append({'path': path.relative_to(self.release).as_posix(),
                               'size': path.stat().st_size, 'sha256': module.digest(path)})
        self.report = {'status': 'build_artifacts_verified', 'product_ready': False,
                       'real_ps5_session_confirmed': False,
                       'onvo_hdmi_overlay_confirmed': False, 'files': self.files}
        self.manifest = self.release / 'DELIVERY_BUNDLE.json'
        self._write()
        self.output = self.root / 'native.zip'

    def _write(self):
        self.manifest.write_text(json.dumps(self.report), encoding='utf-8')

    def test_both_archived_with_crc_and_sha(self):
        # Only the mocked checker is allowed for tests; production CLI always
        # executes real verify_bundle_report and rejects these bytes.
        report = module.package_release(self.release, self.output, verify=lambda _: True)
        self.assertFalse(report['product_ready'])
        self.assertTrue(self.output.with_name('native.zip.sha256').is_file())
        with zipfile.ZipFile(self.output) as archive:
            self.assertIsNone(archive.testzip())
            for row in self.files:
                data = archive.read('CrPlaystationSubs_release/' + row['path'])
                self.assertEqual(hashlib.sha256(data).hexdigest(), row['sha256'])

    def test_requires_release_manifest_verification(self):
        with self.assertRaisesRegex(ValueError, 'checksum verification'):
            module.package_release(self.release, self.output, verify=lambda _: False)
        self.assertFalse(self.output.exists())

    def test_rejects_development_artifacts(self):
        self.report['status'] = 'development_artifacts_only'
        self._write()
        with self.assertRaisesRegex(ValueError, 'native model/OCR/APK'):
            module.package_release(self.release, self.output, verify=lambda _: True)

    def test_requires_physical_evidence_false_not_true(self):
        self.report['onvo_hdmi_overlay_confirmed'] = True
        self._write()
        with self.assertRaisesRegex(ValueError, 'physical-device'):
            module.package_release(self.release, self.output, verify=lambda _: True)

    def test_rejects_missing_real_native_paths(self):
        self.report['files'] = [self.files[0]]
        self._write()
        with self.assertRaisesRegex(ValueError, 'missing real native'):
            module.package_release(self.release, self.output, verify=lambda _: True)

    def test_rejects_parent_escape(self):
        self.report['files'][0] = {'path': '../outside.txt', 'sha256': 'a'*64}
        self._write()
        with self.assertRaisesRegex(ValueError, 'missing real native'):
            module.package_release(self.release, self.output, verify=lambda _: True)

    def test_rejects_existing_output_file(self):
        self.output.write_text('do not overwrite')
        with self.assertRaises(FileExistsError):
            module.package_release(self.release, self.output, verify=lambda _: True)
        self.assertEqual(self.output.read_text(), 'do not overwrite')

    def test_production_cli_rejects_fixture(self):
        self.assertEqual(module.main(['--release', str(self.release),
                                      '--output', str(self.output)]), 2)
        self.assertFalse(self.output.exists())

    def test_rejects_stale_physical_build_report(self):
        (self.release / 'BUILD_REPORT.json').write_text(json.dumps({
            'product_ready': True,
            'real_ps5_video_session_verified': False,
            'onvo_android_9_hdmi_overlay_verified': False,
        }), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'BUILD_REPORT'):
            module.package_release(self.release, self.output, verify=lambda _: True)

    def test_reports_physical_flags_even_with_native_archive(self):
        result = module.package_release(self.release, self.output,
                                        verify=lambda _: True)
        self.assertFalse(result['product_ready'])
        self.assertFalse(result['physical_hdmi_acceptance'])

    def test_job_dependencies_prevent_partial_release(self):
        workflow = (Path(__file__).resolve().parents[2] / '.github' / 'workflows' /
                    'native-release.yml').read_text(encoding='utf-8')
        self.assertIn('needs: [android-apk, windows-exe]', workflow)
        self.assertIn('windows/setup_model_windows.ps1', workflow)
        self.assertIn('scripts/build_tv_windows.ps1', workflow)
        self.assertIn('scripts/package_verified_native.py', workflow)
        self.assertIn('scripts/build_release_windows.ps1', workflow)
        self.assertIn('actions/upload-artifact@v4', workflow)

    def test_local_windows_release_path_produces_single_zip(self):
        root = Path(__file__).resolve().parents[2]
        combined = (root / 'scripts/prepare_and_build_windows.ps1').read_text(encoding='utf-8')
        build = (root / 'scripts/build_release_windows.ps1').read_text(encoding='utf-8')
        self.assertIn('scripts\\package_verified_native.py', combined)
        self.assertIn('if (-not $SkipModel)', combined)
        self.assertIn('--exclude-module', build)
        self.assertIn("'torch'", build)

    def test_licensing_text_is_available_to_frozen_builder(self):
        root = Path(__file__).resolve().parents[2]
        txt = (root / 'docs/licenses/APACHE-2.0.txt').read_text()
        script = (root / 'scripts/build_release_windows.ps1').read_text()
        self.assertIn('Apache License', txt)
        self.assertIn('fallbackLicense', script)
        self.assertIn('tesseract', script)


if __name__ == '__main__':
    unittest.main()
