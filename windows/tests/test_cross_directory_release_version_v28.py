"""Release report version survives the Android builder changing working folder.

Actual Windows Powershell isn't available on this Linux host; this checks the
builder's argv/source contract and runs the equivalent real Python import.
"""
from pathlib import Path
import subprocess
import sys
import unittest
from crps import __version__

ROOT=Path(__file__).resolve().parents[2]

class CrossDirectoryReleaseVersionTests(unittest.TestCase):
    def test_source_version_import_works_from_android_project_cwd(self):
        probe='import sys; sys.path.insert(0, sys.argv[1]); from crps import __version__; print(__version__)'
        process=subprocess.run([sys.executable,'-c',probe,str(ROOT/'windows')],
                               cwd=ROOT/'android-tv',capture_output=True,text=True,timeout=5)
        self.assertEqual(process.returncode,0,process.stderr)
        self.assertEqual(process.stdout.strip(),__version__)

    def test_powershell_builder_passes_absolute_windows_source_to_version_probe(self):
        script=(ROOT/'scripts/prepare_and_build_windows.ps1').read_text()
        self.assertIn("sys.path.insert(0, sys.argv[1])",script)
        self.assertIn("(Join-Path $root 'windows')",script)
        self.assertIn("version = $actualVersion",script)
        self.assertLess(script.index('build_tv_windows.ps1'),script.index('$versionProbe'))

if __name__=='__main__':unittest.main()
