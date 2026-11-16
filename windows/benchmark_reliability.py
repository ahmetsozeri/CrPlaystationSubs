"""Repeat the *actual* synthetic FFmpeg/Tesseract 250ms dialogue benchmark.

This is not a PS5/ONVO or neural translation acceptance test. It surfaces
intermittent OCR misses instead of reporting a single lucky 10/10 run as a
universal guarantee. Each repetition generates original English frames and
uses intentionally pre-filled Turkish test translations.
"""
from __future__ import annotations
import argparse
import json
from statistics import median
from rapid_scene_benchmark import audit


def summarize_audits(results: list[dict]) -> dict:
    if not results:
        raise ValueError('At least one measured run required')
    expected = sum(int(record['expected']) for record in results)
    shown = sum(int(record['shown']) for record in results)
    completed = sum(1 for item in results if item['shown']==item['expected'] and item['in_order'])
    return {
        'scenario': 'synthetic_250ms_ffmpeg_tesseract_cached_turkish',
        'runs': len(results), 'complete_runs': completed,
        'total_expected': expected, 'total_shown': shown,
        'captured_fraction': round(shown/expected,4) if expected else 0,
        'p95_host_ms_median': round(median(item['p95_ms'] for item in results),1),
        'p95_host_ms_max': max(item['p95_ms'] for item in results),
        'status': 'all_runs_complete' if completed==len(results) else 'intermittent_missed_captions',
        'real_neural_inference': False,
        'real_ps5_stream': False,
        'physical_android_hdmi': False,
        'samples': results,
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',type=int,default=3)
    parser.add_argument('--short',action='store_true',help='Use single-word exclamations')
    parser.add_argument('--strict',action='store_true',help='Exit nonzero if any run misses a caption')
    args=parser.parse_args(argv)
    if not 1<=args.runs<=10:
        parser.error('runs must be between 1 and 10')
    try:
        results=[audit(frames_per_dialogue=2,short_utterances=args.short) for _ in range(args.runs)]
    except Exception as exc:
        print(json.dumps({'status':'benchmark_unavailable','detail':str(exc)[:180]},ensure_ascii=False))
        return 2
    report=summarize_audits(results)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 1 if args.strict and report['status']!='all_runs_complete' else 0


if __name__=='__main__':
    raise SystemExit(main())
