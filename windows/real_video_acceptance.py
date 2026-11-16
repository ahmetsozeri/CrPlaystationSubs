"""Proof-oriented local clip rehearsal with the actual installed neural backend.

Example (Windows):
  py -3 real_video_acceptance.py gameclip.mp4 --left 200 --top 850 \
      --width 1400 --height 160 --fps 10 --report result.json

No substitute translation dictionary is allowed. The input clip remains on
this computer, and text is excluded from the default report. --serve-tv can
stream only to a deliberately PIN-paired Android TV on the trusted LAN.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

from crps.capture import CaptureRegion
from crps.real_video_acceptance import rehearse
from crps.settings import load_settings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path)
    parser.add_argument('--left', type=int, required=True)
    parser.add_argument('--top', type=int, required=True)
    parser.add_argument('--width', type=int, required=True)
    parser.add_argument('--height', type=int, required=True)
    parser.add_argument('--fps', type=float, default=8.0)
    parser.add_argument('--seconds', type=float, default=90.0)
    parser.add_argument('--serve-tv', action='store_true',
                        help='Enable local PIN pairing for live TV while replaying')
    parser.add_argument('--report', type=Path,
                        help='Write aggregate JSON evidence without dialogue text')
    args = parser.parse_args(argv)
    try:
        region = CaptureRegion(args.left,args.top,args.width,args.height)
        evidence = rehearse(args.video, region, load_settings(),
                            fps=args.fps, max_seconds=args.seconds,
                            serve_tv=args.serve_tv,
                            progress=lambda line: print(line,flush=True))
    except Exception as exc:
        print('REAL VIDEO + NEURAL ACCEPTANCE BLOCKED: '
              + type(exc).__name__ + ': ' + str(exc),file=sys.stderr)
        return 2
    data = evidence.as_dict()
    print(json.dumps(data,indent=2,ensure_ascii=False))
    if args.report is not None:
        out=args.report.expanduser().resolve()
        out.parent.mkdir(parents=True,exist_ok=True)
        part=out.with_suffix(out.suffix+'.tmp')
        part.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
        part.replace(out)
    return 0 if evidence.status=='neural_non_echo_output_observed' else 2

if __name__=='__main__':
    raise SystemExit(main())
