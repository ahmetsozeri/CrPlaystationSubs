"""Run regression batches with bounded child processes and auditable failures.

Never use subprocess.run(..., PIPE) on a group that spawns descendants: an
orphan keeping the pipe open can stall timeout handling indefinitely. Redirect
output to a file and kill the process tree on a timeout instead.
"""
from pathlib import Path
import json
import os
import re
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
MODULES = sorted((ROOT / 'windows/tests').glob('test_*.py'))
OUT = ROOT / 'docs/test-output'


def _timeout_seconds() -> int:
    raw = os.environ.get('CRPS_TEST_BATCH_TIMEOUT', '140')
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError('CRPS_TEST_BATCH_TIMEOUT must be an integer') from exc
    if not 10 <= value <= 300:
        raise ValueError('CRPS_TEST_BATCH_TIMEOUT must be between 10 and 300 seconds')
    return value


def run_batch(modules, target: Path, environment, *, timeout_s: int):
    """Return actual exit status; a hung regression cannot be counted passed."""
    args = [sys.executable, '-m', 'unittest', '-q', *modules]
    options = {'cwd': ROOT, 'env': environment}
    if os.name == 'nt':
        options['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        options['start_new_session'] = True
    with target.open('w', encoding='utf-8') as out:
        proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT,
                                **options)
        try:
            code = proc.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            # Unittest may spawn grandchildren that inherit stdout. Killing
            # only the parent and calling communicate() is not sufficient.
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=10, check=False)
            else:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
            out.write('\nTIMEOUT - Not Passed (process tree terminated)\n')
            code = 124
        out.flush()
    result = target.read_text(encoding='utf-8', errors='replace')
    return code, result


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ)
    environment['PYTHONPATH'] = os.pathsep.join([
        str(ROOT / 'windows'), str(ROOT / 'windows/tests'),
        environment.get('PYTHONPATH', '')])
    timeout = _timeout_seconds()
    batches = [MODULES[i:i+3] for i in range(0, len(MODULES), 3)]
    report = {'total_modules': len(MODULES), 'batches': [], 'total_tests': 0,
              'suite_complete': False, 'real_ps5_tested': False,
              'real_neural_inference_tested': False,
              'physical_android_tested': False}
    for index, files in enumerate(batches, 1):
        modules = ['windows.tests.' + path.stem for path in files]
        print(f'Batch {index}/{len(batches)}: {len(files)} modules', flush=True)
        started = time.monotonic()
        code, result = run_batch(modules, OUT / f'batch-{index:02}.log',
                                 environment, timeout_s=timeout)
        match = re.search(r'Ran (\d+) tests?', result)
        count = int(match.group(1)) if match else 0
        skipped = re.search(r'skipped=(\d+)', result)
        row = {'batch': index, 'modules': modules, 'tests': count,
               'skips': int(skipped.group(1)) if skipped else 0,
               'exit_code': code, 'seconds': round(time.monotonic()-started, 2)}
        report['batches'].append(row)
        report['total_tests'] += count
        print(f'Completed batch {index}: {count} tests, code={code}, {row["seconds"]}s',
              flush=True)
        if code:
            print(result[-1200:], file=sys.stderr)
            break
    report['suite_complete'] = (len(report['batches']) == len(batches) and
                                all(row['exit_code'] == 0 for row in report['batches']))
    (OUT / 'summary.json').write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                      encoding='utf-8')
    print(f'TOTAL {report["total_tests"]}, completed={report["suite_complete"]}', flush=True)
    return 0 if report['suite_complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
