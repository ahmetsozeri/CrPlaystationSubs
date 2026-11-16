"""TV client acceptance telemetry over real localhost HTTP; not HDMI hardware."""
import json
import threading
import time
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from crps.lan import EventBus, LanServer
from crps.contracts import TvEvent


class TestDeliveryAck(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.server = LanServer(self.bus, '127.0.0.1', 0)
        self.server.start()
        self.url = f'http://127.0.0.1:{self.server.address[1]}'
        self.token = self._request('/api/v1/pair', {'pin': self.server.gate.open()})['token']

    def tearDown(self):
        self.server.stop()

    def _request(self, path, post=None, token=None):
        data = None if post is None else json.dumps(post).encode('utf-8')
        req = Request(self.url + path, data=data, headers={
            'X-CRPS-Token': getattr(self, 'token', '') if token is None else token,
            'Content-Type': 'application/json'})
        with urlopen(req, timeout=3) as response:
            return json.load(response)

    def _show(self):
        self.bus.send(TvEvent(1, 'native-engine', 'show', 'Geliyorum!', source_seq=1))
        return self._request('/api/v1/events?after=0')['event']

    def test_ack_measures_client_acceptance_not_fake_display(self):
        event = self._show()
        self.assertEqual(self.bus.delivery_stats().acknowledged, 0)
        result = self._request('/api/v1/ack', {'session': event['session'], 'seq': event['seq']})
        self.assertTrue(result['accepted'])
        stats = self.bus.delivery_stats()
        self.assertEqual(stats.acknowledged, 1)
        self.assertGreaterEqual(stats.p95_ms, 0)
        self.assertEqual(stats.mean_ms, stats.last_ms)

    def test_only_show_events_are_recorded_and_ack_is_single_use(self):
        event = self._show()
        data = {'session': event['session'], 'seq': event['seq']}
        self.assertTrue(self._request('/api/v1/ack', data)['accepted'])
        self.assertFalse(self._request('/api/v1/ack', data)['accepted'])
        self.bus.send(TvEvent(2, 'native-engine', 'clear', source_seq=2))
        clear = self._request('/api/v1/events?after=1')['event']
        self.assertFalse(self._request('/api/v1/ack', {'session': clear['session'], 'seq': clear['seq']})['accepted'])
        self.assertEqual(self.bus.delivery_stats().acknowledged, 1)

    def test_old_session_ack_cannot_contaminate_new_session(self):
        event = self._show()
        self.bus.reset_session('new-engine')
        self.assertFalse(self._request('/api/v1/ack',
                                       {'session': event['session'], 'seq': event['seq']})['accepted'])
        self.assertEqual(self.bus.delivery_stats().acknowledged, 0)
        self.bus.send(TvEvent(1, 'new-engine', 'show', 'Yeni!', source_seq=1))
        result = self._request('/api/v1/events?after=0')['event']
        self.assertTrue(self._request('/api/v1/ack',
                                      {'session': result['session'], 'seq': result['seq']})['accepted'])

    def test_ack_requires_pairing_and_strict_payload(self):
        event = self._show()
        with self.assertRaises(HTTPError) as error:
            self._request('/api/v1/ack', {'session': event['session'], 'seq': 1}, token='invalid')
        self.assertEqual(error.exception.code, 401)
        for bad in [
            {'session': 'zz' * 16, 'seq': 1},
            {'session': event['session'], 'seq': True},
            {'session': event['session'], 'seq': -2},
            {'session': event['session'], 'seq': '1'},
        ]:
            with self.subTest(bad=bad):
                with self.assertRaises(HTTPError) as err:
                    self._request('/api/v1/ack', bad)
                self.assertEqual(err.exception.code, 400)
        self.assertEqual(self.bus.delivery_stats().acknowledged, 0)

    def test_rapid_ack_queue_is_bounded_and_does_not_delay_subtitles(self):
        for i in range(1, 301):
            self.bus.send(TvEvent(i, 'native-engine', 'show', f'{i}', source_seq=i))
        self.assertLessEqual(len(self.bus._pending_show_acks), 128)
        latest = self._request('/api/v1/events?after=0')['event']
        self.assertEqual(latest['text'], '300')
        self.assertTrue(self._request('/api/v1/ack',
                                      {'session': latest['session'], 'seq': latest['seq']})['accepted'])

if __name__ == '__main__':
    unittest.main()
