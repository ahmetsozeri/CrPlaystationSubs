"""Static Windows PowerShell install contracts (PowerShell not on Linux host)."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]

class PowerShellPythonVersionTests(unittest.TestCase):
    def test_model_setup_only_uses_supported_64bit_versions(self):
        script=(ROOT/'windows/setup_model_windows.ps1').read_text(encoding='utf-8')
        self.assertIn("@('-3.12', '-3.11')",script)
        self.assertIn('sys.maxsize > 2**32',script)
        self.assertIn('$pyCommand.Source $pythonLauncher -m venv .venv',script)
        self.assertIn('$pythonDirect -m venv .venv', script)
        self.assertIn('Get-Command py.exe -ErrorAction SilentlyContinue', script)
        self.assertNotIn('py -3 -m venv .venv',script)

    def test_windows_native_exe_build_uses_supported_runtime(self):
        script=(ROOT/'scripts/build_release_windows.ps1').read_text(encoding='utf-8')
        self.assertIn('$pyCommand.Source $pythonLauncher -m venv .build-venv',script)
        self.assertIn('$pythonDirect -m venv .build-venv', script)
        self.assertIn('Get-Command py.exe -ErrorAction SilentlyContinue', script)
        self.assertIn('Reusing the smoke-tested MarianMT .venv',script)
        self.assertIn('$useModelVenv',script)
        self.assertIn('sys.version_info[:2] in [(3,11),(3,12)]',script)

    def test_standalone_build_script_cannot_accidentally_choose_python_3_13(self):
        script=(ROOT/'windows/build_windows.ps1').read_text(encoding='utf-8')
        self.assertIn('$pyCommand.Source $pythonLauncher -m venv .venv',script)
        self.assertIn('$pythonDirect -m venv .venv', script)
        self.assertIn('Get-Command py.exe -ErrorAction SilentlyContinue', script)

if __name__=='__main__':unittest.main()
