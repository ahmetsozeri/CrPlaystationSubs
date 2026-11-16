"""Win32 64-bit API setup: host mocks, real Windows still requires acceptance."""
import ctypes
from ctypes import wintypes
from types import SimpleNamespace
from unittest.mock import patch
import unittest
from crps.capture import _window_api, WindowScreenSource, list_visible_windows

class FakeFn:
    def __init__(self, implementation=None):
        self.impl = implementation or (lambda *args: True)
        self.argtypes = None
        self.restype = None
    def __call__(self, *args): return self.impl(*args)

class Win32CaptureTests(unittest.TestCase):
    def test_pointer_sized_win32_signatures_are_explicit(self):
        user = SimpleNamespace(**{n:FakeFn() for n in (
            'EnumWindows','IsWindowVisible','IsIconic', 'GetWindowTextLengthW',
            'GetWindowTextW','GetClientRect','ClientToScreen','WindowFromPoint','GetAncestor')})
        with patch.object(ctypes,'windll',SimpleNamespace(user32=user),create=True), \
             patch.object(ctypes,'WINFUNCTYPE',ctypes.CFUNCTYPE,create=True):
            api, callback, c, w = _window_api()
        self.assertEqual(ctypes.sizeof(api.GetClientRect.argtypes[0]),ctypes.sizeof(ctypes.c_void_p))
        self.assertEqual(ctypes.sizeof(api.ClientToScreen.argtypes[0]),ctypes.sizeof(ctypes.c_void_p))
        self.assertEqual(api.EnumWindows.restype,w.BOOL)
        self.assertEqual(api.GetWindowTextW.argtypes[1],w.LPWSTR)

    def test_visible_window_title_match_case_insensitive(self):
        self.assertTrue(WindowScreenSource.match_title('PS Remote Play - Session', 'remote play'))
        self.assertFalse(WindowScreenSource.match_title('Other app', 'remote play'))
        self.assertFalse(WindowScreenSource.match_title('PS Remote Play', ''))

    def test_listing_requires_windows(self):
        with self.assertRaisesRegex(RuntimeError,'Windows'):
            list_visible_windows()

if __name__ == '__main__': unittest.main()
