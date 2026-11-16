import tempfile
import time
import unittest
from pathlib import Path
from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator

class TestLatencyMetrics(unittest.TestCase):
    def test_latency_metrics_and_friendly_missing_model_message(self):
        with tempfile.TemporaryDirectory() as d:
            mem=TranslationMemory(Path(d)/"m.db")
            mem.add("Hello!", "Merhaba!")
            events=[]
            messages=[]
            engine=CaptionEngine(PrioritizedTranslator(mem,None),mem,events.append,on_status=messages.append)
            try:
                engine.on_text("Hello!")
                end=time.monotonic()+1.5
                while not any(x.kind=="show" for x in events) and time.monotonic()<end: time.sleep(.01)
                self.assertTrue(any(x.kind=="show" for x in events))
                stats=engine.stats()
                self.assertEqual(stats.shown,1)
                self.assertGreaterEqual(stats.average_latency_ms,0)
                engine.on_text("untranslated")
                end=time.monotonic()+1.5
                while not messages and time.monotonic()<end: time.sleep(.01)
                self.assertIn("Çeviri yapılamadı",messages[0])
                self.assertGreaterEqual(engine.stats().unavailable,1)
            finally: engine.close()
