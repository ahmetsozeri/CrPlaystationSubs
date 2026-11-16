"""Reliability report cannot disguise intermittent missed OCR captions."""
import unittest
from benchmark_reliability import summarize_audits

class ReliabilitySummaryTests(unittest.TestCase):
    def test_one_miss_is_reported_even_if_other_runs_pass(self):
        report=summarize_audits([
            {'shown':10,'expected':10,'in_order':True,'p95_ms':220},
            {'shown':9,'expected':10,'in_order':True,'p95_ms':410},
            {'shown':10,'expected':10,'in_order':True,'p95_ms':290},
        ])
        self.assertEqual(report['complete_runs'],2)
        self.assertEqual(report['total_shown'],29)
        self.assertEqual(report['total_expected'],30)
        self.assertEqual(report['status'],'intermittent_missed_captions')
        self.assertEqual(report['p95_host_ms_max'],410)
        self.assertFalse(report['real_neural_inference'])

    def test_all_runs_complete_does_not_claim_ps5(self):
        report=summarize_audits([{'shown':10,'expected':10,'in_order':True,'p95_ms':300}])
        self.assertEqual(report['status'],'all_runs_complete')
        self.assertFalse(report['real_ps5_stream'])
        self.assertFalse(report['physical_android_hdmi'])

    def test_invalid_empty_ensemble_rejected(self):
        with self.assertRaises(ValueError):summarize_audits([])

if __name__=='__main__':unittest.main()
