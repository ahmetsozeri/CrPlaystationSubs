"""Native real-video warm-up ordering and honest acceptance boundaries.

Pure host boundary tests: stubs here are NEVER real MarianMT/PS5/HDMI proof.
Actual packaged EXE video+OCR+CT2 acceptance runs on Windows CI separately.
"""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from crps.capture import CaptureRegion
from crps.settings import AppSettings
from crps.real_video_acceptance import rehearse


class ReplayBeforeVideo(Exception):
    pass


class NativeVideoWarmupTests(unittest.TestCase):
    def _video(self, folder):
        path = Path(folder) / 'original-fixture.mp4'
        path.write_bytes(b'fixture; decoder deliberately not invoked')
        return path

    def test_genuine_constructor_warms_before_any_video_frame(self):
        seen = []
        class FakeNativeForOrderingOnly:
            def warm_up(self):
                seen.append('warm')
        def reject_start(*args, **kwargs):
            seen.append('decoder')
            raise ReplayBeforeVideo()
        with tempfile.TemporaryDirectory() as d:
            with patch('crps.real_video_acceptance.local_neural_translator', return_value=FakeNativeForOrderingOnly()):
                with self.assertRaises(ReplayBeforeVideo):
                    rehearse(self._video(d), CaptureRegion(0, 0, 850, 125),
                             AppSettings(backend='ctranslate2'), monitor_factory=reject_start)
        self.assertEqual(seen, ['warm','decoder'])

    def test_injected_test_translator_never_masquerades_as_preheated_native(self):
        seen = []
        class InjectedFixture:
            def warm_up(self):
                raise AssertionError('Mock/test adapter must not be counted as native warm-up')
        def stop(*args, **kwargs):
            seen.append('decoder')
            raise ReplayBeforeVideo()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ReplayBeforeVideo):
                rehearse(self._video(d), CaptureRegion(0, 0, 850, 125),
                         AppSettings(backend='ctranslate2'), translator=InjectedFixture(), monitor_factory=stop)
        self.assertEqual(seen, ['decoder'])

    def test_failed_native_warm_up_blocks_decoding(self):
        class FailingNative:
            def warm_up(self):
                raise RuntimeError('real inference kernel failed')
        with tempfile.TemporaryDirectory() as d:
            with patch('crps.real_video_acceptance.local_neural_translator', return_value=FailingNative()), \
                 patch('crps.real_video_acceptance.VideoReplayMonitor') as decoder:
                with self.assertRaisesRegex(RuntimeError, 'inference kernel failed'):
                    rehearse(self._video(d), CaptureRegion(0, 0, 850, 125),
                             AppSettings(backend='ctranslate2'), monitor_factory=decoder)
                decoder.assert_not_called()

    def test_native_video_smoke_requires_actual_exe_and_does_not_claim_hdmi(self):
        root = Path(__file__).resolve().parents[2]
        workflow = (root / '.github/workflows/native-video-ocr-neural-smoke.yml').read_text()
        ps = (root / 'scripts/windows_video_neural_smoke.ps1').read_text()
        self.assertIn('crps-native-windows-exe',workflow)
        self.assertIn('windows_video_neural_smoke.ps1',workflow)
        self.assertIn('status',ps)
        self.assertIn("'neural_non_echo_output_observed'",ps)
        self.assertIn('actual_model_adapter',ps)
        self.assertIn('real_ps5_video_tested = $false',ps)
        self.assertIn('physical_onvo_hdmi_tested = $false',ps)
        self.assertNotIn('product_ready = $true',ps)

if __name__=='__main__':unittest.main()
