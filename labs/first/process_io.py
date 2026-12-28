"""Trace the lifetime of one teaching process and five recorded bytes."""
import os
import sys
import time
from pathlib import Path

def main():
    if len(sys.argv) not in (2,3) or sys.argv[-1] == "--hold" and len(sys.argv) != 3:
        sys.exit("usage: process_io.py fresh-output-file [--hold]")
    path = Path(sys.argv[1])
    print("pid", os.getpid(), "path", path.resolve(), flush=True)
    try:
        with path.open("xb") as f:
            f.write(b"ABCDE")
        with path.open("rb") as f:
            if sys.argv[-1] == "--hold":
                print("open for 20 seconds", flush=True)
                time.sleep(20)
            for _ in range(3):
                data = f.read(3)
                print("read", len(data), "position", f.tell(), repr(data))
    except FileExistsError:
        sys.exit("File already exists. Choose a fresh output name.")

if __name__ == "__main__":
    main()
