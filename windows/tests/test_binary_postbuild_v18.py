"""Smoke-test a real PyInstaller EXE by running its OCR path after build.

Host unit tests cover report logic. They are NOT proof a Windows EXE exists;
that requires running scripts/build_release_windows.ps1 on Windows 11.
"""
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from crps.binary_selftest import MANDATORY_MODULES, run_selftest, write_selftest_report
import start

GOOD={name: True for name in MANDATORY_MODULES}
OK=SimpleNamespace(status='confirmed',detail='Actual synthetic OCR accepted')


class BinaryProofTests(unittest.TestCase):
    def test_all_dependencies_and_real_ocr_required(self):
        report=run_selftest(dependencies=GOOD,ocr_gate=lambda:OK,
               executable_lookup=lambda name:'/fake/tesseract.exe',
               tessdata_lookup=lambda: Path('/fake/tessdata'),frozen=True,
               probe=lambda cmd:'tesseract 5.5.0')
        self.assertEqual(report['status'],'passed')
        self.assertTrue(report['runtime_modules_present'])
        self.assertFalse(report['product_ready'])
        self.assertFalse(report['frozen_windows_binary']) # Linux host fixture

    def test_missing_tesseract_cannot_fake_positive(self):
        report=run_selftest(dependencies=GOOD,ocr_gate=lambda:OK,
                            executable_lookup=lambda name:None,
                            tessdata_lookup=lambda:None,frozen=True)
        self.assertEqual(report['status'],'blocked')
        self.assertIn('tesseract_binary_unavailable',report['errors'])
        self.assertIn('portable_english_tessdata_missing',report['errors'])

    def test_missing_runtime_module_rejected(self):
        deps=dict(GOOD);deps['ctranslate2']=False
        report=run_selftest(dependencies=deps,ocr_gate=lambda:OK,
                         executable_lookup=lambda name:'tesseract',
                         tessdata_lookup=lambda:Path('tessdata'),frozen=True,
                         probe=lambda cmd:'tesseract')
        self.assertEqual(report['status'],'blocked')
        self.assertIn('ctranslate2',' '.join(report['errors']))

    def test_synthetic_ocr_failure_rejected(self):
        failed=SimpleNamespace(status='blocked',detail='OCR returned only noise')
        report=run_selftest(dependencies=GOOD,ocr_gate=lambda:failed,
                     executable_lookup=lambda name:'tesseract',
                     tessdata_lookup=lambda:Path('tessdata'),frozen=False,
                     probe=lambda cmd:'tesseract')
        self.assertEqual(report['status'],'blocked')
        self.assertIn('ocr_smoke_failed',' '.join(report['errors']))

    def test_selftest_always_writes_file_even_when_probe_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'report.json'
            result=write_selftest_report(file,test_runner=lambda:1/0)
            self.assertEqual(result,2)
            doc=json.loads(file.read_text(encoding='utf-8'))
            self.assertEqual(doc['status'],'blocked')
            self.assertIn('ZeroDivisionError',' '.join(doc['errors']))

    def test_successful_report_is_machine_readable(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'BINARY_SELFTEST.json'
            runner=lambda:{'status':'passed','product_ready':False}
            self.assertEqual(write_selftest_report(file,test_runner=runner),0)
            self.assertTrue(file.is_file())
            self.assertFalse(json.loads(file.read_text())['product_ready'])

    def test_launcher_imports_no_tk_when_selfchecking(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'report.json'
            with patch('crps.binary_selftest.write_selftest_report',return_value=2) as writer:
                result=start.main(['--selfcheck-out',str(file)])
            self.assertEqual(result,2)
            writer.assert_called_once_with(str(file))

    def test_windows_builder_checks_binary_not_only_file_presence(self):
        script=(Path(__file__).resolve().parents[2]/'scripts/build_release_windows.ps1').read_text()
        self.assertIn('Start-Process -FilePath $BinaryPath',script)
        self.assertIn('WaitForExit($MaxSeconds * 1000)',script)
        self.assertIn('Start-Process -FilePath $BinaryPath -ArgumentList $Arguments -PassThru',script)
        self.assertIn('$process.ExitCode',script)
        self.assertIn('ocr_synthetic_sample_confirmed',script)
        self.assertIn('BINARY_SELFTEST.json',script)
        self.assertIn('throw',script)

if __name__=='__main__':unittest.main()
