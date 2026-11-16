"""Real GUI control methods under controlled installer process state, no Windows run claim."""
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from crps.gui import Application


class FakeVar:
    def __init__(self, value=''):self.value=value
    def set(self, value):self.value=value
    def get(self):return self.value


class FakeProcess:
    def __init__(self,code):self.code=code
    def poll(self):return self.code


class InstallCompletionTests(unittest.TestCase):
    def make_gui(self):
        gui=Application.__new__(Application)
        gui._model_install_proc=FakeProcess(0)
        gui._model_install_generation=4
        gui.engine=None
        gui._starting=False
        gui.backend_var=FakeVar('memory')
        gui.model_var=FakeVar('')
        gui.device_var=FakeVar('cpu')
        gui.status_var=FakeVar()
        gui._events=[]
        gui._log=gui._events.append
        return gui

    def test_success_refreshes_selected_model_without_touching_game_configuration(self):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td);(folder/'model.bin').write_bytes(b'model-for-gui-test-not-neural')
            gui=self.make_gui()
            gui.game_var=FakeVar('current-unsaved-game')
            settings=SimpleNamespace(backend='ctranslate2',model_dir=str(folder),translation_device='cpu')
            with patch('crps.gui.load_settings',return_value=settings):
                gui._model_setup_finished(4,0)
            self.assertEqual(gui.model_var.get(),str(folder))
            self.assertEqual(gui.backend_var.get(),'ctranslate2')
            self.assertEqual(gui.game_var.get(),'current-unsaved-game')
            self.assertIn('kuruldu',gui.status_var.get())
            self.assertIsNone(gui._model_install_proc)

    def test_failed_setup_never_marks_ct2_installed(self):
        gui=self.make_gui()
        with patch('crps.gui.load_settings',side_effect=AssertionError('Do not load settings')):
            gui._model_setup_finished(4,1)
        self.assertEqual(gui.backend_var.get(),'memory')
        self.assertIn('başarısız',gui.status_var.get())

    def test_stale_install_completion_ignored(self):
        gui=self.make_gui()
        gui._model_setup_finished(3,0)
        self.assertIsNotNone(gui._model_install_proc)
        self.assertEqual(gui.backend_var.get(),'memory')

    def test_zero_exit_without_model_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            gui=self.make_gui()
            config=SimpleNamespace(backend='ctranslate2',model_dir=td,translation_device='cpu')
            with patch('crps.gui.load_settings',return_value=config):
                gui._model_setup_finished(4,0)
            self.assertEqual(gui.backend_var.get(),'memory')
            self.assertIn('doğrulanamadı',gui.status_var.get())

    def test_do_not_launch_installer_during_engine_run(self):
        gui=self.make_gui()
        gui.engine=object()
        with patch('crps.gui.messagebox.showinfo') as info:
            gui._start_model_setup()
        info.assert_called_once()

    def test_running_installer_cannot_be_started_twice(self):
        gui=self.make_gui()
        gui._model_install_proc=FakeProcess(None)
        with patch('crps.gui.messagebox.showinfo') as info:
            gui._start_model_setup()
        self.assertEqual(len(info.call_args_list),1)

    def test_start_button_blocks_while_installer_runs(self):
        gui=self.make_gui()
        gui._model_install_proc=FakeProcess(None)
        with patch('crps.gui.messagebox.showinfo') as info:
            gui.start()
        info.assert_called_once()

if __name__=='__main__':unittest.main()
