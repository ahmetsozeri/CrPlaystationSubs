"""Real EventBus and HTTP ACK: superseded subtitles cannot claim TV acceptance.

Android receipt means its UI handler accepted an event, *not* that the TV's
HDMI compositor rendered it. All tests run against real production transport.
"""
import unittest
from unittest.mock import patch
from crps.contracts import TvEvent
from crps.lan import EventBus

ENGINE = 'caption-generation-test'


def event(seq, kind='show', source=None):
    return TvEvent(seq, ENGINE, kind, 'Merhaba' if kind == 'show' else '',
                   source_seq=seq if source is None else source,
                   hold_ms=2000)


class SupersededReceiptTests(unittest.TestCase):
    def test_clear_cancels_show_receipt_even_before_ttl(self):
        with patch('crps.lan.time.monotonic', return_value=10.0):
            bus=EventBus(); bus.send(event(1)); session=bus.session
        with patch('crps.lan.time.monotonic', return_value=10.1):
            bus.send(event(2,'clear', source=1))
            self.assertFalse(bus.acknowledge(session, 1))
            self.assertFalse(bus.source_acknowledged(session, 1))
            self.assertEqual(bus.delivery_stats().acknowledged,0)

    def test_newer_show_cancels_older_show_receipt(self):
        with patch('crps.lan.time.monotonic',return_value=40.0):
            bus=EventBus();bus.send(event(1));session=bus.session
            bus.send(event(2))
        with patch('crps.lan.time.monotonic',return_value=40.05):
            self.assertFalse(bus.acknowledge(session,1))
            self.assertTrue(bus.acknowledge(session,2))
            self.assertEqual(bus.delivery_stats().acknowledged,1)

    def test_ordinary_current_caption_is_still_acknowledged(self):
        with patch('crps.lan.time.monotonic',return_value=1.0):
            bus=EventBus();bus.send(event(1));session=bus.session
        with patch('crps.lan.time.monotonic',return_value=1.13):
            self.assertTrue(bus.acknowledge(session,1))
            self.assertTrue(bus.source_acknowledged(session,1))

    def test_rejected_superseded_receipts_do_not_change_p95(self):
        with patch('crps.lan.time.monotonic',return_value=1.0):
            bus=EventBus();bus.send(event(1));session=bus.session
        with patch('crps.lan.time.monotonic',return_value=1.05):
            self.assertTrue(bus.acknowledge(session,1))
            bus.send(event(2))
            bus.send(event(3))
        with patch('crps.lan.time.monotonic',return_value=1.06):
            self.assertFalse(bus.acknowledge(session,2))
            self.assertTrue(bus.acknowledge(session,3))
        stats=bus.delivery_stats()
        self.assertEqual(stats.acknowledged,2)
        self.assertEqual(stats.p95_ms,50)

if __name__=='__main__':unittest.main()
