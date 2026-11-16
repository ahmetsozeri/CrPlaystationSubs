"""Run actual offline model throughput on the local PC, never mock responses."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

from crps.model_benchmark import benchmark_selected
from crps.settings import load_settings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Local EN->TR neural model benchmark')
    parser.add_argument('--json-out', type=Path, help='Optional report file; no automatic upload')
    args = parser.parse_args(argv)
    try:
        results = benchmark_selected(load_settings())
    except Exception as exc:
        print('REAL LOCAL MODEL BENCHMARK BLOCKED: ' + str(exc), file=sys.stderr)
        return 2
    doc = results.as_dict()
    print(json.dumps(doc, indent=2, ensure_ascii=False))
    if args.json_out:
        args.json_out.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding='utf-8')
    return 0 if results.status == 'confirmed' else 2


if __name__ == '__main__':
    raise SystemExit(main())
