"""Active OCR uses the latest *user-selected* window calibration, not stale settings."""
from types import SimpleNamespace
from unittest.mock import patch
import unittest
from crps.gui import Application

class Value:
    def __init__(self, value): self.value=value
    def get(self): return self.value

class Monitor:
    created=[]
    def __init__(self,*args,source=None,**kw):
        self.__class__.created.append(source)
    def start(self): pass

class ActiveCalibrationTests(unittest.TestCase):
    def app(self,title='PS Remote Play'):
        gui=Application.__new__(Application)
        gui.engine=SimpleNamespace(on_blank=lambda: None)
        gui.monitor=None
        gui.region_vars=[Value(160),Value(580),Value(1000),Value(130)]
        gui.window_title_var=Value(title)
        gui.video_device_var=Value('')
        gui._window_reference=(1600,900)
        gui._calibrated_title='PS Remote Play'
        gui.settings=SimpleNamespace(capture_fps=12,
                                     window_reference_width=900,
                                     window_reference_height=500)
        gui.ui_q=SimpleNamespace(put=lambda *args:None)
        gui._on_ocr=lambda *args:None
        gui._log=lambda *args:None
        return gui

    def test_live_calibration_overrides_stale_saved_settings(self):
        app=self.app()
        from crps.capture import WindowScreenSource
        with patch('crps.gui.OcrMonitor',Monitor):
            app.enable_ocr()
        source=Monitor.created[-1]
        self.assertIsInstance(source,WindowScreenSource)
        self.assertEqual(source.reference_size,(1600,900))

    def test_change_window_disables_reference_from_other_window(self):
        app=self.app('Other stream')
        with patch('crps.gui.OcrMonitor',Monitor):
            app.enable_ocr()
        self.assertIsNone(Monitor.created[-1].reference_size)

    def test_without_window_uses_desktop_coordinates(self):
        app=self.app('')
        with patch('crps.gui.OcrMonitor',Monitor):
            app.enable_ocr()
        self.assertIsNone(Monitor.created[-1])

if __name__=='__main__': unittest.main()
