"""Test real EventBus freshness with deterministic monotonic clock.

A LAN client receipt is *not* HDMI paint proof and must never certify an
already expired caption or a retired transport session.
"""
import unittest
from unittest.mock import patch
from crps.contracts import TvEvent
from crps.lan import EventBus

SESSION = 'f' * 32


class ExpiredReceiptTests(unittest.TestCase):
    @staticmethod
    def event(seq, hold_ms=500):
        return TvEvent(seq=seq, session=SESSION, kind='show', text='Merhaba',
                       source_seq=seq, hold_ms=hold_ms, created_epoch_ms=1)

    def test_receipt_before_show_expiry_is_accepted_once(self):
        with patch('crps.lan.time.monotonic', return_value=100.0):
            bus=EventBus(); bus.send(self.event(1))
            session=bus.session
        with patch('crps.lan.time.monotonic', return_value=100.25):
            self.assertTrue(bus.acknowledge(session, 1))
            self.assertTrue(bus.source_acknowledged(session, 1))
            self.assertFalse(bus.acknowledge(session, 1))

    def test_receipt_after_show_expiry_is_rejected(self):
        with patch('crps.lan.time.monotonic', return_value=100.0):
            bus=EventBus(); bus.send(self.event(1)); session=bus.session
        with patch('crps.lan.time.monotonic', return_value=100.501):
            self.assertFalse(bus.acknowledge(session, 1))
            self.assertFalse(bus.source_acknowledged(session, 1))
            self.assertEqual(bus.delivery_stats().acknowledged, 0)

    def test_old_session_receipt_is_rejected_after_reset(self):
        with patch('crps.lan.time.monotonic', return_value=100.0):
            bus=EventBus(); bus.send(self.event(1)); previous=bus.session
            bus.reset_session('e'*32)
            self.assertFalse(bus.acknowledge(previous, 1))

    def test_expired_ack_does_not_mask_a_new_caption_receipt(self):
        with patch('crps.lan.time.monotonic', return_value=100.0):
            bus=EventBus(); bus.send(self.event(1, hold_ms=100));session=bus.session
        with patch('crps.lan.time.monotonic', return_value=100.4):
            self.assertFalse(bus.acknowledge(session, 1))
            bus.send(self.event(2, hold_ms=1000))
        with patch('crps.lan.time.monotonic', return_value=100.5):
            self.assertTrue(bus.acknowledge(session, 2))
            self.assertTrue(bus.source_acknowledged(session, 2))
            self.assertFalse(bus.source_acknowledged(session, 1))

if __name__ == '__main__':unittest.main()
