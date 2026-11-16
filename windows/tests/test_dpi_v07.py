import unittest
from unittest.mock import MagicMock
from crps.win32_dpi import enable_physical_pixel_coordinates

class DpiTests(unittest.TestCase):
    def test_nonwindows_no_native_calls(self):
        w=MagicMock()
        self.assertFalse(enable_physical_pixel_coordinates('posix', w))
        w.assert_not_called()

    def test_per_monitor_first(self):
        w=MagicMock()
        w.shcore.SetProcessDpiAwareness.return_value=0
        self.assertTrue(enable_physical_pixel_coordinates('nt', w))
        w.shcore.SetProcessDpiAwareness.assert_called_once_with(2)

    def test_user32_fallback(self):
        w=MagicMock()
        w.shcore.SetProcessDpiAwareness.return_value=-1
        w.user32.SetProcessDPIAware.return_value=1
        self.assertTrue(enable_physical_pixel_coordinates('nt',w))
        w.user32.SetProcessDPIAware.assert_called_once_with()

if __name__=='__main__': unittest.main()
