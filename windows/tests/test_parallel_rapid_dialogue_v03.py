"""Real engine concurrency regression, not PS5 or real neural inference."""
import tempfile
import threading
import time
import unittest
from pathlib import Path

from crps.engine import CaptionEngine
from crps.lan import EventBus
from crps.memory import TranslationMemory


class SlowFirstLine:
    def __init__(self):
        self.started = threading.Event()
        self.unblock = threading.Event()

    def translate(self, english, game="default"):
        if english == "Old dialogue":
            self.started.set()
            self.unblock.wait(3)
            return "Eski konuşma"
        return "Yeni konuşma"


class ParallelDialogueTests(unittest.TestCase):
    def test_new_uncached_dialogue_not_blocked_by_old_inference(self):
        with tempfile.TemporaryDirectory() as root:
            translator = SlowFirstLine()
            bus = EventBus()
            engine = CaptionEngine(translator, TranslationMemory(Path(root) / "db"),
                                   bus.send, worker_count=2, max_age_ms=1700)
            try:
                engine.on_text("Old dialogue")
                self.assertTrue(translator.started.wait(1.0))
                started = time.monotonic()
                seq = engine.on_text("New dialogue")
                response = bus.poll(0, timeout_s=0.7)
                # Depending on scheduling, a clear can precede the new show.
                end = time.monotonic() + 0.7
                while (response.get("event", {}).get("text") != "Yeni konuşma"
                       and time.monotonic() < end):
                    time.sleep(.008)
                    response = bus.poll(0, timeout_s=0)
                self.assertEqual(response["event"]["text"], "Yeni konuşma")
                self.assertEqual(response["event"]["source_seq"], seq)
                self.assertLess(time.monotonic() - started, 0.7)
                translator.unblock.set()
                time.sleep(.06)
                final = bus.poll(0, timeout_s=0)
                self.assertEqual(final["event"]["text"], "Yeni konuşma")
            finally:
                translator.unblock.set()
                engine.close()

    def test_reject_unbounded_worker_count(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                CaptionEngine(SlowFirstLine(), TranslationMemory(Path(root) / "db"),
                              lambda _: None, worker_count=100)

    def test_single_worker_remains_available_for_low_power_mode(self):
        with tempfile.TemporaryDirectory() as root:
            engine = CaptionEngine(SlowFirstLine(), TranslationMemory(Path(root) / "db"),
                                   lambda _: None, worker_count=1)
            self.assertEqual(len(engine._workers), 1)
            engine.close()


if __name__ == "__main__":
    unittest.main()
