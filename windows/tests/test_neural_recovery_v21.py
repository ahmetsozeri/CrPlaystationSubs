"""Actual production prioritization/backoff implementation, controlled neural fault simulator."""
from pathlib import Path
import tempfile
import threading
import time
import unittest

from crps.inference_backoff import InferenceBackoff
from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator, TranslationUnavailable
from crps.engine import CaptionEngine
from crps.lan import EventBus


class Clock:
    def __init__(self): self.now = 100.0
    def __call__(self): return self.now
    def advance(self, seconds): self.now += seconds


class FlakyNeural:
    cache_id = 'fixture-neural-not-a-real-model'
    def __init__(self, fail=3):
        self.calls = 0
        self.fail = fail
    def translate(self, english, game='default'):
        self.calls += 1
        if self.calls <= self.fail:
            raise RuntimeError('GPU driver temporarily unavailable')
        return 'Türkçe test karşılığı'


class RecoveryPolicyTests(unittest.TestCase):
    def test_bounded_failure_then_recovery(self):
        clock = Clock()
        gate = InferenceBackoff(clock=clock, failures_to_pause=3, cooldown_s=8)
        for i in range(2):
            self.assertTrue(gate.allow())
            self.assertFalse(gate.failure()[0])
        self.assertTrue(gate.allow())
        self.assertEqual(gate.failure(), (True, 8))
        self.assertFalse(gate.allow())
        clock.advance(7.9)
        self.assertFalse(gate.allow())
        clock.advance(.2)
        self.assertTrue(gate.allow())
        self.assertFalse(gate.allow(), 'other neural worker must not run a second probe')
        self.assertTrue(gate.success())
        self.assertTrue(gate.allow())
        self.assertFalse(gate.success())

    def test_repeated_probe_failure_doubles_with_cap(self):
        clock=Clock()
        gate=InferenceBackoff(failures_to_pause=1,cooldown_s=2,max_cooldown_s=5,clock=clock)
        gate.allow(); self.assertEqual(gate.failure(),(True,2))
        clock.advance(2.1);self.assertTrue(gate.allow())
        self.assertEqual(gate.failure(),(True,4))
        clock.advance(4.1);self.assertTrue(gate.allow())
        self.assertEqual(gate.failure(),(True,5))

    def test_failed_old_workers_do_not_reextend_open_gate(self):
        clock=Clock()
        gate=InferenceBackoff(failures_to_pause=1,cooldown_s=3,clock=clock)
        gate.allow();gate.failure()
        self.assertEqual(gate.failure(), (False,3))
        self.assertEqual(gate.seconds_until_probe, 3)

    def test_invalid_policy_cannot_run(self):
        with self.assertRaises(ValueError):InferenceBackoff(failures_to_pause=0)
        with self.assertRaises(ValueError):InferenceBackoff(cooldown_s=61,max_cooldown_s=30)

    def test_manual_translation_works_during_failed_neural_cooldown(self):
        clock=Clock()
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'dict.db')
            memory.add('Open the gate!', 'Kapıyı aç!', 'game')
            backend=FlakyNeural(fail=4)
            statuses=[]
            translator=PrioritizedTranslator(memory,backend,clock=clock,on_status=statuses.append)
            try:
                for i in range(3):
                    with self.assertRaisesRegex(RuntimeError,'temporarily unavailable'):
                        translator.translate(f'New {i}', 'game')
                self.assertEqual(len(statuses), 1)
                with self.assertRaisesRegex(TranslationUnavailable,'temporarily paused'):
                    translator.translate('New 4', 'game')
                self.assertEqual(backend.calls,3)
                self.assertEqual(translator.translate('Open the gate!','game'),'Kapıyı aç!')
                clock.advance(8.1)
                with self.assertRaises(RuntimeError): translator.translate('New 5','game')
                self.assertEqual(backend.calls,4)
                clock.advance(16.1)
                self.assertEqual(translator.translate('New 6','game'),'Türkçe test karşılığı')
                self.assertTrue(any('yeniden' in msg for msg in statuses))
            finally:
                translator.close()

    def test_engine_repeated_error_status_is_rate_limited(self):
        clock=Clock()
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'db.sqlite')
            bus=EventBus()
            messages=[]
            engine=CaptionEngine(FlakyNeural(fail=20),memory,bus.send,clock=clock,
                                 on_status=messages.append,worker_count=1)
            try:
                engine._log_translation_error(1,'disk gone')
                engine._log_translation_error(2,'disk gone')
                self.assertEqual(len(messages),1)
                clock.advance(6)
                engine._log_translation_error(3,'disk gone')
                self.assertEqual(len(messages),2)
                engine._log_translation_error(4,'different error')
                self.assertEqual(len(messages),3)
            finally:engine.close()

    def test_no_neural_backup_does_not_fabricate_new_game_dialogue(self):
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'cache.db')
            translator=PrioritizedTranslator(memory,None)
            self.assertIsNone(translator.inference_backoff)
            with self.assertRaises(TranslationUnavailable):
                translator.translate('New untranslatable game line!')

if __name__=='__main__': unittest.main()
