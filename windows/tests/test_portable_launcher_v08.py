"""Portable Python archive is a convenience only, not a compiled Windows EXE."""
from __future__ import annotations
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

class PortableLaunchTests(unittest.TestCase):
    def test_build_and_selfcheck_are_honest(self):
        root=Path(__file__).resolve().parents[2]
        build=root/'scripts/build_portable_pyz.py'
        with tempfile.TemporaryDirectory() as directory:
            archive=Path(directory)/'CrPlaystationSubs.pyz'
            result=subprocess.run([sys.executable,str(build),'--output',str(archive)],
                                  text=True,capture_output=True,timeout=20)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertTrue(archive.is_file())
            result=subprocess.run([sys.executable,str(archive),'--selfcheck'],
                                  capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads(result.stdout)
            self.assertEqual(report['app'],'CrPlaystationSubs')
            self.assertFalse(report['native_exe'])
            self.assertFalse(report['real_ps5_receiver_bundled'])
            self.assertFalse(report['neural_model_bundled'])

if __name__=='__main__':unittest.main()
