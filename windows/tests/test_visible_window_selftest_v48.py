"""Source/fixture regression for the future REAL Windows native-window gate.

These unit tests do NOT represent Win32 pixels or a physical PS5/ONVO TV.
"""
import json
import tempfile
import unittest
from pathlib import Path

from crps.visible_window_selftest import (
    EXAMPLES, REGION, MAX_AGE_MS, TITLE, matches_ocr,
    accepted_translation, failure_report, run_visible_native_window_selftest,
    write_visible_window_report,
)


def fixture():
    return {
        'schema': 1, 'status':'passed','host':'real-windows-visible-desktop',
        'real_visible_windows_pixels_tested':True,
        'real_win32_occlusion_rejection':True,
        'real_bundled_neural_translation':True,
        'sample_count':2,
        'samples':[{'ocr':english,'turkish':'Nereye gidiyorsun?',
                    'show_event_observed':True} for english in EXAMPLES],
        'real_ps5_tested':False, 'remote_play_video_verified':False,
        'onvo_external_hdmi_tested':False, 'product_ready':False,
    }


class VisibleWindowGateTests(unittest.TestCase):
    def test_ocr_exact_words_ignores_only_punctuation(self):
        self.assertTrue(matches_ocr('Where are you going',EXAMPLES[0]))
        self.assertTrue(matches_ocr('We must leave now!',EXAMPLES[1]))

    def test_incomplete_wrong_or_reordered_english_rejected(self):
        self.assertFalse(matches_ocr('Where are going?',EXAMPLES[0]))
        self.assertFalse(matches_ocr('You going are where?',EXAMPLES[0]))
        self.assertFalse(matches_ocr('Leave us alone',EXAMPLES[1]))

    def test_non_echo_only_not_semantic_claim(self):
        self.assertTrue(accepted_translation(EXAMPLES[0],'Nereye gidiyorsun?'))
        self.assertFalse(accepted_translation(EXAMPLES[0],EXAMPLES[0]))
        self.assertFalse(accepted_translation(EXAMPLES[0],''))

    def test_proof_keeps_real_caption_deadline(self):
        self.assertEqual(MAX_AGE_MS,1600)
        self.assertLessEqual(REGION.left+REGION.width,1040)
        self.assertLessEqual(REGION.top+REGION.height,580)
        self.assertIn('Capture Proof',TITLE)

    def test_linux_cannot_claim_win32_pixels(self):
        import os
        if os.name == 'nt': self.skipTest('Windows proof runs inside native EXE')
        with self.assertRaisesRegex(RuntimeError,'interactive Windows'):
            run_visible_native_window_selftest()

    def test_fixture_writer_success_and_atomicity(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'report.json'
            self.assertEqual(write_visible_window_report(path,runner=fixture),0)
            doc=json.loads(path.read_text())
            self.assertEqual(doc['host'],'real-windows-visible-desktop')
            self.assertFalse(doc['real_ps5_tested'])
            self.assertFalse(path.with_suffix('.json.tmp').exists())

    def test_fake_proofs_are_fail_closed(self):
        for field in ('real_visible_windows_pixels_tested',
                      'real_win32_occlusion_rejection',
                      'real_bundled_neural_translation'):
            with self.subTest(field=field),tempfile.TemporaryDirectory() as td:
                row=fixture();row[field]=False
                path=Path(td)/'report.json'
                self.assertEqual(write_visible_window_report(path,runner=lambda:row),2)
                self.assertEqual(json.loads(path.read_text())['status'],'blocked')

    def test_physical_ps5_hdmi_flags_must_remain_false(self):
        for field in ('real_ps5_tested','remote_play_video_verified',
                      'onvo_external_hdmi_tested','product_ready'):
            with self.subTest(field=field),tempfile.TemporaryDirectory() as td:
                row=fixture();row[field]=True
                path=Path(td)/'report.json'
                self.assertEqual(write_visible_window_report(path,runner=lambda:row),2)

    def test_one_line_cannot_be_faked_as_two(self):
        with tempfile.TemporaryDirectory() as td:
            row=fixture();row['samples']=row['samples'][:1]
            self.assertEqual(write_visible_window_report(Path(td)/'report.json',runner=lambda:row),2)

    def test_wrong_english_fails_even_if_marian_returns_turkish(self):
        with tempfile.TemporaryDirectory() as td:
            row=fixture();row['samples'][0]['ocr']='Some unrelated English words'
            self.assertEqual(write_visible_window_report(Path(td)/'report.json',runner=lambda:row),2)

    def test_os_error_is_never_a_success(self):
        with tempfile.TemporaryDirectory() as td:
            def fail(): raise OSError('No visible Windows desktop')
            path=Path(td)/'report.json'
            self.assertEqual(write_visible_window_report(path,runner=fail),2)
            self.assertIn('OSError',json.loads(path.read_text())['reason'])

    def test_release_manifest_refuses_missing_native_window_proof(self):
        from windows.tests.test_release_integrity_v21 import BuildDistributionTests
        item=BuildDistributionTests('test_manifest_hashes_all_portable_dependency_files_and_apk')
        item.setUp()
        try:
            (item.app/'WINDOW_CAPTURE_BINARY_SELFTEST.json').unlink()
            with self.assertRaisesRegex(ValueError,'WINDOW_CAPTURE_BINARY_SELFTEST'):
                item.generate()
        finally:
            item.doCleanups()

    def test_release_manifest_rejects_fake_native_window_proof(self):
        from windows.tests.test_release_integrity_v21 import BuildDistributionTests
        item=BuildDistributionTests('test_manifest_hashes_all_portable_dependency_files_and_apk')
        item.setUp()
        try:
            path=item.app/'WINDOW_CAPTURE_BINARY_SELFTEST.json'
            report=json.loads(path.read_text())
            report['real_win32_occlusion_rejection']=False
            path.write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError,'visible-window'):
                item.generate()
        finally:
            item.doCleanups()

    def test_launcher_and_release_enforce_frozen_binary_gate(self):
        root=Path(__file__).resolve().parents[2]
        self.assertIn('--visible-window-selfcheck-out',(root/'windows/start.py').read_text())
        build=(root/'scripts/build_release_windows.ps1').read_text()
        self.assertIn('WINDOW_CAPTURE_BINARY_SELFTEST.json',build)
        self.assertIn('--visible-window-selfcheck-out',build)


if __name__=='__main__': unittest.main()
