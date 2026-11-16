"""Regression for the race where late CLEAR erased a newer SHOW."""
import unittest
from crps.contracts import TvEvent
from crps.lan import EventBus


class TestOrdering(unittest.TestCase):
    def test_delayed_clear_cannot_erase_newer_show_of_same_source(self):
        bus = EventBus()
        bus.reset_session('engineA')
        bus.send(TvEvent(2, 'engineA', 'show', 'Merhaba!', source_seq=1))
        bus.send(TvEvent(1, 'engineA', 'clear', source_seq=1))
        event = bus.poll(0, 0)['event']
        self.assertEqual(event['kind'], 'show')
        self.assertEqual(event['text'], 'Merhaba!')

    def test_old_origin_cannot_reappear_after_engine_restart(self):
        bus = EventBus()
        bus.reset_session('engineA')
        bus.send(TvEvent(1, 'engineA', 'show', 'OLD', source_seq=30))
        bus.reset_session('engineB')
        bus.send(TvEvent(2, 'engineA', 'show', 'STALE', source_seq=50))
        self.assertEqual(bus.poll(0,0)['type'], 'heartbeat')
        bus.send(TvEvent(1, 'engineB', 'show', 'NEW', source_seq=1))
        self.assertEqual(bus.poll(0,0)['event']['text'], 'NEW')

    def test_same_source_later_clear_remains_valid(self):
        bus = EventBus()
        bus.send(TvEvent(2, 'A', 'show', 'Hello', source_seq=3))
        bus.send(TvEvent(3, 'A', 'clear', source_seq=3))
        self.assertEqual(bus.poll(0,0)['event']['kind'], 'clear')

if __name__ == '__main__': unittest.main()
