"""Prevent synchronous SQLite reads from freezing OCR during fast dialogue."""
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator
from crps.engine import CaptionEngine
from crps.lan import EventBus


class HotLookupTests(unittest.TestCase):
    def test_manual_hit_publishes_without_opening_sqlite(self):
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'cache.db')
            memory.add('Get out!', 'Dışarı çık!', 'game')
            bus=EventBus()
            engine=CaptionEngine(PrioritizedTranslator(memory, None),memory,bus.send,game='game')
            try:
                with patch.object(memory, '_connect', side_effect=AssertionError('disk opened on OCR thread')):
                    engine.on_text('Get out!')
                self.assertEqual(bus._latest.text, 'Dışarı çık!')
            finally: engine.close()

    def test_cold_sqlite_wait_runs_only_in_translation_worker(self):
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'cache.db')
            memory.add('Behind you!', 'Arkanda!', 'game')
            # Simulate a new application process: positive cache is cold.
            memory._hot.clear()
            blocking=threading.Event()
            release=threading.Event()
            original=memory._find_uncached
            def slow_lookup(key, game):
                blocking.set()
                release.wait(3)
                return original(key, game)
            memory._find_lru = slow_lookup
            bus=EventBus()
            engine=CaptionEngine(PrioritizedTranslator(memory,None),memory,bus.send,game='game')
            try:
                started=time.monotonic()
                engine.on_text('Behind you!')
                self.assertLess(time.monotonic()-started, 0.15, 'OCR waited for SQLite')
                self.assertTrue(blocking.wait(0.6))
                release.set()
                deadline=time.monotonic()+1
                while bus._latest.kind != 'show' and time.monotonic()<deadline:
                    time.sleep(.01)
                self.assertEqual(bus._latest.text, 'Arkanda!')
            finally:
                release.set()
                engine.close()

    def test_global_edit_invalidates_game_warm_result(self):
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'cache.db')
            memory.import_pack([('Wait!','Paket karşılığı')], 'game', 'licensed.csv')
            self.assertEqual(memory.find('Wait!','game'),'Paket karşılığı')
            self.assertEqual(memory.find_hot('Wait!','game'),'Paket karşılığı')
            memory.add('Wait!','Elle düzeltilen', 'default')
            self.assertIsNone(memory.find_hot('Wait!','game'))
            self.assertEqual(memory.find('Wait!','game'),'Elle düzeltilen')
            self.assertEqual(memory.find_hot('Wait!','game'),'Elle düzeltilen')

    def test_global_hot_is_not_mistaken_for_game_override(self):
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'cache.db')
            memory.add('Move!','Genel', 'default')
            memory.add('Move!','Oyun özel', 'game')
            self.assertEqual(memory.find_hot('Move!','game'),'Oyun özel')
            memory._hot.pop(('move!','game'))
            self.assertIsNone(memory.find_hot('Move!','game'))
            self.assertEqual(memory.find('Move!','game'),'Oyun özel')
