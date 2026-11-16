"""Generate entirely original test captions for a *real native EXE* video/OCR/CT2 smoke.

The test video is built from programmatically drawn text only. Do not
include copyrighted PlayStation frames, account credentials, or gameplay
recordings in CI artifacts. FFmpeg encodes the locally drawn frames; no
network or external subtitles are read by this generator.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import tempfile

LINES = ("Where are you going?", "Thank you.", "We must leave now!")
WIDTH, HEIGHT = 850, 125
FPS = 8
FRAMES_PER_LINE = 24


def _font_path():
    candidates = (
        Path('C:/Windows/Fonts/arial.ttf'),
        Path('C:/Windows/Fonts/Arial.ttf'),
        Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
        Path('/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf'),
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError('No suitable locally installed font')


def generate(output: Path, *, ffmpeg: str = 'ffmpeg') -> dict:
    from PIL import Image, ImageDraw, ImageFont
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(str(_font_path()), 40)
    with tempfile.TemporaryDirectory(prefix='crps-original-frames-') as folder:
        frames = Path(folder)
        for index, line in enumerate(LINES):
            image = Image.new('RGB', (WIDTH, HEIGHT), 'white')
            drawer = ImageDraw.Draw(image)
            drawer.text((25, 35), line, fill='black', font=font)
            # The exact same pixel grid is intentional: the production OCR
            # cache must not waste the CPU on repeated captions.
            for duplicate in range(FRAMES_PER_LINE):
                image.save(frames / f'{index*FRAMES_PER_LINE+duplicate:04d}.png')
        command = [ffmpeg, '-nostdin', '-hide_banner', '-loglevel', 'error', '-y',
                   '-framerate', str(FPS), '-i', str(frames/'%04d.png'),
                   '-c:v', 'mpeg4', '-pix_fmt', 'yuv420p', str(output)]
        subprocess.run(command, timeout=90, check=True)
    if not output.is_file() or output.stat().st_size < 1000:
        raise RuntimeError('Original test video was not generated')
    return {
        'kind': 'original_synthetic_subtitle_video',
        'video_duration_seconds': len(LINES)*FRAMES_PER_LINE/FPS,
        'frames': len(LINES)*FRAMES_PER_LINE,
        'fps': FPS,
        'width': WIDTH,
        'height': HEIGHT,
        'real_ps5_source': False,
        'copyrighted_gameplay': False,
        'physical_onvo_hdmi_tested': False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description='Make original, non-copyrighted OCR/translation test video')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--ffmpeg', default='ffmpeg')
    args = parser.parse_args(argv)
    print(json.dumps(generate(args.output, ffmpeg=args.ffmpeg), indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
