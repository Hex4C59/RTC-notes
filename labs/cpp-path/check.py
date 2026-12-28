"""Compile independently and compare observable results, outside the source tree."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

cases = {
    "count": "3\n0\n-1",
    "frames": "17 oldest=17 size=1\n18 oldest=17 size=2\n19 oldest=18 size=2\n20 oldest=19 size=2\nsend=19\nsend=20",
    "borrow": "104 100\n7 bytes=104\nmissing=9\nfound again=104",
    "lifetime": "take=1\ntake=2\nreturn=2\nreturn=1\nused=0\ntake=1\nreturn=1\ntruncated\nused=0",
    "ownership": "copy=9 source=7\nmoved=1\nkept=7\nexpired=1",
    "dispatch": "old=100\nframe=101\nclosed=101",
    "threads": "interleaving=1\naccepted=1 used=1",
    "queue": "1234 end=1 write=0\nafter_close=0 drain=7",
    "publish": "data=42 count=1\ncancelled=1",
    "debug": "id=13",
}
p = argparse.ArgumentParser()
p.add_argument("--cxx", default="g++", help="C++ compiler executable")
p.add_argument("name", choices=[*cases, "all"], default="all", nargs="?")
p.add_argument("--sanitize", action="store_true", help="Linux GCC, ASan and UBSan")
p.add_argument("--file", type=Path, help="source to check instead of the named exercise")
p.add_argument("--repeat", type=int, default=1)
args = p.parse_args()
if args.file and args.name == "all":
    p.error("--file needs an exercise name")
if not 1 <= args.repeat <= 200:
    p.error("choose 1 to 200 repetitions")
root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="cpp-study-") as d:
    for name, want in cases.items():
        if args.name not in ("all", name):
            continue
        exe = Path(d) / (name + (".exe" if os.name == "nt" else ""))
        src = args.file or root / (name + ".cpp")
        flags = ["-std=c++20" if name == "publish" else "-std=c++17",
                 "-O0", "-g", "-Wall", "-Wextra", "-Wpedantic", "-pthread"]
        if args.sanitize:
            flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                      "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
        subprocess.run([args.cxx, *flags, str(src), "-o", str(exe)],
                       check=True, timeout=120)
        for _ in range(args.repeat):
            proc = subprocess.run([str(exe)], capture_output=True, text=True, timeout=8)
            if proc.returncode or proc.stdout.strip() != want or proc.stderr:
                raise SystemExit(f"FAIL {name}: expected {want!r}, got {proc}")
        if args.name != "all":
            print(proc.stdout, end="")
        if name == "debug":
            bad = subprocess.run([str(exe), "bad"], capture_output=True, text=True, timeout=8)
            if bad.returncode != 2 or bad.stderr.strip() != "index outside [0,2)":
                raise SystemExit(f"FAIL debug error path: {bad}")
        print(f"PASS {name} x{args.repeat}", flush=True)
