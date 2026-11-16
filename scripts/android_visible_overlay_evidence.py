#!/usr/bin/env python3
"""Prove emulator overlay pixels, NOT visibility on external HDMI hardware.

Captures the actual Android 9 framebuffer and runs system Tesseract once.
A service, WindowManager overlay or LAN ACK alone never counts as visible
caption evidence. The input is original synthetic diagnostic text.
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import unicodedata

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

def normalized_text(text: str) -> str:
    return " ".join(re.findall(r"[A-Z0-9]+",
                    unicodedata.normalize("NFKD", text).upper().replace("\u0130", "I")))

def matching_terms(recognized: str, expected: tuple[str, ...]) -> list[str]:
    parts = set(normalized_text(recognized).split())
    return [w for w in expected if normalized_text(w) in parts]

def capture_visible_text(output_dir: Path, name: str, *,
                         expected: tuple[str, ...], minimum: int = 2) -> dict:
    if not 1 <= minimum <= len(expected):
        raise ValueError("Invalid screenshot OCR acceptance threshold")
    if not re.fullmatch(r"[a-z0-9_-]{1,64}", name):
        raise ValueError("Unsafe screenshot name")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    image = output / (name + ".png")
    shot = subprocess.run(["adb","exec-out","screencap","-p"],
                          capture_output=True, timeout=25, check=True)
    if not shot.stdout.startswith(PNG_SIGNATURE) or len(shot.stdout) < 3000:
        raise RuntimeError("Android framebuffer screenshot absent or invalid")
    image.write_bytes(shot.stdout)
    ocr = subprocess.run(["tesseract",str(image),"stdout","-l","eng","--psm","11"],
                         capture_output=True,encoding="utf-8",errors="replace",
                         timeout=35,check=True)
    matched = matching_terms(ocr.stdout, expected)
    # Store only recognized expected words, not the entire screen transcript.
    return {
        "screenshot": str(image), "image_bytes": len(shot.stdout),
        "required_words": list(expected), "matched_words": matched,
        "min_required": minimum,
        "visible_text_confirmed": len(matched) >= minimum,
        "real_android_framebuffer": True,
        "external_hdmi_compositor_tested": False,
        "device": "Android 9 emulator, not ONVO TV"
    }

def foreground_changed_from_tv(dumpsys_activity: str, package: str) -> bool:
    """Require a resumed Activity other than our setup window."""
    candidates = [line for line in dumpsys_activity.splitlines()
                  if any(k in line for k in
                         ("mResumedActivity:", "topResumedActivity=", "ResumedActivity:"))]
    return bool(candidates) and all(package not in line for line in candidates)
