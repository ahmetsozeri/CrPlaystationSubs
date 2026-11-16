"""Bundle previously verified MarianMT weights into a Windows release onedir.

Must be executed after the one-time local model installer has passed its real
Turkish smoke test. This tool never downloads weights and cannot invent them.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from crps.model_bundle import (MODEL_SUBDIR, bundle_model, verify_model_manifest,
                               require_official_release_provenance)
from crps.settings import load_settings


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='Bundle the actual installed CT2 MarianMT model')
    p.add_argument('--app', required=True, type=Path, help='Release EXE folder')
    p.add_argument('--source', type=Path, help='Local converted model (default: user settings)')
    args = p.parse_args(argv)
    source = args.source or Path(load_settings().model_dir)
    try:
        if not source or str(source) in ('', '.'):
            raise RuntimeError('Install and verify a local MarianMT model before packaging')
        require_official_release_provenance(source)
        output = bundle_model(source, args.app / MODEL_SUBDIR)
        verify_model_manifest(args.app / MODEL_SUBDIR)
    except (OSError, ValueError, RuntimeError) as exc:
        print('PORTABLE MODEL BUNDLE BLOCKED: ' + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
