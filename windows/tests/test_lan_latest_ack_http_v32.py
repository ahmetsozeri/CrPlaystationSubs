"""Actual localhost authenticated server ACKs only currently eligible caption.

Tests use a real HTTP server socket and the production Windows EventBus;
this is still NOT confirmation of a physical Android HDMI overlay.
"""
import json
import unittest
from urllib.request import Request, urlopen
from crps.contracts import TvEvent
from crps.lan import EventBus, LanServer


class LatestHttpAckTests(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.server = LanServer(self.bus, '127.0.0.1', 0)
        self.server.start()
        self.base = f'http://127.0.0.1:{self.server.address[1]}'
        self.token = self.request('/api/v1/pair', {'pin': self.server.gate.open()})['token']

    def tearDown(self):
        self.server.stop()

    def request(self, path, body=None):
        data = None if body is None else json.dumps(body).encode('utf8')
        req = Request(self.base+path, data=data, headers={
            'Content-Type': 'application/json',
            'X-CRPS-Token': getattr(self, 'token', '')})
        with urlopen(req, timeout=3) as response:
            return json.load(response)

    def send(self, seq, kind='show', source_seq=None):
        self.bus.send(TvEvent(seq,'live-engine',kind,
                              'Merhaba' if kind=='show' else '',
                              seq if source_seq is None else source_seq,
                              4000))
        return {'session':self.bus.session,'seq':seq}

    def test_old_show_cannot_be_accepted_by_tv_after_clear(self):
        shown = self.send(1)
        received = self.request('/api/v1/events?after=0')['event']
        self.assertEqual(received['kind'],'show')
        self.send(2,'clear',source_seq=1)
        self.assertFalse(self.request('/api/v1/ack',shown)['accepted'])
        self.assertEqual(self.bus.delivery_stats().acknowledged,0)

    def test_old_show_ack_rejected_when_new_show_is_latest(self):
        first = self.send(1)
        second = self.send(2)
        self.assertFalse(self.request('/api/v1/ack',first)['accepted'])
        self.assertTrue(self.request('/api/v1/ack',second)['accepted'])
        self.assertEqual(self.bus.delivery_stats().acknowledged,1)

    def test_current_show_ack_is_still_accepted_via_real_http(self):
        latest=self.send(1)
        self.assertTrue(self.request('/api/v1/ack',latest)['accepted'])
        self.assertFalse(self.request('/api/v1/ack',latest)['accepted'])

if __name__=='__main__': unittest.main()
