#!/usr/bin/env python3
"""Inspect or change the local experiment; never changes an OS interface."""
import argparse
import json
import urllib.request
from turn_proxy import PROFILES

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('profile', choices=['status']+list(PROFILES))
parser.add_argument('--direction', choices=['up', 'down'], default='up')
args = parser.parse_args()
body = None if args.profile == 'status' else json.dumps({'profile': args.profile, 'direction': args.direction}).encode()
request = urllib.request.Request('http://127.0.0.1:3481/'+('status' if body is None else 'profile'), data=body, headers={'Content-Type': 'application/json'})
try:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=5) as response:
        print(json.dumps(json.load(response), ensure_ascii=False, indent=2))
except Exception as error:
    raise SystemExit(f'Control failed: {error}')
