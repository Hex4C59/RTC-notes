"""FFmpeg 8.1/libx264 teaching lab: real bitstream, offline RTP and synthetic pcap.
Not a WebRTC transport, live capture, SRTP decryptor or general depacketizer.
"""
import argparse
import collections
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

WIDTH, HEIGHT, FPS, FRAMES = 320, 180, 10, 20
PAYLOAD_MAX = 600
FRAME_BYTES = WIDTH * HEIGHT * 3 // 2


def nals(data):
    starts = list(re.finditer(b"\x00\x00(?:\x00)?\x01", data))
    if not starts or starts[0].start() != 0:
        raise ValueError("fixture must start with an Annex B start code")
    units = [data[m.end():starts[i+1].start() if i+1 < len(starts) else len(data)] for i, m in enumerate(starts)]
    if any(not n or n[0] & 0x80 for n in units):
        raise ValueError("empty NAL or forbidden_zero_bit set")
    return units


def access_units(units):
    groups = []
    for n in units:
        if n[0] & 31 == 9:
            groups.append([])
        if not groups:
            raise ValueError("this fixture requires AUD before each access unit")
        groups[-1].append(n)
    if len(groups) != FRAMES:
        raise ValueError("unexpected number of AUD-delimited access units")
    return groups


def packetize(groups):
    packets, seq, nal_index = [], 1000, 0
    for au, group in enumerate(groups):
        for j, n in enumerate(group):
            if len(n) <= PAYLOAD_MAX:
                pieces = [(n, True, True)]
            else:
                body = n[1:]
                chunks = [body[k:k+PAYLOAD_MAX-2] for k in range(0, len(body), PAYLOAD_MAX-2)]
                pieces = []
                for k, chunk in enumerate(chunks):
                    start, end = k == 0, k == len(chunks)-1
                    payload = bytes([(n[0] & 0xe0) | 28, (n[0] & 31) | (128 if start else 0) | (64 if end else 0)]) + chunk
                    pieces.append((payload, start, end))
            for k, (payload, start, end) in enumerate(pieces):
                marker = j == len(group)-1 and k == len(pieces)-1
                timestamp = au * (90000 // FPS)
                header = struct.pack("!BBHII", 0x80, 96 | (128 if marker else 0), seq, timestamp, 0x12345678)
                packets.append({"seq": seq, "timestamp": timestamp, "marker": marker, "au": au,
                                "nal_index": nal_index, "nal_type": n[0] & 31, "start": start, "end": end,
                                "fragmented": len(pieces) > 1, "rtp": header + payload})
                seq = (seq+1) & 0xffff
            nal_index += 1
    return packets


def reassemble(packets):
    result, active, rejects = [], None, 0
    for packet in packets:
        data = packet["rtp"]
        if len(data) < 13 or data[0] != 0x80 or data[1] & 127 != 96:
            raise ValueError("unsupported fixture RTP header")
        seq, timestamp = struct.unpack("!HI", data[2:8])
        payload = data[12:]
        kind = payload[0] & 31
        if 1 <= kind <= 23:
            if active:
                rejects += 1
                active = None
            result.append(payload)
        elif kind == 28:
            if len(payload) < 3 or payload[1] & 32:
                raise ValueError("invalid FU-A fixture")
            start, end = bool(payload[1] & 128), bool(payload[1] & 64)
            header = (payload[0] & 0xe0) | (payload[1] & 31)
            if start and end:
                raise ValueError("FU-A cannot set start and end together")
            if start:
                if active:
                    rejects += 1
                active = {"timestamp": timestamp, "next_seq": (seq+1) & 0xffff,
                          "header": header, "data": bytearray([header]) + payload[2:]}
            elif active and active["timestamp"] == timestamp and active["header"] == header and active["next_seq"] == seq:
                active["data"].extend(payload[2:])
                active["next_seq"] = (seq+1) & 0xffff
                if end:
                    result.append(bytes(active["data"]))
                    active = None
            else:
                # After a gap, abandon the whole incomplete NAL. Later tail
                # fragments cannot establish a new NAL without a start.
                if active:
                    rejects += 1
                active = None
        else:
            raise ValueError("only single NAL and FU-A are supported")
    if active:
        rejects += 1
    return result, rejects


def checksum(data):
    if len(data) % 2:
        data += b"\0"
    total = sum(struct.unpack("!" + "H" * (len(data)//2), data))
    while total >> 16:
        total = (total & 65535) + (total >> 16)
    return (~total) & 65535


def write_synthetic_pcap(path, packets):
    # DLT_RAW 101: records contain IPv4, not Ethernet. Timestamps are made-up
    # 1 ms spacing from Unix epoch 0, and are NOT captured send/arrival times.
    with path.open("xb") as f:
        f.write(struct.pack("<IHHIIII", 0xa1b2c3d4, 2, 4, 0, 0, 65535, 101))
        for i, packet in enumerate(packets):
            rtp = packet["rtp"]
            udp = struct.pack("!HHHH", 50000, 50002, 8+len(rtp), 0) + rtp
            ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20+len(udp), i & 65535, 0, 64, 17, 0,
                             b"\x7f\0\0\1", b"\x7f\0\0\1")
            ip = ip[:10] + struct.pack("!H", checksum(ip)) + ip[12:]
            wire = ip + udp
            f.write(struct.pack("<IIII", i//1000, (i%1000)*1000, len(wire), len(wire)))
            f.write(wire)


def command(args, log, allow_failure=False):
    result = subprocess.run(args, capture_output=True, text=True)
    log.append({"command": args, "returncode": result.returncode})
    if result.returncode and not allow_failure:
        raise RuntimeError(result.stderr[-3000:])
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, help="new directory; default: private temporary directory")
    args = ap.parse_args()
    for tool in ["ffmpeg", "ffprobe"]:
        if not shutil.which(tool):
            ap.error("missing tool: " + tool)
    out = args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix="rtc-h264-"))
    if args.output:
        out.mkdir(parents=True, exist_ok=False)
    logs = []
    version = command(["ffmpeg", "-version"], logs).stdout.splitlines()[0]
    source = out / "source.yuv"
    command(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n", "-f", "lavfi", "-i",
             "testsrc2=size=320x180:rate=10", "-frames:v", "20", "-pix_fmt", "yuv420p", "-f", "rawvideo", str(source)], logs)
    if source.stat().st_size != FRAME_BYTES * FRAMES:
        raise RuntimeError("raw source length mismatch")
    results = {}
    for name, bitrate, gop in [("baseline", 120000, 10), ("lower_rate", 60000, 10), ("shorter_gop", 120000, 5)]:
        path = out / (name + ".h264")
        encode = ["ffmpeg", "-hide_banner", "-loglevel", "info", "-nostdin", "-n", "-f", "rawvideo", "-pixel_format", "yuv420p",
                  "-video_size", "320x180", "-framerate", "10", "-i", str(source), "-frames:v", "20", "-an",
                  "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency", "-threads", "1", "-bf", "0",
                  "-b:v", str(bitrate), "-maxrate", str(bitrate), "-bufsize", str(bitrate), "-g", str(gop),
                  "-keyint_min", str(gop), "-sc_threshold", "0", "-x264-params", "repeat-headers=1:aud=1:open-gop=0",
                  "-f", "h264", str(path)]
        encoded = command(encode, logs)
        (out / (name + "-encode.log")).write_text(encoded.stderr)
        probe = command(["ffprobe", "-v", "error", "-show_frames", "-show_entries", "frame=key_frame,pict_type,pkt_size", "-of", "json", str(path)], logs)
        info = json.loads(probe.stdout)
        (out / (name + "-frames.json")).write_text(json.dumps(info, indent=2) + "\n")
        units = nals(path.read_bytes())
        groups = access_units(units)
        results[name] = {"target_bitrate_bit_s": bitrate, "gop_frames": gop, "bytes": path.stat().st_size,
                         "annex_b_average_bit_s": path.stat().st_size*8/2,
                         "nal_type_counts": dict(collections.Counter(n[0] & 31 for n in units)),
                         "access_unit_bytes": [sum(len(n) for n in group) for group in groups],
                         "decoded_frame_types": [frame["pict_type"] for frame in info["frames"]]}
        if name != "baseline":
            continue
        packets = packetize(groups)
        restored, rejects = reassemble(packets)
        if restored != units or rejects:
            raise RuntimeError("lossless RTP reassembly differs from original NALs")
        (out / "reassembled.h264").write_bytes(b"".join(b"\0\0\0\1"+n for n in restored))
        # Remove ONE middle FU-A packet in the FIRST IDR NAL, not a random UDP packet.
        dropped = next(p for p in packets if p["nal_type"] == 5 and p["fragmented"] and not p["start"] and not p["end"])
        damaged_packets = [p for p in packets if p is not dropped]
        damaged, rejected = reassemble(damaged_packets)
        if rejected != 1 or len(damaged) != len(units)-1:
            raise RuntimeError("expected exactly one incomplete NAL to be rejected")
        (out / "damaged.h264").write_bytes(b"".join(b"\0\0\0\1"+n for n in damaged))
        write_synthetic_pcap(out / "normal-synthetic.pcap", packets)
        write_synthetic_pcap(out / "loss-synthetic.pcap", damaged_packets)
        inventory = [{k:v for k,v in p.items() if k != "rtp"} | {"rtp_bytes": len(p["rtp"]), "rtp_hex": p["rtp"].hex()} for p in packets]
        (out / "packets.json").write_text(json.dumps(inventory, indent=2) + "\n")
        decoded = {}
        for label in ["reassembled", "damaged"]:
            target = out / (label + ".yuv")
            result = command(["ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostdin", "-n", "-i", str(out / (label+".h264")),
                              "-pix_fmt", "yuv420p", "-fps_mode", "passthrough", "-f", "rawvideo", str(target)], logs, allow_failure=True)
            (out / (label+"-decode.log")).write_text(result.stderr)
            size = target.stat().st_size if target.exists() else 0
            if size % FRAME_BYTES:
                raise RuntimeError("decoded output not a whole number of frames")
            decoded[label] = {"returncode": result.returncode, "frames": size//FRAME_BYTES, "bytes": size}
        results[name]["rtp"] = {"packets": len(packets), "payload_max_bytes": PAYLOAD_MAX, "reassembly_equal": True,
                                 "dropped_seq": dropped["seq"], "dropped_au": dropped["au"], "rejected_nals": rejected,
                                 "decoded": decoded, "pcap_scope": "constructed offline IPv4/UDP/RTP records; no live capture; invented 1ms timestamps"}
    report = {"ffmpeg_version": version, "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
              "program_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "scope": "synthetic source, software encoding, offline RTP packetization and decoding; no WebRTC/SRTP/network/devices",
              "results": results, "commands": logs}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"output_directory": str(out), "ffmpeg_version": version, "results": results}, indent=2))


if __name__ == "__main__":
    main()
