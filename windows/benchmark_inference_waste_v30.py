"""Reproducible evidence that expired subtitles do not waste model inference.

Uses real CaptionEngine, PrioritizedTranslator, TranslationMemory and a real
SQLite database, but injects a 280-ms DB wait and a counted TEST translator.
The test translator is NOT MarianMT, PS5 footage or a latency benchmark.
Run on both previous and updated source trees for a fair before/after check.
"""
from __future__ import annotations
import json
from pathlib import Path
import tempfile
import threading
import time

from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.lan import EventBus
from crps.translation import PrioritizedTranslator

class CountedSyntheticTranslation:
    def __init__(self):
        self.calls = 0
    def translate(self, text, game='default'):
        self.calls += 1
        return 'Test amaçlı Türkçe'


def run():
    with tempfile.TemporaryDirectory(prefix='crps-stale-translation-') as tmp:
        memory = TranslationMemory(Path(tmp) / 'memory.sqlite3')
        old_lookup = memory.find
        entered = threading.Event()
        finished = threading.Event()
        def slow_lookup(text, game='default'):
            entered.set()
            time.sleep(.28)
            finished.set()
            return old_lookup(text, game)
        memory.find = slow_lookup
        fake = CountedSyntheticTranslation()
        engine = CaptionEngine(PrioritizedTranslator(memory, fake), memory,
                               EventBus().send, max_age_ms=150,
                               worker_count=1)
        started = time.monotonic()
        try:
            engine.on_text('Where are they?')
            if not entered.wait(1):
                raise RuntimeError('Real SQLite lookup was not executed')
            if not finished.wait(2):
                raise RuntimeError('SQLite fixture did not complete')
            # The worker has to release the lookup and either infer or skip.
            time.sleep(.06)
            result = {'scenario': 'real_sqlite_and_engine_synthetic_280ms_delay',
                      'max_caption_age_ms': 150,
                      'slow_sqlite_ms': 280,
                      'model_calls_after_caption_expiry': fake.calls,
                      'elapsed_ms': round((time.monotonic()-started)*1000),
                      'real_neural_inference': False, 'real_ps5': False,
                      'real_hdmi_output': False}
            return result
        finally:
            engine.close()

if __name__ == '__main__':
    print(json.dumps(run(), indent=2, ensure_ascii=False))
