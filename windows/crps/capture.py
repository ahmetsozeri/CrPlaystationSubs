"""Local desktop OCR and latency-conscious subtitle change detection.

DesktopScreenSource reads only *visible Windows desktop pixels*. It is not a
PS5 capture implementation, and protected/accelerated windows may be black.
"""
from __future__ import annotations
from dataclasses import dataclass
from collections import deque
from threading import Condition, Event, Thread, current_thread
from typing import Callable
import time
import hashlib
import re
from difflib import SequenceMatcher

from .contracts import normalized, key_for
from .ocr_layout import assemble_tesseract


@dataclass(frozen=True)
class CaptureRegion:
    left: int
    top: int
    width: int
    height: int

    def __post_init__(self):
        if self.width <= 0 or self.height <= 0 or self.width > 7680 or self.height > 4320:
            raise ValueError("Invalid capture dimensions")
        if self.left < -7680 or self.top < -4320:
            raise ValueError("Region coordinates are out of bounds")

    @property
    def bbox(self):
        return (self.left, self.top, self.left + self.width, self.top + self.height)


class RegionOcr:
    def __init__(self, executable: str | None = None):
        try:
            import pytesseract
            from PIL import ImageOps, ImageEnhance
        except ImportError as exc:
            raise RuntimeError("Install Pillow and pytesseract for OCR") from exc
        self.pt = pytesseract
        from .runtime import bundled_executable, bundled_tessdata
        found = executable or bundled_executable('tesseract')
        if found:
            self.pt.pytesseract.tesseract_cmd = found
        tessdata = bundled_tessdata()
        if tessdata:
            import os
            os.environ['TESSDATA_PREFIX'] = str(tessdata)

    def read(self, image) -> tuple[str, float]:
        from PIL import ImageOps, ImageEnhance
        processed = ImageOps.autocontrast(ImageOps.grayscale(image))
        # Large subtitle ROIs often have text already large enough for OCR.
        # Unconditionally enlarging them 2x consumes CPU and may delay a short
        # dialogue beyond the caption freshness window. Try 1x first, and
        # upscale only when recognition is uncertain. A tiny ROI goes directly
        # through the historical 2x path.
        sizes = (1, 2) if image.width >= 450 and image.height >= 55 else (2,)
        result = None
        for scale in sizes:
            candidate = processed if scale == 1 else processed.resize(
                (processed.width * scale, processed.height * scale))
            candidate = ImageEnhance.Contrast(candidate).enhance(1.4)
            # A stalled Tesseract child must not block forever. Late OCR
            # results are independently discarded by OcrMonitor.
            data = self.pt.image_to_data(candidate, lang="eng", config="--psm 6",
                                         output_type=self.pt.Output.DICT, timeout=2.0)
            layout = assemble_tesseract(data)
            result = layout
            if layout.text and layout.confidence >= .75:
                break
        self.last_layout = result
        return result.text, result.confidence



class DesktopScreenSource:
    def grab(self, region: CaptureRegion):
        from PIL import ImageGrab
        return ImageGrab.grab(bbox=region.bbox, all_screens=True)


def _window_api():
    """Explicit 64-bit HWND signatures for Windows desktop capture.

    ctypes defaults to 32-bit C ints for untyped Win32 functions. Window
    handles are pointer-sized, and silently truncating them can break capture
    on 64-bit Windows (especially on recent Windows 11 builds).
    """
    import ctypes
    from ctypes import wintypes
    if not hasattr(ctypes, "windll"):
        raise RuntimeError("Pencere yakalama yalnızca Windows'ta destekleniyor")
    api = ctypes.windll.user32
    callback = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    signatures = {
        "EnumWindows": ([callback, wintypes.LPARAM], wintypes.BOOL),
        "IsWindowVisible": ([wintypes.HWND], wintypes.BOOL),
        "IsIconic": ([wintypes.HWND], wintypes.BOOL),
        "GetWindowTextLengthW": ([wintypes.HWND], ctypes.c_int),
        "GetWindowTextW": ([wintypes.HWND, wintypes.LPWSTR, ctypes.c_int], ctypes.c_int),
        "GetClientRect": ([wintypes.HWND, ctypes.POINTER(wintypes.RECT)], wintypes.BOOL),
        "ClientToScreen": ([wintypes.HWND, ctypes.POINTER(wintypes.POINT)], wintypes.BOOL),
        # Win32 WindowFromPoint consumes POINT by value, not by pointer.
        # GetAncestor(GA_ROOT=2) maps a video-renderer child HWND to the
        # enclosing Remote Play window before comparing visibility.
        "WindowFromPoint": ([wintypes.POINT], wintypes.HWND),
        "GetAncestor": ([wintypes.HWND, wintypes.UINT], wintypes.HWND),
    }
    for name, (args, result) in signatures.items():
        method = getattr(api, name)
        method.argtypes = args
        method.restype = result
    return api, callback, ctypes, wintypes


def list_visible_windows() -> list[str]:
    """List distinct user-facing window titles; do not read process contents."""
    import os
    if os.name != "nt":
        raise RuntimeError("Görünür Windows pencereleri yalnızca Windows'ta listelenebilir")
    api, callback_type, ctypes, _ = _window_api()
    titles = []

    @callback_type
    def callback(handle, _):
        if not api.IsWindowVisible(handle) or api.IsIconic(handle):
            return True
        length = api.GetWindowTextLengthW(handle)
        if not 1 <= length <= 512:
            return True
        buffer = ctypes.create_unicode_buffer(length + 1)
        api.GetWindowTextW(handle, buffer, length + 1)
        title = buffer.value.strip()
        if title and title not in titles:
            titles.append(title)
        return True

    if not api.EnumWindows(callback, 0):
        raise RuntimeError("Windows pencereleri listelenemedi")
    return titles


def scaled_window_region(region: CaptureRegion, reference: tuple[int, int],
                         current: tuple[int, int]) -> CaptureRegion:
    """Keep a manually calibrated ROI aligned after resizing a video window.

    Scaling is opt-in and only applies to a region calibrated in the window's
    client area. Rounding both rectangle edges avoids cumulative drift.
    This does not infer subtitle position after aspect-ratio/letterbox changes.
    """
    rw, rh = reference
    cw, ch = current
    if min(rw, rh, cw, ch) <= 0 or max(rw, cw) > 7680 or max(rh, ch) > 4320:
        raise ValueError('Invalid window calibration dimensions')
    if region.left < 0 or region.top < 0 or region.left + region.width > rw or region.top + region.height > rh:
        raise ValueError('OCR ROI is outside the calibrated video window')
    left = round(region.left * cw / rw)
    top = round(region.top * ch / rh)
    right = round((region.left + region.width) * cw / rw)
    bottom = round((region.top + region.height) * ch / rh)
    return CaptureRegion(min(left, cw - 1), min(top, ch - 1),
                         max(1, min(cw, right) - min(left, cw - 1)),
                         max(1, min(ch, bottom) - min(top, ch - 1)))


def resolve_visible_window(matches: list[tuple[int, str]], title_contains: str) -> int:
    """Select a game window deterministically; never read the wrong session.

    Exact title matches take precedence over partial matches. If a title is
    ambiguous, fail closed rather than silently picking the first HWND that
    happens to be returned by EnumWindows (which can change on Win11).
    """
    wanted = title_contains.strip().casefold()
    if not wanted:
        raise ValueError("Visible window title required")
    exact = [(handle, title) for handle, title in matches
             if title.strip().casefold() == wanted]
    selected = exact if exact else [(handle, title) for handle, title in matches
                                     if wanted in title.casefold()]
    if not selected:
        raise RuntimeError(f"Windows penceresi bulunamadı: {title_contains}")
    if len(selected) > 1:
        raise RuntimeError("Birden fazla aynı isimli pencere bulunuyor; diğerlerini kapatıp yeniden seçin")
    return selected[0][0]


class CaptureOccluded(RuntimeError):
    """The selected visible-window OCR ROI belongs to another window now."""


def _hwnd_number(value) -> int:
    """Windows ctypes HWNDs may be ints or pointer wrappers."""
    return int(getattr(value, 'value', value) or 0)


def visible_region_is_owned(target_handle, observed_handle, root_of) -> bool:
    """Whether the visible desktop pixel belongs to the target top-level window.

    This checks a *point*, not a screen-content/DRM guarantee. A child HWND
    used for video rendering is valid when its GA_ROOT matches the target.
    On failure, never translate some other foreground app's private text.
    """
    target = _hwnd_number(target_handle)
    observed = _hwnd_number(observed_handle)
    if not target or not observed:
        return False
    return observed == target or _hwnd_number(root_of(observed)) == target


def visible_roi_probe_points(x: int, y: int, width: int, height: int) -> tuple[tuple[int, int], ...]:
    """Interior Win32 hit-test points covering a visible OCR subtitle ROI.

    This is a low-cost partial-occlusion guard, not a pixel- or DRM-validity
    proof. Avoid border pixels that can belong to the window frame.
    """
    if width <= 0 or height <= 0:
        raise ValueError('Invalid visible ROI')
    inset_x = min(8, max(0, (width - 1) // 4))
    inset_y = min(8, max(0, (height - 1) // 4))
    return tuple(dict.fromkeys((
        (x + width // 2, y + height // 2),
        (x + inset_x, y + inset_y),
        (x + width - 1 - inset_x, y + inset_y),
        (x + inset_x, y + height - 1 - inset_y),
        (x + width - 1 - inset_x, y + height - 1 - inset_y),
    )))


class WindowScreenSource:
    """Optional Win32 visible-window OCR source, independent of any PS5 SDK.

    The capture rectangle is relative to the target window's *client area*.
    The external video window must be running, visible and not minimized.
    This is a fallback visual capture source, NOT a native PS5 receiver.
    """
    def __init__(self, title_contains: str, reference_size: tuple[int, int] | None = None):
        if not title_contains or not title_contains.strip():
            raise ValueError("Window title required")
        if reference_size is not None and (len(reference_size) != 2 or
                not (isinstance(reference_size[0], int) and 32 <= reference_size[0] <= 7680 and
                     isinstance(reference_size[1], int) and 32 <= reference_size[1] <= 4320)):
            raise ValueError("Invalid reference window dimensions")
        self.title_contains = title_contains.strip().casefold()
        self.reference_size = reference_size
        self._target_hwnd = None

    @staticmethod
    def match_title(visible_title: str, wanted: str) -> bool:
        return bool(wanted.strip()) and wanted.strip().casefold() in visible_title.casefold()

    def _client_origin_and_size(self) -> tuple[int, int, int, int]:
        import os
        if os.name != "nt":
            raise RuntimeError("Window title capture is only supported on Windows")
        api, callback_type, ctypes, wintypes = _window_api()
        matches = []

        @callback_type
        def callback(handle, _):
            if not api.IsWindowVisible(handle) or api.IsIconic(handle):
                return True
            length = api.GetWindowTextLengthW(handle)
            if not 1 <= length <= 512:
                return True
            buf = ctypes.create_unicode_buffer(length + 1)
            api.GetWindowTextW(handle, buf, length + 1)
            if self.match_title(buf.value, self.title_contains):
                matches.append((handle, buf.value.strip()))
            return True

        if not api.EnumWindows(callback, 0):
            raise RuntimeError("Windows pencereleri listelenemedi")
        handle = resolve_visible_window(matches, self.title_contains)
        self._target_hwnd = handle
        # Always use pointer-sized handles via explicit Win32 argtypes.
        rect = wintypes.RECT()
        point = wintypes.POINT(0, 0)
        if not api.GetClientRect(handle, ctypes.byref(rect)) or not api.ClientToScreen(handle, ctypes.byref(point)):
            raise RuntimeError("Pencerenin görüntü alanı okunamadı")
        if rect.right <= 0 or rect.bottom <= 0:
            raise RuntimeError("Pencerenin görüntü alanı boş")
        return point.x, point.y, rect.right, rect.bottom

    def _assert_target_visible(self, x: int, y: int) -> None:
        """Reject desktop pixels from an unrelated window covering the game.

        ImageGrab is a screenshot of what is visible on screen, NOT an API
        that reliably captures an occluded HWND's video surface. If another
        app covers the OCR region, translating its text as PS5 dialogue would
        be misleading and could expose unrelated private on-screen content.
        Only the actual Windows capture path invokes Win32 hit-testing.
        """
        handle = self._target_hwnd
        if not handle:
            raise RuntimeError('Remote Play penceresinin kimliği doğrulanamadı')
        api, _, _, wintypes = _window_api()
        observed = api.WindowFromPoint(wintypes.POINT(x, y))
        if not visible_region_is_owned(handle, observed,
                                       lambda hwnd: api.GetAncestor(hwnd, 2)):
            raise CaptureOccluded('Oyun penceresinin altyazı bölgesi başka pencereyle örtülüyor; '
                                  'Remote Play penceresini öne getirin. OCR otomatik devam edecek.')

    def grab(self, region: CaptureRegion):
        from PIL import ImageGrab
        left, top, width, height = self._client_origin_and_size()
        if self.reference_size is not None:
            region = scaled_window_region(region, self.reference_size, (width, height))
        if region.left < 0 or region.top < 0 or region.left + region.width > width or region.top + region.height > height:
            raise RuntimeError(f"OCR bölgesi pencereye sığmıyor ({width}x{height}); koordinatları pencere içine göre ayarla")
        # Check the center AND four interior corners. The previous center-only
        # check could OCR another window that overlapped just the left/right
        # portion of the subtitle line while leaving the center exposed.
        # Recheck after ImageGrab because another app may move mid-capture.
        probes = visible_roi_probe_points(left + region.left, top + region.top,
                                          region.width, region.height)
        for probe_x, probe_y in probes:
            self._assert_target_visible(probe_x, probe_y)
        image = ImageGrab.grab(bbox=(left + region.left, top + region.top,
                                     left + region.left + region.width,
                                     top + region.top + region.height), all_screens=True)
        for probe_x, probe_y in probes:
            self._assert_target_visible(probe_x, probe_y)
        return image


class SubtitleDebouncer:
    """Two-way OCR stabilizer without forcing two frames for strong dialogue.

    High-confidence multiword lines can pass on the first observation. Lower
    confidence/short lines require repeated identical reads. Blank frames are
    delayed to avoid clearing the screen during a single missed OCR sample.
    The timestamp of the *first* observation is preserved for freshness checks.
    """
    def __init__(self, stable_reads: int = 2, strong_confidence: float = 0.90,
                 blank_grace_s: float = 0.30):
        if stable_reads < 1 or not (0 <= strong_confidence <= 1) or blank_grace_s < 0:
            raise ValueError("Invalid OCR stabilizer parameters")
        self.stable_reads = stable_reads
        self.strong_confidence = strong_confidence
        self.blank_grace_s = blank_grace_s
        self.last_key = ""
        self.candidate_key = ""
        self.candidate = ""
        self.candidate_stamp = 0.0
        self.count = 0
        self.blank_start: float | None = None
        self.blank_count = 0

    def observe(self, text: str, confidence: float, stamp: float) -> tuple[str, str, float] | None:
        """Return ('text', English, first_seen_time) or ('blank', '', time)."""
        english = normalized(text) if confidence >= 0.45 else ""
        if english:
            self.blank_count = 0
            self.blank_start = None
            key = key_for(english)
            if key == self.last_key:
                self.candidate_key = ""
                self.count = 0
                return None
            if key == self.candidate_key:
                self.count += 1
            else:
                self.candidate_key, self.candidate = key, english
                self.candidate_stamp, self.count = stamp, 1
            strong = (confidence >= self.strong_confidence and
                      len(english) >= 9 and len(english.split()) >= 2)
            # An isolated "Run!" or "Stop!" often survives just one OCR
            # sample during fast scenes. At very high OCR confidence accept
            # short, punctuation-terminated dialogue without a second frame.
            # Plain short HUD labels still need repeated observations.
            short_complete = (confidence >= max(.95, self.strong_confidence) and
                              re.fullmatch(r"[A-Za-z][A-Za-z'\-]{1,15}[!?]", english) is not None)
            if short_complete:
                strong = True
            # Small OCR character/punctuation flicker can look high-confidence
            # in *both* frames, repeatedly clearing and retranslating a long
            # caption. Require one confirming read only for nearly identical
            # candidates; genuinely different rapid dialogue still passes on
            # its first reliable observation.
            if strong and self.last_key and abs(len(key) - len(self.last_key)) <= 3:
                if SequenceMatcher(None, self.last_key, key, autojunk=False).ratio() >= 0.92:
                    strong = False
            if strong or self.count >= self.stable_reads:
                self.last_key = key
                self.candidate_key = ""
                self.count = 0
                return ("text", english, self.candidate_stamp)
            return None
        self.candidate_key = ""
        self.count = 0
        if self.blank_start is None:
            self.blank_start = stamp
        self.blank_count += 1
        if self.last_key and self.blank_count >= 2 and stamp - self.blank_start >= self.blank_grace_s:
            self.last_key = ""
            self.blank_count = 0
            self.blank_start = None
            return ("blank", "", stamp)
        return None


@dataclass(frozen=True)
class OcrStats:
    captured: int = 0
    recognized: int = 0
    reused: int = 0
    overwritten: int = 0
    stale: int = 0
    accepted: int = 0
    reconnects: int = 0
    capture_errors: int = 0
    occlusion_pauses: int = 0


def exact_frame_key(image, max_bytes: int = 3 * 1024 * 1024):
    """Digest a bounded pixel buffer without sacrificing one-character changes.

    For non-Pillow or very large images return None and keep the safe normal
    queue behavior. Images are *not* uploaded, blurred or written to disk.
    """
    if not all(hasattr(image, attr) for attr in ("tobytes", "size", "mode")):
        return None
    width, height = image.size
    channels = len(image.getbands()) if hasattr(image, "getbands") else 4
    if width <= 0 or height <= 0 or width * height * channels > max_bytes:
        return None
    return (image.size, image.mode,
            hashlib.blake2b(image.tobytes(), digest_size=16).digest())


class FrameOcrCache:
    """Reuse OCR only for byte-exact frames, bounded to small subtitle crops."""
    def __init__(self, max_bytes: int = 3 * 1024 * 1024):
        self.max_bytes = max_bytes
        self._key = None
        self._result = None

    def read(self, image, ocr) -> tuple[tuple[str, float], bool]:
        key = exact_frame_key(image, self.max_bytes)
        if key is not None and key == self._key and self._result is not None:
            return self._result, True
        result = ocr.read(image)
        self._key, self._result = key, result if key is not None else None
        return result, False


@dataclass
class _PendingFrame:
    image: object
    first_stamp: float
    last_stamp: float
    key: tuple | None
    repeats: int = 1


class OcrMonitor:
    """Capture ahead of OCR with at most three distinct pending images.

    Identical pictures are coalesced (their observation count is preserved),
    while one-off short dialogue frames are kept even if OCR is processing the
    previous sentence. Old pending images are dropped when this strict queue
    fills; stale frames are never sent to the translation engine. Still one
    OCR worker, so no uncontrolled CPU contention or video backlog.
    """
    def __init__(self, region: CaptureRegion, on_text: Callable[[str, float], None],
                 on_blank: Callable[[], None],
                 on_status: Callable[[str], None] = lambda _: None,
                 fps: float = 12.0, stable_reads: int = 2,
                 source=None, ocr=None, clock=time.monotonic,
                 strong_confidence: float = 0.90, blank_grace_s: float = 0.30,
                 max_frame_age_s: float = 0.7):
        if not 0.1 <= max_frame_age_s <= 2.0:
            raise ValueError("Invalid frame freshness limit")
        self.region, self.on_text, self.on_blank = region, on_text, on_blank
        self.on_status, self.clock = on_status, clock
        # Permit a fast mode for brief subtitle exposures, with a strict upper
        # bound to avoid starving the local translation engine on weak PCs.
        self.fps = max(1, min(20, fps))
        self.debouncer = SubtitleDebouncer(stable_reads, strong_confidence, blank_grace_s)
        self.source = source or DesktopScreenSource()
        self.ocr = ocr or RegionOcr()
        self.max_frame_age_s = max_frame_age_s
        self._stop = Event()
        self._cv = Condition()
        self._pending = deque()
        self._pending_limit = 3
        self._threads = []
        self._thread: Thread | None = None  # compatibility with existing diagnostics
        self._cache = FrameOcrCache()
        self._counts = dict(captured=0, recognized=0, reused=0,
                            overwritten=0, stale=0, accepted=0,
                            reconnects=0, capture_errors=0, occlusion_pauses=0)
        self._capture_generation = 0
        self._debouncer_generation = -1

    def stats(self) -> OcrStats:
        with self._cv:
            return OcrStats(**self._counts)

    def _increment(self, name):
        with self._cv:
            self._counts[name] += 1

    def start(self):
        if any(thread.is_alive() for thread in self._threads): return
        self._stop.clear()
        with self._cv:
            self._pending.clear()
            self._capture_generation += 1
        self._cache = FrameOcrCache()
        self.debouncer = SubtitleDebouncer(self.debouncer.stable_reads,
                                           self.debouncer.strong_confidence,
                                           self.debouncer.blank_grace_s)
        self._threads = [Thread(target=self._capture_loop, name="crps-frame-capture", daemon=True),
                         Thread(target=self._ocr_loop, name="crps-latest-frame-ocr", daemon=True)]
        self._thread = self._threads[1]
        for thread in self._threads: thread.start()

    def stop(self):
        self._stop.set()
        with self._cv:
            self._pending.clear()
            self._cv.notify_all()
        # Stop a persistent FFmpeg/video-device reader before joining threads:
        # a disconnected device can block indefinitely inside pipe.read().
        closer = getattr(self.source, "close", None)
        if callable(closer): closer()
        for thread in self._threads:
            if thread is not current_thread(): thread.join(timeout=2)

    def _capture_loop(self):
        # Transient Windows screen/presentation errors can happen when changing
        # HDMI inputs, resizing a Remote Play window or switching monitors.
        # Retry a small bounded number of times without replaying stale frames.
        # Persistent DirectShow pipe failures still terminate the session: the
        # FFmpeg subprocess must be re-created explicitly by restarting OCR.
        failures = 0
        occluded = False
        recovery_times: deque[float] = deque()
        try:
            while not self._stop.is_set():
                started = self.clock()
                try:
                    image = self.source.grab(self.region)
                except CaptureOccluded as exc:
                    # Alt-tab and occasional foreground dialogs are normal in
                    # gameplay. Do NOT permanently stop OCR or translate the
                    # other window's private text; wait for Remote Play to be
                    # visible again. No new FFmpeg process or busy spinning.
                    if not occluded:
                        occluded = True
                        self.on_status('Remote Play penceresi örtüldü; OCR duraklatıldı. '
                                       'Pencereyi öne getirince otomatik devam edecek.')
                        with self._cv:
                            self._counts['occlusion_pauses'] += 1
                            self._pending.clear()
                            self._capture_generation += 1
                            self._cv.notify_all()
                        self.on_blank()
                    if self._stop.wait(.30):
                        break
                    continue
                except (OSError, RuntimeError) as exc:
                    if self._stop.is_set():
                        break  # Explicit user stop is not a recoverable failure.
                    failures += 1
                    reconnect = getattr(self.source, 'reopen', None)
                    recoverable = callable(reconnect) or not callable(getattr(self.source, 'close', None))
                    with self._cv:
                        self._counts['capture_errors'] += 1
                        self._pending.clear()
                        # Any old OCR currently being processed is not valid
                        # for a new camera session; invalidate its generation.
                        self._capture_generation += 1
                        self._cv.notify_all()
                    now = self.clock()
                    while recovery_times and now - recovery_times[0] > 60:
                        recovery_times.popleft()
                    # The source stopped providing video; a still-visible old
                    # caption must not imply a new dialogue is being observed.
                    if failures == 1 and not self._stop.is_set():
                        self.on_blank()
                    if not recoverable or failures >= 5 or len(recovery_times) >= 5:
                        raise
                    if callable(reconnect):
                        recovery_times.append(now)
                        reconnect()
                        with self._cv: self._counts['reconnects'] += 1
                    if failures == 1:
                        self.on_status('Görüntü kaynağı kesildi, yeniden bağlanıyor: ' + str(exc)[:120])
                    if self._stop.wait(min(0.15 * (2 ** (failures - 1)), 1.2)):
                        break
                    continue
                if occluded:
                    self.on_status('Remote Play yeniden görünür; OCR otomatik devam ediyor')
                    occluded = False
                if failures:
                    self.on_status("Görüntü yakalama yeniden başladı")
                failures = 0
                if self._stop.is_set(): break
                key = exact_frame_key(image)
                with self._cv:
                    self._counts["captured"] += 1
                    if self._pending and key is not None and self._pending[-1].key == key:
                        # Record another observation of the same picture
                        # without storing an identical screenshot or calling
                        # slow Tesseract again. These copies can confirm an
                        # uncertain OCR sample when the worker catches up.
                        pending = self._pending[-1]
                        pending.last_stamp = started
                        pending.repeats += 1
                    else:
                        if len(self._pending) == self._pending_limit:
                            removed = self._pending.popleft()
                            self._counts["overwritten"] += removed.repeats
                        self._pending.append(_PendingFrame(image, started, started, key))
                    self._cv.notify_all()
                if self._stop.wait(max(0.0, 1.0 / self.fps - (self.clock() - started))): break
        except Exception as exc:
            if not self._stop.is_set():
                self.on_status(f"OCR capture failed: {exc}")
                self._stop.set()
                with self._cv: self._cv.notify_all()

    def _ocr_loop(self):
        try:
            while not self._stop.is_set():
                with self._cv:
                    while not self._pending and not self._stop.is_set():
                        self._cv.wait(timeout=0.25)
                    if self._stop.is_set(): return
                    batch = self._pending.popleft()
                    generation = self._capture_generation
                if generation != self._debouncer_generation:
                    # A fresh FFmpeg subprocess is a fresh observation
                    # session. Never allow OCR cache or debounce state from
                    # its predecessor to accept a stale caption.
                    self._cache = FrameOcrCache()
                    self.debouncer = SubtitleDebouncer(self.debouncer.stable_reads,
                                                       self.debouncer.strong_confidence,
                                                       self.debouncer.blank_grace_s)
                    self._debouncer_generation = generation
                # Use newest observation for freshness, but keep the earliest
                # still-valid sighting for latency and debounce bookkeeping.
                if self.clock() - batch.last_stamp > self.max_frame_age_s:
                    self._increment("stale")
                    continue
                try:
                    (english, confidence), reused = self._cache.read(batch.image, self.ocr)
                except RuntimeError as exc:
                    if "timeout" not in str(exc).lower():
                        raise
                    self._increment("stale")
                    self.on_status("Tesseract OCR timeout; güncel görüntüyle devam ediliyor")
                    continue
                self._increment("reused" if reused else "recognized")
                if batch.repeats > 1:
                    with self._cv:
                        self._counts["reused"] += batch.repeats - 1
                if self._stop.is_set(): return
                with self._cv:
                    if generation != self._capture_generation:
                        self._counts['stale'] += 1
                        continue
                if self.clock() - batch.last_stamp > self.max_frame_age_s:
                    self._increment("stale")
                    continue
                # The first observation can be stale if the same text remained
                # on-screen. Never send that old timestamp as a fresh line.
                first = (batch.first_stamp if self.clock() - batch.first_stamp <= self.max_frame_age_s
                         else batch.last_stamp)
                stamps = [first]
                if batch.repeats > 1 and batch.last_stamp > first:
                    stamps.append(batch.last_stamp)
                for stamp in stamps:
                    with self._cv:
                        if generation != self._capture_generation:
                            self._counts['stale'] += 1
                            break
                    result = self.debouncer.observe(english, confidence, stamp)
                    if result and not self._stop.is_set():
                        self._increment("accepted")
                        if result[0] == "text": self.on_text(result[1], result[2])
                        else: self.on_blank()
        except Exception as exc:
            if not self._stop.is_set():
                self.on_status(f"OCR processing failed: {exc}")
                self._stop.set()
                with self._cv: self._cv.notify_all()
