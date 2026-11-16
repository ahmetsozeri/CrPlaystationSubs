"""Real localhost HTTP saturation: bounded long polls do not starve server."""
from concurrent.futures import ThreadPoolExecutor
from threading import Condition, Event
import json
import time
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError

from crps.lan import LanServer, PairingGate


class HeldBus:
    def __init__(self):
        self.gate = Condition()
        self.calls = 0
        self.release = Event()

    def poll(self, after, client_session=""):
        with self.gate:
            self.calls += 1
            self.gate.notify_all()
        self.release.wait(timeout=4)
        return {"v": 1, "type": "heartbeat", "session": "a" * 32, "seq": 0}


class PollLimitTests(unittest.TestCase):
    def test_ninth_poll_rejected_without_exhausting_server(self):
        bus=HeldBus()
        srv=LanServer(bus,host='127.0.0.1',port=0)
        srv.start()
        token=srv.gate.pair(srv.gate.open(), '127.0.0.1')
        url=f'http://127.0.0.1:{srv.address[1]}/api/v1/events?after=0'
        def req():
            return json.load(urlopen(Request(url,headers={'X-CRPS-Token':token}),timeout=6))
        try:
            with ThreadPoolExecutor(max_workers=9) as pool:
                workers=[pool.submit(req) for _ in range(8)]
                with bus.gate:
                    deadline=time.monotonic()+2
                    while bus.calls < 8 and time.monotonic() < deadline:
                        bus.gate.wait(timeout=.05)
                self.assertEqual(bus.calls,8)
                started=time.monotonic()
                with self.assertRaises(HTTPError) as ctx:
                    req()
                self.assertEqual(ctx.exception.code,503)
                self.assertLess(time.monotonic()-started,1.0)
                self.assertEqual(json.loads(ctx.exception.read())['error'],'too_many_poll_clients')
                bus.release.set()
                self.assertTrue(all(job.result(timeout=2)['type']=='heartbeat' for job in workers))
        finally:
            bus.release.set()
            srv.stop()

if __name__=='__main__': unittest.main()
