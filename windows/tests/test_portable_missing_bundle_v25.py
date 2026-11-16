"""Real production model resolution with a simulated frozen EXE filesystem.

No fake weights are reported as real translation evidence. These tests check
path priority/fail-closed behavior only.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import sys

from crps.model_bundle import MODEL_SUBDIR, resolve_model_dir


class MissingPortableBundleTests(TestCase):
    def setUp(self):
        self.workspace = TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        self.exe = self.root / 'portable' / 'CrPlaystationSubs.exe'
        self.exe.parent.mkdir()
        self.exe.write_bytes(b'test fixture, not a native binary')
        self.expected = self.exe.parent / MODEL_SUBDIR
        self.profile = self.root / 'Profile'
        self.standard = self.profile / 'CrPlaystationSubs' / 'models' / 'opus-mt-tc-big-en-tr-int8'
        self.standard.mkdir(parents=True)
        (self.standard / 'model.bin').write_bytes(b'old local weights')
        self.custom = self.root / 'My Models' / 'my-trained-model'

    def context(self):
        from contextlib import ExitStack
        stack = ExitStack()
        stack.enter_context(patch.object(sys, 'frozen', True, create=True))
        stack.enter_context(patch.object(sys, 'executable', str(self.exe)))
        stack.enter_context(patch.dict('os.environ', {'LOCALAPPDATA': str(self.profile)}, clear=False))
        return stack

    def test_entire_portable_model_directory_missing_does_not_use_old_profile(self):
        with self.context():
            self.assertFalse(self.expected.exists())
            self.assertEqual(resolve_model_dir(self.standard), self.expected)

    def test_no_explicit_model_also_fails_closed_when_bundle_absent(self):
        with self.context():
            self.assertEqual(resolve_model_dir(None), self.expected)
            self.assertEqual(resolve_model_dir(''), self.expected)

    def test_missing_custom_model_stays_custom_instead_of_silent_fallback(self):
        with self.context():
            self.assertFalse(self.custom.exists())
            self.assertEqual(resolve_model_dir(self.custom), self.custom)
            self.expected.mkdir(parents=True)
            self.assertEqual(resolve_model_dir(self.custom), self.custom)

    def test_existing_custom_model_remains_custom(self):
        self.custom.mkdir(parents=True)
        (self.custom / 'model.bin').write_bytes(b'custom model placeholder')
        with self.context():
            self.assertEqual(resolve_model_dir(self.custom), self.custom)

    def test_default_model_is_portable_even_when_bundle_folder_exists_but_weights_missing(self):
        self.expected.mkdir(parents=True)
        with self.context():
            self.assertEqual(resolve_model_dir(self.standard), self.expected)

    def test_legacy_settings_migrate_old_nonportable_path_to_current_exe(self):
        import json
        from crps.settings import load_settings
        settings_file = self.profile / 'CrPlaystationSubs' / 'settings.json'
        settings_file.parent.mkdir(parents=True, exist_ok=True)
        settings_file.write_text(json.dumps({'backend': 'ctranslate2',
                                             'model_dir': str(self.root / 'old-pc-model')}))
        with self.context():
            settings = load_settings()
            self.assertEqual(Path(settings.model_dir), self.expected)
            self.assertEqual(settings.model_path_policy, 'auto')

    def test_explicit_custom_settings_do_not_migrate_to_bundle(self):
        import json
        from crps.settings import load_settings
        settings_file = self.profile / 'CrPlaystationSubs' / 'settings.json'
        settings_file.parent.mkdir(parents=True, exist_ok=True)
        settings_file.write_text(json.dumps({'backend': 'ctranslate2',
                                             'model_dir': str(self.custom),
                                             'model_path_policy': 'custom'}))
        with self.context():
            settings = load_settings()
            self.assertEqual(Path(settings.model_dir), self.custom)
            self.assertEqual(settings.model_path_policy, 'custom')

    def test_source_mode_does_not_impose_portable_paths(self):
        with patch.object(sys, 'frozen', False, create=True):
            self.assertEqual(resolve_model_dir(self.standard), self.standard)
            self.assertEqual(resolve_model_dir(self.custom), self.custom)


if __name__ == '__main__':
    import unittest
    unittest.main()
