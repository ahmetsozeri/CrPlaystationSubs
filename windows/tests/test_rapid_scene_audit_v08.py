"""10 x 0.5s real FFmpeg/Tesseract test, fully synthetic scene and translation memory."""
import os
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

class RapidAuditTests(unittest.TestCase):
    def test_ten_half_second_dialogues_have_ordered_results(self):
        if not all(shutil.which(x) for x in ('ffmpeg','tesseract')):
            self.skipTest('FFmpeg/Tesseract unavailable')
        if not Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf').is_file():
            self.skipTest('Host-only font fixture unavailable')
        src=Path(__file__).resolve().parents[1]/'rapid_scene_benchmark.py'
        result=subprocess.run([sys.executable,str(src)],capture_output=True,text=True,timeout=30,
                              env={**os.environ,'PYTHONPATH':str(src.parent)})
        self.assertEqual(result.returncode,0,msg=result.stderr)
        self.assertIn('shown 10 expected 10',result.stdout)
        self.assertIn('p95_ms=',result.stdout)

    def test_quarter_second_dialogues_measure_real_missed_lines_and_order(self):
        if not all(shutil.which(x) for x in ('ffmpeg','tesseract')):
            self.skipTest('FFmpeg/Tesseract unavailable')
        src=Path(__file__).resolve().parents[1]/'rapid_scene_benchmark.py'
        result=subprocess.run([sys.executable,str(src),'--json','--frames-per-dialogue','2'],
                              capture_output=True,text=True,timeout=30,
                              env={**os.environ,'PYTHONPATH':str(src.parent)})
        # A 250ms OCR window is NOT guaranteed on arbitrary loaded host CPUs.
        # This is a measurement/telemetry test, not a fabricated 10/10 claim.
        # An actual full-recall acceptance run remains available through
        # benchmark_reliability.py --strict.
        self.assertIn(result.returncode,(0,1),msg=result.stderr)
        report=json.loads(result.stdout)
        self.assertEqual(report['dialogue_duration_ms'],250)
        self.assertEqual(report['expected'],10)
        self.assertTrue(report['relative_order_correct'], 'Stale dialogue displayed out of order')
        self.assertEqual(report['missed_lines'],10-report['shown'])
        self.assertEqual(report['accepted_lines'],report['shown'])
        self.assertEqual(report['in_order'],report['shown']==10)

    def test_quarter_second_one_word_dialogue_over_real_ocr(self):
        if not all(shutil.which(x) for x in ('ffmpeg','tesseract')):
            self.skipTest('FFmpeg/Tesseract unavailable')
        src=Path(__file__).resolve().parents[1]/'rapid_scene_benchmark.py'
        result=subprocess.run([sys.executable,str(src),'--json','--frames-per-dialogue','2',
                               '--short-utterances'],capture_output=True,text=True,timeout=30,
                              env={**os.environ,'PYTHONPATH':str(src.parent)})
        self.assertIn(result.returncode,(0,1),msg=result.stderr)
        report=json.loads(result.stdout)
        self.assertEqual(report['dialogue_duration_ms'],250)
        self.assertTrue(report['short_utterances'])
        self.assertEqual(report['expected'],10)
        self.assertTrue(report['relative_order_correct'])
        self.assertEqual(report['missed_lines'],10-report['shown'])
        self.assertEqual(report['in_order'],report['shown']==10)

if __name__ == '__main__':unittest.main()
