#!/usr/bin/env python3
"""RFC 3550 binary SR/RR exercise with NACK/PLI examples. Python 3.9+."""
import argparse
import json
import struct
from pathlib import Path


def packet(pt, count, payload):
    if len(payload) % 4 or not 0 <= count <= 31:
        raise ValueError('RTCP payload must be word aligned')
    return struct.pack('!BBH', 0x80 | count, pt, len(payload)//4) + payload


def report_block(ssrc, fraction, lost, highest, jitter, lsr, dlsr):
    if not -(1 << 23) <= lost < (1 << 23) or not 0 <= fraction <= 255:
        raise ValueError('report loss field out of range')
    return (struct.pack('!IB', ssrc, fraction) + (lost & 0xFFFFFF).to_bytes(3, 'big')
            + struct.pack('!IIII', highest, jitter, lsr, dlsr))


def cname(ssrc, text):
    value = text.encode('ascii')
    if not 1 <= len(value) <= 255:
        raise ValueError('invalid CNAME')
    payload = struct.pack('!I', ssrc) + bytes([1, len(value)]) + value + b'\0'
    payload += b'\0' * (-len(payload) % 4)
    return packet(202, 1, payload)


def parse(data):
    results, pos = [], 0
    while pos < len(data):
        if len(data)-pos < 4:
            raise ValueError('truncated header')
        first, pt, length = struct.unpack_from('!BBH', data, pos)
        size = (length+1)*4
        if first >> 6 != 2 or first & 0x20 or size > len(data)-pos:
            raise ValueError('invalid version, unsupported padding or truncated packet')
        rc = first & 31
        raw = data[pos+4:pos+size]
        item = dict(packet_type=pt, count=rc, bytes=size)
        if pt in (200, 201):
            base = 24 if pt == 200 else 4
            if len(raw) != base+rc*24:
                raise ValueError('invalid SR/RR count or length')
            item['sender_ssrc'] = struct.unpack_from('!I', raw)[0]
            if pt == 200:
                item['sender_info'] = dict(zip(['ntp_seconds', 'ntp_fraction', 'rtp_timestamp', 'packet_count', 'octet_count'], struct.unpack_from('!IIIII', raw, 4)))
            item['reports'] = []
            for offset in range(base, len(raw), 24):
                ssrc, fraction = struct.unpack_from('!IB', raw, offset)
                lost = int.from_bytes(raw[offset+5:offset+8], 'big')
                if lost & 0x800000:
                    lost -= 1 << 24
                fields = struct.unpack_from('!IIII', raw, offset+8)
                item['reports'].append(dict(ssrc=ssrc, fraction_lost=fraction, cumulative_lost=lost,
                                           **dict(zip(['extended_highest_sequence', 'jitter', 'lsr', 'dlsr'], fields))))
        results.append(item)
        pos += size
    if not results:
        raise ValueError('empty input')
    return results


def rtt_ms(a, lsr, dlsr):
    if lsr == 0:
        return None
    delta = (a-lsr-dlsr) & 0xFFFFFFFF
    if delta >= 0x80000000:
        return None  # this simple sample cannot interpret the interval
    return delta*1000/65536


class FeedbackGate:
    def __init__(self):
        self.last = {}

    def allow(self, kind, ssrc, now_ms, sequence=None):
        # Teaching policy, not a protocol default or a complete loss-recovery strategy.
        interval = {'nack': 100, 'pli': 500}[kind]
        key = (kind, ssrc, sequence if kind == 'nack' else None)
        if key in self.last and now_ms-self.last[key] < interval:
            return False
        self.last[key] = now_ms
        return True


def main(directory):
    directory.mkdir(parents=True, exist_ok=False)
    source, receiver = 0x11223344, 0x55667788
    lsr, dlsr, a = 10*65536, 32768, 11*65536
    block = report_block(source, 12, 5, 1099, 480, lsr, dlsr)
    sr = packet(200, 0, struct.pack('!IIIIII', source, 10, 0, 480000, 100, 16000)) + cname(source, 'study-source')
    rr = packet(201, 1, struct.pack('!I', receiver)+block) + cname(receiver, 'study-receiver')
    nack = packet(205, 1, struct.pack('!IIHH', receiver, source, 1002, 0))
    pli = packet(206, 1, struct.pack('!II', receiver, source))
    for name, value in [('sr-compound.bin', sr), ('rr-compound.bin', rr), ('nack.bin', nack), ('pli.bin', pli)]:
        (directory/name).write_bytes(value)
    decoded = parse(rr)
    assert decoded[0]['reports'][0]['cumulative_lost'] == 5
    assert parse(packet(201, 1, struct.pack('!I', receiver)+report_block(source, 0, -1, 10, 0, 0, 0)))[0]['reports'][0]['cumulative_lost'] == -1
    for bad in [rr[:-1], b'\x40\xc9\0\x01'+rr[4:8], rr[:2]+b'\xff\xff'+rr[4:]]:
        try:
            parse(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input was accepted')
    # Transit deltas are expressed in the same 48 kHz clock units, not milliseconds.
    jitter = 0.0
    for delta in [0, 480, -480, 0]:
        jitter += (abs(delta)-jitter)/16
    gate = FeedbackGate()
    result = dict(parsed_sr=parse(sr), parsed_rr=decoded, rtt_ms=rtt_ms(a, lsr, dlsr),
                  jitter_clock_units=jitter, jitter_ms=jitter/48,
                  nack_allowed=[gate.allow('nack', source, t, 1002) for t in [0, 20, 100]],
                  pli_allowed=[gate.allow('pli', source, t) for t in [0, 100, 500]],
                  invalid_packets_rejected=3)
    (directory/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='new output directory')
    main(parser.parse_args().out)
