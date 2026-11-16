"""v0.2 regression: rapid captions, model cache and Stop/Start TV sessions."""
import tempfile
import threading
import time
import unittest
from pathlib import Path
from crps.capture import SubtitleDebouncer
from crps.engine import CaptionEngine
from crps.lan import EventBus
from crps.contracts import TvEvent
from crps.memory import TranslationMemory
from crps.translation import PrioritizedTranslator


class DebounceTests(unittest.TestCase):
    def test_confident_two_word_line_is_emitted_on_first_frame(self):
        d = SubtitleDebouncer()
        self.assertEqual(d.observe("Wait for me!", .96, 10.0), ("text", "Wait for me!", 10.0))
        self.assertIsNone(d.observe("Wait for me!", .95, 10.15))
        self.assertEqual(d.observe("They're coming!", .95, 10.25),
                         ("text", "They're coming!", 10.25))

    def test_confident_complete_short_line_is_fast_but_uncertain_ocr_needs_second_read(self):
        d = SubtitleDebouncer()
        # v0.8: "No!" with strong OCR certainty is a complete utterance;
        # do not miss it waiting for a second 250ms frame. An uncertain
        # reading still takes two observations before publication.
        self.assertEqual(d.observe("No!", .99, 1.0), ("text", "No!", 1.0))
        self.assertIsNone(d.observe("No!", .99, 1.2))
        self.assertIsNone(d.observe("Follow them!", .60, 1.4))
        self.assertEqual(d.observe("Follow them!", .62, 1.6),
                         ("text", "Follow them!", 1.4))

    def test_single_ocr_blank_does_not_clear(self):
        d = SubtitleDebouncer()
        d.observe("Don't stop!", .96, 1.0)
        self.assertIsNone(d.observe("", .0, 1.1))
        self.assertIsNone(d.observe("Don't stop!", .95, 1.2))
        self.assertIsNone(d.observe("", .0, 1.4))
        self.assertIsNone(d.observe("", .0, 1.56))
        self.assertEqual(d.observe("", .0, 1.73)[0], "blank")

    def test_noisy_ocr_does_not_trigger_new_line(self):
        d = SubtitleDebouncer()
        d.observe("Move to cover!", .98, 1.0)
        self.assertIsNone(d.observe("M0ve to cover!", .55, 1.1))
        self.assertIsNone(d.observe("Move to cover!", .96, 1.2))
        self.assertIsNone(d.observe("M0ve to cover!", .55, 1.3))

    def test_bad_parameters_are_rejected(self):
        with self.assertRaises(ValueError): SubtitleDebouncer(stable_reads=0)
        with self.assertRaises(ValueError): SubtitleDebouncer(blank_grace_s=-.1)


class QuickPathTests(unittest.TestCase):
    def test_saved_dialogue_appears_before_slow_inference_finishes(self):
        class Blocked:
            def __init__(self):
                self.entered = threading.Event()
                self.release = threading.Event()
            def translate(self, text, game):
                self.entered.set()
                self.release.wait(3)
                return "Yavaş çeviri"
        with tempfile.TemporaryDirectory() as d:
            memory = TranslationMemory(Path(d)/"m.db")
            memory.add("They're coming!", "Geliyorlar!")
            blocked = Blocked()
            bus = EventBus()
            engine = CaptionEngine(PrioritizedTranslator(memory, blocked), memory, bus.send)
            try:
                engine.on_text("Unknown sentence")
                self.assertTrue(blocked.entered.wait(1))
                t0 = time.monotonic()
                seq = engine.on_text("They're coming!")
                self.assertLess(time.monotonic()-t0, .20)
                event = bus.poll(0, 0)["event"]
                self.assertEqual((event["kind"], event["text"], event["source_seq"]),
                                 ("show", "Geliyorlar!", seq))
                self.assertEqual(engine.stats().instant_shown, 1)
            finally:
                blocked.release.set()
                engine.close()

    def test_engine_cache_persists_separately_from_human_corrections(self):
        class DummyModel:
            cache_id = "model-A"
            def __init__(self): self.calls = 0
            def translate(self, text, game):
                self.calls += 1
                return "Makine karşılığı"
        with tempfile.TemporaryDirectory() as d:
            mem = TranslationMemory(Path(d)/"m.db")
            model = DummyModel()
            provider = PrioritizedTranslator(mem, model)
            self.assertEqual(provider.translate("We must leave!", "game1"), "Makine karşılığı")
            self.assertEqual(provider.find_cached("WE MUST LEAVE!", "game1"), "Makine karşılığı")
            self.assertEqual(provider.translate("We must leave!", "game1"), "Makine karşılığı")
            self.assertEqual(model.calls, 1)
            self.assertIsNone(PrioritizedTranslator(mem, None).find_cached("We must leave!", "game1"))
            mem.add("We must leave!", "Gitmeliyiz!", "game1")
            self.assertEqual(provider.find_cached("We must leave!", "game1"), "Gitmeliyiz!")
            self.assertIsNone(mem.find_machine("We must leave!", "game1", "model-B"))

    def test_same_english_other_game_does_not_reuse_generated_model_result(self):
        with tempfile.TemporaryDirectory() as d:
            mem = TranslationMemory(Path(d)/"m.db")
            mem.add_machine("Watch out!", "Dikkat!", "game-one", "modelA")
            self.assertIsNone(mem.find_machine("Watch out!", "game-two", "modelA"))


class GenerationTests(unittest.TestCase):
    def test_restart_accepts_source_sequence_one_again(self):
        bus = EventBus()
        bus.send(TvEvent(1,"ignored","show","OLD",source_seq=32))
        before = bus.session
        bus.reset_session()
        self.assertNotEqual(before, bus.session)
        bus.send(TvEvent(1,"ignored","show","NEW",source_seq=1))
        evt = bus.poll(0,0)["event"]
        self.assertEqual(evt["text"], "NEW")
        self.assertEqual(evt["source_seq"], 1)

    def test_long_poll_wakes_on_reset(self):
        bus = EventBus()
        result = []
        waiter = threading.Thread(target=lambda: result.append(bus.poll(0,3)))
        waiter.start()
        time.sleep(.05)
        bus.reset_session()
        waiter.join(1)
        self.assertFalse(waiter.is_alive())
        self.assertEqual(result[0]["type"], "reset")

    def test_old_cursor_asks_for_reset(self):
        bus = EventBus()
        for seq in range(1,10):
            bus.send(TvEvent(seq,"a","show","old",source_seq=seq))
        bus.reset_session()
        self.assertEqual(bus.poll(9,0)["type"], "reset")

if __name__ == "__main__": unittest.main()

class RePairTests(unittest.TestCase):
    def test_tv_pairing_remains_valid_on_same_windows_run(self):
        from crps.lan import PairingGate, LanServer
        gate = PairingGate()
        pin = gate.open()
        token = gate.pair(pin, "127.0.0.1")
        self.assertTrue(token)
        srv = LanServer(EventBus(), host="127.0.0.1", port=0, gate=gate)
        try:
            self.assertTrue(srv.gate.authorized(token))
            gate.reset()
            self.assertFalse(srv.gate.authorized(token))
        finally:
            srv.http.server_close()

class NetworkRestartTests(unittest.TestCase):
    def test_same_tv_token_receives_new_generation_after_server_restarts(self):
        import json
        from urllib.request import Request, urlopen
        from crps.lan import LanServer, PairingGate
        bus = EventBus()
        gate = PairingGate()
        srv = LanServer(bus, host="127.0.0.1", port=0, gate=gate)
        port = srv.address[1]
        srv.start()
        base = f"http://127.0.0.1:{port}"
        try:
            body = json.dumps({"pin": gate.open()}).encode("utf-8")
            with urlopen(Request(base+"/api/v1/pair", data=body,
                                 headers={"Content-Type":"application/json"}), timeout=3) as resp:
                token = json.loads(resp.read())["token"]
            bus.send(TvEvent(1,"a","show","önceki",source_seq=80))
            with urlopen(Request(base+"/api/v1/events?after=0",
                                 headers={"X-CRPS-Token":token}),timeout=3) as resp:
                old = json.loads(resp.read())["event"]
        finally:
            srv.stop()
        bus.reset_session()
        srv = LanServer(bus, host="127.0.0.1", port=port, gate=gate)
        srv.start()
        try:
            bus.send(TvEvent(1,"b","show","yeni",source_seq=1))
            with urlopen(Request(base+f"/api/v1/events?after={old['seq']}&session={old['session']}",
                                 headers={"X-CRPS-Token":token}),timeout=3) as resp:
                reset = json.loads(resp.read())
            self.assertEqual(reset["type"], "reset")
            with urlopen(Request(base+"/api/v1/events?after=0",
                                 headers={"X-CRPS-Token":token}),timeout=3) as resp:
                fresh = json.loads(resp.read())["event"]
            self.assertEqual((fresh["text"],fresh["source_seq"]), ("yeni",1))
        finally:
            srv.stop()

class WindowCaptureTests(unittest.TestCase):
    def test_title_matching_does_not_depend_on_specific_remote_play_brand(self):
        from crps.capture import WindowScreenSource
        self.assertTrue(WindowScreenSource.match_title("My Game Window - Stream", "game window"))
        self.assertFalse(WindowScreenSource.match_title("Some Other Program", "game window"))
        self.assertFalse(WindowScreenSource.match_title("Game Window", ""))

    def test_window_capture_is_explicitly_windows_only(self):
        import os
        from crps.capture import WindowScreenSource
        if os.name == "nt": self.skipTest("Host is Windows")
        with self.assertRaises(RuntimeError):
            WindowScreenSource("Test Window")._client_origin_and_size()
