"""Live hybrid scheduling and safety tests; models are deliberate local fakes."""
import tempfile
import threading
import time
import unittest
from pathlib import Path

from crps.engine import CaptionEngine
from crps.lan import EventBus
from crps.memory import TranslationMemory
from crps.translation import (PrioritizedTranslator, QuietHybridTranslator,
                              valid_refinement)


def wait_until(predicate, timeout=1.5):
    stop = time.monotonic() + timeout
    while time.monotonic() < stop:
        if predicate():
            return True
        time.sleep(0.008)
    return predicate()


class FastFake:
    cache_id = 'fake-marian-v1'
    def __init__(self):
        self.calls = []

    def translate(self, english, game='default'):
        self.calls.append((english, game))
        return {'Come here!': 'Buraya gel!', 'Find the 3 keys!': '3 anahtarı bul!',
                'Get out!': 'Çık dışarı!', 'Wait!': 'Bekle!'}.get(english, 'Diyalog')


class QualityFake:
    cache_id = 'fake-llm-v1'
    def __init__(self, answer='Hemen buraya gel!'):
        self.answer = answer
        self.started = threading.Event()
        self.gate = threading.Event()
        self.gate.set()
        self.calls = []

    def refine(self, english, base, game='default'):
        self.calls.append((english, base, game))
        self.started.set()
        self.gate.wait(1.0)
        return self.answer


class HybridTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.mem = TranslationMemory(Path(self.temp.name)/'db')
        self.fast = FastFake()
        self.quality = QualityFake()
        self.hybrid = QuietHybridTranslator(self.fast, self.quality, self.mem, quiet_s=.07)
        self.wrapper = PrioritizedTranslator(self.mem, self.hybrid)

    def tearDown(self):
        # A wrapper can have an asynchronous machine-cache writer even after
        # the idle-quality worker has stopped. Flush BOTH before deleting the
        # SQLite directory to avoid a racy late WAL/shm file creation.
        self.wrapper.close()  # also closes its active hybrid backend
        self.temp.cleanup()

    def test_first_translation_never_waits_for_local_llm(self):
        self.quality.gate.clear()
        start = time.monotonic()
        first = self.wrapper.translate('Come here!', 'game-a')
        self.assertEqual(first, 'Buraya gel!')
        self.assertLess(time.monotonic()-start, .20)
        self.assertTrue(self.quality.started.wait(.6))
        self.assertEqual(self.wrapper.find_cached('Come here!', 'game-a'), 'Buraya gel!')
        self.quality.gate.set()
        self.assertTrue(wait_until(lambda: self.hybrid.find_refinement('Come here!', 'game-a') is not None))
        self.assertEqual(self.wrapper.find_cached('Come here!', 'game-a'), 'Hemen buraya gel!')
        self.assertEqual(len(self.fast.calls), 1)

    def test_user_correction_beats_both_machine_caches(self):
        self.wrapper.translate('Come here!', 'game-a')
        self.assertTrue(wait_until(lambda: self.hybrid.find_refinement('Come here!', 'game-a') is not None))
        self.mem.add('Come here!', 'Buraya!', 'game-a')
        self.assertEqual(self.wrapper.find_cached('Come here!', 'game-a'), 'Buraya!')

    def test_never_publish_quality_after_old_dialogue(self):
        self.quality.gate.clear()
        bus = EventBus()
        eng = CaptionEngine(self.wrapper, self.mem, bus.send, worker_count=2)
        bus.reset_session(eng.session)
        try:
            eng.on_text('Come here!')
            self.assertTrue(wait_until(lambda: bus.poll(0, 0).get('event', {}).get('text') == 'Buraya gel!'))
            self.assertTrue(self.quality.started.wait(0.7))
            eng.on_text('Get out!')
            self.assertTrue(wait_until(lambda: bus.poll(0, 0).get('event', {}).get('text') == 'Çık dışarı!'))
            self.quality.gate.set()
            self.assertTrue(wait_until(lambda: self.hybrid.find_refinement('Come here!', context=()) is not None))
            self.assertEqual(bus.poll(0, 0)['event']['text'], 'Çık dışarı!')
        finally:
            self.quality.gate.set()
            eng.close()

    def test_bounded_queue_discards_older_pending_quality_jobs(self):
        self.hybrid.close()
        self.hybrid = QuietHybridTranslator(self.fast, self.quality, self.mem,
                                            quiet_s=.3, max_pending=2)
        self.wrapper = PrioritizedTranslator(self.mem, self.hybrid)
        for line in ('one', 'two', 'three', 'four'):
            self.hybrid.notify_activity()
            self.wrapper.translate(line)
        self.assertTrue(self.hybrid._pending.keys() <= {('default', 'three'), ('default', 'four')})
        self.assertEqual(len(self.hybrid._pending), 2)

    def test_invalid_or_hallucinated_quality_never_overwrites_base(self):
        self.quality.answer = '99 anahtar bul!'
        self.wrapper.translate('Find the 3 keys!')
        self.assertTrue(self.quality.started.wait(.6))
        self.assertTrue(wait_until(lambda: len(self.hybrid._pending) == 0))
        time.sleep(.03)
        self.assertIsNone(self.hybrid.find_refinement('Find the 3 keys!'))
        self.assertEqual(self.wrapper.find_cached('Find the 3 keys!'), '3 anahtarı bul!')

    def test_quality_is_deferred_while_new_dialogue_arrives(self):
        self.wrapper.translate('Come here!')
        for _ in range(4):
            time.sleep(.025)
            self.hybrid.notify_activity()
        self.assertFalse(self.quality.started.is_set())
        self.assertTrue(self.quality.started.wait(.5))

    def test_validation_filters_number_changes_and_multiline(self):
        self.assertFalse(valid_refinement('Find the 3 keys!', '99 anahtar bul!', '3 anahtarı bul!'))
        self.assertFalse(valid_refinement('Come here!', 'İşte çeviri:\nGel!', 'Gel!'))
        self.assertFalse(valid_refinement('Come here!', 'Translation: Gel!', 'Gel!'))
        self.assertTrue(valid_refinement('Come here!', 'Hemen buraya gel!', 'Buraya gel!'))


if __name__ == '__main__': unittest.main()
