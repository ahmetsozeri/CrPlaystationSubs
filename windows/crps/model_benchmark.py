"""Evidence-based offline EN->TR latency probe for the user's own Windows PC.

This is an *actual inference* probe when the real backend is installed, unlike
host mocks. It never downloads weights, contacts a cloud API or invents output.
The embedded examples are original short phrases; no game scripts are copied.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math
import statistics
import time
from typing import Callable

from .contracts import normalized

ORIGINAL_GAME_LINES = (
    "Wait!", "Run!", "Get down!", "Follow me.",
    "Where is the key?", "I cannot open this door.",
    "We need to leave now!", "The enemy is coming!",
    "I have only three bullets.", "Don't leave anyone behind.",
    "The bridge is about to collapse.",
    "I don't know who I can trust anymore.",
    "This place looks familiar, but something is different.",
    "John: Wait for me! / Mary: We have to go!",
    "We will meet again at the old station tomorrow.",
)


@dataclass(frozen=True)
class InferenceSample:
    english: str
    turkish: str
    elapsed_ms: float
    status: str


@dataclass(frozen=True)
class ModelBenchmark:
    engine: str
    sample_count: int
    success_count: int
    failed_count: int
    p50_ms: float
    p95_ms: float
    total_ms: float
    samples: tuple[InferenceSample, ...]
    status: str  # confirmed | partial | blocked

    def as_dict(self):
        out = asdict(self)
        out["warning"] = ("Measures inference only, not the full OCR/PS5/TV delay; "
                          "nonempty output does not prove linguistic accuracy")
        return out


def benchmark_engine(engine, *, samples=ORIGINAL_GAME_LINES,
                     clock: Callable[[], float] = time.perf_counter) -> ModelBenchmark:
    """Measure every neural call independently; failures are reported honestly.

    A test-double may be provided by unit tests. Production callers instantiate
    the selected *real* adapter first. There is no implicit or fake fallback.
    """
    if not samples or len(samples) > 100:
        raise ValueError("Expected between 1 and 100 original evaluation sentences")
    readings = []
    measurements = []
    for english in samples:
        if not isinstance(english, str) or not normalized(english) or len(english) > 650:
            raise ValueError("Invalid evaluation sentence")
        started = clock()
        try:
            value = engine.translate(english)
            turkish = normalized(value) if isinstance(value, str) else ""
            status = ("ok" if turkish and turkish.casefold() != normalized(english).casefold()
                      else "empty_or_echo")
        except Exception as exc:
            # Reporting must not turn a failing model into a fabricated answer.
            turkish = ""
            status = "error:" + type(exc).__name__
        duration = max(0.0, (clock() - started) * 1000)
        readings.append(InferenceSample(english, turkish, round(duration, 2), status))
        if status == "ok":
            measurements.append(duration)
    times = sorted(measurements)
    p50 = times[(len(times)-1)//2] if times else 0.0
    p95 = times[max(0, math.ceil(len(times)*0.95)-1)] if times else 0.0
    completed = len(measurements)
    return ModelBenchmark(
        engine=str(getattr(engine, 'cache_id', type(engine).__name__))[:120],
        sample_count=len(readings), success_count=completed,
        failed_count=len(readings)-completed,
        p50_ms=round(p50,2), p95_ms=round(p95,2),
        total_ms=round(sum(record.elapsed_ms for record in readings),2),
        samples=tuple(readings),
        status=("confirmed" if completed == len(readings) else
                "partial" if completed else "blocked"))


def benchmark_selected(settings, *, samples=ORIGINAL_GAME_LINES) -> ModelBenchmark:
    """Production path only. Does not allow memory-only or uninstalled models."""
    from .translation import CTranslate2Translator, LocalOllamaTranslator
    if settings.backend in ("ctranslate2", "hybrid"):
        model = CTranslate2Translator(settings.model_dir, device=settings.translation_device)
    elif settings.backend == "ollama":
        model = LocalOllamaTranslator(settings.ollama_model)
    else:
        raise RuntimeError("Select a real local neural backend before benchmarking")
    return benchmark_engine(model, samples=samples)
