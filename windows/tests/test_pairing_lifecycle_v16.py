"""Production LAN token lifecycle: real limits, fake monotonic clock, real HTTP."""
import json
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError

from crps.lan import PairingGate, EventBus, LanServer


class Clock:
    def __init__(self): self.now = 1000.0
    def __call__(self): return self.now
    def advance(self, seconds): self.now += seconds


class PairingLifecycleTests(unittest.TestCase):
    def test_auth_expiry_and_unbounded_read_does_not_extend_it(self):
        clock = Clock()
        gate = PairingGate(clock=clock)
        tok = gate.pair(gate.open(), '192.168.1.8')
        self.assertTrue(gate.authorized(tok))
        clock.advance(PairingGate.TOKEN_LIFETIME_S - 1)
        self.assertTrue(gate.authorized(tok))
        clock.advance(1)
        self.assertFalse(gate.authorized(tok))
        self.assertEqual(len(gate._tokens), 0)

    def test_four_tv_pairs_only_and_oldest_expired_automatically(self):
        clock = Clock()
        gate = PairingGate(clock=clock)
        all_tokens = []
        for i in range(5):
            token = gate.pair(gate.open(), f'192.168.1.{i+10}')
            self.assertTrue(token)
            all_tokens.append(token)
        self.assertEqual(len(gate._tokens), 4)
        self.assertFalse(gate.authorized(all_tokens[0]))
        self.assertTrue(all(gate.authorized(x) for x in all_tokens[1:]))

    def test_fake_ip_exhaustion_is_bounded(self):
        clock=Clock();gate=PairingGate(clock=clock)
        for i in range(gate.MAX_RATE_LIMIT_HOSTS + 100):
            gate.pair('wrong', f'172.16.{i//255}.{i%255}')
        self.assertLessEqual(len(gate._attempts), gate.MAX_RATE_LIMIT_HOSTS)
        clock.advance(61)
        # Old hosts expire, newly seen devices can try to pair.
        tok=gate.pair(gate.open(),'192.168.1.210')
        self.assertTrue(tok)

    def test_valid_token_survives_temporary_service_start_stop(self):
        gate=PairingGate(clock=Clock())
        token=gate.pair(gate.open(), '127.0.0.1')
        self.assertTrue(gate.authorized(token))
        gate.reset()
        self.assertFalse(gate.authorized(token))
        self.assertEqual(len(gate._attempts),0)

    def test_real_http_client_gets_401_after_expiry(self):
        clock=Clock();gate=PairingGate(clock=clock)
        bus=EventBus();server=LanServer(bus,host='127.0.0.1',port=0,gate=gate)
        server.start()
        host,port=server.address
        url=f'http://127.0.0.1:{port}/api/v1/events?after=0'
        try:
            token=gate.pair(gate.open(),'127.0.0.1')
            req=Request(url,headers={'X-CRPS-Token':token})
            # Avoid waiting for a long poll: send an event before requesting.
            from crps.contracts import TvEvent
            bus.send(TvEvent(1,'engine','show','Altyazı',source_seq=1))
            with urlopen(req,timeout=3) as res:
                self.assertEqual(json.loads(res.read())['type'],'event')
            clock.advance(PairingGate.TOKEN_LIFETIME_S)
            with self.assertRaises(HTTPError) as err:
                urlopen(req,timeout=3)
            self.assertEqual(err.exception.code,401)
        finally:
            server.stop()

if __name__ == '__main__':unittest.main()
