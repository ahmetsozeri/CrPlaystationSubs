"""Native artifact acceptance contract. Fakes verify guards; never count as APK/EXE acceptance."""
import json
import os
import sys
import types
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

from crps.release_bundle import create_bundle_report, save_bundle_report, verify_bundle_report
from verify_release import verify_apk_identity, main
from windows.tests import test_release_integrity_v21 as _release_fixture

BADGING = ("package: name='com.crplaystationsubs.tv' versionCode='52' "
           "versionName='0.48.4-dev' platformBuildVersionName='15'\n"
           "sdkVersion:'26'\ntargetSdkVersion:'32'\n")


class ArtifactIdentityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.apk = root / 'app-debug.apk'
        self.apk.write_bytes(b'not a real apk: test identity parser only')
        self.aapt2 = root / 'aapt2.exe'
        self.aapt2.write_bytes(b'dummy')
        self.gradle = root / 'build.gradle'
        self.gradle.write_text("""defaultConfig {
            applicationId 'com.crplaystationsubs.tv'
            minSdk 26
            targetSdk 32
            versionCode 52
            versionName '0.48.4-dev'
        }""")

    @patch('verify_release.subprocess.run')
    def test_matching_sdk_tool_result(self, runner):
        runner.return_value = Mock(returncode=0, stdout=BADGING)
        from crps import __version__
        self.assertEqual(__version__, '0.48.4-dev')
        result = verify_apk_identity(self.apk, self.aapt2, self.gradle)
        self.assertEqual(result['min_sdk'], 26)
        self.assertTrue(result['sdk_aapt2_verified'])
        self.assertEqual(runner.call_args[0][0][1:3], ['dump', 'badging'])

    @patch('verify_release.subprocess.run')
    def test_aapt2_with_extra_fields_and_different_field_order(self, runner):
        # The SDK's package line may interleave unrelated build metadata.
        # Blank/indented SDK lines must still be parsed and VERIFIED.
        shuffled = ("package: platformBuildVersionCode='35' "
                    "versionName='0.48.4-dev' name='com.crplaystationsubs.tv' "
                    "compileSdkVersion='35' versionCode='52'\n"
                    "   sdkVersion:'26'\n   targetSdkVersion:'32'\n")
        runner.return_value = Mock(returncode=0, stdout=shuffled)
        result = verify_apk_identity(self.apk, self.aapt2, self.gradle)
        self.assertEqual(result['version_code'], 52)
        self.assertTrue(result['sdk_aapt2_verified'])

    @patch('verify_release.subprocess.run')
    def test_aapt2_inlined_minimum_sdk_is_still_checked(self, runner):
        result_text = BADGING.replace("sdkVersion:'26'", "uses-sdk: sdkVersion:'26'")
        runner.return_value = Mock(returncode=0, stdout=result_text)
        result = verify_apk_identity(self.apk, self.aapt2, self.gradle)
        self.assertEqual(result['min_sdk'], 26)
        runner.return_value = Mock(returncode=0, stdout=result_text.replace(
            "sdkVersion:'26'", "sdkVersion:'28'"))
        with self.assertRaisesRegex(ValueError, 'differs'):
            verify_apk_identity(self.apk, self.aapt2, self.gradle)

    @patch('verify_release.subprocess.run')
    def test_real_android_sdk35_minsdkversion_field(self, runner):
        # Exact field spelling observed in the real GitHub Windows SDK logs.
        badging = BADGING.replace("sdkVersion:'26'", "minSdkVersion:'26'")
        runner.return_value = Mock(returncode=0, stdout=badging)
        result = verify_apk_identity(self.apk, self.aapt2, self.gradle)
        self.assertEqual(result['min_sdk'], 26)
        runner.return_value = Mock(returncode=0, stdout=badging.replace(
            "minSdkVersion:'26'", "minSdkVersion:'28'"))
        with self.assertRaisesRegex(ValueError, 'differs'):
            verify_apk_identity(self.apk, self.aapt2, self.gradle)

    @patch('verify_release.subprocess.run')
    def test_old_wrong_or_unreadable_apk_rejected(self, runner):
        for text in (
            BADGING.replace('versionCode=\'52\'', 'versionCode=\'43\''),
            BADGING.replace('sdkVersion:\'26\'', 'sdkVersion:\'28\''),
            BADGING.replace('name=\'com.crplaystationsubs.tv\'', 'name=\'other.tv\''),
            BADGING.replace('versionName=\'0.48.4-dev\'', 'versionName=\'0.43.0-dev\''),
            'not apk badging',
        ):
            runner.return_value = Mock(returncode=0, stdout=text)
            with self.subTest(text=text[:55]), self.assertRaisesRegex(ValueError, 'differs'):
                verify_apk_identity(self.apk, self.aapt2, self.gradle)
        runner.return_value = Mock(returncode=3, stdout='')
        with self.assertRaisesRegex(ValueError, 'could not inspect'):
            verify_apk_identity(self.apk, self.aapt2, self.gradle)

    @patch('verify_release.subprocess.run')
    def test_source_version_is_not_silently_ignored(self, runner):
        runner.return_value = Mock(returncode=0, stdout=BADGING)
        self.gradle.write_text(self.gradle.read_text().replace('0.48.4-dev', '0.44.0-dev'))
        with self.assertRaisesRegex(ValueError, 'Windows source version'):
            verify_apk_identity(self.apk, self.aapt2, self.gradle)

    def test_cli_rejects_missing_sdk_tools_before_writing(self):
        root = self.apk.parent
        self.assertEqual(main(['--release', str(root), '--write', '--apksigner', str(self.aapt2)]), 2)
        self.assertFalse((root / 'DELIVERY_BUNDLE.json').exists())

    def test_frozen_translator_disables_optional_framework_loaders(self):
        from crps.translation import CTranslate2Translator
        class Tokenizer:
            @staticmethod
            def from_pretrained(*args, **kwargs):
                return object()
        class CTranslate2:
            def __init__(self, *args, **kwargs):
                pass
        with tempfile.TemporaryDirectory() as folder_name:
            folder = Path(folder_name)
            (folder / 'model.bin').write_bytes(b'fake model; NOT neural evidence')
            (folder / 'tokenizer_config.json').write_text('{}')
            with patch.object(sys, 'frozen', True, create=True), \
                 patch.dict(os.environ, {'USE_TORCH': 'AUTO', 'USE_TF': 'AUTO', 'USE_FLAX': 'AUTO'}), \
                 patch.dict(sys.modules, {
                     'ctranslate2': types.SimpleNamespace(Translator=CTranslate2),
                     'transformers': types.SimpleNamespace(MarianTokenizer=Tokenizer)
                 }), patch('crps.model_bundle.packaged_dir', return_value=None):
                CTranslate2Translator(folder)
                self.assertEqual([os.environ[k] for k in ('USE_TORCH', 'USE_TF', 'USE_FLAX')], ['0','0','0'])

    def test_native_build_uses_bounded_checks(self):
        build = (Path(__file__).resolve().parents[2] / 'scripts/build_release_windows.ps1').read_text()
        self.assertEqual(build.count('Invoke-BoundedFrozenCheck -BinaryPath $binary'), 4)
        self.assertIn('WaitForExit($MaxSeconds * 1000)', build)
        self.assertIn('taskkill.exe /PID $process.Id /T /F', build)
        driver = (Path(__file__).resolve().parents[2] / 'scripts/prepare_and_build_windows.ps1').read_text()
        self.assertIn("'--aapt2', $aapt2", driver)
        workflow = (Path(__file__).resolve().parents[2] / '.github/workflows/native-release.yml').read_text()
        self.assertIn('--aapt2 (Join-Path $env:ANDROID_HOME', workflow)


class NativeReportMetricsTests(unittest.TestCase):
    setUp = _release_fixture.BuildDistributionTests.setUp
    generate = _release_fixture.BuildDistributionTests.generate
    """Reuse a synthetic release fixture; test report acceptance only."""

    def test_realtime_missing_metrics_never_verify_native_release(self):
        path = self.app / 'PIPELINE_BINARY_SELFTEST.json'
        document = json.loads(path.read_text())
        del document['realtime_trials']
        path.write_text(json.dumps(document))
        with self.assertRaisesRegex(ValueError, 'pipeline acceptance'):
            self.generate()

    def test_realtime_bogus_success_cannot_be_reported(self):
        path = self.app / 'PIPELINE_BINARY_SELFTEST.json'
        document = json.loads(path.read_text())
        document['realtime_shown'] = 2
        document['realtime_engine_candidate'] = True
        path.write_text(json.dumps(document))
        with self.assertRaisesRegex(ValueError, 'pipeline acceptance'):
            self.generate()

    def test_manifest_rejects_removed_sdk_identity_proof(self):
        report = self.generate()
        report['apk_evidence']['source_identity_verified'] = False
        save_bundle_report(self.release / 'DELIVERY_BUNDLE.json', report)
        with self.assertRaisesRegex(ValueError, 'identity'):
            verify_bundle_report(self.release)

    def test_binary_report_is_not_equivalent_to_physical_hdmi(self):
        report = self.generate()
        self.assertFalse(report['product_ready'])
        self.assertFalse(report['onvo_hdmi_overlay_confirmed'])
        self.assertTrue(report['apk_evidence']['source_identity_verified'])


if __name__ == '__main__':
    unittest.main()
