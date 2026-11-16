"""Real archive hashing and build acceptance report checks, no fake EXE claim."""
from pathlib import Path
import json
import tempfile
import unittest
from zipfile import ZipFile, ZIP_DEFLATED
from unittest.mock import patch

from crps.release_bundle import (check_apk, check_reports, create_bundle_report,
                                 save_bundle_report, verify_bundle_report)
from crps.model_bundle import MODEL_SUBDIR, bundle_model
from verify_release import main


class BuildDistributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.release = Path(self.temp.name) / 'release'
        app = self.release / 'CrPlaystationSubs'
        app.mkdir(parents=True)
        self.app = app
        (app / 'CrPlaystationSubs.exe').write_bytes(b'fake-host-test-only-EXE')
        (app / 'LICENSE').write_text('synthetic host test')
        (app / 'THIRD_PARTY_README.md').write_text('synthetic host test')
        (app / 'some-dependency.dll').write_bytes(b'dll-1')
        (app / 'BINARY_SELFTEST.json').write_text(json.dumps({
            'status':'passed','frozen_windows_binary':True,
            'ocr_synthetic_sample_confirmed':True,'runtime_modules_present':True,
            'bundled_tessdata_present':True,'product_ready':False
        }))
        (app / 'NEURAL_BINARY_SELFTEST.json').write_text(json.dumps({
            'status':'passed','native_windows_binary':True,
            'model_smoke_confirmed':True,'packaged_model_verified':True,
            'test_injected':False,'sample_count':2,'product_ready':False
        }))
        # Synthetic fixture report: tests report-field validation only.
        # It is never evidence that this host built a native Windows EXE.
        (app / 'PIPELINE_BINARY_SELFTEST.json').write_text(json.dumps({
            'status':'passed','native_windows_binary':True,
            'model_injected':False,'packaged_model_verified':True,
            'authenticated_http_pairing':True,
            'translated_show_events':3,'accepted_tv_receipts':3,
            'native_ocr_read_confirmed':True, 'ocr_to_neural_show_events':1,
            'ocr_elapsed_ms':100, 'product_ready':False,
            'realtime_deadline_ms':1600, 'realtime_trials':3, 'realtime_shown':3,
            'realtime_latencies_ms':[100,150,200], 'realtime_engine_candidate':True
        }))
        # Synthetic host fixture. Only the real frozen EXE may claim this
        # after actual Win32 HWND, Tesseract, CT2 and occlusion assertions.
        (app / 'WINDOW_CAPTURE_BINARY_SELFTEST.json').write_text(json.dumps({
            'schema':1, 'status':'passed','host':'real-windows-visible-desktop',
            'real_visible_windows_pixels_tested':True,
            'real_win32_occlusion_rejection':True,
            'real_bundled_neural_translation':True,
            'sample_count':2,
            'samples':[
                {'ocr':'Where are you going?', 'turkish':'Nereye gidiyorsun?',
                 'show_event_observed':True},
                {'ocr':'We must leave now!', 'turkish':'Şimdi gitmeliyiz!',
                 'show_event_observed':True}],
            'product_ready':False,'real_ps5_tested':False,
            'remote_play_video_verified':False,'onvo_external_hdmi_tested':False
        }))
        # A production distribution is invalid without its *actual* portable
        # model directory. Only this host fixture uses synthetic model bytes.
        source = Path(self.temp.name) / 'local_fake_model'
        source.mkdir()
        (source/'model.bin').write_bytes(b'CT2-fake-not-executable' + b'\0' * 1_000_128)
        (source/'config.json').write_text('{"native_ct2_fixture": true}')
        (source/'source_config.json').write_text('{"model_type": "marian"}')
        (source/'CRPS_MODEL_SOURCE.json').write_text(json.dumps({
            'license':'CC-BY-4.0', 'attribution':'Helsinki-NLP / OPUS-MT', 'source_contract':'pinned-official-sha256-verified', 'official_weights_sha256_verified':True, 'default_download_revision':'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6', 'default_download_weights_sha256':'1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1'}))
        for name in ('tokenizer_config.json','vocab.json','source.spm','target.spm'):
            (source/name).write_bytes(b'fixture-only')
        bundle_model(source, app/MODEL_SUBDIR)
        self.apk = self.release / 'CrPlaystationSubs_TV_debug.apk' 
        with ZipFile(self.apk, 'w', ZIP_DEFLATED) as zip:
            zip.writestr('AndroidManifest.xml', b'A' * 80)
            zip.writestr('classes.dex', b'dex\n035\0' + b'F' * 160)

    def generate(self):
        report=create_bundle_report(self.release, android_signature_verified=True,
                                    android_identity_verified=True)
        save_bundle_report(self.release/'DELIVERY_BUNDLE.json',report)
        return report

    def test_manifest_hashes_all_portable_dependency_files_and_apk(self):
        report=self.generate()
        self.assertTrue(verify_bundle_report(self.release))
        self.assertEqual(report['status'],'build_artifacts_verified')
        self.assertEqual(report['file_count'], len(report['files']))
        self.assertFalse(report['product_ready'])
        self.assertTrue(any(item['path']=='CrPlaystationSubs/some-dependency.dll'
                            for item in report['files']))
        self.assertTrue(report['apk_evidence']['signature_verified'])

    def test_altered_dll_detected_even_when_exe_is_unchanged(self):
        self.generate()
        (self.app/'some-dependency.dll').write_bytes(b'dll-2')
        with self.assertRaisesRegex(ValueError,'Altered'):
            verify_bundle_report(self.release)

    def test_missing_library_detected(self):
        self.generate()
        (self.app/'some-dependency.dll').unlink()
        with self.assertRaisesRegex(ValueError,'Missing'):
            verify_bundle_report(self.release)

    def test_unlisted_extra_file_detected(self):
        self.generate()
        (self.app/'unexpected.dll').write_text('new unrecorded bytes')
        with self.assertRaisesRegex(ValueError,'Unlisted'):
            verify_bundle_report(self.release)

    def test_build_report_generated_after_manifest_is_excluded(self):
        self.generate()
        (self.release/'BUILD_REPORT.json').write_text('{"product_ready":false}')
        self.assertTrue(verify_bundle_report(self.release))

    def test_neural_report_fixtures_do_not_count(self):
        data=json.loads((self.app/'NEURAL_BINARY_SELFTEST.json').read_text())
        data['test_injected']=True
        (self.app/'NEURAL_BINARY_SELFTEST.json').write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,'neural acceptance'):
            self.generate()

    def test_negative_ocr_report_blocks_release(self):
        doc=json.loads((self.app/'BINARY_SELFTEST.json').read_text())
        doc['ocr_synthetic_sample_confirmed']=False
        (self.app/'BINARY_SELFTEST.json').write_text(json.dumps(doc))
        with self.assertRaisesRegex(ValueError,'OCR acceptance'):
            self.generate()

    def test_zip_without_dex_rejected(self):
        with ZipFile(self.apk,'w') as zip:
            zip.writestr('AndroidManifest.xml',b'A'*160)
        with self.assertRaisesRegex(ValueError,'bytecode'):
            check_apk(self.apk)

    def test_malicious_apk_zip_paths_rejected(self):
        with ZipFile(self.apk,'w') as zip:
            zip.writestr('AndroidManifest.xml',b'A'*160)
            zip.writestr('classes.dex',b'dexbytes')
            zip.writestr('../escape.txt',b'bad')
        with self.assertRaisesRegex(ValueError,'unsafe ZIP'):
            check_apk(self.apk)

    def test_dev_only_never_claims_product_or_signed_release(self):
        (self.app/'NEURAL_BINARY_SELFTEST.json').unlink()
        report=create_bundle_report(self.release,require_neural=False,
                                    android_signature_verified=False)
        self.assertEqual(report['status'],'development_artifacts_only')
        self.assertFalse(report['product_ready'])
        self.assertFalse(report['native_reports']['native_exe_neural_report_passed'])

    def test_cli_roundtrip_for_host_fixture_cannot_prove_hardware(self):
        # Host cannot run the real Windows SDK; simulate ONLY its process exit.
        # A real build must invoke the actual apksigner executable.
        with patch('verify_release.verify_apk_signature') as verifier, \
             patch('verify_release.verify_apk_identity') as identity:
            self.assertEqual(main(['--release',str(self.release),'--write',
                                   '--apksigner',str(self.apk), '--aapt2',str(self.apk)]),0)
            verifier.assert_called_once()
            identity.assert_called_once()
        self.assertEqual(main(['--release',str(self.release)]),0)
        report=json.loads((self.release/'DELIVERY_BUNDLE.json').read_text())
        self.assertFalse(report['real_ps5_session_confirmed'])
        self.assertFalse(report['onvo_hdmi_overlay_confirmed'])

    def test_bad_json_rejected_instead_of_crashing(self):
        (self.app/'BINARY_SELFTEST.json').write_text('not JSON')
        with self.assertRaises(json.JSONDecodeError):
            check_reports(self.release)

    def test_dist_rejects_symbolic_links(self):
        link=self.app/'injected.dll'
        try: link.symlink_to(self.app/'some-dependency.dll')
        except OSError: self.skipTest('This filesystem forbids symlinks')
        with self.assertRaisesRegex(ValueError,'symbolic'):
            self.generate()

    def test_powershell_removes_previous_acceptance_evidence_before_launch(self):
        from pathlib import Path
        root=Path(__file__).resolve().parents[2]
        builder=(root/'scripts/build_release_windows.ps1').read_text()
        self.assertIn('Invoke-BoundedFrozenCheck -BinaryPath $binary', builder)
        self.assertIn('WaitForExit($MaxSeconds * 1000)', builder)
        self.assertIn('& taskkill.exe /PID $process.Id /T /F', builder)
        self.assertIn('--model-selfcheck-out', builder)
        self.assertIn('--pipeline-selfcheck-out', builder)
        self.assertIn('--visible-window-selfcheck-out', builder)
        full=(root/'scripts/prepare_and_build_windows.ps1').read_text()
        self.assertIn('apksigner.bat',full)
        self.assertIn('aapt2.exe',full)
        self.assertLess(full.index("& $apksigner 'verify'"),
                        full.index("'--release', $release, '--write'"))
        self.assertIn('windows\\verify_release.py',full)


if __name__=='__main__': unittest.main()
