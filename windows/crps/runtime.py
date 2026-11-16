"""Resolve optional local binaries both from source and PyInstaller onedir.

Never downloads executables, changes PATH globally, or executes arbitrary
external URLs. Bundled vendor tools must carry their own redistribution terms.
"""
from __future__ import annotations
from pathlib import Path
import shutil
import sys


def bundled_executable(name: str, root: Path | None = None) -> str | None:
    if name not in ('ffmpeg', 'tesseract'):
        raise ValueError('Unrecognized local tool')
    exe = name + ('.exe' if sys.platform.startswith('win') else '')
    bases = []
    if root is not None: bases.append(Path(root))
    else:
        if hasattr(sys, '_MEIPASS'): bases.append(Path(sys._MEIPASS))
        if getattr(sys, 'frozen', False): bases.append(Path(sys.executable).parent)
    for base in bases:
        for relative in (Path('bin')/exe, Path(name)/exe, Path(exe)):
            candidate = base / relative
            if candidate.is_file(): return str(candidate)
    return shutil.which(exe) or shutil.which(name)


def bundled_tessdata(root: Path | None = None) -> Path | None:
    bases = [Path(root)] if root is not None else []
    if not bases:
        if hasattr(sys, '_MEIPASS'): bases.append(Path(sys._MEIPASS))
        if getattr(sys,'frozen',False): bases.append(Path(sys.executable).parent)
    for base in bases:
        directory = base / 'tesseract' / 'tessdata'
        if (directory / 'eng.traineddata').is_file(): return directory
    return None
