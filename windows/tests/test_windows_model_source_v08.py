"""Checks source hand-off to Windows install script; not a PowerShell runtime test."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]

class InstallerSourceTests(unittest.TestCase):
    def test_licensed_local_model_snapshot_handoff(self):
        installer=(ROOT/'windows/setup_model_windows.ps1').read_text(encoding='utf-8')
        prepare=(ROOT/'windows/prepare_offline_model.py').read_text(encoding='utf-8')
        self.assertIn('param([string]$LocalSource',installer)
        self.assertIn("$installArgs += @('--source', $resolvedSource)",installer)
        self.assertIn("Resolve-Path -LiteralPath $LocalSource",installer)
        self.assertIn('source_override: Path | None = None',prepare)
        self.assertIn('check_source(source_override)',prepare)
        self.assertIn('runs a *real* local inference smoke test',prepare)

if __name__=='__main__':unittest.main()
