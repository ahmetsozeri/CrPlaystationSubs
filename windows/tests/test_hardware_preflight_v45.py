"""High-value product acceptance contracts, not physical TV proof."""
import unittest
from pathlib import Path
from crps.engine import CaptionEngine, DEFAULT_MAX_AGE_MS
from crps.real_video_acceptance import VideoNeuralEvidence

ROOT=Path(__file__).resolve().parents[2]
class HardwarePreflightTests(unittest.TestCase):
    def test_prod_and_video_replay_use_same_realtime_deadline(self):
        self.assertEqual(DEFAULT_MAX_AGE_MS,1600)
        src=(ROOT/'windows/crps/real_video_acceptance.py').read_text()
        self.assertIn('max_age_ms=DEFAULT_MAX_AGE_MS',src)
        self.assertNotIn('max_age_ms=1900',src)

    def test_60_second_probe_expires_and_service_remains_private(self):
        smoke=(ROOT/'scripts/android_emulator_smoke.py').read_text()
        self.assertIn('external_private_service_denied',smoke)
        self.assertIn('hdmi_probe_auto_expired',smoke)
        self.assertIn('wait_for_probe_cleanup',smoke)
        manifest=(ROOT/'android-tv/app/src/main/AndroidManifest.xml').read_text()
        self.assertIn('android:exported="false"',manifest)
        self.assertIn('MainActivity',manifest)

    def test_new_build_must_validate_same_run_on_android9_and_windows(self):
        wf=(ROOT/'.github/workflows/native-release-device-smoke.yml').read_text()
        self.assertIn('github.event.workflow_run.id',wf)
        self.assertIn('github.event.workflow_run.head_sha',wf)
        self.assertNotIn('run-id: 43895675299',wf)
        self.assertIn('android_emulator_smoke.py',wf)
        self.assertIn('android_emulator_lan_smoke.py',wf)
        self.assertIn('windows_gui_smoke.ps1',wf)
        self.assertIn("github.event.workflow_run.conclusion == 'success'",wf)
        self.assertIn('github.event.workflow_run.head_repository.full_name == github.repository',wf)

    def test_timing_reports_label_the_real_live_deadline(self):
        self.assertEqual(VideoNeuralEvidence.__dataclass_fields__['live_caption_deadline_ms'].default,1600)

if __name__=='__main__':unittest.main()
