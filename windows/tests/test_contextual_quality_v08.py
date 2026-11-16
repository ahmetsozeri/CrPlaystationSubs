"""Offline context for local quality pass; no real model inference."""
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from crps.memory import TranslationMemory
from crps.translation import QuietHybridTranslator, LocalOllamaTranslator, PrioritizedTranslator
from crps.engine import CaptionEngine
from crps.lan import EventBus

class Fast:
    cache_id='stub-fast-v08'
    def translate(self,en,game='default'):return 'Hızlı Türkçe.'

class Quality:
    cache_id='stub-quality-v08'
    def __init__(self):
        self.done=threading.Event()
        self.calls=[]
    def refine_with_context(self,en,base,game,history):
        self.calls.append((en,game,tuple(history)))
        self.done.set()
        return 'Doğal Türkçe.'

class ContextTests(unittest.TestCase):
    def test_previous_lines_only_and_game_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            mem=TranslationMemory(Path(td)/'db')
            quality=Quality()
            h=QuietHybridTranslator(Fast(),quality,mem,quiet_s=.02)
            try:
                for i in range(10):
                    h.translate(f'english line {i}', 'game-one')
                h.translate('other game text','game-two')
                self.assertTrue(quality.done.wait(1))
                end=time.monotonic()+1
                while not any(row[0]=='other game text' for row in quality.calls) and time.monotonic()<end:
                    time.sleep(.005)
                chosen=[x for x in quality.calls if x[0]=='other game text']
                self.assertTrue(chosen)
                self.assertEqual(chosen[-1][2],())
            finally:
                h.close()

    def test_context_order_and_bound_without_awaiting_quality_model(self):
        with tempfile.TemporaryDirectory() as td:
            mem=TranslationMemory(Path(td)/'db')
            quality=Quality()
            h=QuietHybridTranslator(Fast(),quality,mem,quiet_s=5)
            try:
                for i in range(8):
                    start=time.monotonic()
                    self.assertEqual(h.translate(f'line {i}','g'), 'Hızlı Türkçe.')
                    self.assertLess(time.monotonic()-start,.1)
                pending=h._pending[('g','line 7')]
                self.assertEqual(pending[3],tuple(f'line {i}' for i in range(1,7)))
                self.assertNotIn('line 7', pending[3])
            finally:h.close()

    def test_quality_cache_cannot_leak_across_different_dialogue_contexts(self):
        # One English phrase can mean different things in two scenes. A slow
        # post-editor's result must be stored under its captured predecessor
        # fingerprint rather than reused for every future occurrence.
        class SceneQuality:
            cache_id='scene-aware-fake'
            def refine_with_context(self, en, draft, game, history):
                return 'Sahne A çevirisi.' if not history else 'Sahne B çevirisi.'
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'db')
            h=QuietHybridTranslator(Fast(),SceneQuality(),memory,quiet_s=.01)
            try:
                self.assertEqual(h.translate('Follow me!','game'), 'Hızlı Türkçe.')
                deadline=time.monotonic()+1
                while h.find_refinement('Follow me!','game',context=()) is None and time.monotonic()<deadline:
                    time.sleep(.01)
                self.assertEqual(h.find_refinement('Follow me!','game',context=()),'Sahne A çevirisi.')
                h.translate('Wait for the others!','game')
                self.assertIsNone(h.find_refinement('Follow me!','game'))
                self.assertEqual(h.translate('Follow me!','game'), 'Hızlı Türkçe.')
                scene_b=('Follow me!','Wait for the others!')
                deadline=time.monotonic()+1
                while h.find_refinement('Follow me!','game',context=scene_b) is None and time.monotonic()<deadline:
                    time.sleep(.01)
                self.assertEqual(h.find_refinement('Follow me!','game',context=scene_b),'Sahne B çevirisi.')
                self.assertEqual(h.find_refinement('Follow me!','game',context=()),'Sahne A çevirisi.')
            finally:
                h.close()

    def test_manual_cached_dialogue_still_informs_following_qwen_context(self):
        with tempfile.TemporaryDirectory() as td:
            memory=TranslationMemory(Path(td)/'db')
            memory.add('Meet me at the shelter!', 'Sığınakta buluşalım!', 'game-a')
            quality=Quality()
            hybrid=QuietHybridTranslator(Fast(), quality, memory, quiet_s=2)
            wrapper=PrioritizedTranslator(memory, hybrid)
            bus=EventBus()
            engine=CaptionEngine(wrapper, memory, bus.send, game='game-a')
            bus.reset_session(engine.session)
            try:
                engine.on_text('Meet me at the shelter!')
                engine.on_text('Watch the gate!')
                deadline=time.monotonic()+1
                while ('game-a','watch the gate!') not in hybrid._pending and time.monotonic()<deadline:
                    time.sleep(.005)
                self.assertIn(('game-a','watch the gate!'), hybrid._pending)
                context=hybrid._pending[('game-a','watch the gate!')][3]
                self.assertEqual(context,('Meet me at the shelter!',))
            finally:
                engine.close()

    def test_ollama_context_serialized_as_data_not_instruction(self):
        model=LocalOllamaTranslator()
        captured=[]
        with patch.object(model,'_query',side_effect=lambda prompt: captured.append(prompt) or 'Tamam'):
            self.assertEqual(model.refine_with_context('Go now!', 'Şimdi git!', 'game',
                                ['Earlier character says wait', 'Look behind you!']), 'Tamam')
        self.assertIn('previous_english_lines',captured[0])
        self.assertIn('Earlier character says wait',captured[0])
        self.assertIn('Go now!',captured[0])
        self.assertNotIn('previous_english_lines: "',captured[0])

if __name__ == '__main__':unittest.main()
