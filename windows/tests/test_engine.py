import tempfile
import threading
import time
import unittest
from pathlib import Path
from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.translation import MemoryTranslator, TranslationUnavailable
from crps.lan import EventBus

class SlowTranslator:
    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
    def translate(self, english, game="default"):
        if english == "first":
            self.entered.set()
            self.release.wait(timeout=2)
        return {"first":"İlk", "second":"İkinci", "third":"Üçüncü"}.get(english, "Hazır")

class TestEngine(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.memory = TranslationMemory(Path(self.temp.name)/"t.db")
        self.bus = EventBus()
        self.translator = SlowTranslator()
        self.engine = CaptionEngine(self.translator, self.memory, self.bus.send, max_age_ms=1200)

    def tearDown(self):
        self.translator.release.set()
        self.engine.close()
        self.temp.cleanup()

    def wait_event(self, kind, source_seq=None):
        end = time.monotonic()+2
        while time.monotonic()<end:
            with self.bus._condition: evt = self.bus._latest
            if evt is not None and evt.kind==kind and (source_seq is None or evt.source_seq==source_seq):
                return evt
            time.sleep(.02)
        self.fail(f"Never saw {kind} for {source_seq}")

    def test_newest_wins_while_old_translation_is_running(self):
        first = self.engine.on_text("first")
        self.assertTrue(self.translator.entered.wait(1))
        second = self.engine.on_text("second")
        self.translator.release.set()
        evt = self.wait_event("show", second)
        self.assertEqual(evt.text, "İkinci")
        self.assertNotEqual(evt.source_seq, first)
        statuses = {x["status"] for x in self.memory.recent()}
        self.assertIn("superseded", statuses)

    def test_queue_coalesces_incoming_dialogue(self):
        self.engine.on_text("first")
        self.assertTrue(self.translator.entered.wait(1))
        self.engine.on_text("second")
        last = self.engine.on_text("third")
        self.translator.release.set()
        self.assertEqual(self.wait_event("show", last).text, "Üçüncü")
        self.assertGreaterEqual(self.engine.stats().superseded, 1)

    def test_duplicate_not_retranslated(self):
        seq = self.engine.on_text("second")
        self.assertIsNone(self.engine.on_text("  SECOND "))
        self.assertEqual(self.engine.stats().duplicates, 1)
        self.assertEqual(self.wait_event("show", seq).text, "İkinci")

    def test_old_and_future_frame_rejected(self):
        now = time.monotonic()
        self.assertIsNone(self.engine.on_text("first", now-5))
        self.assertIsNone(self.engine.on_text("first", now+5))
        self.assertEqual(self.engine.stats().expired, 2)

    def test_clear_invalidates_old_work(self):
        self.engine.on_text("first")
        self.assertTrue(self.translator.entered.wait(1))
        self.engine.on_blank()
        self.translator.release.set()
        time.sleep(.10)
        with self.bus._condition: evt=self.bus._latest
        self.assertEqual(evt.kind, "clear")

    def test_same_line_after_blank_is_new(self):
        a=self.engine.on_text("second")
        self.engine.on_blank()
        b=self.engine.on_text("second")
        self.assertGreater(b, a)

class TestBus(unittest.TestCase):
    def test_bus_rejects_late_source(self):
        from crps.contracts import TvEvent
        bus=EventBus()
        bus.send(TvEvent(1,"a","clear", source_seq=4))
        bus.send(TvEvent(2,"a","show", "OLD", source_seq=3))
        self.assertEqual(bus.poll(0,0)["event"]["kind"],"clear")

    def test_expired_show_becomes_clear(self):
        from crps.contracts import TvEvent
        bus=EventBus()
        bus.send(TvEvent(1,"a","show","test",source_seq=1,hold_ms=10))
        time.sleep(.03)
        self.assertEqual(bus.poll(0,0)["event"]["kind"],"clear")

    def test_poll_reset_when_server_restarted(self):
        bus=EventBus()
        self.assertEqual(bus.poll(55,0)["type"],"reset")
