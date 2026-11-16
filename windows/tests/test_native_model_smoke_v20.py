"""Real-model *binary gate* host tests; fakes cannot count as Windows proof."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import json
import tempfile
import unittest
from crps.binary_selftest import run_neural_selftest, write_neural_selftest_report
import start

class NativeModelSelfTest(unittest.TestCase):
    def good_settings(self):
        return SimpleNamespace(backend='ctranslate2', model_dir='/fake/marian', translation_device='cpu')

    def test_host_fixture_never_reports_native_success(self):
        class FakeEngine:
            def __init__(self, *args, **kwargs):pass
            def translate(self,text):
                return 'Nereye gidiyorsun?' if 'going' in text else 'Teşekkür ederim.'
        report=run_neural_selftest(model_factory=FakeEngine,settings=self.good_settings(),frozen=False)
        self.assertEqual(report['status'],'host_fixture_only')
        self.assertFalse(report['model_smoke_confirmed'])
        self.assertTrue(report['test_injected'])
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(write_neural_selftest_report(Path(td)/'evidence.json',test_runner=lambda:report),2)

    def test_even_injected_fake_cannot_pass_when_frozen(self):
        class FakeEngine:
            def __init__(self,*args,**kwargs):pass
            def translate(self,t):return 'Nereye gidiyorsun?' if 'going' in t else 'Sağ ol.'
        report=run_neural_selftest(model_factory=FakeEngine,settings=self.good_settings(),frozen=True)
        self.assertFalse(report['model_smoke_confirmed'])

    def test_source_without_model_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            source=self.good_settings();source.model_dir=td
            report=run_neural_selftest(settings=source,frozen=False)
            self.assertEqual(report['status'],'blocked')
            self.assertFalse(report['model_smoke_confirmed'])

    def test_memory_backend_is_not_a_model_smoke(self):
        cfg=self.good_settings();cfg.backend='memory'
        self.assertEqual(run_neural_selftest(settings=cfg,frozen=True)['status'],'blocked')

    def test_start_entrypoint_is_headless_and_honors_output(self):
        with tempfile.TemporaryDirectory() as td:
            with patch('crps.binary_selftest.write_neural_selftest_report',return_value=2) as write:
                code=start.main(['--model-selfcheck-out',str(Path(td)/'evidence.json')])
            self.assertEqual(code,2)
            write.assert_called_once_with(str(Path(td)/'evidence.json'), require_bundled=False)

    def test_report_is_atomic_and_rejects_errors(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'report.json'
            self.assertEqual(write_neural_selftest_report(path,test_runner=lambda:1/0),2)
            doc=json.loads(path.read_text())
            self.assertEqual(doc['status'],'blocked')
            self.assertFalse(doc['product_ready'])

    def test_builder_requires_real_two_line_neural_smoke(self):
        source=(Path(__file__).resolve().parents[2]/'scripts/build_release_windows.ps1').read_text()
        self.assertIn('--model-selfcheck-out',source)
        self.assertIn('NEURAL_BINARY_SELFTEST.json',source)
        self.assertIn('$neural.model_smoke_confirmed',source)
        self.assertIn('$neural.sample_count -lt 2',source)

if __name__=='__main__':unittest.main()
