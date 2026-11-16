"""High-churn native caption ordering stress, mock translation, real SQLite/EventBus."""
import tempfile
import threading
import time
import unittest
from pathlib import Path
from crps.engine import CaptionEngine
from crps.lan import EventBus
from crps.memory import TranslationMemory

class BlockingFirstTranslator:
    def __init__(self):
        self.started = threading.Event()
        self.release = threading.Event()
    def translate(self, english, game='default'):
        if english == 'First slow caption':
            self.started.set()
            self.release.wait(timeout=3)
            return 'Geç gelen ilk cümle'
        raise AssertionError('Subsequent cached phrases must bypass neural worker')

class DialogueStressTests(unittest.TestCase):
    def test_rapid_60_cached_dialogues_beat_delayed_first_inference(self):
        with tempfile.TemporaryDirectory() as td:
            memory = TranslationMemory(Path(td)/'memory.sqlite')
            for index in range(60):
                memory.add(f'Rapid caption {index}', f'Hızlı altyazı {index}', 'default')
            slow = BlockingFirstTranslator()
            bus = EventBus()
            engine = CaptionEngine(slow, memory, bus.send, worker_count=2, max_age_ms=1600)
            try:
                engine.on_text('First slow caption')
                self.assertTrue(slow.started.wait(1.0))
                for index in range(60):
                    engine.on_text(f'Rapid caption {index}')
                latest = bus.poll(0, timeout_s=0)
                self.assertEqual(latest['event']['text'], 'Hızlı altyazı 59')
                self.assertEqual(engine.stats().instant_shown, 60)
                slow.release.set()
                time.sleep(.04)
                after = bus.poll(0, timeout_s=0)
                self.assertEqual(after['event']['text'], 'Hızlı altyazı 59')
            finally:
                slow.release.set()
                engine.close()

    def test_stopped_engine_rejects_late_duplicate_activity(self):
        with tempfile.TemporaryDirectory() as td:
            memory = TranslationMemory(Path(td)/'memory.sqlite')
            slow = BlockingFirstTranslator()
            bus = EventBus()
            engine = CaptionEngine(slow, memory, bus.send)
            engine.on_text('First slow caption')
            self.assertTrue(slow.started.wait(1.0))
            slow.release.set()
            engine.close()
            self.assertIsNone(engine.on_text('After stop'))

if __name__ == '__main__': unittest.main()
