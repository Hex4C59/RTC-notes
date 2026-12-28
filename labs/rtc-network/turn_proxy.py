#!/usr/bin/env python3
"""Loopback-only TURN/UDP experiment. Python 3.9+, no administrator access."""
import argparse
import asyncio
import collections
import json
import random
import signal
import struct
import time
from pathlib import Path

PROFILES = {
    'baseline': (0, 0, 0, 0),
    'delay': (80, 0, 0, 0),
    'loss': (0, 0, 0.08, 0),
    'rate': (0, 0, 0, 60_000),
    'jitter': (80, 70, 0, 0),
    'blackhole': (0, 0, 1, 0),
}


def carried_data(data):
    """Recognize TURN envelopes, without inspecting the encrypted peer payload."""
    if len(data) < 4:
        return False
    kind, length = struct.unpack('!HH', data[:4])
    if 0x4000 <= kind <= 0x7FFF:
        return length <= len(data) - 4
    return (len(data) >= 20 and kind in (0x0016, 0x0017)
            and data[4:8] == b'\x21\x12\xa4\x42'
            and length == len(data) - 20 and length % 4 == 0)


class Upstream(asyncio.DatagramProtocol):
    def __init__(self, owner, client):
        self.owner, self.client = owner, client

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, addr):
        self.owner.transmit(data, self.client, 'down',
                            lambda payload: self.owner.transport.sendto(payload, self.client))

    def error_received(self, error):
        self.owner.record('udp_error', direction='down', error=type(error).__name__)


class Proxy(asyncio.DatagramProtocol):
    def __init__(self, log, seed):
        self.log, self.rng = log, random.Random(seed)
        self.profile, self.direction, self.generation = 'baseline', 'up', 0
        self.flows, self.creating, self.handles = {}, {}, set()
        self.slots = {}
        self.counts = collections.Counter()
        self.queued_bytes = 0
        self.datagram_id = 0
        self.started = time.monotonic()
        self.closing = False

    def record(self, kind, **fields):
        row = dict(kind=kind, monotonic_ms=round((time.monotonic()-self.started)*1000, 3),
                   profile=self.profile, generation=self.generation, **fields)
        self.log.write(json.dumps(row, separators=(',', ':'))+'\n')
        self.log.flush()

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, client):
        if client[0] != '127.0.0.1' or self.closing:
            return
        if client in self.flows:
            upstream = self.flows[client]
            self.transmit(data, client, 'up', upstream.sendto)
        elif client in self.creating:
            if len(self.creating[client]) < 32:
                self.creating[client].append(data)
        elif len(self.flows)+len(self.creating) < 8:
            self.creating[client] = [data]
            asyncio.create_task(self.make_flow(client))

    async def make_flow(self, client):
        try:
            transport, _ = await asyncio.get_running_loop().create_datagram_endpoint(
                lambda: Upstream(self, client), remote_addr=('127.0.0.1', 3478))
            if self.closing:
                transport.close()
                return
            self.flows[client] = transport
            self.record('flow_created', flow=list(self.flows).index(client)+1)
            for data in self.creating.pop(client, []):
                self.transmit(data, client, 'up', transport.sendto)
        except OSError as error:
            self.creating.pop(client, None)
            self.record('flow_error', error=type(error).__name__)

    def transmit(self, data, client, direction, send):
        self.datagram_id += 1
        datagram_id = self.datagram_id
        flow_id = list(self.flows).index(client)+1
        peer = carried_data(data)
        self.counts[direction+'_received'] += 1
        self.counts[direction+('_carried' if peer else '_control')] += 1
        affected = peer and direction == self.direction
        delay, jitter, loss, rate = PROFILES[self.profile] if affected else PROFILES['baseline']
        if self.rng.random() < loss:
            self.counts[direction+'_loss_drop'] += 1
            self.record('drop', datagram_id=datagram_id, flow=flow_id, direction=direction, reason='probability', bytes=len(data))
            return
        loop = asyncio.get_running_loop()
        arrived = loop.time()
        slot = max(arrived, self.slots.get((client, direction), arrived)) if rate else arrived
        serialization = len(data)*8/rate if rate else 0
        if rate and slot+serialization-arrived > 0.250:
            self.counts[direction+'_queue_drop'] += 1
            self.record('drop', datagram_id=datagram_id, flow=flow_id, direction=direction, reason='queue_limit', bytes=len(data))
            return
        if rate:
            self.slots[client, direction] = slot+serialization
        due = slot+serialization+max(0, delay+self.rng.uniform(-jitter, jitter))/1000
        if due <= arrived:
            send(data)
            self.counts[direction+'_forwarded'] += 1
            return
        self.queued_bytes += len(data)
        generation = self.generation
        handle = None
        def deliver():
            self.handles.discard(handle)
            self.queued_bytes -= len(data)
            if not self.closing:
                send(data)
                self.counts[direction+'_forwarded'] += 1
                self.record('forward', datagram_id=datagram_id, flow=flow_id, direction=direction, bytes=len(data),
                            admitted_generation=generation,
                            wait_ms=round((loop.time()-arrived)*1000, 3))
        handle = loop.call_at(due, deliver)
        self.handles.add(handle)

    def status(self):
        return dict(profile=self.profile, direction=self.direction, generation=self.generation,
                    parameters=dict(zip(['delay_ms', 'jitter_ms', 'loss_probability', 'payload_rate_bps'], PROFILES[self.profile])),
                    flows=len(self.flows), queued_datagrams=len(self.handles),
                    queued_bytes=self.queued_bytes, counts=dict(self.counts))

    async def http(self, reader, writer):
        status, body = 200, {}
        try:
            line = await asyncio.wait_for(reader.readline(), 3)
            if len(line) > 2048:
                raise ValueError('request too long')
            method, path, _ = line.decode('ascii').strip().split(' ')
            headers = {}
            for _ in range(30):
                line = await asyncio.wait_for(reader.readline(), 3)
                if line == b'\r\n':
                    break
                if not line or len(line) > 2048:
                    raise ValueError('invalid header')
                k, v = line.decode('ascii').split(':', 1)
                headers[k.lower()] = v.strip()
            else:
                raise ValueError('too many headers')
            # CLI controller only. Browser origins are deliberately not accepted.
            if 'origin' in headers or headers.get('host') not in ('127.0.0.1:3481', 'localhost:3481'):
                status, body = 403, {'error': 'use the loopback CLI controller'}
            elif method == 'GET' and path == '/status':
                body = self.status()
            elif method == 'POST' and path == '/profile':
                length = int(headers.get('content-length', '0'))
                if not 0 < length <= 256:
                    raise ValueError('invalid body length')
                value = json.loads(await asyncio.wait_for(reader.readexactly(length), 3))
                if (not isinstance(value, dict) or set(value) != {'profile', 'direction'}
                        or not isinstance(value['profile'], str) or not isinstance(value['direction'], str)
                        or value['profile'] not in PROFILES or value['direction'] not in ('up', 'down')):
                    raise ValueError('invalid profile or direction')
                self.profile, self.direction = value['profile'], value['direction']
                self.generation += 1
                # Old admitted packets retain their scheduled deadlines; no hidden flushing.
                self.slots.clear()
                self.record('profile_changed', direction=self.direction)
                body = self.status()
            else:
                status, body = 404, {'error': 'unknown endpoint'}
        except (ValueError, UnicodeError, asyncio.IncompleteReadError, asyncio.TimeoutError):
            status, body = 400, {'error': 'invalid request'}
        payload = json.dumps(body).encode()
        writer.write(f'HTTP/1.1 {status} Result\r\nContent-Type: application/json\r\nContent-Length: {len(payload)}\r\nConnection: close\r\n\r\n'.encode()+payload)
        try:
            await writer.drain()
        except ConnectionError:
            pass
        writer.close()
        await writer.wait_closed()

    def close(self):
        self.closing = True
        for handle in self.handles:
            handle.cancel()
        self.handles.clear()
        self.queued_bytes = 0
        for transport in self.flows.values():
            transport.close()
        self.transport.close()
        self.record('stopped', counts=dict(self.counts))


async def main(args):
    with args.log.open('x', encoding='utf-8') as log:
        proxy = Proxy(log, args.seed)
        loop = asyncio.get_running_loop()
        transport, _ = await loop.create_datagram_endpoint(lambda: proxy, local_addr=('127.0.0.1', 3480))
        try:
            server = await asyncio.start_server(proxy.http, '127.0.0.1', 3481, limit=4096)
            stopped = asyncio.Event()
            for sig in (signal.SIGINT, signal.SIGTERM):
                try:
                    loop.add_signal_handler(sig, stopped.set)
                except NotImplementedError:  # Windows event loops do not expose add_signal_handler.
                    signal.signal(sig, lambda *_: loop.call_soon_threadsafe(stopped.set))
            proxy.record('started', seed=args.seed)
            print('TURN proxy: UDP 127.0.0.1:3480 -> 127.0.0.1:3478; control: 127.0.0.1:3481', flush=True)
            async with server:
                await stopped.wait()
        finally:
            proxy.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log', required=True, type=Path, help='new NDJSON file; existing files are refused')
    parser.add_argument('--seed', type=int, default=20261013, help='random sequence seed, not a guarantee of identical browser traffic')
    try:
        asyncio.run(main(parser.parse_args()))
    except OSError as error:
        raise SystemExit(f'Cannot start proxy: {error}')
