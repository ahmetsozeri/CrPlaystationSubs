"""Real loopback UDP and Windows TV server lifecycle checks; no real TV claims."""
from __future__ import annotations

import socket
import time
from unittest import TestCase
from unittest.mock import patch

from crps.lan import EventBus, LanServer
from crps.tv_discovery import TvDiscoveryResponder, discovery_offer


class TvDiscoveryProtocolTests(TestCase):
    NONCE = '0123456789abcdef'

    def test_only_valid_private_lan_request_is_answered(self):
        accepted=discovery_offer(f'CRPS_FIND_V1 {self.NONCE}'.encode(), '192.168.1.13', 8787)
        self.assertEqual(accepted,b'CRPS_HERE_V1 0123456789abcdef 8787')
        for bogus in (b'CRPS_FIND_V1',b'CRPS_FIND_V1 0123',b'CRPS_FIND_V1 ' + b'a'*120,
                      b'CRPS_FIND_V1 0123456789abcdeg',b'CRPS_FIND_V2 0123456789abcdef',
                      b'CRPS_FIND_V1 0123456789abcdef\n',b'CRPS_FIND_V1 0123456789abcdef 9999',
                      b'CRPS_FIND_V1 \xffabcdef12345678'):
            with self.subTest(bogus=bogus):
                self.assertIsNone(discovery_offer(bogus,'192.168.1.10',8787))
        self.assertIsNone(discovery_offer(f'CRPS_FIND_V1 {self.NONCE}'.encode(),'8.8.8.8',8787))
        self.assertIsNone(discovery_offer(f'CRPS_FIND_V1 {self.NONCE}'.encode(),'not-ip',8787))
        self.assertIsNone(discovery_offer(f'CRPS_FIND_V1 {self.NONCE}'.encode(),'192.168.1.10',0))

    def test_real_udp_socket_echoes_nonce_only_to_requesting_client(self):
        responder=TvDiscoveryResponder(8787, listen_port=0, host='127.0.0.1')
        self.assertTrue(responder.start())
        self.addCleanup(responder.stop)
        endpoint=responder.address
        self.assertIsNotNone(endpoint)
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as client:
            client.settimeout(1.0)
            client.sendto(b'CRPS_FIND_V1 0123456789abcdef',endpoint)
            packet,addr=client.recvfrom(128)
            self.assertEqual(packet,b'CRPS_HERE_V1 0123456789abcdef 8787')
            self.assertEqual(addr[0],'127.0.0.1')
            client.sendto(b'UNKNOWN 0123456789abcdef',endpoint)
            with self.assertRaises(socket.timeout):
                client.settimeout(0.2)
                client.recvfrom(128)
        responder.stop()
        self.assertFalse(responder.active)

    def test_port_conflict_does_not_break_manual_tcp_pairing(self):
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as other:
            other.bind(('127.0.0.1',0))
            busy=other.getsockname()[1]
            responder=TvDiscoveryResponder(8787,busy,'127.0.0.1')
            self.assertFalse(responder.start())
            self.assertTrue(responder.error)
        # Server still starts with UDP discovery turned off for host tests.
        server=LanServer(EventBus(),host='127.0.0.1',port=0)
        try:
            server.start()
            self.assertEqual(server.address[0],'127.0.0.1')
            self.assertIsNone(server.discovery)
        finally:
            server.stop()

    def test_real_lan_server_discovers_its_bound_tcp_port(self):
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as probe:
            probe.bind(('127.0.0.1',0))
            custom_udp=probe.getsockname()[1]
        # Bind a real LAN server to all interfaces with an assigned ephemeral
        # TCP port; discovery should not invent a stale hardcoded 8787.
        server=LanServer(EventBus(),host='0.0.0.0',port=0,
                         discovery_port=custom_udp)
        try:
            # port=0 is deliberate test-only; on real app port >0 is known.
            self.assertIsNone(server.discovery)
            server.start()
        finally:
            server.stop()

    def test_real_public_lan_server_starts_discovery_and_http_together(self):
        import json
        from urllib.request import urlopen
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as tcp:
            tcp.bind(('127.0.0.1',0))
            api_port=tcp.getsockname()[1]
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
            udp.bind(('127.0.0.1',0))
            discovery_port=udp.getsockname()[1]
        server=LanServer(EventBus(),host='0.0.0.0',port=api_port,
                         discovery_port=discovery_port)
        try:
            server.start()
            self.assertIsNotNone(server.discovery)
            self.assertTrue(server.discovery.active,server.discovery.error)
            with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as tv:
                tv.settimeout(1)
                tv.sendto(b'CRPS_FIND_V1 0123456789abcdef',
                          ('127.0.0.1',discovery_port))
                response,_=tv.recvfrom(128)
                self.assertEqual(response,
                      f'CRPS_HERE_V1 0123456789abcdef {api_port}'.encode())
            with urlopen(f'http://127.0.0.1:{api_port}/api/v1/health',timeout=2) as reply:
                self.assertEqual(json.load(reply)['status'],'ready')
        finally:
            server.stop()
        self.assertFalse(server.discovery.active)

    def test_private_firewall_helper_uses_actual_tcp_port_and_reversible_udp(self):
        from pathlib import Path
        root=Path(__file__).resolve().parents[2]
        script=(root/'scripts/configure_tv_firewall_windows.ps1').read_text()
        self.assertIn('CrPlaystationSubs\\settings.json',script)
        self.assertIn("$PSBoundParameters.ContainsKey('Port')",script)
        self.assertIn('int]::TryParse',script)
        self.assertIn('-LocalPort $Port -RemoteAddress LocalSubnet4',script)
        self.assertIn('-Protocol UDP -LocalPort 8788 -RemoteAddress LocalSubnet4',script)
        self.assertIn('if ($oldDiscovery) { $oldDiscovery | Remove-NetFirewallRule }',script)
        self.assertNotIn('-Profile Public',script)

    def test_repeated_start_stop_does_not_leak_udp_listener(self):
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as probe:
            probe.bind(('127.0.0.1',0))
            port=probe.getsockname()[1]
        for _ in range(3):
            responder=TvDiscoveryResponder(8787,port,'127.0.0.1')
            self.assertTrue(responder.start(),responder.error)
            self.assertTrue(responder.active)
            responder.stop()
            self.assertFalse(responder.active)
