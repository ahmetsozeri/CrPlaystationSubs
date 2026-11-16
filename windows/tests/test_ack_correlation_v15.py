"""Ack correlation cannot report unrelated captions as a TV probe success."""
import unittest
from crps.lan import EventBus
from crps.contracts import TvEvent


class ExactAckTests(unittest.TestCase):
    def test_other_subtitle_ack_does_not_report_test_probe_received(self):
        bus = EventBus()
        bus.send(TvEvent(1, 'engine', 'show', 'Normal altyazı', source_seq=1))
        session=bus.session
        self.assertTrue(bus.acknowledge(session, 1))
        self.assertTrue(bus.source_acknowledged(session, 1))
        bus.send(TvEvent(2, 'engine', 'show', 'TV testi', source_seq=2))
        self.assertFalse(bus.source_acknowledged(session, 2))
        self.assertTrue(bus.acknowledge(session, 2))
        self.assertTrue(bus.source_acknowledged(session, 2))

    def test_reset_discards_ack_and_late_session_receipts(self):
        bus=EventBus()
        bus.send(TvEvent(1,'old','show','Old',source_seq=1))
        old=bus.session
        self.assertTrue(bus.acknowledge(old, 1))
        bus.reset_session('new')
        self.assertFalse(bus.source_acknowledged(old, 1))
        self.assertFalse(bus.acknowledge(old, 1))
        self.assertFalse(bus.source_acknowledged(bus.session,1))
        bus.send(TvEvent(1,'new','show','New',source_seq=1))
        self.assertTrue(bus.acknowledge(bus.session,1))
        self.assertTrue(bus.source_acknowledged(bus.session,1))

    def test_delivered_ack_receipts_are_bounded(self):
        bus=EventBus()
        for i in range(1,301):
            bus.send(TvEvent(i,'engine','show',str(i),source_seq=i))
            bus.acknowledge(bus.session,i)
        self.assertLessEqual(len(bus._recent_source_acks),128)
        self.assertFalse(bus.source_acknowledged(bus.session,1))
        self.assertTrue(bus.source_acknowledged(bus.session,300))

if __name__=='__main__': unittest.main()
