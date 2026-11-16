"""v0.41: distinguish working MarianMT from real-time candidate; host-only tests."""
import json
import time
import unittest
from pathlib import Path
from crps.native_pipeline_selftest import probe_production_deadline, run_native_pipeline


class FastSyntheticModel:
    def translate(self, _english, game='default'):
        return 'Güncel yerel Türkçe metin.'


class SlowSyntheticModel:
    def translate(self, _english, game='default'):
        time.sleep(0.125)
        return 'Bu çeviri zamanında yetişmedi.'


class RealtimeNativeGateTests(unittest.TestCase):
    def test_fast_engine_keeps_three_separate_lines_within_deadline(self):
        result = probe_production_deadline(FastSyntheticModel(), deadline_ms=110)
        self.assertEqual(result['trials'], 3)
        self.assertEqual(result['shown'], 3)
        self.assertTrue(result['all_within_deadline'])
        self.assertEqual(len(result['latencies_ms']), 3)
        self.assertTrue(all(v is not None and v <= 110 for v in result['latencies_ms']))

    def test_slow_engine_expires_without_fake_visible_output(self):
        result = probe_production_deadline(SlowSyntheticModel(), deadline_ms=70)
        self.assertEqual(result['shown'], 0)
        self.assertFalse(result['all_within_deadline'])
        self.assertEqual(result['latencies_ms'], [None, None, None])

    def test_fixture_release_still_cannot_become_native_proof(self):
        report = run_native_pipeline(model_factory=FastSyntheticModel, native_override=True)
        self.assertEqual(report['status'], 'host_fixture_only')
        self.assertFalse(report['realtime_engine_candidate'])
        self.assertEqual(report['realtime_trials'], 0)
        self.assertFalse(report['product_ready'])

    def test_real_exe_builder_exposes_the_deadline_and_reports_warning(self):
        root = Path(__file__).resolve().parents[2]
        builder = (root / 'scripts/build_release_windows.ps1').read_text('utf-8')
        pipeline = (root / 'scripts/prepare_and_build_windows.ps1').read_text('utf-8')
        self.assertIn('$pipeline.realtime_trials -ne 3', builder)
        self.assertIn('$pipeline.realtime_deadline_ms -ne 1600', builder)
        self.assertIn('realtime_engine_candidate', pipeline)
        self.assertIn('real_ps5_video_session_verified = $false', pipeline)
        self.assertIn('onvo_android_9_hdmi_overlay_verified = $false', pipeline)


if __name__ == '__main__':
    unittest.main()
