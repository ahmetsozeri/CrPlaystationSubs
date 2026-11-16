"""Isolated production source regression runner, no test result fabrication.

Each test module gets its own process to avoid leaked listeners, FFmpeg child
processes and Tk event loops contaminating subsequent test modules. Any timeout,
nonzero exit or skipped test is visible and makes the suite unsuccessful.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
MODULES=tuple(sorted((ROOT/'windows/tests').glob('test_*.py')))


def run(*, directory=None, module_timeout=55, modules=None) -> dict:
    if not 3 <= module_timeout <= 180:
        raise ValueError('Module timeout must be 3..180 seconds')
    cases=tuple(MODULES if modules is None else modules)
    if not cases:
        raise ValueError('No regression tests found')
    root=ROOT
    output=Path(directory) if directory is not None else root/'docs/test-output-v21'
    output.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ)
    env['PYTHONPATH']=os.pathsep.join((str(root/'windows'),str(root/'windows/tests'),env.get('PYTHONPATH','')))
    summary={'schema':1,'app':'CrPlaystationSubs','module_count':len(cases),
             'tests_passed':0,'skipped':0,'timed_out':0,'failed':0,
             'complete':False,'individual_modules':[],
             'real_ps5_tested':False,'real_neural_inference_tested':False,
             'physical_android_tested':False}
    for index,path in enumerate(cases,1):
        name=Path(path).stem
        if not re.fullmatch(r'test_[A-Za-z0-9_]+',name):
            raise ValueError('Unsafe unit test module name: '+name)
        started=time.monotonic()
        try:
            process=subprocess.run([sys.executable,'-m','unittest','-q',f'windows.tests.{name}'],
                cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                text=True,timeout=module_timeout)
            result, code=process.stdout,process.returncode
        except subprocess.TimeoutExpired as exc:
            output_data=exc.stdout or b''
            result=(output_data.decode(errors='replace') if isinstance(output_data,bytes) else output_data)
            result+='\nTIMEOUT: module did NOT pass\n'
            code=124
        match=re.search(r'Ran (\d+) tests?',result)
        skipped=re.search(r'skipped=(\d+)',result)
        count=int(match.group(1)) if match else 0
        skips=int(skipped.group(1)) if skipped else 0
        passed=(code==0 and count>0 and skips==0 and bool(re.search(r'\bOK\b',result)))
        (output/f'{name}.log').write_text(result,encoding='utf-8')
        record={'module':name,'tests':count,'skips':skips,'exit_code':code,
                'duration_s':round(time.monotonic()-started,2),
                'passed':passed}
        summary['individual_modules'].append(record)
        summary['tests_passed']+=count if passed else 0
        summary['skipped']+=skips
        if code==124:summary['timed_out']+=1
        if not passed:summary['failed']+=1
        print(f'[{index}/{len(cases)}] {name}: {count} tests, '
              f'{record["duration_s"]:.1f}s, {"PASS" if passed else "FAIL"}',flush=True)
        # Stop on the first failed module. Its exact log remains available.
        if not passed: break
    summary['complete']=(len(summary['individual_modules'])==len(cases) and not summary['failed']
                         and not summary['skipped'])
    (output/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeout',type=int,default=55)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    result=run(directory=args.output,module_timeout=args.timeout)
    print(f'SOURCE TESTS VERIFIED: {result["tests_passed"]}, '
          f'modules={len(result["individual_modules"])}; complete={result["complete"]}')
    raise SystemExit(0 if result['complete'] else 2)
