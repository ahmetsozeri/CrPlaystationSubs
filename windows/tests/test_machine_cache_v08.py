"""Live translation never waits for diagnostic/model cache writes. Model is fake."""
import tempfile
import threading
import time
import unittest
from pathlib import Path
from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator
from crps.machine_cache import BufferedMachineCache

class TinyModel:
    cache_id = 'synthetic-v08'
    def __init__(self): self.calls = 0
    def translate(self, en, game='default'):
        self.calls += 1
        return 'Beni bekle!'

class SlowMemory:
    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
        self.written = []
    def find(self, en, game): return None
    def find_machine(self, en, game, model): return None
    def add_machine(self, en, tr, game, model):
        self.entered.set()
        self.release.wait(3)
        self.written.append((en, tr, game, model))

class ModelCacheTests(unittest.TestCase):
    def test_slow_disk_cannot_delay_new_caption(self):
        memory = SlowMemory()
        model = TinyModel()
        t = PrioritizedTranslator(memory, model)
        try:
            t0 = time.monotonic()
            self.assertEqual(t.translate('Wait for me!', 'game'), 'Beni bekle!')
            self.assertLess(time.monotonic() - t0, .12)
            self.assertTrue(memory.entered.wait(1))
            t0 = time.monotonic()
            self.assertEqual(t.translate('Wait for me!', 'game'), 'Beni bekle!')
            self.assertLess(time.monotonic() - t0, .12)
            self.assertEqual(model.calls, 1)
            self.assertFalse(memory.written)
        finally:
            memory.release.set()
            t.close()
        self.assertEqual(len(memory.written), 1)

    def test_manual_correction_wins_even_before_pending_cache_flush(self):
        with tempfile.TemporaryDirectory() as td:
            m = TranslationMemory(Path(td) / 'cache.db')
            t = PrioritizedTranslator(m, TinyModel())
            try:
                t.translate('Wait!', 'game')
                m.add('Wait!', 'Dur!', 'game')
                self.assertEqual(t.find_cached('Wait!', 'game'), 'Dur!')
            finally:
                t.close()

    def test_cache_persisted_for_next_session_after_flush(self):
        with tempfile.TemporaryDirectory() as td:
            m = TranslationMemory(Path(td) / 'cache.db')
            t = PrioritizedTranslator(m, TinyModel())
            self.assertEqual(t.translate('Wait!', 'game'), 'Beni bekle!')
            self.assertTrue(t._cache_writer.flush(2))
            t.close()
            self.assertEqual(m.find_machine('Wait!', 'game', 'synthetic-v08'), 'Beni bekle!')

    def test_queue_is_bounded_and_drops_obsolete_results(self):
        memory = SlowMemory()
        writer = BufferedMachineCache(memory, max_pending=8)
        try:
            for i in range(60):
                writer.submit(f'line {i}', f'çeviri {i}', 'game', 'model')
            self.assertLessEqual(writer.stats().pending, 9)
            self.assertGreaterEqual(writer.stats().dropped, 50)
            self.assertEqual(writer.find('line 59', 'game', 'model'), 'çeviri 59')
        finally:
            memory.release.set()
            writer.close()

    def test_separate_game_and_engine_caches(self):
        memory = SlowMemory()
        writer = BufferedMachineCache(memory)
        try:
            writer.submit('Wait!', 'Bekle!', 'game-a', 'engine-a')
            self.assertIsNone(writer.find('Wait!', 'game-b', 'engine-a'))
            self.assertIsNone(writer.find('Wait!', 'game-a', 'engine-b'))
        finally:
            memory.release.set()
            writer.close()

if __name__ == '__main__': unittest.main()
