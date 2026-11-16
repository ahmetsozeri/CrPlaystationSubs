"""Evidence report schema checks; fixture timings are NOT real neural speed."""
import unittest
from types import SimpleNamespace
from pathlib import Path
from crps.binary_selftest import run_neural_selftest


class NativeInferenceTimingReportTests(unittest.TestCase):
    def test_two_samples_have_measurable_duration_but_host_remains_fixture(self):
        class FakeModel:
            def __init__(self, *a, **kw): pass
            def translate(self, text):
                return 'Nereye gidiyorsun?' if 'going' in text else 'Teşekkür ederim.'
        settings = SimpleNamespace(backend='ctranslate2', model_dir='/synthetic-model',
                                   translation_device='cpu')
        report = run_neural_selftest(model_factory=FakeModel, settings=settings,
                                     frozen=False)
        self.assertEqual(report['status'], 'host_fixture_only')
        self.assertFalse(report['model_smoke_confirmed'])
        self.assertFalse(report['packaged_model_verified'])
        self.assertEqual(report['sample_count'], 2)
        self.assertEqual(len(report['inference_ms']), 2)
        self.assertGreaterEqual(report['model_load_ms'], 0)
        self.assertGreaterEqual(report['inference_p95_ms'], report['inference_p50_ms'])

    def test_windows_build_only_reports_real_frozen_model_evidence(self):
        root = Path(__file__).resolve().parents[2]
        script = (root / 'scripts/prepare_and_build_windows.ps1').read_text('utf-8')
        self.assertIn('NEURAL_BINARY_SELFTEST.json', script)
        self.assertIn("$neuralEvidence.status -ne 'passed'", script)
        self.assertIn('neural_inference_p50_ms', script)
        self.assertIn('neural_inference_p95_ms', script)
        self.assertIn('real_ps5_video_session_verified = $false', script)
        self.assertIn('onvo_android_9_hdmi_overlay_verified = $false', script)


if __name__ == '__main__': unittest.main()
