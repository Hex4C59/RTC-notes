"""Independent acceptance for the fixed 320x180, 10 fps, two-second Matroska exercise."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile


def require(valid, message):
    if not valid:
        raise ValueError(message)


def parse(text, label, inject):
    require("time_base=1/1000" in text.split(), "expected 1/1000 Matroska track")
    rows = []
    for line in text.splitlines():
        if line.startswith("phase="):
            match = re.fullmatch(r"phase=(input|drain) frame=(\d+) pts=(-?\d+) size=(\d+x\d+) format=(\S+)", line)
            require(match, "unrecognized output: " + line)
            _, n, pts, size, fmt = match.groups()
            rows.append((int(n), int(pts), size, fmt))
    require("output_eof total_frames=20 " in text, label + ": incomplete drain")
    require(len(rows) == 20, label + ": wrong frame count")
    if inject:
        rows[8] = rows[7]  # repeat 8 and remove 9, only in memory
    for i, row in enumerate(rows):
        expected = (i+1, 100*i, "320x180", "yuv420p")
        require(row == expected, f"{label} position {i+1} expected {expected}, got {row}")
    print(label, "20 frames", text.count("send_eagain "), "retries")
    return rows


def run():
    cli = argparse.ArgumentParser()
    cli.add_argument("reader", type=Path, help="compiled decode_video executable")
    cli.add_argument("sample", type=Path, help="two-second sample.mkv made by this lesson")
    cli.add_argument("--fault", choices=["duplicate", "pixel"])
    args = cli.parse_args()
    require(args.reader.is_file() and args.sample.is_file(), "supply reader and generated sample")
    program = str(args.reader.resolve())
    with tempfile.TemporaryDirectory(prefix="frames-") as d:
        root = Path(d)
        # No writable paths from the lesson input; only short ASCII names for the C runtime.
        (root / "test.mkv").write_bytes(args.sample.read_bytes())
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
                        "-protocol_whitelist", "file", "-i", "test.mkv", "-map", "0:v:0",
                        "-pix_fmt", "yuv420p", "-f", "rawvideo", "expected.yuv"],
                       cwd=root, check=True, timeout=30)
        raw = (root / "expected.yuv").read_bytes()
        require(len(raw) == 20*86400, "reference size")
        reference = None
        for label, opts in [("normal", []), ("deferred", ["--defer-receive"])]:
            dest = label + ".yuv"
            result = subprocess.run([program, "test.mkv", *opts, "--yuv", dest],
                                    cwd=root, text=True, check=True, stdout=subprocess.PIPE, timeout=30)
            items = parse(result.stdout, label, label == "deferred" and args.fault == "duplicate")
            if reference is None:
                reference = items
            require(items == reference, "different frame sequences")
            body = bytearray((root / dest).read_bytes())
            require(len(body) == len(raw), "different output length")
            if label == "deferred" and args.fault == "pixel":
                body[8*86400] ^= 1
            if body != raw:
                index = next(i for i, value in enumerate(body) if raw[i] != value)
                raise ValueError(f"{label} pixel mismatch at frame {index//86400+1}, offset {index%86400}")
    print("OK both orders, times and 1728000 bytes per file")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit("FAIL: " + str(exc))
