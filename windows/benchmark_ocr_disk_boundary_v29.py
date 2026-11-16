"""Host-only reproducible comparison of direct-adapter OCR input latency.

Does NOT measure live PS5, Tesseract, real SQLite disk, translated quality or TV.
It puts a fixed 280ms disk-lock stand-in into TranslationMemory.find and
measures whether CaptionEngine.on_text waits for it. We do not mock the
CaptionEngine itself. Output is one JSON object for the source snapshot.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import threading
import time
from unittest.mock import patch
from crps.engine import CaptionEngine
from crps.memory import TranslationMemory
from crps.lan import EventBus

class RawAdapter:
    def translate(self, text, game='default'):
        return 'Test Türkçe cümlesi'

with TemporaryDirectory() as td:
    mem=TranslationMemory(Path(td)/'test.sqlite')
    original=mem.find
    calls=[]
    def cold(english,game='default'):
        calls.append(threading.current_thread().name)
        time.sleep(.28)
        return original(english,game)
    bus=EventBus()
    engine=CaptionEngine(RawAdapter(),mem,bus.send,max_age_ms=1800,game='test')
    with patch.object(mem,'find',side_effect=cold):
        t=time.monotonic()
        engine.on_text('We should leave now!')
        capture_latency_ms=round((time.monotonic()-t)*1000,2)
        deadline=time.monotonic()+2
        while time.monotonic()<deadline:
            if bus._latest is not None and bus._latest.kind=='show':break
            time.sleep(.005)
    result={'scenario':'280ms synthetic cold SQLite lookup with real CaptionEngine; NO real PS5/model',
            'version':__import__('crps').__version__,
            'ocr_on_text_ms':capture_latency_ms,
            'lookup_thread_names':calls,
            'show_event_created':bus._latest is not None and bus._latest.kind=='show',
            'neural_inference_tested':False,
            'physical_tv_tested':False}
    engine.close()
    print(json.dumps(result,ensure_ascii=False))
