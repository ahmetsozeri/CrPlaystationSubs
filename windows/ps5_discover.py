"""Optional PS5 discovery diagnostic; no Remote Play login is performed."""
import argparse
import json
from dataclasses import asdict
from crps.ps5_discovery import find_ps5


def main():
    p = argparse.ArgumentParser(description='CrPlaystationSubs LAN PS5 discovery (status only)')
    p.add_argument('--ip', default='255.255.255.255', help='PS5 IPv4 or LAN broadcast')
    p.add_argument('--timeout', type=float, default=2)
    args = p.parse_args()
    results = find_ps5(args.ip, args.timeout)
    print(json.dumps([asdict(x) for x in results], ensure_ascii=False, indent=2))
    if not results: print('No PS5 responded; check LAN and console status.')


if __name__ == '__main__': main()
