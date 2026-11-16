"""Real CaptionEngine regression: no cold SQLite on the OCR capture thread.

On real Windows a database lock can stall for seconds while a 250-ms spoken
line disappears. A direct translator lacking find_hot previously made the
OCR input path call TranslationMemory.find() synchronously. Cold reads and
manual/pack checks now belong on the bounded translation workers only.
"""
from pathlib import Path
import tempfile
from contextlib import contextmanager
import threading
import time
import unittest
from unittest.mock import patch

from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.lan import EventBus


class DirectModel:
    def translate(self, english, game='default'):
        return 'Model Türkçe sonucu'


class RawModelWithoutCacheTests(unittest.TestCase):
    @contextmanager
    def lifetime_dir(self):
        # Engine shutdown is registered *after* the directory cleanup.
        # unittest runs cleanups in reverse order, so all translation workers
        # stop before SQLite data files disappear. A normal `with TemporaryDirectory`
        # ended too early and sporadically raced a worker still opening SQLite.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        yield tmp.name

    def setup_engine(self, memory, game='game'):
        bus=EventBus()
        engine=CaptionEngine(DirectModel(), memory, bus.send,
                             game=game, max_age_ms=2400)
        self.addCleanup(engine.close)
        return engine,bus

    @staticmethod
    def wait_show(bus):
        end=time.monotonic()+2.5
        while time.monotonic()<end:
            with bus._condition:
                latest=bus._latest
            if latest is not None and latest.kind=='show':return latest
            time.sleep(.005)
        raise AssertionError('No real caption produced')

    def test_cold_disk_read_is_never_on_ocr_caller(self):
        with self.lifetime_dir() as td:
            memory=TranslationMemory(Path(td)/'real.sqlite3')
            engine,bus=self.setup_engine(memory)
            main_id=threading.get_ident()
            original=memory.find
            callers=[]
            def delayed_database(english, game='default'):
                callers.append(threading.get_ident())
                # Deliberately hold ONLY translation worker, never OCR caller.
                time.sleep(.28)
                return original(english,game)
            with patch.object(memory,'find',side_effect=delayed_database):
                started=time.monotonic()
                sequence=engine.on_text('Where is everyone?')
                elapsed=time.monotonic()-started
                self.assertIsNotNone(sequence)
                self.assertLess(elapsed,.15,'Cold SQLite disk read blocked live OCR')
                show=self.wait_show(bus)
                self.assertEqual(show.text,'Model Türkçe sonucu')
            self.assertTrue(callers,'Cold game correction lookup was skipped')
            self.assertTrue(all(i!=main_id for i in callers),
                            'A database read happened on the live OCR thread')

    def test_cold_manual_correction_still_precedes_direct_neural_adapter(self):
        with self.lifetime_dir() as td:
            memory=TranslationMemory(Path(td)/'real.sqlite3')
            memory.add('Follow me!', 'Beni takip et!', game='game')
            memory._hot.clear()  # a new application with a cold memory cache
            engine,bus=self.setup_engine(memory)
            start=time.monotonic()
            seq=engine.on_text('Follow me!')
            self.assertIsNotNone(seq)
            self.assertLess(time.monotonic()-start,.15)
            self.assertEqual(self.wait_show(bus).text,'Beni takip et!')

    def test_slow_cold_manual_lookup_cannot_publish_expired_subtitle(self):
        with self.lifetime_dir() as td:
            memory=TranslationMemory(Path(td)/'real.sqlite3')
            memory.add('Look out!', 'Dikkat et!', game='game')
            memory._hot.clear()
            bus=EventBus()
            engine=CaptionEngine(DirectModel(), memory, bus.send,
                                 game='game', max_age_ms=140)
            self.addCleanup(engine.close)
            original=memory.find
            def delayed(english, game='default'):
                time.sleep(.23)
                return original(english,game)
            with patch.object(memory,'find',side_effect=delayed):
                started=time.monotonic()
                engine.on_text('Look out!')
                self.assertLess(time.monotonic()-started,.12)
                time.sleep(.3)
            with bus._condition:
                event=bus._latest
            self.assertEqual(event.kind,'clear',
                'An already expired manual subtitle was shown after a slow disk read')

    def test_adapter_find_cached_does_not_run_on_ocr_thread(self):
        with self.lifetime_dir() as td:
            memory=TranslationMemory(Path(td)/'real.sqlite3')
            class LegacyCacheAdapter(DirectModel):
                def find_cached(self, english, game='default'):
                    raise AssertionError('Slow cached read should never run on OCR input')
            bus=EventBus()
            engine=CaptionEngine(LegacyCacheAdapter(), memory, bus.send,
                                 game='game', max_age_ms=1400)
            self.addCleanup(engine.close)
            engine.on_text('Good morning!')
            self.assertEqual(self.wait_show(bus).text,'Model Türkçe sonucu')

    def test_broken_optional_database_does_not_disable_real_direct_model(self):
        with self.lifetime_dir() as td:
            memory=TranslationMemory(Path(td)/'real.sqlite3')
            engine,bus=self.setup_engine(memory)
            import sqlite3
            with patch.object(memory,'find',side_effect=sqlite3.OperationalError('disk locked')):
                engine.on_text('Please hurry!')
                self.assertEqual(self.wait_show(bus).text,'Model Türkçe sonucu')

    def test_warm_correction_still_publishes_instantly(self):
        with self.lifetime_dir() as td:
            memory=TranslationMemory(Path(td)/'real.sqlite3')
            memory.add('Stop!', 'Dur!', game='game')
            engine,bus=self.setup_engine(memory)
            with patch.object(memory,'find',side_effect=AssertionError('Disk opened')):
                engine.on_text('Stop!')
                with bus._condition:
                    result=bus._latest
                self.assertEqual(result.text,'Dur!')

if __name__=='__main__':unittest.main()
