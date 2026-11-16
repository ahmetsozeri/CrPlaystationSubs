"""User-run Windows acceptance: actual local OCR, visible window, neural model.

Never sends screenshots, account credentials or translated game text off-device.
--json-out saves only status/metrics, never screen pixels.
"""
import argparse
import json
from pathlib import Path
from crps.acceptance import run_acceptance
from crps.settings import load_settings


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skip-model', action='store_true', help='Do not attempt neural inference')
    parser.add_argument('--skip-window', action='store_true', help='Do not capture game window')
    parser.add_argument('--json-out',type=Path,help='Optional local evidence report path')
    args=parser.parse_args(argv)
    report=run_acceptance(load_settings(), include_model=not args.skip_model,
                          include_window=not args.skip_window)
    data=report.as_dict()
    print(json.dumps(data,indent=2,ensure_ascii=False))
    if args.json_out:
        args.json_out.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
    # Exit code 2 means required, selected tests were not accepted; never
    # present a partial prototype as a fully proven product.
    selected = [gate for gate in report.gates if gate.name in ('real_ocr','visible_window','real_neural_en_tr')]
    return 0 if all(gate.status in ('confirmed','not_checked') for gate in selected) else 2


if __name__ == '__main__':
    raise SystemExit(main())
