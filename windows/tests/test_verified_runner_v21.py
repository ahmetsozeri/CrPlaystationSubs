"""A timed-out/failing unit test cannot masquerade as a successful suite."""
from pathlib import Path
import tempfile
import unittest

from scripts.run_python_verified import run, ROOT

class RunnerEvidenceTests(unittest.TestCase):
    def test_one_real_source_module_can_finish_as_verified(self):
        with tempfile.TemporaryDirectory() as td:
            summary=run(directory=Path(td),module_timeout=12,
                        modules=[ROOT/'windows/tests/test_ct2_thread_budget_v21.py'])
            self.assertTrue(summary['complete'])
            self.assertEqual(summary['tests_passed'],7)
            self.assertEqual(summary['skipped'],0)
            self.assertEqual(summary['failed'],0)
            self.assertTrue((Path(td)/'test_ct2_thread_budget_v21.log').exists())

    def test_invalid_nonexistent_unit_test_fails_not_passes(self):
        with tempfile.TemporaryDirectory() as td:
            summary=run(directory=Path(td),module_timeout=12,
                        modules=[ROOT/'windows/tests/test_this_module_does_not_exist.py'])
            self.assertFalse(summary['complete'])
            self.assertEqual(summary['tests_passed'],0)
            self.assertEqual(summary['failed'],1)

    def test_bad_name_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                run(directory=Path(td),module_timeout=12,modules=[Path('unexpected.py')])

    def test_explicit_empty_test_selection_must_not_fall_back_to_full_suite(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError, 'No regression tests'):
                run(directory=Path(td),module_timeout=12,modules=[])

    def test_timeout_policy_is_bounded(self):
        with self.assertRaises(ValueError): run(module_timeout=1)
        with self.assertRaises(ValueError): run(module_timeout=200)

if __name__=='__main__': unittest.main()
