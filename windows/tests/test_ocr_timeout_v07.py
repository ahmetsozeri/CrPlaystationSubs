"""Bounded Tesseract subprocess timeout, real preprocess but mock OCR process."""
import unittest
from unittest.mock import patch
from PIL import Image
from crps.capture import RegionOcr

class OCRTimeoutTests(unittest.TestCase):
    def test_ocr_subprocess_has_finite_deadline(self):
        ocr = RegionOcr()
        with patch.object(ocr.pt,'image_to_data',return_value={'text':['Hello'], 'conf':['95']}) as fake:
            text, confidence = ocr.read(Image.new('RGB',(350,90),'white'))
        self.assertEqual(text,'Hello')
        self.assertEqual(confidence,.95)
        self.assertEqual(fake.call_args.kwargs['timeout'],2.0)
