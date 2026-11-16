"""Real SQLite -> translation memory -> queue -> HTTP -> TV protocol, no fakes."""
import json
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from crps.engine import CaptionEngine
from crps.lan import EventBus, LanServer
from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator

class TestIntegratedLocalSubtitle(unittest.TestCase):
    def test_turkish_reaches_tv_with_pairing(self):
        with tempfile.TemporaryDirectory() as directory:
            mem = TranslationMemory(Path(directory) / "memory.db")
            mem.add("They are coming!", "Geliyorlar!")
            bus = EventBus()
            server = LanServer(bus, "127.0.0.1", 0)
            server.start()
            engine = CaptionEngine(PrioritizedTranslator(mem, None), mem, bus.send, max_age_ms=1600)
            try:
                base = f"http://127.0.0.1:{server.address[1]}"
                payload = json.dumps({"pin": server.gate.open()}).encode()
                req = Request(base + "/api/v1/pair", data=payload,
                              headers={"Content-Type":"application/json"})
                with urlopen(req, timeout=4) as response:
                    token = json.loads(response.read())["token"]
                source_seq = engine.on_text("They are coming!")
                self.assertIsNotNone(source_seq)
                deadline = time.monotonic() + 2
                last = {}
                while time.monotonic() < deadline:
                    req = Request(base + "/api/v1/events?after=0",
                                  headers={"X-CRPS-Token":token})
                    with urlopen(req, timeout=4) as response:
                        result = json.loads(response.read())
                    last = result.get("event", {})
                    if last.get("kind") == "show": break
                    time.sleep(.02)
                self.assertEqual(last["text"], "Geliyorlar!")
                self.assertEqual(last["source_seq"], source_seq)
                self.assertEqual(mem.recent()[0]["status"], "shown")
            finally:
                engine.close()
                server.stop()
