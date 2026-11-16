"""Build the original Python-source Windows launcher without network or packaging SDKs.

A .pyz is *not* a Windows EXE and does not include Python, Tesseract, Pillow,
Qwen, MarianMT or model weights. It is a convenient single-file launcher for
users who already have a suitable Python installation. See README_TR.md.
"""
from __future__ import annotations
import argparse
import shutil
import tempfile
import zipapp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MAIN = '''"""CrPlaystationSubs Python launcher (NOT a native EXE)."""
from __future__ import annotations
import importlib.util
import json
import shutil
import sys

if len(sys.argv) == 2 and sys.argv[1] == "--selfcheck":
    from crps import __version__
    print(json.dumps({
        "app": "CrPlaystationSubs",
        "version": __version__,
        "windows_host": sys.platform.startswith("win"),
        "python_version": list(sys.version_info[:3]),
        "pillow_installed": importlib.util.find_spec("PIL") is not None,
        "pytesseract_installed": importlib.util.find_spec("pytesseract") is not None,
        "tesseract_on_path": shutil.which("tesseract.exe") is not None or shutil.which("tesseract") is not None,
        "real_ps5_receiver_bundled": False,
        "neural_model_bundled": False,
        "native_exe": False,
    }, ensure_ascii=False, indent=2))
elif len(sys.argv) == 1:
    from crps.gui import Application
    Application().run()
elif len(sys.argv) == 2 and sys.argv[1] == "--model-benchmark":
    from crps.model_benchmark import benchmark_selected
    from crps.settings import load_settings
    try:
        result = benchmark_selected(load_settings())
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        raise SystemExit(0 if result.status == "confirmed" else 2)
    except Exception as exc:
        print("REAL MODEL BENCHMARK BLOCKED: " + str(exc), file=sys.stderr)
        raise SystemExit(2)
elif len(sys.argv) == 2 and sys.argv[1] == "--acceptance":
    from crps.acceptance import run_acceptance
    from crps.settings import load_settings
    report = run_acceptance(load_settings())
    print(json.dumps(report.as_dict(), ensure_ascii=False, indent=2))
    # This is informational; native PS5 & HDMI acceptance remain unverified.
    raise SystemExit(0 if all(g.status in ("confirmed", "not_checked")
                              for g in report.gates[:3]) else 2)
elif len(sys.argv) == 2 and sys.argv[1] == "--gui-smoke":
    # Developer-only host check. A graphical desktop/X server is required.
    from crps.gui import Application
    app = Application()
    app.root.after(500, app.close)
    app.run()
    print("CrPlaystationSubs source archive GUI opened and closed")
else:
    raise SystemExit("Usage: py -3 CrPlaystationSubs.pyz [--selfcheck|--model-benchmark|--acceptance|--gui-smoke]")
'''


def build(output: Path) -> Path:
    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="crps-pyz-build-") as directory:
        stage = Path(directory)
        shutil.copytree(ROOT / 'windows' / 'crps', stage / 'crps',
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '*.sqlite3'))
        (stage / '__main__.py').write_text(MAIN, encoding='utf-8')
        zipapp.create_archive(stage, output, compressed=True)
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'windows' / 'portable' / 'CrPlaystationSubs.pyz')
    args = parser.parse_args()
    print(build(args.output))
