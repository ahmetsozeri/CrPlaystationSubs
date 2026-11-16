"""Default user-facing PrioritizedTranslator must not infer stale subtitles.

Real SQLite TranslationMemory + live CaptionEngine and a counted *test*
translation backend. No neural weights or PS5 are asserted.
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
from crps.translation import PrioritizedTranslator


class TestBackend:
    def __init__(self):
        self.calls = []
        self.lock = threading.Lock()
    def translate(self, english, game='default'):
        with self.lock:
            self.calls.append(english)
        return 'Gerçek model değil: test çevirisi'


class PrioritizedFreshnessTests(unittest.TestCase):
    def setUp(self):
        workspace=tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.memory=TranslationMemory(Path(workspace.name)/'cache.sqlite3')
        self.backup=TestBackend()
        self.statuses=[]
        self.translator=PrioritizedTranslator(self.memory, self.backup,
                                              on_status=self.statuses.append)
        self.bus=EventBus()
        self.engine=CaptionEngine(self.translator,self.memory,self.bus.send,
                                  worker_count=1,max_age_ms=800,
                                  on_status=self.statuses.append)
        self.addCleanup(self.engine.close)

    def delayed_old_sql(self):
        entered=threading.Event()
        released=threading.Event()
        original=self.memory.find
        calls=[]
        def slow(english,game='default'):
            calls.append(english)
            if english=='Old dialogue':
                entered.set()
                if not released.wait(2):
                    raise AssertionError('Test did not release DB')
            return original(english,game)
        return entered,released,slow,calls

    def wait_show(self):
        deadline=time.monotonic()+1.6
        while time.monotonic()<deadline:
            with self.bus._condition:
                evt=self.bus._latest
                if evt and evt.kind=='show':return evt
            time.sleep(.004)
        self.fail('Fresh translated show never appeared')

    def test_superseded_old_sql_does_not_start_backup_model(self):
        entered,released,lookup,_=self.delayed_old_sql()
        with patch.object(self.memory,'find',side_effect=lookup):
            self.engine.on_text('Old dialogue')
            self.assertTrue(entered.wait(.8))
            self.engine.on_text('New dialogue')
            released.set()
            self.assertEqual(self.wait_show().source_seq,2)
            self.assertEqual(self.backup.calls,['New dialogue'])

    def test_expired_old_sql_does_not_start_backup_model(self):
        entered,released,lookup,_=self.delayed_old_sql()
        with patch.object(self.memory,'find',side_effect=lookup):
            self.engine.on_text('Old dialogue')
            self.assertTrue(entered.wait(.8))
            time.sleep(.83)
            released.set()
            deadline=time.monotonic()+.5
            while self.engine.stats().expired==0 and time.monotonic()<deadline:
                time.sleep(.004)
            self.assertGreater(self.engine.stats().expired,0)
            self.assertFalse(self.backup.calls)

    def test_current_line_has_only_one_cold_lookup(self):
        original=self.memory.find
        seen=[]
        def counting(english,game='default'):
            seen.append((english,threading.current_thread().name))
            return original(english,game)
        with patch.object(self.memory,'find',side_effect=counting):
            self.engine.on_text('Current conversation')
            self.wait_show()
        self.assertEqual([c[0] for c in seen],['Current conversation'])
        self.assertEqual(self.backup.calls,['Current conversation'])
        self.assertTrue(seen[0][1].startswith('crps-translation-'))

    def test_manual_precedence_survives_one_lookup(self):
        self.memory.add('Pick it up!', 'Al şunu!',game='default')
        self.memory._hot.clear()
        self.engine.on_text('Pick it up!')
        self.assertEqual(self.wait_show().text,'Al şunu!')
        self.assertEqual(self.backup.calls,[])

    def test_cache_failure_does_not_disable_healthy_model(self):
        with patch.object(self.translator,'find_cached',side_effect=RuntimeError('sqlite busy')):
            self.engine.on_text('Go now!')
            self.assertEqual(self.wait_show().text,'Gerçek model değil: test çevirisi')
        self.assertEqual(self.backup.calls,['Go now!'])
        self.assertTrue(any('sqlite busy' in x for x in self.statuses))


if __name__=='__main__':unittest.main()
