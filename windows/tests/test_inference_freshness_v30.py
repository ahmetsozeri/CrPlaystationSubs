"""Live translation work must not start a model for already retired dialogue.

These tests exercise the actual CaptionEngine + real SQLite file boundary,
with a deliberately blocked SQL read. Translator stubs count invocation;
they are NOT MarianMT inference or PS5 device proof.
"""
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from crps.engine import CaptionEngine
from crps.lan import EventBus
from crps.memory import TranslationMemory


class CountingModel:
    def __init__(self):
        self.calls = []
        self.lock = threading.Lock()
    def translate(self, text, game='default'):
        with self.lock:
            self.calls.append(text)
        return 'Türkçe deneme sonucu'


class FreshnessBeforeInferenceTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.memory = TranslationMemory(Path(self.directory.name) / 'real.sqlite3')
        self.model = CountingModel()
        self.bus = EventBus()
        self.engine = CaptionEngine(self.model, self.memory, self.bus.send,
                                    max_age_ms=850, worker_count=1)
        self.addCleanup(self.engine.close)

    def delay_first_sql(self):
        entered = threading.Event()
        release = threading.Event()
        original = self.memory.find
        lock = threading.Lock()
        calls = []
        def delayed(text, game='default'):
            with lock:
                calls.append(text)
            if text == 'Old dialogue':
                entered.set()
                if not release.wait(2):
                    raise AssertionError('Test did not release SQL read')
            return original(text, game)
        return entered, release, delayed, calls

    def wait_show(self, timeout=1.5):
        limit = time.monotonic() + timeout
        while time.monotonic() < limit:
            with self.bus._condition:
                event = self.bus._latest
                if event and event.kind == 'show':
                    return event
            time.sleep(.005)
        self.fail('New dialogue never reached the real EventBus')

    def test_replaced_sentence_never_starts_expensive_model(self):
        entered, release, delayed, calls = self.delay_first_sql()
        with patch.object(self.memory, 'find', side_effect=delayed):
            self.engine.on_text('Old dialogue')
            self.assertTrue(entered.wait(.6))
            self.engine.on_text('New dialogue')
            release.set()
            try:
                event = self.wait_show()
                self.assertEqual(event.source_seq, 2)
                self.assertEqual(self.model.calls, ['New dialogue'])
                self.assertEqual(calls[:2], ['Old dialogue', 'New dialogue'])
            finally:
                release.set()

    def test_cleared_screen_never_starts_expensive_model(self):
        entered, release, delayed, _ = self.delay_first_sql()
        with patch.object(self.memory, 'find', side_effect=delayed):
            self.engine.on_text('Old dialogue')
            self.assertTrue(entered.wait(.6))
            self.engine.on_blank()
            release.set()
            deadline = time.monotonic() + .5
            while self.engine.stats().superseded == 0 and time.monotonic() < deadline:
                time.sleep(.005)
            self.assertEqual(self.model.calls, [])
            with self.bus._condition:
                self.assertEqual(self.bus._latest.kind, 'clear')

    def test_expired_sql_lookup_never_starts_model(self):
        entered, release, delayed, _ = self.delay_first_sql()
        with patch.object(self.memory, 'find', side_effect=delayed):
            self.engine.on_text('Old dialogue')
            self.assertTrue(entered.wait(.6))
            time.sleep(.88)
            release.set()
            deadline = time.monotonic() + .4
            while self.engine.stats().expired == 0 and time.monotonic() < deadline:
                time.sleep(.005)
            self.assertGreaterEqual(self.engine.stats().expired, 1)
            self.assertEqual(self.model.calls, [])

    def test_valid_current_sentence_still_infers(self):
        self.engine.on_text('Newest line')
        self.assertEqual(self.wait_show().text, 'Türkçe deneme sonucu')
        self.assertEqual(self.model.calls, ['Newest line'])

    def test_manual_correction_from_slow_lookup_is_not_shown_after_clear(self):
        self.memory.add('Old dialogue', 'Eski Türkçe', game='default')
        self.memory._hot.clear()
        entered, release, delayed, _ = self.delay_first_sql()
        with patch.object(self.memory, 'find', side_effect=delayed):
            self.engine.on_text('Old dialogue')
            self.assertTrue(entered.wait(.6))
            self.engine.on_blank()
            release.set()
            deadline = time.monotonic() + .4
            while self.engine.stats().superseded == 0 and time.monotonic() < deadline:
                time.sleep(.005)
            self.assertEqual(self.model.calls, [])
            with self.bus._condition:
                self.assertEqual(self.bus._latest.kind, 'clear')

if __name__ == '__main__':
    unittest.main()
