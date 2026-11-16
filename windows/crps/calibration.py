"""Original, offline caption-region calibration for an already-visible video frame.

No external Remote Play implementation is embedded. Screenshots exist only in
memory. Automatic suggestions are deliberately *not* treated as proof of a
correct game subtitle area; user can drag a replacement rectangle.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Callable

from .capture import CaptureRegion, RegionOcr
from .contracts import normalized


@dataclass(frozen=True)
class RegionSuggestion:
    region: CaptureRegion
    english: str
    confidence: float
    score: float


# Wide, overlapping regions: text can appear just below the middle or on the
# bottom margin, and low lines may be partly occluded by a UI banner.
CAPTION_BANDS = ((0.43, 0.66), (0.55, 0.77), (0.66, 0.87),
                 (0.76, 0.97), (0.35, 0.95))


def region_from_fraction(size: tuple[int, int], x1: float, y1: float,
                         x2: float, y2: float) -> CaptureRegion:
    """Convert screenshot-relative normalized bounds to a positive ROI."""
    width, height = size
    if width < 32 or height < 32 or not (0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1):
        raise ValueError("Invalid screenshot dimensions or region bounds")
    left, top = int(width * x1), int(height * y1)
    right, bottom = min(width, round(width * x2)), min(height, round(height * y2))
    return CaptureRegion(left, top, max(1, right - left), max(1, bottom - top))


def clamp_region(size: tuple[int, int], rect: tuple[int, int, int, int],
                 minimum_pixels: int = 12) -> CaptureRegion:
    """Convert two points to a clipped rectangle, irrespective of drag direction."""
    w, h = size
    if w <= 0 or h <= 0:
        raise ValueError("Invalid screenshot dimensions")
    xa, ya, xb, yb = rect
    left, right = sorted((max(0, min(w, xa)), max(0, min(w, xb))))
    top, bottom = sorted((max(0, min(h, ya)), max(0, min(h, yb))))
    if right - left < minimum_pixels or bottom - top < minimum_pixels:
        raise ValueError("Seçilen bölge çok küçük")
    return CaptureRegion(left, top, right-left, bottom-top)


def suggested_regions(image, ocr=None, minimum_confidence: float = .48) -> list[RegionSuggestion]:
    """Rank possible regions using *real OCR text*, not just screen location.

    OCR is never trusted blindly: candidates need a reasonably confident
    multiword line with enough alphabetic material. HUD text can still rank
    highly; a human must confirm the final selection.
    """
    if not 0 <= minimum_confidence <= 1:
        raise ValueError("Invalid minimum confidence")
    w, h = image.size
    engine = ocr or RegionOcr()
    candidates = []
    for y1, y2 in CAPTION_BANDS:
        region = region_from_fraction((w, h), .07, y1, .93, y2)
        snippet, confidence = engine.read(image.crop(region.bbox))
        snippet = normalized(snippet)
        if confidence < minimum_confidence or len(snippet) < 9:
            continue
        words = snippet.split()
        alpha = sum(c.isalpha() for c in snippet)
        if len(words) < 2 or alpha < 7 or not re.search(r"[A-Za-z]", snippet):
            continue
        # Favor recognizability. Prevent very long HUD text from dominating.
        length_bonus = min(6, len(words)) * .05
        score = float(confidence) + length_bonus - (0.1 if y1 < .45 else 0)
        candidates.append(RegionSuggestion(region, snippet, float(confidence), round(score, 4)))
    return sorted(candidates, key=lambda item: item.score, reverse=True)


def screenshot_for_calibration(window_title: str = ""):
    """Get a full *visible* window client image or the main Windows desktop.

    The caller owns the image and must not upload/persist it automatically.
    ROI coordinates are in client space for named windows, main-screen space
    for desktop captures; matching OcrMonitor sources must use the same mode.
    """
    from PIL import ImageGrab
    if window_title.strip():
        from .capture import WindowScreenSource
        source = WindowScreenSource(window_title.strip())
        x, y, w, h = source._client_origin_and_size()
        if w <= 0 or h <= 0:
            raise RuntimeError("Pencerenin görüntü alanı boş")
        # The screenshot is a visible desktop crop, not private HWND pixels.
        # Reject when a foreground app covers the middle or normal subtitle
        # area of the selected Remote Play window. No unrelated screenshot
        # contents are saved, OCR'd, or shown in calibration.
        source._assert_target_visible(x + w // 2, y + h // 2)
        source._assert_target_visible(x + w // 2, y + (h * 3) // 4)
        # Named windows can be on a secondary monitor with negative screen
        # coordinates. Match WindowScreenSource.grab(all_screens=True), or the
        # calibration screenshot and live OCR will use different pixel spaces.
        image = ImageGrab.grab(bbox=(x, y, x + w, y + h), all_screens=True)
        # Do not open a calibration dialog on an unrelated app that moved in
        # front during the visible-desktop screenshot.
        source._assert_target_visible(x + w // 2, y + h // 2)
        source._assert_target_visible(x + w // 2, y + (h * 3) // 4)
        return image
    return ImageGrab.grab()
