import unittest
from unittest.mock import patch
from crps.model_benchmark import benchmark_engine, benchmark_selected, ORIGINAL_GAME_LINES
from crps.settings import AppSettings


class FakeClock:
    def __init__(self): self.value = 0.0
    def __call__(self): self.value += .015; return self.value

class OfflineBenchmarkTests(unittest.TestCase):
    def test_all_examples_original_short_dialogue(self):
        self.assertGreaterEqual(len(ORIGINAL_GAME_LINES), 12)
        self.assertTrue(any(' / ' in line for line in ORIGINAL_GAME_LINES))

    def test_real_metrics_only_from_nonempty_non_echo_results(self):
        class Engine:
            cache_id = 'test-model'
            def translate(self, text): return 'Türkçe: ' + text
        result=benchmark_engine(Engine(), samples=('Go!', 'Wait!'),clock=FakeClock())
        self.assertEqual(result.status,'confirmed')
        self.assertEqual(result.success_count,2)
        self.assertAlmostEqual(result.p95_ms, 15, places=3)
        self.assertEqual(len(result.as_dict()['samples']), 2)

    def test_errors_are_not_counted_as_success(self):
        class Engine:
            def translate(self, text): raise RuntimeError('no weights')
        report=benchmark_engine(Engine(),samples=('Wait!',),clock=FakeClock())
        self.assertEqual(report.status,'blocked')
        self.assertEqual(report.failed_count,1)
        self.assertEqual(report.samples[0].turkish,'')

    def test_echo_does_not_count_as_translation(self):
        class Engine:
            def translate(self, text): return text
        report=benchmark_engine(Engine(),samples=('Run!',),clock=FakeClock())
        self.assertEqual(report.status,'blocked')
        self.assertEqual(report.samples[0].status,'empty_or_echo')

    def test_partial_neural_outputs_are_visible(self):
        class Engine:
            def translate(self, text): return 'Koş!' if text == 'Run!' else ''
        report=benchmark_engine(Engine(),samples=('Run!','Wait!'),clock=FakeClock())
        self.assertEqual(report.status,'partial')
        self.assertEqual(report.success_count,1)

    def test_benchmark_forbids_memory_mode_masquerading_as_neural(self):
        with self.assertRaises(RuntimeError): benchmark_selected(AppSettings(backend='memory'))

    def test_invalid_input_rejected(self):
        with self.assertRaises(ValueError): benchmark_engine(object(),samples=('a'*651,))

if __name__=='__main__': unittest.main()
