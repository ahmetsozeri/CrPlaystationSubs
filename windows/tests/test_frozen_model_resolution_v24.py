"""Real local model selection semantics; mock weights are never neural evidence."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys
import unittest

from crps.model_bundle import resolve_model_dir, MODEL_SUBDIR, bundle_model, verify_model_manifest
from crps.settings import AppSettings, load_settings


class FrozenModelResolutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.binary=self.root/'portable'/'CrPlaystationSubs.exe'
        self.binary.parent.mkdir(parents=True)
        self.binary.write_bytes(b'not an actual Windows exe')
        self.bundle=self.binary.parent / MODEL_SUBDIR
        self.profile=self.root/'MyProfile'
        self.legacy=self.profile/'CrPlaystationSubs'/'models'/'opus-mt-tc-big-en-tr-int8'
        self.legacy.mkdir(parents=True)
        (self.legacy/'model.bin').write_bytes(b'old-model-placeholder')
        self.bundle.mkdir(parents=True)
        (self.bundle/'model.bin').write_bytes(b'bundled-model-placeholder')

    def frozen_context(self):
        from contextlib import ExitStack
        stack=ExitStack()
        stack.enter_context(patch.object(sys,'frozen',True,create=True))
        stack.enter_context(patch.object(sys,'executable',str(self.binary)))
        stack.enter_context(patch.dict('os.environ',{'LOCALAPPDATA':str(self.profile)},clear=False))
        return stack

    def test_frozen_release_prefers_portable_model_over_old_installed_profile(self):
        with self.frozen_context():
            chosen=resolve_model_dir(self.legacy)
            self.assertEqual(chosen.resolve(), self.bundle.resolve(),
                'A copied EXE incorrectly picked a builder-local model and skipped package integrity')

    def test_frozen_release_uses_bundle_even_if_package_weight_missing(self):
        (self.bundle/'model.bin').unlink()
        with self.frozen_context():
            chosen=resolve_model_dir(self.legacy)
            self.assertEqual(chosen.resolve(),self.bundle.resolve(),
                'A damaged package must fail later, not silently fall back to local profile')

    def test_explicit_custom_nonstandard_model_is_still_allowed(self):
        custom=self.root/'explicit-model'
        custom.mkdir()
        (custom/'model.bin').write_bytes(b'custom user choice')
        with self.frozen_context():
            self.assertEqual(resolve_model_dir(custom).resolve(),custom.resolve())

    def test_symlinked_notice_or_manifest_must_not_be_trusted(self):
        from test_portable_marian_bundle_v22 import PortableModelTests
        # Re-use the actual staged bundle builder rather than a paper mock.
        fixture = PortableModelTests(methodName='test_model_and_license_are_inside_distributable_exe_folder')
        fixture.setUp()
        try:
            fixture.publish()
            for name in ('MODEL_NOTICE.txt', 'MODEL_SHA256.json'):
                file = fixture.destination / name
                backup = fixture.root / ('backup-' + name)
                file.rename(backup)
                try:
                    file.symlink_to(backup)
                except OSError:
                    self.skipTest('Host does not permit symbolic links')
                with self.assertRaisesRegex(ValueError, 'Unsafe'):
                    verify_model_manifest(fixture.destination)
                file.unlink()
                backup.rename(file)
        finally:
            fixture.temp.cleanup()

    def test_existing_memory_mode_remains_memory(self):
        settings_file=self.profile/'CrPlaystationSubs'/'settings.json'
        settings_file.parent.mkdir(parents=True,exist_ok=True)
        settings_file.write_text(json.dumps({'backend':'memory','model_dir':str(self.legacy)}))
        with self.frozen_context():
            self.assertEqual(load_settings().backend,'memory')

if __name__=='__main__':unittest.main()
