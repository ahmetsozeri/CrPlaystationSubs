"""Reproducible offline OCR benchmark from a local video file.

Usage: python -m crps.video_benchmark clip.mp4 --left 0 --top 0 --width 960 --height 150

This replays existing local video frames through the *real* Tesseract OCR and
SubtitleDebouncer. It does NOT access the PS5 or translate with neural weights.
Only local ffmpeg, Pillow and pytesseract are used; no cloud API is contacted.
"""
from __future__ import annotations
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import time
from typing import Iterator

from .capture import CaptureRegion, RegionOcr, SubtitleDebouncer


@dataclass(frozen=True)
class VideoResult:
    frame_count: int
    frame_rate: float
    elapsed_ms: int
    average_ocr_ms: float
    accepted_count: int
    observations: tuple[dict, ...]

    def as_dict(self) -> dict:
        return dict(frame_count=self.frame_count, frame_rate=self.frame_rate,
                    elapsed_ms=self.elapsed_ms, average_ocr_ms=self.average_ocr_ms,
                    accepted_count=self.accepted_count, observations=list(self.observations))


def decode_frames(file: str | Path, region: CaptureRegion, fps: float = 8.0,
                  executable: str = "ffmpeg") -> Iterator:
    """Stream cropped RGB frames with bounded memory; no video fully buffered."""
    if not (1 <= fps <= 30):
        raise ValueError("Benchmark fps out of range")
    file = Path(file)
    if not file.is_file():
        raise FileNotFoundError(file)
    if region.left < 0 or region.top < 0:
        raise ValueError("Video crop coordinates must be nonnegative")
    # Formatting validated positive integers from CaptureRegion; never shell.
    # FFmpeg defaults to rounding odd crop coordinates/sizes down to its
    # subsampled chroma grid (e.g. YUV420p). Our raw RGB frame reader requires
    # *exactly* width*height*3 bytes per frame. exact=1 prevents mismatched
    # 1-pixel truncation on subtitle regions with odd sizes or origins.
    filter_chain = (f"crop={region.width}:{region.height}:{region.left}:{region.top}:exact=1,"
                    f"fps={fps:g}")
    if executable == 'ffmpeg':
        from .runtime import bundled_executable
        executable = bundled_executable('ffmpeg') or executable
    cmd = [executable, "-hide_banner", "-loglevel", "error", "-nostdin", "-i", str(file),
           "-vf", filter_chain, "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    frame_size = region.width * region.height * 3
    try:
        from PIL import Image
        while True:
            parts = bytearray()
            while len(parts) < frame_size:
                next_chunk = proc.stdout.read(frame_size - len(parts))
                if not next_chunk:
                    break
                parts.extend(next_chunk)
            if not parts:
                break
            if len(parts) != frame_size:
                raise RuntimeError("FFmpeg produced a truncated frame")
            yield Image.frombytes("RGB", (region.width, region.height), bytes(parts))
        err = proc.stderr.read().decode("utf-8", errors="replace")[-2048:]
        if proc.wait(timeout=5) != 0:
            raise RuntimeError("FFmpeg decoding failed: " + err)
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=5)
        proc.stdout.close()
        proc.stderr.close()


def benchmark(file: str | Path, region: CaptureRegion, fps: float = 8.0,
              ocr=None) -> VideoResult:
    """Return recognized transitions and timestamps using actual OCR on frames."""
    engine = ocr if ocr is not None else RegionOcr()
    debounce = SubtitleDebouncer()
    events: list[dict] = []
    total_ocr = 0.0
    frames = 0
    start = time.monotonic()
    for image in decode_frames(file, region, fps):
        before = time.monotonic()
        english, confidence = engine.read(image)
        total_ocr += (time.monotonic() - before) * 1000
        result = debounce.observe(english, confidence, frames / fps)
        if result:
            events.append({"kind": result[0], "text": result[1],
                           "first_seen_ms": round(result[2] * 1000),
                           "ocr_confidence": round(confidence, 3)})
        frames += 1
    return VideoResult(frames, fps, round((time.monotonic()-start)*1000),
                       round(total_ocr / frames, 2) if frames else 0.0,
                       sum(x["kind"] == "text" for x in events), tuple(events))


def main() -> None:
    parser = argparse.ArgumentParser(description="CrPlaystationSubs local video OCR benchmark")
    parser.add_argument("video", help="Local MP4/MKV file")
    parser.add_argument("--left", type=int, default=0)
    parser.add_argument("--top", type=int, default=0)
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--fps", type=float, default=8.0)
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()
    result = benchmark(args.video, CaptureRegion(args.left, args.top,
                       args.width, args.height), args.fps)
    output = json.dumps(result.as_dict(), ensure_ascii=False, indent=2)
    if args.json_out is not None:
        args.json_out.write_text(output, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
