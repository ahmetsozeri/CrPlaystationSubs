"""Actual HTTP socket regression for incomplete/slow local pairing messages."""
import json
import socket
import time
import unittest
from urllib.request import urlopen
from crps.lan import LanServer, EventBus


class LanFaultToleranceTests(unittest.TestCase):
    def setUp(self):
        self.api=LanServer(EventBus(),host='127.0.0.1',port=0)
        self.api.start()
        self.port=self.api.address[1]

    def tearDown(self):
        self.api.stop()

    def _raw(self,body,declared=None):
        data=body.encode('utf-8')
        claimed=len(data) if declared is None else declared
        with socket.create_connection(('127.0.0.1',self.port),timeout=3) as sock:
            sock.settimeout(3)
            sock.sendall((f'POST /api/v1/pair HTTP/1.1\r\nHost: localhost\r\n'
                          f'Content-Length: {claimed}\r\nConnection: close\r\n\r\n').encode()+data)
            sock.shutdown(socket.SHUT_WR)
            response=b''
            while True:
                chunk=sock.recv(4096)
                if not chunk:break
                response+=chunk
            return response

    def test_declared_longer_body_than_transmitted_is_rejected(self):
        response=self._raw('{"pin":"123456"}',200)
        self.assertIn(b'400 Bad Request',response)
        self.assertIn(b'invalid_payload',response)

    def test_malformed_post_does_not_terminate_server(self):
        result=self._raw('not-json')
        self.assertIn(b'400 Bad Request',result)
        with urlopen(f'http://127.0.0.1:{self.port}/api/v1/health',timeout=2) as reply:
            self.assertEqual(json.load(reply)['status'],'ready')

    def test_post_body_over_one_kilobyte_rejected_without_reading_payload(self):
        response=self._raw('{"pin":"123456"}',2000)
        self.assertIn(b'400 Bad Request',response)

    def test_pairing_still_works_after_bad_post(self):
        self._raw('broken')
        pin=self.api.gate.open()
        response=self._raw(json.dumps({'pin':pin}))
        self.assertIn(b'200 OK',response)
        self.assertIn(b'"token"',response)

if __name__=='__main__':unittest.main()
