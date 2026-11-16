"""Static source contracts; do not claim Windows native compilation."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[2]
class WindowsPythonBootstrapTests(unittest.TestCase):
    def test_windows_python_install_is_interactive_and_exact(self):
        text=(ROOT/'scripts/ensure_python_windows.ps1').read_text('utf8')
        for token in ('function Find-CrpsPython', 'function Test-CrpsPython',
                      "Python.Python.3.12", 'Get-Command py.exe',
                      'CRPS_PYTHON_READY','sys.maxsize > 2**32',
                      'Read-Host', "'--exact'",'^(?i:e|evet|y|yes)$'):
            self.assertIn(token,text)
        self.assertNotIn('--accept-package-agreements',text)
        self.assertNotIn('--silent',text)
    def test_real_build_entries_share_python_preparation(self):
        for rel in ('scripts/prepare_and_build_windows.ps1',
                    'scripts/build_release_windows.ps1',
                    'windows/setup_model_windows.ps1',
                    'windows/build_windows.ps1'):
            text=(ROOT/rel).read_text('utf8')
            with self.subTest(script=rel): self.assertIn("ensure_python_windows.ps1'",text)

if __name__=='__main__': unittest.main()
