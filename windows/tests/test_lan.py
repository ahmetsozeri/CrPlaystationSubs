import json
import threading
import time
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from crps.lan import EventBus, LanServer, PairingGate
from crps.contracts import TvEvent

class TestLan(unittest.TestCase):
    def setUp(self):
        self.bus=EventBus()
        self.srv=LanServer(self.bus, host="127.0.0.1", port=0)
        self.srv.start()
        self.url=f"http://127.0.0.1:{self.srv.address[1]}"

    def tearDown(self): self.srv.stop()

    def request(self, path, token="", post=None):
        data=None if post is None else json.dumps(post).encode()
        request=Request(self.url+path,data=data,headers={"X-CRPS-Token":token,
                    "Content-Type":"application/json"})
        with urlopen(request,timeout=4) as response:
            return json.loads(response.read())

    def test_health(self):
        self.assertEqual(self.request("/api/v1/health")["v"],1)

    def test_unauthenticated_cannot_read_subtitles(self):
        with self.assertRaises(HTTPError) as context:
            self.request("/api/v1/events?after=0")
        self.assertEqual(context.exception.code,401)

    def test_pair_then_receive_turkish(self):
        pin=self.srv.gate.open()
        token=self.request("/api/v1/pair",post={"pin":pin})["token"]
        self.bus.send(TvEvent(1,"s","show","Beni bekle!", source_seq=1))
        result=self.request("/api/v1/events?after=0",token)
        self.assertEqual(result["event"]["text"],"Beni bekle!")
        self.assertEqual(result["event"]["v"],1)

    def test_pair_pin_one_use(self):
        pin=self.srv.gate.open()
        self.request("/api/v1/pair",post={"pin":pin})
        with self.assertRaises(HTTPError): self.request("/api/v1/pair",post={"pin":pin})

    def test_latest_only_in_fast_dialogues(self):
        token=self.request("/api/v1/pair",post={"pin":self.srv.gate.open()})["token"]
        for i in range(1,16):
            self.bus.send(TvEvent(i,"s","show",f"Diyalog {i}",source_seq=i))
        evt=self.request("/api/v1/events?after=0",token)["event"]
        self.assertEqual(evt["text"],"Diyalog 15")

    def test_long_poll_is_woken_by_event(self):
        token=self.request("/api/v1/pair",post={"pin":self.srv.gate.open()})["token"]
        got=[]
        thread=threading.Thread(target=lambda: got.append(self.request("/api/v1/events?after=0",token)))
        thread.start()
        time.sleep(.10)
        self.bus.send(TvEvent(1,"s","show","Merhaba",source_seq=1))
        thread.join(2)
        self.assertEqual(got[0]["event"]["text"],"Merhaba")

    def test_pair_rate_limit(self):
        gate=PairingGate()
        gate.open()
        for _ in range(5): self.assertIsNone(gate.pair("000000", "192.168.1.50") if gate._pin!="000000" else gate.pair("999999", "192.168.1.50"))
        self.assertIsNone(gate.pair(gate._pin, "192.168.1.50"))
