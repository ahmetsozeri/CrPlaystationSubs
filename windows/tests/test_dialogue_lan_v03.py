"""Latest-first dialogue delivery across *real loopback HTTP*, model stub only."""
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from urllib.request import Request, urlopen

from crps.engine import CaptionEngine
from crps.lan import EventBus, PairingGate, LanServer
from crps.memory import TranslationMemory


class StalledOld:
    def __init__(self):
        self.started = threading.Event()
        self.finish = threading.Event()

    def translate(self, english, game="default"):
        if english == "Old dialogue":
            self.started.set()
            self.finish.wait(3)
            return "Önceki"
        return "Güncel"


class LiveLanTests(unittest.TestCase):
    def test_fast_new_result_wins_over_slow_old_result_over_authenticated_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            bus = EventBus()
            gate = PairingGate()
            server = LanServer(bus, host="127.0.0.1", port=0, gate=gate)
            server.start()
            translator = StalledOld()
            memory = TranslationMemory(Path(tmp) / "tr.sqlite3")
            engine = CaptionEngine(translator, memory, bus.send, worker_count=2)
            origin = "http://127.0.0.1:%s" % server.address[1]
            try:
                body = json.dumps({"pin": gate.open()}).encode("utf-8")
                with urlopen(Request(origin + "/api/v1/pair", data=body,
                                     headers={"Content-Type":"application/json"}), timeout=2) as response:
                    token = json.load(response)["token"]
                engine.on_text("Old dialogue")
                self.assertTrue(translator.started.wait(1))
                wanted_source = engine.on_text("New dialogue")
                final = None
                stop = time.monotonic() + 0.7
                while time.monotonic() < stop:
                    req = Request(origin + "/api/v1/events?after=0",
                                  headers={"X-CRPS-Token": token})
                    with urlopen(req, timeout=2) as response:
                        packet = json.load(response)
                    if packet.get("type") == "event" and packet["event"]["text"] == "Güncel":
                        final = packet["event"]
                        break
                    time.sleep(.008)
                self.assertIsNotNone(final, "New uncached translation was blocked")
                self.assertEqual(final["source_seq"], wanted_source)
                translator.finish.set()
                time.sleep(.08)
                req = Request(origin + "/api/v1/events?after=0",
                              headers={"X-CRPS-Token": token})
                with urlopen(req, timeout=2) as response:
                    last = json.load(response)["event"]
                self.assertEqual(last["text"], "Güncel")
            finally:
                translator.finish.set()
                engine.close()
                server.stop()


if __name__ == '__main__': unittest.main()
