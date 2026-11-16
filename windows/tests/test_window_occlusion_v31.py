"""Windows visible-game capture must not OCR unrelated foreground windows.

The same test root handle may own a child video surface. Pure host tests do
NOT claim that the Win32 capture path has been exercised on real Windows.
"""
import ctypes
from ctypes import wintypes
from types import SimpleNamespace
from unittest.mock import patch, call
import unittest
from PIL import Image

from crps.capture import (CaptureRegion, WindowScreenSource,
                          visible_region_is_owned, visible_roi_probe_points, _window_api)


class WindowOcclusionTests(unittest.TestCase):
    def test_root_window_or_its_child_are_accepted(self):
        self.assertTrue(visible_region_is_owned(0x123456789ABC, 0x123456789ABC, lambda _: 0))
        self.assertTrue(visible_region_is_owned(0x123456789ABC, 33, lambda _: 0x123456789ABC))

    def test_other_apps_and_missing_handles_rejected(self):
        self.assertFalse(visible_region_is_owned(0x123456789ABC, 44, lambda _: 66))
        self.assertFalse(visible_region_is_owned(0, 44, lambda _: 44))
        self.assertFalse(visible_region_is_owned(99, None, lambda _: 99))
        self.assertFalse(visible_region_is_owned(99, 44, lambda _: None))

    def test_visible_area_probe_queries_win32_point_and_root(self):
        source = WindowScreenSource('PS Remote Play')
        source._target_hwnd = 0x123456789ABC
        points = []
        def hit(point):
            points.append((point.x, point.y))
            return 101
        api = SimpleNamespace(WindowFromPoint=hit, GetAncestor=lambda observed, which: (
            0x123456789ABC if observed == 101 and which == 2 else None))
        with patch('crps.capture._window_api', return_value=(api, None, None, wintypes)):
            source._assert_target_visible(170, 201)
        self.assertEqual(points, [(170, 201)])

    def test_occluded_window_error_explains_user_action(self):
        source = WindowScreenSource('PS Remote Play')
        source._target_hwnd = 0x123456789ABC
        api = SimpleNamespace(WindowFromPoint=lambda _: 55, GetAncestor=lambda _, __: 999)
        with patch('crps.capture._window_api', return_value=(api, None, None, wintypes)):
            with self.assertRaisesRegex(RuntimeError, 'öne getirin'):
                source._assert_target_visible(100, 110)

    def test_grab_checks_cover_before_capturing_any_private_pixels(self):
        source = WindowScreenSource('PS Remote Play')
        region = CaptureRegion(11, 31, 100, 50)
        with patch.object(source, '_client_origin_and_size', return_value=(100, 200, 400, 300)), \
             patch.object(source, '_assert_target_visible', side_effect=RuntimeError('covered')) as check, \
             patch('PIL.ImageGrab.grab') as grab:
            with self.assertRaisesRegex(RuntimeError, 'covered'):
                source.grab(region)
            check.assert_called_once_with(161, 256)
            grab.assert_not_called()

    def test_window_becomes_covered_during_screenshot_and_is_not_passed_to_ocr(self):
        source=WindowScreenSource('PS Remote Play')
        area=CaptureRegion(11,31,100,50)
        with patch.object(source, '_client_origin_and_size',return_value=(100,200,400,300)), \
             patch.object(source, '_assert_target_visible',side_effect=[None] * 5 + [RuntimeError('covered midway')]) as check, \
             patch('PIL.ImageGrab.grab',return_value=Image.new('RGB',(100,50),'white')) as grab:
            with self.assertRaisesRegex(RuntimeError,'covered midway'):
                source.grab(area)
            self.assertEqual(check.call_count,6)
            grab.assert_called_once()

    def test_visible_grab_uses_selected_client_coordinates_only(self):
        source = WindowScreenSource('PS Remote Play')
        region = CaptureRegion(11, 31, 100, 50)
        original = Image.new('RGB', (100, 50), 'white')
        with patch.object(source, '_client_origin_and_size', return_value=(100, 200, 400, 300)), \
             patch.object(source, '_assert_target_visible') as check, \
             patch('PIL.ImageGrab.grab', return_value=original) as grab:
            result = source.grab(region)
            self.assertIs(result, original)
            points = visible_roi_probe_points(111, 231, 100, 50)
            self.assertEqual(check.call_args_list, [call(*point) for point in points] * 2)
            grab.assert_called_once_with(bbox=(111, 231, 211, 281), all_screens=True)

    def test_partial_occlusion_of_subtitle_corner_is_not_sent_to_ocr(self):
        source=WindowScreenSource('PS Remote Play')
        area=CaptureRegion(0,0,200,60)
        probes=visible_roi_probe_points(100,200,200,60)
        self.assertEqual(len(probes),5)
        self.assertEqual(probes[0],(200,230))
        # The center is still the correct Remote Play window, but a
        # notification/pop-up covers the upper-left corner of the dialogue.
        seen=[]
        def guard(x,y):
            seen.append((x,y))
            if (x,y)==probes[1]: raise RuntimeError('other app partly covers OCR')
        with patch.object(source,'_client_origin_and_size',return_value=(100,200,640,480)), \
             patch.object(source,'_assert_target_visible',side_effect=guard), \
             patch('PIL.ImageGrab.grab') as screenshot:
            with self.assertRaisesRegex(RuntimeError,'partly covers'):
                source.grab(area)
            screenshot.assert_not_called()
        self.assertEqual(seen, list(probes[:2]))

    def test_window_becomes_partly_covered_after_imagegrab(self):
        source=WindowScreenSource('PS Remote Play')
        area=CaptureRegion(0,0,200,60)
        probes=visible_roi_probe_points(100,200,200,60)
        def guard(x,y):
            guard.count+=1
            if guard.count == 8: raise RuntimeError('new overlap during capture')
        guard.count=0
        with patch.object(source,'_client_origin_and_size',return_value=(100,200,640,480)), \
             patch.object(source,'_assert_target_visible',side_effect=guard), \
             patch('PIL.ImageGrab.grab',return_value=Image.new('RGB',(200,60))) as screenshot:
            with self.assertRaisesRegex(RuntimeError,'new overlap'):
                source.grab(area)
            screenshot.assert_called_once()
        self.assertEqual(guard.count,8)

    def test_win32_function_signatures_are_64bit_safe_and_point_by_value(self):
        class FakeWinFn:
            argtypes = None
            restype = None
            def __call__(self, *a): return 1
        names = ('EnumWindows', 'IsWindowVisible', 'IsIconic',
                 'GetWindowTextLengthW', 'GetWindowTextW', 'GetClientRect',
                 'ClientToScreen', 'WindowFromPoint', 'GetAncestor')
        user = SimpleNamespace(**{n: FakeWinFn() for n in names})
        with patch.object(ctypes, 'windll', SimpleNamespace(user32=user), create=True), \
             patch.object(ctypes, 'WINFUNCTYPE', ctypes.CFUNCTYPE, create=True):
            api, _, _, _ = _window_api()
        self.assertEqual(api.WindowFromPoint.argtypes, [wintypes.POINT])
        self.assertEqual(api.GetAncestor.restype, wintypes.HWND)
        self.assertEqual(ctypes.sizeof(api.GetAncestor.argtypes[0]), ctypes.sizeof(ctypes.c_void_p))

if __name__=='__main__':unittest.main()
