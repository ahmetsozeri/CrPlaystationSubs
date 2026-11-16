"""Stop must retire history writer and other live resources, not leave daemon leaks."""
from __future__ import annotations
import unittest
from unittest.mock import MagicMock
from crps.gui import Application

class StopCleanupTests(unittest.TestCase):
    def test_stop_retires_all_live_components_in_dependency_order(self):
        app=Application.__new__(Application)
        order=[]
        def mock_part(name):
            component=MagicMock()
            component.stop.side_effect=lambda:order.append(name+'.stop')
            component.close.side_effect=lambda:order.append(name+'.close')
            return component
        app.monitor=mock_part('monitor')
        app.engine=mock_part('engine')
        app.history=mock_part('history')
        app.server=mock_part('server')
        app._start_generation=2
        app._starting=True
        app.status_var=MagicMock()
        app.pin_var=MagicMock()
        app._log=MagicMock()
        app.stop()
        self.assertEqual(order,['monitor.stop','engine.close','history.close','server.stop'])
        self.assertIsNone(app.monitor)
        self.assertIsNone(app.engine)
        self.assertIsNone(app.history)
        self.assertIsNone(app.server)
        self.assertFalse(app._starting)

    def test_double_stop_is_safe(self):
        app=Application.__new__(Application)
        app.monitor=app.engine=app.history=app.server=None
        app._start_generation=1
        app._starting=False
        app.status_var=MagicMock()
        app.pin_var=MagicMock()
        app._log=MagicMock()
        app.stop()
        app.stop()
        self.assertEqual(app._start_generation,3)
        app.status_var.set.assert_called_with('Durduruldu')

if __name__=='__main__':unittest.main()
