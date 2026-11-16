"""Run all original Python tests in small, independently reported batches.

Full-suite OCR/video tests can take longer than constrained agent runtimes
allow; this runner executes every test module exactly once and propagates a
nonzero exit code if any batch fails. No test is skipped deliberately.
"""
from __future__ import annotations
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TESTS = sorted((ROOT/'windows/tests').glob('test_*.py'))


def main() -> int:
    if not TESTS:
        print('No Python test modules found', file=sys.stderr)
        return 2
    cutoff = (len(TESTS) + 1) // 2
    groups = (TESTS[:cutoff], TESTS[cutoff:])
    env = dict(os.environ)
    env['PYTHONPATH'] = os.pathsep.join([str(ROOT/'windows'), str(ROOT/'windows/tests'),
                                         env.get('PYTHONPATH','')])
    print(f'CrPlaystationSubs: running all {len(TESTS)} test modules in 2 groups', flush=True)
    for number, group in enumerate(groups, 1):
        names = ['windows.tests.' + f.stem for f in group]
        print(f'--- Group {number}: {len(names)} modules ---', flush=True)
        completed = subprocess.run([sys.executable, '-m', 'unittest', *names, '-q'],
                                   cwd=ROOT, env=env, check=False)
        if completed.returncode:
            print(f'Group {number} failed with code {completed.returncode}',file=sys.stderr)
            return completed.returncode
    print('Both groups passed; real PS5, neural model and Android device are NOT tested here.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
