"""Repeatable 10 x 0.5-second original dialogue audit (FFmpeg + Tesseract).

This is a real OCR/video/SQLite/event-bus test over *synthetic* English
captions and pre-filled translation memory. It is NEVER evidence of Sony PS5
streaming, Android overlay, or actual MarianMT/Qwen model inference.

    cd windows
    python rapid_scene_benchmark.py --json

Returns nonzero when a test line is lost or delivered out of order. Stores no
captures permanently. The optional JSON makes regressions easy to compare.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
import subprocess
import tempfile
from PIL import Image, ImageFont, ImageDraw

from crps.capture import CaptureRegion
from crps.memory import TranslationMemory
from crps.translation import MemoryTranslator
from crps.engine import CaptionEngine
from crps.lan import EventBus
from crps.video_replay import VideoReplayMonitor

ORIGINAL_SHORT = (
    "Run!", "Stop!", "Go!", "Wait!", "Help!", "Duck!", "Jump!", "Hide!", "Move!", "No!",
)

ORIGINAL_ENGLISH = (
    "Keep moving now!", "Follow the signal!", "We have to leave!",
    "Watch your back!", "We need more time!", "Run to the shelter!",
    "Get the supplies!", "Where are they?", "They are behind us!",
    "Move out of the way!",
)


def _font():
    candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
    )
    for name in candidates:
        if Path(name).is_file():
            return ImageFont.truetype(name, 30)
    return ImageFont.load_default(size=30)


def is_ordered_subsequence(observed: list[str], expected: list[str]) -> bool:
    """True when observed captions kept their correct relative order.

    Missing a 250ms line is a **failure of recall**, not necessarily a
    stale/reordered subtitle. Report those two phenomena separately.
    """
    cursor = iter(expected)
    for caption in observed:
        if not any(known == caption for known in cursor):
            return False
    return True


def audit(*, ffmpeg: str = "ffmpeg", timeout_s: float = 18.0,
          frames_per_dialogue: int = 4, short_utterances: bool = False,
          cycles: int = 1) -> dict:
    """Run a controlled, actual OCR workload and return measured outcomes."""
    if not 2 <= frames_per_dialogue <= 8:
        raise ValueError("Dialogues need 2..8 frames at 8 FPS")
    if not 1 <= cycles <= 5:
        raise ValueError("Cycles must be between one and five")
    base_lines = ORIGINAL_SHORT if short_utterances else ORIGINAL_ENGLISH
    lines = base_lines * cycles
    with tempfile.TemporaryDirectory(prefix="crps-rapid-") as temporary:
        root = Path(temporary)
        frames = root / "frames"
        frames.mkdir()
        font = _font()
        for number, line in enumerate(lines):
            image = Image.new("RGB", (960, 540), (25, 30, 45))
            draw = ImageDraw.Draw(image)
            draw.text((100, 454), line, font=font, fill="white",
                      stroke_width=2, stroke_fill="black")
            for repeat in range(frames_per_dialogue):
                image.save(frames / f"{number * frames_per_dialogue + repeat:04d}.png")
        video = root / "test.mp4"
        subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                        "-framerate", "8", "-i", str(frames / "%04d.png"),
                        "-c:v", "mpeg4", "-q:v", "2", str(video)],
                       check=True, stdout=subprocess.DEVNULL, timeout=20)
        memory = TranslationMemory(root / "cache.sqlite")
        for number, en in enumerate(base_lines):
            memory.add(en, f"Türkçe cümle {number}")
        bus = EventBus()
        events = []
        bus.subscribe(events.append)
        engine = CaptionEngine(MemoryTranslator(memory), memory, bus.send,
                               max_age_ms=1600)
        bus.reset_session(engine.session)
        monitor = VideoReplayMonitor(video, CaptureRegion(40, 426, 880, 110),
                                     engine.on_text, engine.on_blank, fps=8)
        try:
            monitor.start()
            monitor._thread.join(timeout_s)
            if monitor._thread.is_alive():
                raise RuntimeError("OCR video replay exceeded its time budget")
            shown = [event.text for event in events if event.kind == "show"]
            expected = [f"Türkçe cümle {i % len(base_lines)}" for i in range(len(lines))]
            result = {
                "scenario": "synthetic_mp4_real_ffmpeg_tesseract_cached_turkish",
                "expected": len(expected),
                "dialogue_duration_ms": frames_per_dialogue * 125,
                "short_utterances": short_utterances,
                "cycles": cycles,
                "shown": len(shown),
                "in_order": shown == expected,
                "relative_order_correct": is_ordered_subsequence(shown, expected),
                "missed_lines": max(0, len(expected) - len(shown)),
                "completion_rate": round(len(shown)/len(expected), 4),
                "observed_frames": monitor.stats.observed_frames,
                "accepted_lines": monitor.stats.accepted_lines,
                "skipped_stale_frames": monitor.stats.skipped_stale_frames,
                "reused_frames": monitor.stats.reused_frames,
                "p95_ms": engine.stats().p95_latency_ms,
                "avg_ms": engine.stats().average_latency_ms,
            }
            return result
        finally:
            monitor.stop()
            engine.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit a machine-readable report")
    parser.add_argument("--frames-per-dialogue", type=int, default=4,
                        help="Number of 8fps frames per utterance: 2 is 250ms, 4 is 500ms")
    parser.add_argument("--short-utterances", action="store_true",
                        help="Test short, highly confident one-word utterances like Run!")
    parser.add_argument("--cycles", type=int, default=1,
                        help="Repeat the original ten-line scene up to five times")
    args = parser.parse_args()
    try:
        report = audit(frames_per_dialogue=args.frames_per_dialogue,
                       short_utterances=args.short_utterances, cycles=args.cycles)
    except Exception as exc:
        print("Synthetic OCR benchmark could not run: " + str(exc), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("Scenario:", report["scenario"])
        print(f"shown {report['shown']} expected {report['expected']} ",
              "in-order=" + str(report["in_order"]))
        print(f"p95_ms= {report['p95_ms']} avg_ms= {report['avg_ms']}")
        print(f"frames: {report['observed_frames']} reused: {report['reused_frames']}")
    return 0 if report["shown"] == report["expected"] and report["in_order"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
