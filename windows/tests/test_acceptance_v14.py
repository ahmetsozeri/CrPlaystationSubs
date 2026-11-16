"""Real host OCR plus strict negative acceptance controls; no PS5/ONVO mock success."""
import unittest
from PIL import Image, ImageDraw
from crps.acceptance import (Gate, synthetic_ocr_gate, visible_window_gate,
                             neural_gate, run_acceptance)
from crps.settings import AppSettings
from crps.diagnostics import RealTranslationProof


class AcceptanceTests(unittest.TestCase):
    def test_real_tesseract_synthetic_sample(self):
        result=synthetic_ocr_gate()
        self.assertEqual(result.status,'confirmed',result.detail)
        self.assertGreater(result.observed_ms,0)

    def test_real_window_not_claimed_on_linux(self):
        result=visible_window_gate('PS Remote Play',platform='linux')
        self.assertEqual(result.status,'not_checked')

    def test_known_black_window_is_blocked(self):
        result=visible_window_gate('Game',platform='win32',
                screenshot_factory=lambda _:Image.new('RGB',(640,400),'black'))
        self.assertEqual(result.status,'blocked')

    def test_varied_pixels_mean_only_capture_not_ps5(self):
        image=Image.new('RGB',(640,400),'black')
        ImageDraw.Draw(image).rectangle((30,40,410,300),fill='white')
        result=visible_window_gate('Game',platform='win32',
                                   screenshot_factory=lambda _:image)
        self.assertEqual(result.status,'confirmed')
        self.assertNotIn('PS5 verified',result.detail)

    def test_memory_mode_is_not_neural_inference(self):
        result=neural_gate(AppSettings(backend='memory'))
        self.assertEqual(result.status,'blocked')

    def test_real_model_test_double_never_confirms_product(self):
        def fake(_):
            return Gate('real_neural_en_tr','confirmed','fake simulated model',22)
        result=run_acceptance(AppSettings(),include_window=False,
                              ocr_gate=lambda:Gate('real_ocr','confirmed','fixture'),
                              model_gate=fake)
        self.assertEqual(result.gates[2].status,'confirmed')
        self.assertFalse(result.as_dict()['completed_product'])
        self.assertEqual(result.gates[-1].status,'not_checked')
        self.assertEqual(result.gates[-3].status,'blocked')

    def test_proof_result_status_mapping(self):
        simulated=RealTranslationProof('ctranslate2','blocked','Go!','',13,'missing model')
        result=neural_gate(AppSettings(),proof_factory=lambda _:simulated)
        self.assertEqual(result.status,'blocked')
        self.assertEqual(result.observed_ms,13)

if __name__ == '__main__':unittest.main()
