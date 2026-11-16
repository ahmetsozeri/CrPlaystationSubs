"""Engine hot-path regression: repeated OCR frames must not touch disk cache."""
import tempfile
import unittest
from pathlib import Path
from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator


class CountingMemory(TranslationMemory):
    def __init__(self, path):
        super().__init__(path)
        self.lookups = 0
    def find(self, english, game='default'):
        self.lookups += 1
        return super().find(english, game)


class TestDuplicateFastPath(unittest.TestCase):
    def test_repeated_ocr_frame_avoids_sqlite_queries(self):
        with tempfile.TemporaryDirectory() as temp:
            memory = CountingMemory(Path(temp) / 'memory.sqlite3')
            memory.add('Get down!', 'Eğil!')
            translator = PrioritizedTranslator(memory, None)
            received=[]
            engine = CaptionEngine(translator, memory, received.append)
            try:
                engine.on_text('Get down!')
                before = memory.lookups
                for i in range(40):
                    self.assertIsNone(engine.on_text(' GET  DOWN! '))
                self.assertEqual(memory.lookups, before)
                self.assertEqual(engine.stats().duplicates, 40)
                self.assertEqual(len([e for e in received if e.kind == 'show']), 1)
            finally:
                engine.close()

if __name__ == '__main__': unittest.main()
