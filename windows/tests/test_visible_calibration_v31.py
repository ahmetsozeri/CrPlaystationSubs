"""Visible-window calibration and readiness must never sample Tk or other apps."""
import queue
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch, call
from PIL import Image

from crps.calibration import screenshot_for_calibration
from crps.gui import Application


class VisibleCalibrationTests(unittest.TestCase):
    def test_full_window_calibration_checks_two_visible_points_before_capture(self):
        image = Image.new('RGB', (640, 480), 'blue')
        with patch('crps.capture.WindowScreenSource._client_origin_and_size',
                   return_value=(200, 100, 640, 480)), \
             patch('crps.capture.WindowScreenSource._assert_target_visible') as visible, \
             patch('PIL.ImageGrab.grab', return_value=image) as grab:
            result = screenshot_for_calibration('PS Remote Play')
        self.assertIs(result, image)
        self.assertEqual(visible.call_args_list,[call(520,340),call(520,460),call(520,340),call(520,460)])
        grab.assert_called_once_with(bbox=(200,100,840,580), all_screens=True)

    def test_secondary_monitor_negative_origin_matches_live_ocr_coordinates(self):
        image=Image.new('RGB',(640,480),'blue')
        with patch('crps.capture.WindowScreenSource._client_origin_and_size',
                   return_value=(-1280, 40, 640, 480)), \
             patch('crps.capture.WindowScreenSource._assert_target_visible') as visible, \
             patch('PIL.ImageGrab.grab', return_value=image) as grab:
            self.assertIs(screenshot_for_calibration('PS Remote Play'), image)
        self.assertEqual(visible.call_args_list,[call(-960,280),call(-960,400),call(-960,280),call(-960,400)])
        grab.assert_called_once_with(bbox=(-1280,40,-640,520), all_screens=True)

    def test_calibration_rejects_window_covered_during_screenshot(self):
        with patch('crps.capture.WindowScreenSource._client_origin_and_size',
                   return_value=(0,0,640,480)), \
             patch('crps.capture.WindowScreenSource._assert_target_visible',
                   side_effect=[None,None,RuntimeError('overlay during capture')]), \
             patch('PIL.ImageGrab.grab', return_value=Image.new('RGB',(640,480))) as grab:
            with self.assertRaisesRegex(RuntimeError,'overlay during capture'):
                screenshot_for_calibration('PS Remote Play')
            grab.assert_called_once()

    def test_calibration_rejects_foreground_obstruction_before_reading_pixels(self):
        with patch('crps.capture.WindowScreenSource._client_origin_and_size',
                   return_value=(0, 0, 640, 480)), \
             patch('crps.capture.WindowScreenSource._assert_target_visible',
                   side_effect=RuntimeError('occluded')), \
             patch('PIL.ImageGrab.grab') as grab:
            with self.assertRaisesRegex(RuntimeError,'occluded'):
                screenshot_for_calibration('PS Remote Play')
            grab.assert_not_called()

    def test_readiness_hides_ui_before_scheduling_capture(self):
        app = Application.__new__(Application)
        app.window_title_var = SimpleNamespace(get=lambda:'PS Remote Play')
        events=[]
        class Root:
            def iconify(self): events.append('iconify')
            def after(self,delay,fn): events.append(('after',delay)); events.append(fn)
        app.root=Root()
        app.probe_game_frame()
        self.assertEqual(events[0],'iconify')
        self.assertEqual(events[1],('after',350))
        self.assertTrue(callable(events[2]))

    def test_readiness_restores_ui_after_success_or_failure(self):
        for problem in (False,True):
            with self.subTest(error=problem):
                app = Application.__new__(Application)
                actions=queue.SimpleQueue()
                notes=queue.SimpleQueue()
                state=[]
                app.ui_actions=actions
                app.ui_q=notes
                app.root=SimpleNamespace(winfo_exists=lambda:True,
                                         deiconify=lambda:state.append('restored'))
                def screenshot(_):
                    if problem: raise OSError('screen unavailable')
                    return Image.new('RGB',(640,480),'white')
                with patch('crps.calibration.screenshot_for_calibration',side_effect=screenshot):
                    app._probe_game_frame_hidden('PS Remote Play')
                    end=time.monotonic()+2
                    while actions.empty() and time.monotonic()<end:
                        time.sleep(.01)
                self.assertFalse(actions.empty())
                actions.get_nowait()()
                self.assertEqual(state,['restored'])
                detail=notes.get_nowait()
                self.assertIn('[ENGEL]' if problem else '[blank_sample]',detail)

if __name__=='__main__':unittest.main()
