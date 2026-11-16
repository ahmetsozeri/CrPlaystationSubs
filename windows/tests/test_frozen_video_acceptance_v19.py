"""Native launcher headless acceptance writes honest JSON without a GUI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from crps.real_video_acceptance import VideoNeuralEvidence

import start


class FrozenVideoAcceptanceTests(unittest.TestCase):
    def test_missing_video_writes_blocked_not_product_ready(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'evidence.json'
            result = start.main(['--accept-video',str(Path(td)/'not-found.mp4'),
                                 '--left','0','--top','0','--width','400','--height','80',
                                 '--report',str(path)])
            self.assertEqual(result,2)
            report=json.loads(path.read_text())
            self.assertEqual(report['status'],'blocked')
            self.assertFalse(report['product_ready'])
            self.assertFalse(report['real_neural_en_tr_inference_confirmed'])

    def test_real_neural_non_echo_output_still_not_product_ready(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'evidence.json'
            proof=VideoNeuralEvidence(1,'neural_non_echo_output_observed',
                     'owned.mp4',8,'ctranslate2',True,True,30,3,2,2,1,3,250,0,
                     {'shown':2},('Not Android HDMI display proof',))
            with patch('crps.real_video_acceptance.rehearse',return_value=proof):
                result=start.main(['--accept-video','owned.mp4',
                                 '--left','0','--top','0','--width','500','--height','75',
                                 '--report',str(path)])
            self.assertEqual(result,0)
            evidence=json.loads(path.read_text())
            self.assertTrue(evidence['actual_model_adapter'])
            self.assertFalse(evidence['product_ready'])

    def test_not_using_model_does_not_enter_tk(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'evidence.json'
            with patch('tkinter.Tk',side_effect=AssertionError('GUI must not open')):
                result=start.main(['--accept-video','fake.mp4','--report',str(path)])
            self.assertEqual(result,2)
            self.assertTrue(path.exists())

if __name__=='__main__': unittest.main()
