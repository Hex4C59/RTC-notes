"""Build isolated C++20 teaching examples and check observable output."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CASES = {
    "callback_queue": ["reuse 41", "dropped 0", "accepted 42", "expired 1"],
    "lifetime": [
        "resources IOSoi IOoi!",
        "dispatch BDDDB",
        "forward CMC",
        "ranges 1100",
        "frames 7 8 1 1",
    ],
    "interleaving": [
        "claimed 5 4",
        "after 010",
        "before 000",
        "slot 1 0 13",
        "result decode",
    ],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["all", *CASES], default="all", nargs="?")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--cxx", default="g++")
    parser.add_argument("--sanitize", action="store_true", help="GCC on Linux, ASan + UBSan")
    parser.add_argument("--file", type=Path, help="alternative source for one case")
    args = parser.parse_args()
    if args.repeat < 1 or (args.file and args.case == "all"):
        parser.error("give a positive repeat count and only one case for --file")
    flags = ["-std=c++20", "-g", "-O1", "-pthread", "-Wall", "-Wextra", "-Wpedantic"]
    if args.sanitize:
        flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                  "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
    with tempfile.TemporaryDirectory(prefix="interview-cpp-") as tmp:
        exe = Path(tmp) / ("example.exe" if os.name == "nt" else "example")
        for case, expected in CASES.items():
            if args.case not in ("all", case):
                continue
            src = args.file or ROOT / (case + ".cpp")
            subprocess.run([args.cxx, *flags, str(src), "-o", str(exe)], check=True,
                           timeout=180)
            for trial in range(args.repeat):
                run = subprocess.run([str(exe)], capture_output=True, text=True,
                                     timeout=10)
                if run.returncode or run.stdout.splitlines() != expected or run.stderr:
                    raise SystemExit(f"FAIL {case} trial {trial + 1}: {run}")
            print(run.stdout, end="")
            print(f"PASS {case} x{args.repeat}")


if __name__ == "__main__":
    main()
