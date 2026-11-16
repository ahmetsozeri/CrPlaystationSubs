"""Model/setting activation is one rollback unit; fake weights only."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import prepare_offline_model as setup
from test_model_install_v03 import mock_source, fake_convert

class AtomicActivationTests(unittest.TestCase):
    def test_previous_model_restored_if_settings_activation_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            target=root/'model';target.mkdir()
            (target/'model.bin').write_bytes(b'old-known-working')
            src=root/'src';mock_source(src)
            with patch.object(setup,'convert_model',side_effect=fake_convert),\
                 patch.object(setup,'activate_settings',side_effect=OSError('settings write denied')):
                with self.assertRaisesRegex(OSError,'settings write denied'):
                    setup.install(target,source_override=src,smoke=lambda _: 'Deneme',converter_path=Path('stub'))
            self.assertEqual((target/'model.bin').read_bytes(),b'old-known-working')
            self.assertFalse((root/'model.previous').exists())

    def test_refuse_to_discard_unknown_previous_backup(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            current=root/'model';current.mkdir()
            backup=root/'model.previous';backup.mkdir()
            (backup/'model.bin').write_bytes(b'old backup')
            staging=root/'staging';staging.mkdir()
            with self.assertRaisesRegex(RuntimeError,'previous model backup'):
                setup.publish(staging,current)
            self.assertEqual((backup/'model.bin').read_bytes(),b'old backup')
            self.assertTrue(current.exists())
            self.assertTrue(staging.exists())

    def test_interrupted_previous_move_is_recovered(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            previous=root/'model.previous';previous.mkdir()
            (previous/'model.bin').write_bytes(b'old')
            staged=root/'new';staged.mkdir()
            (staged/'model.bin').write_bytes(b'new')
            def cannot_activate():
                raise RuntimeError('activation failed')
            with self.assertRaisesRegex(RuntimeError,'activation failed'):
                setup.publish(staged,root/'model',activate=cannot_activate)
            self.assertEqual((root/'model/model.bin').read_bytes(),b'old')
            self.assertFalse((root/'model.previous').exists())

if __name__=='__main__':unittest.main()
