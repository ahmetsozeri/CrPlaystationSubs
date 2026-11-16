"""Real-time local video replay into the actual Windows->TV caption engine.

Uses original FFmpeg and Tesseract adapters, not a PS5 connection. Designed
for reproducible rapid-dialogue checks using gameplay clips owned by the user.
No gameplay, third-party subtitles or neural model weights are bundled.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from threading import Event, Thread, current_thread
import time
from typing import Callable

from .capture import CaptureRegion, RegionOcr, SubtitleDebouncer, FrameOcrCache
from .video_benchmark import decode_frames


@dataclass(frozen=True)
class ReplayStats:
    observed_frames: int
    skipped_stale_frames: int
    accepted_lines: int
    elapsed_ms: int
    completed: bool
    reused_frames: int = 0


class VideoReplayMonitor:
    """Pace a decoded video to wall-clock time; never inject stale captions.

    This is a local replay mode for the *same* CaptionEngine used by live OCR.
    Each OCR observation gets the monotonic time when its frame was due,
    enabling the freshness guard in CaptionEngine to drop slow analysis.
    """
    def __init__(self, video: str | Path, region: CaptureRegion,
                 on_text: Callable[[str, float], None], on_blank: Callable[[], None],
                 on_status: Callable[[str], None] = lambda _: None,
                 fps: float = 6.0, ocr=None, clock=time.monotonic, sleeper=time.sleep,
                 decoder=decode_frames):
        if fps < 1 or fps > 15:
            raise ValueError('Video replay FPS must be within 1..15')
        if not Path(video).is_file():
            raise FileNotFoundError(video)
        self.video, self.region = Path(video), region
        self.on_text, self.on_blank, self.on_status = on_text, on_blank, on_status
        self.fps, self.ocr, self.clock, self.sleeper = fps, ocr, clock, sleeper
        self.decoder = decoder
        self._stop = Event()
        self._thread: Thread | None = None
        self.stats = ReplayStats(0, 0, 0, 0, False)

    def start(self):
        if self._thread is not None and self._thread.is_alive(): return
        self._stop.clear()
        self._thread = Thread(target=self._run, name='crps-video-replay', daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread and self._thread is not current_thread():
            self._thread.join(timeout=3)

    def _run(self):
        observed, skipped, lines, index = 0, 0, 0, 0
        reused = 0
        start = self.clock()
        completed = False
        debounce = SubtitleDebouncer()
        cache = FrameOcrCache()
        frames = None
        try:
            ocr = self.ocr or RegionOcr()
            frames = self.decoder(self.video, self.region, self.fps)
            for frame in frames:
                if self._stop.is_set(): break
                due = start + index / self.fps
                index += 1
                remaining = due - self.clock()
                if remaining > 0:
                    if self._stop.wait(remaining): break
                # Skip stale visual frames rather than injecting already expired
                # subtitles into the live engine and increasing queue pressure.
                if self.clock() - due > 0.35:
                    skipped += 1
                    continue
                (en, confidence), was_reused = cache.read(frame, ocr)
                observed += 1
                if was_reused: reused += 1
                event = debounce.observe(en, confidence, due)
                if event:
                    if event[0] == 'text':
                        self.on_text(event[1], event[2])
                        lines += 1
                    else:
                        self.on_blank()
            else:
                completed = True
        except Exception as exc:
            self.on_status(f'Video OCR durduruldu: {str(exc)[:170]}')
        finally:
            if frames is not None:
                close = getattr(frames, 'close', None)
                if callable(close): close()
            self.on_blank()
            self.stats = ReplayStats(observed, skipped, lines,
                                     max(0, round((self.clock()-start)*1000)), completed, reused)
            self.on_status(f'Video testi: {observed} OCR, {lines} konuşma, '
                           f'{skipped} gecikmiş kare, tamamlandı={completed}')
