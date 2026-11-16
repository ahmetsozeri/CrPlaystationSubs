import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch
from crps.translation_resources import budget_for
from crps.translation import CTranslate2Translator


class CPUReservationTests(unittest.TestCase):
    def test_single_cpu_does_not_oversubscribe(self):
        b=budget_for('cpu',1)
        self.assertEqual((b.inter_threads,b.intra_threads),(1,1))

    def test_four_logical_cpus_reserves_an_ocr_thread(self):
        b=budget_for('cpu',4)
        self.assertLess(b.inter_threads*b.intra_threads,4)
        self.assertGreaterEqual(b.reserved_for_ocr,1)

    def test_eight_logical_cpus_does_not_use_all_threads(self):
        b=budget_for('cpu',8)
        self.assertEqual((b.inter_threads,b.intra_threads),(2,3))
        self.assertEqual(b.reserved_for_ocr,2)

    def test_sixteen_logical_cpus_capped_to_eight_translation_threads(self):
        b=budget_for('cpu',16)
        self.assertEqual(b.inter_threads*b.intra_threads,8)

    def test_cuda_does_not_allocate_unnecessary_cpu_thread_pool(self):
        b=budget_for('cuda',8)
        self.assertEqual((b.inter_threads,b.intra_threads),(2,1))

    def test_invalid_device_fails_at_construction_budget(self):
        with self.assertRaises(ValueError):budget_for('opencl',8)

    def test_actual_ct2_adapter_uses_calculated_cores(self):
        seen=[]
        class StubTokenizer:
            @staticmethod
            def from_pretrained(*args, **kwargs):return object()
        class CT2:
            def __init__(self,folder,**kwargs):seen.append(kwargs)
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            (folder/'model.bin').write_bytes(b'fixture-not-a-real-model')
            (folder/'tokenizer_config.json').write_text('{}')
            with patch.dict(sys.modules, {
                'ctranslate2':types.SimpleNamespace(Translator=CT2),
                'transformers':types.SimpleNamespace(MarianTokenizer=StubTokenizer)
            }),patch('crps.translation.budget_for',return_value=budget_for('cpu',4)):
                model=CTranslate2Translator(folder)
        self.assertEqual(seen[0]['inter_threads'],1)
        self.assertEqual(seen[0]['intra_threads'],3)
        self.assertEqual(model.thread_budget.reserved_for_ocr,1)

if __name__=='__main__':unittest.main()
