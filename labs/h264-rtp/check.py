"""Read only the two synthetic pcaps and the companion run_lab.py fixtures."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct


FRAME = 320*180*3//2


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def unpack_pcap(path):
    data = path.read_bytes()
    require(len(data) >= 24 and struct.unpack_from("<IHHIIII", data, 0)
            == (0xa1b2c3d4, 2, 4, 0, 0, 65535, 101), "unsupported synthetic pcap")
    i = 24
    packets = []
    while i < len(data):
        require(i+16 <= len(data), "truncated record header")
        secs, us, cap, wire = struct.unpack_from("<IIII", data, i)
        i += 16
        require(cap == wire and 41 <= cap <= 640 and i+cap <= len(data), "record size")
        require(secs*1000000+us == len(packets)*1000, "synthetic record spacing")
        ip = data[i:i+cap]
        i += cap
        require(ip[:2] == b"\x45\x00" and ip[9] == 17 and int.from_bytes(ip[2:4], "big") == cap,
                "IPv4 header")
        require(ip[12:20] == b"\x7f\x00\x00\x01"*2, "fixture is loopback")
        require(sum(struct.unpack("!10H", ip[:20])) % 65535 == 0, "bad IPv4 checksum")
        require(struct.unpack_from("!HHHH", ip, 20) == (50000, 50002, cap-20, 0), "UDP header")
        packets.append(ip[28:])
    return packets


def nals(path):
    parts = re.split(b"\x00{2,3}\x01", path.read_bytes())
    require(parts and not parts[0] and all(parts[1:]), "Annex B boundaries")
    return parts[1:]


def check(root):
    report = json.loads((root/"report.json").read_text(encoding="utf-8"))
    raw = (root/"source.yuv").read_bytes()
    require(len(raw) == 20*FRAME and hashlib.sha256(raw).hexdigest() == report["source_sha256"],
            "check the uncompressed input")
    packets = unpack_pcap(root/"normal-synthetic.pcap")
    damaged = unpack_pcap(root/"loss-synthetic.pcap")
    base = report["results"]["baseline"]["rtp"]
    lost = base["dropped_seq"] - 1000
    require(len(packets) == base["packets"] and 0 <= lost < len(packets), "packet count or gap")
    require(damaged == packets[:lost] + packets[lost+1:], "unexpected changes in loss group")
    inventory = json.loads((root/"packets.json").read_text(encoding="utf-8"))
    require(len(inventory) == len(packets), "wrong inventory length")
    units = nals(root/"baseline.h264")
    require(nals(root/"reassembled.h264") == units, "reassembled stream")
    index = 0
    au = -1
    offset = 0
    missing_unit = None
    for pos, (rtp, record) in enumerate(zip(packets, inventory)):
        require(rtp.hex() == record["rtp_hex"] and len(rtp) == record["rtp_bytes"],
                f"packet differs from inventory at {pos}")
        require(index < len(units), "unexpected extra unit")
        nal = units[index]
        kind = nal[0] & 31
        if offset == 0 and kind == 9:
            au += 1
        v, pm, seq, ts, ssrc = struct.unpack_from("!BBHII", rtp)
        require((v, pm & 127, seq, ts, ssrc) == (128, 96, 1000+pos, au*9000, 0x12345678),
                f"RTP header at {pos}")
        payload = rtp[12:]
        fragment = len(nal) > 600
        if not fragment:
            require(payload == nal and offset == 0, f"single NAL at {seq}")
            start = end = True
        else:
            start = offset == 0
            offset = max(1, offset)
            chunk = nal[offset:offset+598]
            offset += len(chunk)
            end = offset == len(nal)
            require(not (start and end) and payload[0] == (nal[0] & 224) + 28
                    and payload[1] == (128*start + 64*end + kind) and payload[2:] == chunk,
                    f"fragment at {seq}")
        marker = end and (index+1 == len(units) or units[index+1][0] & 31 == 9)
        require(bool(pm >> 7) == marker, f"marker at {seq}")
        for key, value in dict(seq=seq, au=au, timestamp=ts, nal_index=index, nal_type=kind,
                               fragmented=fragment, start=start, end=end, marker=marker).items():
            require(record[key] == value, f"{key} at {seq}")
        if pos == lost:
            require(au == 0 and kind == 5 and not start and not end, "expected middle of first IDR")
            missing_unit = index
        if end:
            index += 1
            offset = 0
    require(index == len(units) and au == 19 and missing_unit is not None, "incomplete inventory")
    require(nals(root/"damaged.h264") == units[:missing_unit] + units[missing_unit+1:],
            "incomplete unit must be removed as a whole")
    good = (root/"reassembled.yuv").read_bytes()
    after = (root/"damaged.yuv").read_bytes()
    require(len(good) == 20*FRAME, "expected 20 complete frames")
    require(after == good[10*FRAME:], "expected decoded bytes of frames 10..19 with this decoder")
    for label, yuv in (("reassembled", good), ("damaged", after)):
        require(base["decoded"][label] == {"returncode": 0, "frames": len(yuv)//FRAME, "bytes": len(yuv)},
                "check decode report")
    print(f"OK pcap {len(packets)} -> {len(damaged)} packets, dropped {lost+1000},"
          f" NAL {len(units)} -> {len(units)-1}, decoded 20 -> 10, bytes match 10..19")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path, help="one output directory made by run_lab.py")
    check(ap.parse_args().root)
