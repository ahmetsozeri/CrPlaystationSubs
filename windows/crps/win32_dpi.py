"""Unify Windows screenshot and client-rectangle coordinates at non-100% DPI."""
from __future__ import annotations
import os


def enable_physical_pixel_coordinates(platform: str | None = None, windll=None) -> bool:
    if (platform or os.name) != 'nt': return False
    if windll is None:
        import ctypes
        windll = ctypes.windll
    try:
        # Per-monitor DPI awareness. A failure can mean another library has
        # already set it, in which case the Win32 fallback is also attempted.
        result = windll.shcore.SetProcessDpiAwareness(2)
        if result == 0: return True
    except (AttributeError, OSError): pass
    try:
        return bool(windll.user32.SetProcessDPIAware())
    except (AttributeError, OSError): return False
