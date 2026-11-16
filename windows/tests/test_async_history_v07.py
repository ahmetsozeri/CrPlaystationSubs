import threading
import time
import tempfile
import unittest
from pathlib import Path
from crps.history import BufferedHistory
from crps.memory import TranslationMemory
from crps.engine import CaptionEngine
from crps.translation import MemoryTranslator

class BufferedHistoryTests(unittest.TestCase):
    def test_writer_persists_in_order(self):
        with tempfile.TemporaryDirectory() as root:
            mem=TranslationMemory(Path(root)/'h.db')
            writer=BufferedHistory(mem)
            for n in range(20): writer.log('s',n,f'English {n}',f'Turkish {n}','shown')
            self.assertTrue(writer.flush(3))
            self.assertEqual(writer.stats().written,20)
            recent=mem.recent(20)
            self.assertEqual([row['seq'] for row in recent],list(reversed(range(20))))
            self.assertTrue(writer.close())

    def test_nonblocking_under_blocked_disk(self):
        gate=threading.Event()
        class Slow:
            def log(self,*args): gate.wait(2)
        writer=BufferedHistory(Slow(),max_pending=8)
        start=time.monotonic()
        for n in range(250): writer.log('s',n,'EN','TR','shown')
        elapsed=time.monotonic()-start
        self.assertLess(elapsed,0.15)
        self.assertGreater(writer.stats().dropped,0)
        gate.set()
        self.assertTrue(writer.close(3))

    def test_errors_are_not_swallowed_in_metrics(self):
        statuses=[]
        class Broken:
            def log(self,*args): raise OSError('disk full')
        writer=BufferedHistory(Broken(),status=statuses.append)
        writer.log('s',1,'a','b','shown')
        self.assertTrue(writer.flush(2))
        self.assertEqual(writer.stats().errors,1)
        self.assertIn('disk full',statuses[0])
        self.assertTrue(writer.close())

    def test_engine_uses_async_history_only_for_log(self):
        with tempfile.TemporaryDirectory() as root:
            mem=TranslationMemory(Path(root)/'h.db')
            mem.add('Hello there','Merhaba')
            hist=BufferedHistory(mem)
            sent=[]
            engine=CaptionEngine(MemoryTranslator(mem),mem,sent.append,history=hist)
            self.assertIsNotNone(engine.on_text('Hello there'))
            self.assertTrue(hist.flush(2))
            self.assertEqual(mem.recent(1)[0]['turkish'],'Merhaba')
            engine.close()
            self.assertFalse(hist._worker.is_alive())

if __name__ == '__main__':unittest.main()
