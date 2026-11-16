"""PS5 DDP parser and live local UDP loopback test, NOT a real console."""
import socket
import threading
import unittest
from crps.ps5_discovery import parse_status, find_ps5, DDP_SEARCH

REPLY = (b'HTTP/1.1 200 Ok\r\nhost-type:PS5\r\nhost-name:Test Console\r\n'
         b'system-version:14000039\r\n')

class TestPs5Discovery(unittest.TestCase):
    def test_parse_valid_ps5_status(self):
        obj = parse_status(REPLY, '192.168.1.50')
        self.assertEqual(obj.address,'192.168.1.50')
        self.assertEqual(obj.name,'Test Console')
        self.assertEqual(obj.status,'awake')

    def test_reject_non_ps5_and_invalid_packets(self):
        self.assertIsNone(parse_status(b'HTTP/1.1 200 Ok\r\nhost-type:PS4\r\n', '127.0.0.1'))
        self.assertIsNone(parse_status(REPLY + b'X'*5000, '127.0.0.1'))
        self.assertIsNone(parse_status(b'not a response', '127.0.0.1'))
        self.assertIsNone(parse_status(REPLY,'invalid'))

    def test_local_udp_discovery_roundtrip(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(('127.0.0.1',0))
            port = server.getsockname()[1]
            packets = []
            def serve():
                server.settimeout(2)
                try:
                    payload, addr = server.recvfrom(1024)
                    packets.append(payload)
                    server.sendto(REPLY,addr)
                except socket.timeout: pass
            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            found = find_ps5('127.0.0.1',.2,port)
            thread.join(timeout=2)
            self.assertIn(b'SRCH',packets[0])
            self.assertEqual(len(found),1)
            self.assertEqual(found[0].address,'127.0.0.1')

    def test_reject_public_network_scanning(self):
        with self.assertRaises(ValueError): find_ps5('8.8.8.8',.1)

if __name__ == '__main__': unittest.main()
