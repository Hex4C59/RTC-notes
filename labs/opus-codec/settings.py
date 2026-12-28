"""Compile the independent C++ experiment and check all 4200 Opus calls."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shlex
import statistics
import subprocess
import sys


PLANS = {
    "base": (20, 5, 0, 1),
    "short": (10, 5, 0, 1),
    "simple": (20, 1, 0, 1),
    "complex": (20, 10, 0, 1),
    "quiet": (20, 5, 1, 1),
    "fixed": (20, 5, 0, 0),
}


def require(condition, hint):
    if not condition:
        raise ValueError(hint)


def validate(path):
    with path.open(encoding="ascii", newline="") as f:
        data = list(csv.DictReader(f))
    require(len(data) == 4200, "expected 4200 frames")
    stats = {}
    for plan, expected in PLANS.items():
        ms, _, use_dtx, vbr = expected
        step = 16 * ms
        rounds = []
        totals = []
        for trial in range(3):
            rows = [{k: int(v) for k, v in r.items() if k != "plan"} for r in data
                    if r["plan"] == plan and r["trial"] == str(trial)]
            require(len(rows) * ms == 4000, f"{plan}: frame count")
            for i, row in enumerate(rows):
                require(tuple(row[k] for k in ("ms", "complexity", "dtx", "vbr")) == expected,
                        f"{plan}: wrong settings")
                require(row["samples"] == step and row["first_sample"] == i*step,
                        f"{plan}: gap or overlap at {i}")
                require(row["ahead"] >= 0 and row["ns"] >= 0 and 0 < row["bytes"] <= 4000,
                        f"{plan}: invalid measurement")
                require(0 <= row["in_dtx"] <= use_dtx, f"{plan}: impossible DTX state")
                if not vbr:
                    require(row["bytes"] * 8 == 24*ms, "unexpected fixed byte count")
            rounds.append([(r["bytes"], r["in_dtx"], r["ahead"]) for r in rows])
            totals.append(sum(r["ns"] for r in rows))
        require(rounds[0] == rounds[1] == rounds[2], f"{plan}: nondeterministic sizes or flags")
        sizes = [r[0] for r in rounds[0]]
        sent = [size for size in sizes if size > 2]
        n = len(sizes) // 2
        stats[plan] = dict(
            ms=ms, frames=len(sizes), rtp_step=48*ms, ahead_samples=rounds[0][0][2],
            first_2s_bytes=sum(sizes[:n]), last_2s_bytes=sum(sizes[n:]),
            last_2s_in_dtx=sum(r[1] for r in rounds[0][n:]),
            last_2s_skipped=sum(size <= 2 for size in sizes[n:]),
            payload_B=sum(sizes), kept_frames=len(sent), kept_payload_B=sum(sent),
            header_B_if_all=40*len(sizes), header_B_if_skip=40*len(sent),
            elapsed_ms=[round(t/1e6, 3) for t in totals],
            median_ms=round(statistics.median(totals)/1e6, 3),
        )
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True, help="2s mono, 16 kHz signed little-endian PCM")
    ap.add_argument("--out", type=Path, required=True, help="new output directory")
    ap.add_argument("--root", type=Path, help="libopus install prefix; otherwise uses pkg-config")
    ap.add_argument("--sanitize", action="store_true", help="GCC ASan + UBSan (Linux)")
    args = ap.parse_args()
    if args.input.stat().st_size != 64000:
        ap.error("expected 64000 bytes of PCM (not WAV)")
    raw = args.input.read_bytes()
    if args.root:
        prefix = args.root.resolve()
        flags = ["-I" + str(prefix/"include/opus"), str(prefix/"lib/libopus.a"), "-lm"]
    else:
        flags = shlex.split(subprocess.check_output(
            ["pkg-config", "--cflags", "--libs", "opus"], text=True))
    if args.sanitize:
        if not sys.platform.startswith("linux"):
            ap.error("--sanitize requires Linux")
        flags += ["-g", "-fno-pie", "-no-pie", "-fno-omit-frame-pointer",
                  "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
    source = Path(__file__).with_name("settings.cpp").resolve()
    out = args.out.resolve()
    out.mkdir(parents=True)
    binary = out / ("settings.exe" if os.name == "nt" else "settings")
    cmd = ["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2", str(source),
           "-o", str(binary)] + flags
    subprocess.run(cmd, check=True, timeout=180)
    (out/"input.s16le").write_bytes(raw)
    csv_path = out/"packets.csv"
    with csv_path.open("xb") as f:
        result = subprocess.run([str(binary)], cwd=out, check=True, stdout=f,
                                stderr=subprocess.PIPE, timeout=60)
    stats = validate(csv_path)
    summary = dict(opus=result.stderr.decode().strip(), build=cmd,
                   input_sha256=hashlib.sha256(raw).hexdigest(), stats=stats)
    (out/"summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    print(summary["opus"], "OK 4200 calls")
    for name, row in stats.items():
        print(name, *[f"{k}={v}" for k, v in row.items() if k != "elapsed_ms"])


if __name__ == "__main__":
    main()
