"""Stereo output model. Reference here is an independent per-frame sequence."""
import argparse
from pathlib import Path
import os
import random
import subprocess
import tempfile

here=Path(__file__).resolve().parent

def oracle(lines):
    session=0
    capacity=0
    got=0
    played=0
    queued=[]
    for line in lines:
        kind,g,a,b=line.split()
        g,a,b=map(int,(g,a,b))
        n=silence=0
        if min(a,b)<0 or max(a,b)>96000:status="invalid"
        elif kind=="open":
            if g<=session:status="old"
            elif not a:status="invalid"
            else:
                status="opened"
                session=g
                capacity=a
                played=0
                queued=[]
        elif g!=session:status="old"
        elif not capacity:status="offline"
        elif kind in ("lose","stop"):
            queued=[]
            capacity=0
            status="closed"
        elif kind=="tick":
            part=queued[:a]
            del queued[:a]
            played+=sum(part)
            silence=a-len(part)
            status="gap" if silence else "played"
        elif kind in ("fill","abort"):
            size=min(capacity-len(queued),a)
            if not size:status="skip"
            else:
                got+=1
                status="cancel" if kind=="abort" else "sent"
                if kind=="fill":
                    flags=[int(i<b) for i in range(size)]
                    n=sum(flags)
                    silence=size-n
                    queued+=flags
        else:status="invalid"
        yield f"{status} {capacity-len(queued)} {len(queued)} {4*n} {silence} {played} {got} {got}"

def run(exe,lines,verbose=False):
    proc=subprocess.run([str(exe)],input="\n".join(lines)+"\n",capture_output=True,text=True,timeout=15)
    if proc.returncode:raise SystemExit(proc.stderr or "unexpected exit")
    rows=proc.stdout.splitlines()
    if len(rows)!=len(lines):raise SystemExit("FAIL need one reply per step")
    for i,(want,got) in enumerate(zip(oracle(lines),rows),1):
        if verbose:print(i,lines[i-1],"->",got)
        if want!=got:raise SystemExit(f"FAIL {i} at {lines[i-1]} expected {want} received {got}")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--student",action="store_true")
    p.add_argument("--sanitize",action="store_true")
    p.add_argument("--verbose",action="store_true")
    p.add_argument("--seed",type=int,default=9901)
    args=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        binary=Path(tmp)/("pull.exe" if os.name=="nt" else "pull")
        cmd=["g++","-std=c++17","-g","-O1","-Wall","-Wextra","-pedantic",str(here/"main.cpp"),"-o",str(binary)]
        if args.student:cmd.append("-DPRACTICE")
        if args.sanitize:cmd.extend(["-fsanitize=address,undefined","-fno-sanitize-recover=all","-fno-omit-frame-pointer"])
        subprocess.run(cmd,check=True,timeout=75,cwd=tmp)
        run(binary,(here/"pull.txt").read_text().splitlines(),args.verbose)
        print("PASS sample 15")
        rng=random.Random(args.seed)
        lines=["open 7 0 0","open 7 96001 0","open 7 32 0","fill 7 -1 0","tick 7 0 0","bad 7 0 0"]
        for g in range(8,48):
            cap=rng.randint(1,800)
            lines.append(f"open {g} {cap} 0")
            for _ in range(39):
                event=rng.choice(("fill","fill","abort","tick","tick"))
                s=rng.choice((g,g,g,g-1))
                lines.append(f"{event} {s} {rng.randint(0,cap)} {rng.randrange(cap+1)}")
            lines.extend([f"lose {g} 0 0",f"open {g} {cap} 0",f"tick {g} 1 0"])
        run(binary,lines)
        print("PASS cases",len(lines),"seed",args.seed,"audio model, no hardware")

if __name__=="__main__":main()
