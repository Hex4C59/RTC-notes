"""Measure bytes and luma error, then simulate an explicitly separate queue."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import time
import struct
import zlib

Y_SIZE = 320 * 180
FRAME = Y_SIZE * 3 // 2
N = 20


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def run(args, log):
    begin = time.perf_counter_ns()
    res = subprocess.run(args, capture_output=True, timeout=90)
    duration = (time.perf_counter_ns() - begin) / 1e6
    log.append({"args": args, "elapsed_ms": round(duration, 3), "returncode": res.returncode})
    if res.returncode:
        raise RuntimeError(res.stderr.decode("utf-8", "replace")[-2500:])
    return res


def quality(original, decoded):
    """Equal dimensions, frame count, no drops, in display order. Luma only."""
    require(len(original) == len(decoded) == N * FRAME, "mismatched YUV lengths")
    sse = []
    for start in range(0, len(original), FRAME):
        end = start+Y_SIZE
        sse.append(sum((a-b)**2 for a, b in zip(original[start:end], decoded[start:end])))
    mse = sum(sse) / (N*Y_SIZE)
    return sse, mse, 10*math.log10(255**2/mse) if mse else None


def model(sizes, budget):
    """One arrival per 100 ms in decode order; no transport headers."""
    # 1 kbit/s * 100 ms = 100 bits. Work in bits to retain partial bytes.
    remaining = 0
    for size in sizes:
        before = remaining
        peak = before+size*8
        remaining = max(0, peak - 100*budget)
        yield before, peak, remaining


def observe(out, src, kind, qp, low, budget):
    tag = f"{kind}-{qp}-" + ("low" if low else "preset")
    bitstream = out/(tag+".264")
    logs = []
    command = ["ffmpeg", "-hide_banner", "-loglevel", "info", "-nostdin", "-n",
               "-f", "rawvideo", "-pixel_format", "yuv420p", "-video_size", "320x180",
               "-framerate", "10", "-i", str(src), "-frames:v", str(N), "-an",
               "-c:v", "libx264", "-preset", "veryfast", "-threads", "1",
               "-qp", str(qp), "-g", "10", "-keyint_min", "10", "-sc_threshold", "0",
               "-x264-params", "repeat-headers=1:aud=1:open-gop=0"]
    if low:
        command += ["-tune", "zerolatency", "-bf", "0"]
    encoded = run(command + ["-f", "h264", str(bitstream)], logs)
    (out/(tag+".log")).write_bytes(encoded.stderr)
    probe = run(["ffprobe", "-v", "error", "-show_frames", "-show_entries",
                 "frame=key_frame,pict_type,pkt_pos,pkt_size", "-of", "json", str(bitstream)], logs)
    frames = json.loads(probe.stdout)["frames"]
    require(len(frames) == N, f"{tag}: missing decoded frame")
    target = out/(tag+".yuv")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
         "-i", str(bitstream), "-pix_fmt", "yuv420p", "-fps_mode", "passthrough",
         "-f", "rawvideo", str(target)], logs)
    sse, mse, psnr = quality(src.read_bytes(), target.read_bytes())
    # ffprobe reports decoded frames. File byte offsets give coded order
    # in this AUD-delimited Annex B fixture. Do not use this for arbitrary containers.
    order = sorted(range(N), key=lambda i: int(frames[i]["pkt_pos"]))
    sizes = [int(frames[i]["pkt_size"]) for i in order]
    total = bitstream.stat().st_size
    require(sum(sizes) == total, f"{tag}: file bytes not accounted for")
    positions = [int(frames[i]["pkt_pos"]) for i in order]
    require(positions == [sum(sizes[:i]) for i in range(N)], f"{tag}: packet offsets")
    if low:
        require(order == list(range(N)) and all(f["pict_type"] != "B" for f in frames),
                f"{tag}: unexpected reordering")
    timeline = list(model(sizes, budget))
    keys = [k for k, i in enumerate(order) if frames[i]["key_frame"]]
    require(keys and order[0] == 0, f"{tag}: no starting key frame")
    with (out/(tag+".csv")).open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["coded", "display", "type", "key", "file_start_B", "size_B",
                         "Y_squared_error_sum", "before_bit", "after_add_bit", "left_bit"])
        for k, i in enumerate(order):
            writer.writerow([k, i, frames[i]["pict_type"], frames[i]["key_frame"],
                             positions[k], sizes[k], sse[i], *timeline[k]])
    summary = dict(tag=tag, source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                   bytes=total, max_key_B=max(sizes[k] for k in keys),
                   max_B=max(sizes), Y_mse=round(mse, 5),
                   Y_psnr_dB=None if psnr is None else round(psnr, 4),
                   encode_process_ms=logs[0]["elapsed_ms"], coded_to_display=order,
                   types_display="".join(frame["pict_type"] for frame in frames),
                   max_queued_bit=max(q[1] for q in timeline), remaining_at_2s_bit=timeline[-1][-1])
    print(tag, total, "B", summary["Y_psnr_dB"], "dB", order[:6],
          "queue end", summary["remaining_at_2s_bit"], "bit")
    return {"summary": summary, "commands": logs}


def draw_error(path, orig, a, b, number):
    """2 x 2 grayscale PNG. First row: decoded Y. Second: min(255, abs(error)*16)."""
    left = number*FRAME
    original, fine, coarse = [plane[left:left+Y_SIZE] for plane in (orig, a, b)]
    width, height = 644, 364
    scan = bytearray()
    for y in range(height):
        row = bytearray([128]*width)
        if not 180 <= y < 184:
            start = (y % 184)*320
            for offset, decoded in ((0, fine), (324, coarse)):
                for x in range(320):
                    i = start+x
                    row[offset+x] = (decoded[i] if y < 180
                                     else min(255, 16*abs(decoded[i]-original[i])))
        scan.append(0)  # PNG scanline filter: None
        scan.extend(row)

    def chunk(kind, payload):
        return (struct.pack("!I", len(payload)) + kind + payload
                + struct.pack("!I", zlib.crc32(kind+payload)))

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 0, 0, 0, 0)
    with path.open("xb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(scan)) + chunk(b"IEND", b""))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, required=True, help="source.yuv from run_lab.py")
    ap.add_argument("--out", type=Path, required=True, help="new output directory")
    ap.add_argument("--budget", type=int, default=120, help="model bandwidth in kbit/s")
    args = ap.parse_args()
    if args.budget <= 0:
        ap.error("budget must be positive")
    if args.input.stat().st_size != N*FRAME:
        ap.error("expected 20 raw YUV420p frames, 320 by 180")
    raw = args.input.read_bytes()
    out = args.out.resolve()
    out.mkdir(parents=True)
    cmd = []
    version = run(["ffmpeg", "-version"], cmd).stdout.decode().splitlines()[0]
    still = out/"still.yuv"
    still.write_bytes(raw[:FRAME]*N)
    cases = [observe(out, src, name, qp, True, args.budget)
             for src, name in ((args.input.resolve(), "moving"), (still, "still"))
             for qp in (18, 38)]
    cases.append(observe(out, args.input.resolve(), "moving", 18, False, args.budget))
    draw_error(out/"frame-07.png", raw, (out/"moving-18-low.yuv").read_bytes(),
               (out/"moving-38-low.yuv").read_bytes(), 7)
    doc = {"ffmpeg": version, "budget_kbit_s": args.budget, "cases": cases,
           "scope": "fixture, full 8-bit peak for Y, simulated queue, no device, no transmission"}
    (out/"summary.json").write_text(json.dumps(doc, indent=2)+"\n", encoding="utf-8")
    print("OK 5 pairs of encoded and decoded clips; see summary.json")


if __name__ == "__main__":
    main()
