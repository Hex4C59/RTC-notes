"""Black-box checks for a synthetic desktop source. No desktop access."""
import argparse
import csv
from pathlib import Path
import random
import subprocess
import tempfile
import sys

HERE = Path(__file__).resolve().parent
KEYS = "ms event action epoch ready working replaced acquired released output pixels".split()

def drive(exe, events):
    run = subprocess.run([str(exe)], input=events, capture_output=True,
                         text=True, timeout=15)
    if run.returncode:
        sys.exit(f"FAIL program {run.returncode}: {run.stderr[-1000:]}")
    result = list(csv.DictReader(run.stdout.splitlines()))
    if len(result) != len(events.splitlines()) or not result or list(result[0]) != KEYS:
        sys.exit("FAIL need exactly one row per event")
    return result

def trial(exe, events, actions, outputs, replaced, n):
    records = drive(exe, events)
    for i, (line, expected) in enumerate(zip(records, actions.split()), 1):
        if line["action"] != expected:
            sys.exit(f"FAIL event {i} {line['event']} expected {expected}, got {line['action']}")
        if line["acquired"] != line["released"]:
            sys.exit("FAIL wrong release count")
        if (line["action"] == "output") != (line["output"] != "0"):
            sys.exit("FAIL inconsistent output indication")
    observed = [(int(r["ms"]), int(r["output"]), r["pixels"]) for r in records if r["output"] != "0"]
    wanted = [(ms, i, "".join(f"{(i+j)%200}-" for j in range(6))) for ms, i in outputs]
    last = records[-1]
    if len(actions.split()) != len(records) or observed != wanted:
        sys.exit(f"FAIL wrong output expected {wanted[:5]} got {observed[:5]}")
    if (int(last["replaced"]), int(last["acquired"])) != (replaced,n):
        sys.exit(f"FAIL expected replaced={replaced} acquired={n}, got {last}")
    return records

def check(exe, seed):
    fixture = (HERE / "switch.txt").read_text(encoding="utf-8")
    rows = trial(exe, fixture, "open store begin store store skip cursor wait output begin "
                 "reset closed open store busy stale begin output stop stopped",
                 [(31,5),(42,10)],1,6)
    for i, epoch, ready, working, releases in (
        (5,1,7,5,3), (8,1,7,5,5), (11,1,0,7,5),
        (14,2,10,7,6), (16,2,10,0,6), (19,2,0,0,6)):
        got = tuple(int(rows[i-1][k]) for k in ("epoch","ready","working","released"))
        if got != (epoch,ready,working,releases):
            sys.exit(f"FAIL event {i} state {got}")
    print("PASS switch 5 -> 10; 7 is stale; release 6/6")
    actions = "open same empty empty store begin store stop stopped stale empty stopped stopped"
    kinds = "open open begin end frame begin frame stop begin end end open stop"
    events = "".join(f"{i} {kind} {i+1}\n" for i,kind in enumerate(kinds.split()))
    end = trial(exe,events,actions,[],0,2)[-1]
    if (end["ready"],end["working"],end["epoch"]) != ("0","0","1"):
        sys.exit("FAIL shutdown leaked a slot")
    print("PASS close with both slots in use")
    for text in ("2 open 1\n1 frame 1\n","0 begin 1\n0 what 2\n","0 lost 0\n","0 open"):
        rejected=subprocess.run([str(exe)],input=text,text=True,capture_output=True,timeout=15)
        if rejected.returncode != 2:
            sys.exit("FAIL should reject invalid input")
    print("PASS invalid events rejected")
    rng = random.Random(seed)
    lines, actions, expected = ["0 open 1"], ["open"], []
    total = skipped = 0
    for batch in range(100):
        now = 100*batch
        size = rng.randrange(1,21)
        for i in range(size):
            frame = rng.randrange(1,1000001)
            lines.append(f"{now+i} frame {frame}")
            actions.append("store")
        total += size + 2
        skipped += size - 1
        lines.extend([f"{now+30} begin 1",f"{now+35} bad-copy 1",f"{now+41} timeout 1",
                      f"{now+42} pointer 1",f"{now+50} end 1"])
        actions.extend(["begin","skip","wait","cursor","output"])
        expected.append((now+50,frame))
    trial(exe,"\n".join(lines)+"\n"," ".join(actions),expected,skipped,total)
    print("PASS 100 bursts seed",seed,"replaced",skipped,"released",total)
    # Periodic source. At equal times, process end, then frame, then begin.
    for stride in (20,40):
        lines, actions, expected = ["0 open 1"], ["open"], []
        for ms in range(0,1001,20):
            if ms and ms % 40 == 0:
                lines.append(f"{ms} end 1")
                actions.append("output")
                expected.append((ms,(ms-40)//stride+1))
            if ms < 1000 and ms % stride == 0:
                lines.append(f"{ms} frame {ms//stride+1}")
                actions.append("store")
            if ms < 1000 and ms % 40 == 0:
                lines.append(f"{ms} begin 1")
                actions.append("begin")
        lines.append("1000 stop 1")
        actions.append("stop")
        count = 1000//stride
        skipped = count-25-(stride==20)
        rows = trial(exe,"\n".join(lines)+"\n"," ".join(actions),expected,skipped,count)
        rest = int(rows[-2]["ready"] != "0")
        if rest+skipped+len(expected) != count:
            sys.exit("FAIL counts don't balance at stop")
        print(f"PASS period={stride}ms in={count} out={len(expected)} replaced={skipped} stopped={rest}")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cxx",default="g++")
    parser.add_argument("--student",action="store_true")
    parser.add_argument("--trace",action="store_true")
    parser.add_argument("--input",type=Path,help="print states for this local event file")
    parser.add_argument("--seed",type=int,default=71)
    parser.add_argument("--sanitize",action="store_true")
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        binary=Path(folder)/("screen.exe" if sys.platform=="win32" else "screen")
        cmd=[args.cxx,"-std=c++17","-Wall","-Wextra","-pedantic","-O1","-g"]
        if args.student:cmd.append("-DPRACTICE")
        if args.sanitize:cmd.extend(["-fsanitize=address,undefined","-fno-omit-frame-pointer",
                                     "-fno-sanitize-recover=all","-no-pie"])
        subprocess.run([*cmd, "main.cpp", "-o", str(binary)],cwd=HERE,check=True,timeout=120)
        if args.trace or args.input:
            with (args.input or HERE/"switch.txt").open("rb") as fixture:
                raise SystemExit(subprocess.run([str(binary)], stdin=fixture, timeout=15).returncode)
        else:
            check(binary,args.seed)

if __name__=="__main__":
    main()
