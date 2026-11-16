"""Real, local video -> OCR -> neural translation -> optional TV-LAN rehearsal.

This is an *acceptance instrument*, not an embedded PS5 Remote Play client.
The CLI creates the real CTranslate2 or Ollama adapter before accepting any
model result; it NEVER substitutes a translation dictionary. No screenshots
or game text are included in the default report.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import json
import time
from threading import Lock

from .capture import CaptureRegion
from .engine import CaptionEngine, DEFAULT_MAX_AGE_MS
from .contracts import normalized
from .lan import EventBus, LanServer, PairingGate
from .translation import CTranslate2Translator, LocalOllamaTranslator
from .video_replay import VideoReplayMonitor


class _NoCachedTranslations:
    """Deliberately bypass translation memory for genuine neural evidence."""

    @staticmethod
    def find(_english: str, _game: str = "default") -> None:
        return None


class _InMemoryHistory:
    def __init__(self):
        self.lock = Lock()
        self.statuses: dict[str, int] = {}
        self.non_echo_outputs = 0

    def log(self, session: str, source_seq: int, english: str,
            turkish: str | None, status: str) -> None:
        # Only aggregate counts are kept. User clips and dialogue text are
        # never stored by the diagnostic unless explicitly requested later.
        with self.lock:
            self.statuses[status] = self.statuses.get(status, 0) + 1
            if (status == "shown" and isinstance(turkish, str) and
                    normalized(turkish) and
                    normalized(turkish).casefold() != normalized(english).casefold()):
                self.non_echo_outputs += 1

    def snapshot(self) -> dict[str, int]:
        with self.lock:
            return dict(self.statuses)


@dataclass(frozen=True)
class VideoNeuralEvidence:
    schema: int
    status: str
    video_file: str
    video_fps: float
    backend: str
    actual_model_adapter: bool
    replay_completed: bool
    capture_frames: int
    replay_accepted_lines: int
    translated_show_events: int
    non_echo_outputs: int
    expired_or_skipped: int
    source_count: int
    p95_caption_pipeline_ms: int
    tv_acks: int
    history_statuses: dict[str, int]
    warnings: tuple[str, ...]
    live_caption_deadline_ms: int = DEFAULT_MAX_AGE_MS

    def as_dict(self):
        return asdict(self)


def local_neural_translator(settings):
    """A real model constructor is mandatory in the user-facing execution."""
    if settings.backend in ("ctranslate2", "hybrid"):
        return CTranslate2Translator(settings.model_dir,
                                     device=settings.translation_device)
    if settings.backend == "ollama":
        return LocalOllamaTranslator(settings.ollama_model)
    raise RuntimeError("Select CTranslate2/MarianMT or local Ollama; memory mode is not neural")


def rehearse(video: Path, region: CaptureRegion, settings, *, fps: float = 8,
             max_seconds: float = 90, serve_tv: bool = False,
             translator=None, monitor_factory=VideoReplayMonitor,
             progress=lambda _: None) -> VideoNeuralEvidence:
    """Replay at wall-clock rate, with honest source/model/TV status separation.

    `translator` injection is only a unit-test facility. Any run using it is
    explicitly marked non-neural; neither the API nor CLI may claim proof of
    real MarianMT based on a test double.
    """
    video = Path(video).expanduser().resolve()
    if not video.is_file():
        raise FileNotFoundError(video)
    if not 1 <= fps <= 15 or not 1 <= max_seconds <= 600:
        raise ValueError("FPS must be 1..15 and max seconds must be 1..600")
    real_adapter = translator is None
    backend = settings.backend
    engine_adapter = local_neural_translator(settings) if real_adapter else translator
    # Prewarm genuine CT2 kernels before the first video frame. Never treat
    # an injected test translator as pretrained MarianMT evidence.
    if real_adapter and settings.backend in ("ctranslate2", "hybrid"):
        warm = getattr(engine_adapter, "warm_up", None)
        if not callable(warm):
            raise RuntimeError("Real CTranslate2 adapter cannot warm before video OCR")
        progress("Gerçek yerel MarianMT modeli video öncesi ısıtılıyor…")
        warm()
    history = _InMemoryHistory()
    bus = EventBus()
    # Capture aggregate numbers without retaining user-owned game dialogue
    # strings or an unbounded event array in RAM.
    shown_count = [0]
    shown_lock = Lock()
    def observe(event):
        if event.kind == "show":
            with shown_lock:
                shown_count[0] += 1
    bus.subscribe(observe)
    gate = PairingGate()
    server = None
    engine = CaptionEngine(engine_adapter, _NoCachedTranslations(), bus.send,
                           history=history, game=settings.game,
                           max_age_ms=DEFAULT_MAX_AGE_MS, on_status=progress)
    bus.reset_session(engine.session)
    monitor = monitor_factory(video, region, engine.on_text, engine.on_blank,
                              on_status=progress, fps=fps)
    stopped_early = False
    try:
        if serve_tv:
            # Local TV sees these same events. Pairing requires a human-entered
            # PIN and the session is in-memory; no PSN/cloud interaction.
            server = LanServer(bus, port=settings.port, gate=gate)
            server.start()
            pin = gate.open()
            progress(f"TV eşleştirme PIN: {pin}, yerel bağlantı portu {server.address[1]}")
        monitor.start()
        monitor._thread.join(max_seconds)
        if monitor._thread.is_alive():
            stopped_early = True
            monitor.stop()
        # The monitor clears the subtitle at the video end. We must snapshot
        # only after its on_blank() and translation worker have settled.
        stats = monitor.stats
        # `engine.close` joins workers, so no extra output can appear after
        # we count the final statuses and SHOW events.
        engine.close()
        counts = history.snapshot()
        with shown_lock:
            shown = shown_count[0]
        with history.lock:
            non_echo = history.non_echo_outputs
        e = engine.stats()
        delivery = bus.delivery_stats()
        completed = stats.completed and not stopped_early
        warnings = ["Not a PS5 streaming test", "Not Android HDMI display proof",
                    "Clip recognition and model inference only; semantic quality not scored"]
        if not real_adapter:
            warnings.append("Translator was injected for tests, not genuine neural model proof")
        if not serve_tv:
            warnings.append("TV connection not requested; delivery acknowledgments not measured")
        if not completed:
            warnings.append("Video replay was incomplete or stopped by deadline")
        status = ("neural_non_echo_output_observed"
                  if real_adapter and completed and shown > 0 and non_echo > 0
                  else "no_accepted_neural_captions" if real_adapter
                  else "test_adapter_only")
        return VideoNeuralEvidence(1, status, video.name, fps, backend,
                                   real_adapter, completed, stats.observed_frames,
                                   stats.accepted_lines, shown, non_echo,
                                   stats.skipped_stale_frames + e.expired,
                                   e.source_count, e.p95_latency_ms,
                                   delivery.acknowledged, counts, tuple(warnings))
    finally:
        monitor.stop()
        engine.close()
        if server is not None:
            server.stop()
