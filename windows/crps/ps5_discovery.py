"""Independent PS5 LAN discovery using the public DDP status exchange.

This is discovery/status ONLY, not registration, credential handling, video
streaming or a Remote Play implementation. No third-party client source used.
No console modifications or account credentials are required.
"""
from __future__ import annotations
from dataclasses import dataclass
import ipaddress
import socket
import time

DDP_PS5_PORT = 9302
DDP_VERSION = '00030010'
# Standard console status query, not a secret/authenticated request.
DDP_SEARCH = (f'SRCH * HTTP/1.1\r\ndevice-discovery-protocol-version:{DDP_VERSION}\r\n\r\n').encode('ascii')


@dataclass(frozen=True)
class DiscoveredPS5:
    address: str
    name: str
    status: str
    system_version: str


def parse_status(payload: bytes, sender: str) -> DiscoveredPS5 | None:
    if not payload or len(payload) > 4096:
        return None
    try:
        ip = ipaddress.IPv4Address(sender)
        text = payload.rstrip(b'\x00').decode('utf-8', errors='strict')
    except (ValueError, UnicodeError, ipaddress.AddressValueError):
        return None
    lines = [part.strip() for part in text.replace('\r','').split('\n') if part.strip()]
    if not lines or not lines[0].startswith('HTTP/1.1 200'):
        return None
    props = {}
    for line in lines[1:]:
        if ':' in line:
            name, value = line.split(':', 1)
            props[name.strip().lower()] = value.strip()
    if props.get('host-type', '').upper() != 'PS5':
        return None
    raw_name = props.get('host-name', 'PS5')[:80]
    # Never render untrusted terminal escape/control bytes or HTML from UDP.
    safe_name = ''.join(ch for ch in raw_name if ch.isprintable()) or 'PS5'
    status = 'awake' if '200' in lines[0] else 'unknown'
    return DiscoveredPS5(str(ip), safe_name, status,
                         props.get('system-version', '')[:40])


def find_ps5(target: str = '255.255.255.255', timeout_s: float = 2,
             port: int = DDP_PS5_PORT) -> list[DiscoveredPS5]:
    """Send one discovery request on the user's LAN, collect PS5 responses.

    The destination must be private, loopback or a LAN broadcast. No scanning
    of internet IP ranges and no login/wake/control requests are sent.
    """
    ip = ipaddress.IPv4Address(target)
    if not (ip.is_private or ip.is_loopback or target == '255.255.255.255'):
        raise ValueError('PS5 discovery is restricted to private IPv4 networks')
    if not (0.1 <= timeout_s <= 5) or not (1 <= port <= 65535):
        raise ValueError('Invalid discovery timeout/port')
    found = {}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        udp.bind(('0.0.0.0', 0))
        udp.sendto(DDP_SEARCH, (target, port))
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            udp.settimeout(max(0.001, deadline - time.monotonic()))
            try:
                payload, (sender, _) = udp.recvfrom(4097)
            except socket.timeout:
                break
            result = parse_status(payload, sender)
            if result:
                found[result.address] = result
    return sorted(found.values(), key=lambda x: x.address)
