"""Tk controller model warmup tests with no real GPU/model/Windows device."""
from dataclasses import dataclass
import queue
import threading
import time
import unittest
from unittest.mock import patch
from crps.gui import Application
from crps.settings import AppSettings

class V:
    def __init__(self,v=''): self.value=v
    def set(self,v): self.value=v
    def get(self): return self.value

class Translator:
    def __init__(self): self.closed=False
    def close(self): self.closed=True

class AsyncStartTests(unittest.TestCase):
    def app(self):
        a=Application.__new__(Application)
        a.engine=None
        a.monitor=None
        a.server=None
        a.history=None
        a._start_generation=0
        a._starting=False
        a.status_var=V()
        a.pin_var=V()
        a.ui_q=queue.SimpleQueue()
        a.ui_actions=queue.SimpleQueue()
        a.logs=[]
        a._log=lambda line:a.logs.append(line)
        a._settings=lambda: AppSettings(backend='memory')
        a.memory=object()
        return a

    def test_slow_model_never_blocks_ui_and_stop_cancels(self):
        app=self.app()
        begin=threading.Event()
        release=threading.Event()
        fake=Translator()
        def slow(*args):
            begin.set()
            release.wait(2)
            return fake
        with patch.object(Application,'_load_backend', side_effect=slow), \
             patch('crps.gui.save_settings'):
            t=time.monotonic()
            app.start()
            self.assertLess(time.monotonic()-t,.15)
            self.assertTrue(begin.wait(.7))
            self.assertTrue(app._starting)
            app.stop()
            self.assertFalse(app._starting)
            release.set()
            end=time.monotonic()+1
            while not fake.closed and time.monotonic()<end:
                time.sleep(.005)
            self.assertTrue(fake.closed)
            self.assertIsNone(app.engine)

    def test_error_does_not_claim_running(self):
        app=self.app()
        with patch.object(Application, '_load_backend', side_effect=RuntimeError('missing weights')), \
             patch('crps.gui.save_settings'):
            app.start()
            until=time.monotonic()+1
            while app.ui_actions.empty() and time.monotonic()<until: time.sleep(.005)
            with patch('crps.gui.messagebox.showerror'):
                app.ui_actions.get_nowait()()
        self.assertEqual(app.status_var.get(),'Model açılamadı')
        self.assertIsNone(app.engine)
        self.assertFalse(app._starting)

    def test_old_generation_callback_cannot_start_server(self):
        app=self.app()
        fake=Translator()
        app._start_generation=2
        with patch('crps.gui.LanServer', side_effect=AssertionError('must not start')):
            app._start_ready(1,AppSettings(),fake)
        self.assertTrue(fake.closed)
        self.assertIsNone(app.server)

if __name__=='__main__': unittest.main()
