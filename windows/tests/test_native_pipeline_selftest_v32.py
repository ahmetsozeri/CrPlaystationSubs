"""Production HTTP/engine path with test-only translator; never neural proof."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from crps.native_pipeline_selftest import run_native_pipeline, write_native_pipeline_report
from crps.release_bundle import check_reports
import test_release_integrity_v21 as release_fixtures


class _FixtureTranslator:
    calls=[]
    def translate(self, english, game='default'):
        self.__class__.calls.append(english)
        return 'Nereye gidiyorsun?' if 'going' in english else 'Teşekkür ederim.'


class _FailingTranslator:
    def translate(self, *_args, **_kwargs):
        raise RuntimeError('model-missing-test-only')


class RealLoopbackFixtureTests(TestCase):
    def setUp(self):
        _FixtureTranslator.calls.clear()

    def test_engine_and_real_paired_http_two_captions_acknowledged(self):
        report=run_native_pipeline(model_factory=_FixtureTranslator,native_override=True)
        self.assertEqual(report['status'],'host_fixture_only')
        self.assertEqual(report['translated_show_events'],2)
        self.assertEqual(report['accepted_tv_receipts'],2)
        self.assertTrue(report['authenticated_http_pairing'])
        self.assertFalse(report['packaged_model_verified'])
        self.assertFalse(report['product_ready'])
        self.assertEqual(_FixtureTranslator.calls,['Where are you going?','Thank you.'])

    def test_host_fixture_cannot_become_native_release_proof(self):
        report=run_native_pipeline(model_factory=_FixtureTranslator,native_override=True)
        self.assertNotEqual(report['status'],'passed')
        with TemporaryDirectory() as tmp:
            result=Path(tmp)/'native-pipeline.json'
            self.assertEqual(write_native_pipeline_report(result,runner=lambda:report),2)
            self.assertEqual(json.loads(result.read_text())['status'],'host_fixture_only')

    def test_missing_real_bundled_model_blocks_without_test_adapter(self):
        report=run_native_pipeline(model_locator=lambda:None,native_override=True)
        self.assertEqual(report['status'],'blocked')
        self.assertFalse(report['authenticated_http_pairing'])
        self.assertFalse(report['packaged_model_verified'])
        self.assertIn('no bundled',report['error'].lower())

    def test_non_windows_host_always_blocks_real_release_attempt(self):
        report=run_native_pipeline(native_override=False)
        self.assertEqual(report['status'],'blocked')
        self.assertFalse(report['model_injected'])
        self.assertIn('native Windows',report['error'])

    def test_bundle_gating_rejects_injected_or_missing_pipeline_receipt(self):
        fixture=release_fixtures.BuildDistributionTests('test_manifest_hashes_all_portable_dependency_files_and_apk')
        fixture.setUp()
        try:
            reportpath=fixture.app/'PIPELINE_BINARY_SELFTEST.json'
            data=json.loads(reportpath.read_text())
            self.assertTrue(check_reports(fixture.release)['native_exe_pipeline_report_passed'])
            data['model_injected']=True
            reportpath.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'pipeline acceptance'):
                check_reports(fixture.release)
            data['model_injected']=False
            data['accepted_tv_receipts']=0
            reportpath.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'pipeline acceptance'):
                check_reports(fixture.release)
            data['accepted_tv_receipts']=3
            data['native_ocr_read_confirmed']=False
            reportpath.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'pipeline acceptance'):
                check_reports(fixture.release)
            reportpath.unlink()
            with self.assertRaisesRegex(ValueError,'PIPELINE_BINARY_SELFTEST'):
                check_reports(fixture.release)
        finally:
            fixture.doCleanups()

    def test_windows_builder_calls_frozen_exe_then_validates_http_proof(self):
        root=Path(__file__).resolve().parents[2]
        ps=(root/'scripts/build_release_windows.ps1').read_text()
        self.assertIn('--pipeline-selfcheck-out',ps)
        self.assertIn('PIPELINE_BINARY_SELFTEST.json',ps)
        self.assertIn('accepted_tv_receipts',ps)
        source=(root/'windows/start.py').read_text()
        self.assertIn('write_native_pipeline_report',source)


if __name__=='__main__':
    import unittest
    unittest.main()
