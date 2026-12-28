"""Independent exact checks. Each input row is a new decision; no real socket or device."""
import argparse
from fractions import Fraction
from again import restart, restart_rows, confirm, confirm_rows
from pathlib import Path
import os
import random
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parent

def relay(row):
    # Build the demand for each slot, then use a prefix sum in cyclic order.
    n,pos,quantum,budget=row[:4]
    wait,ready=row[4:4+n],row[4+n:]
    assert len(ready)==n
    order=[*range(pos,n),*range(0,pos)]
    dropped=sum(wait[i] for i in range(n) if ready[i]==-1)
    demand=[min(quantum,wait[i],max(ready[i],0)) for i in order]
    prefix=0
    sent=[0]*n
    next_pos=pos
    for i,take in zip(order,demand):
        sent[i]=min(prefix+take,budget)-min(prefix,budget)
        prefix+=take
        if sent[i]:next_pos=(i+1)%n
    remains=[wait[i]-sent[i] if ready[i]!=-1 else 0 for i in range(n)]
    assert sum(wait)==sum(remains)+sum(sent)+dropped
    return [next_pos,budget-sum(sent),dropped,*sent,*remains]

def player(row):
    # Compare exact fractions of one second. Do not imitate the C++ scaling.
    n,session,window,last,rate,played,limit=row[:7]
    assert len(row)==7+4*n
    pts=[]
    for j in range(7,len(row),4):
        fid,s,w,t=row[j:j+4]
        if (s,w)==(session,window) and t>last:
            pts.append((Fraction(t,90000),fid))
    stale=n-len(pts)
    if played<0:return [-1,stale,0,0,len(pts)]
    now=Fraction(played,rate)
    threshold=now-Fraction(limit,1000)
    old=sum(t<threshold for t,_ in pts)
    keep=sum(t>now for t,_ in pts)
    usable=sorted((-t,fid) for t,fid in pts if threshold<=t<=now)
    return [usable[0][1] if usable else -1,stale,old,max(0,len(usable)-1),keep]

def relay_rows(rng):
    high=10000000000
    for count in (1,2,4):
        for start in range(count):
            for budget in (0,1,10,high):
                for end in (-1,0,1,high):
                    yield [count,start,high,budget,*([high]*count),*([high]*(count-1)),end]
    for _ in range(500):
        n=rng.randrange(1,44)
        yield [n,rng.randrange(n),rng.randrange(1,110),rng.randrange(0,450),
               *(rng.randrange(0,120) for _ in range(n)),
               *(rng.choice([-1,0,0,rng.randrange(1,300)]) for _ in range(n))]
    n=50000
    yield [n,n-1,high,high,*([high]*n),*([-1]*(n-2)),4,high-4]

def player_rows(rng):
    for rate in (44100,48000):
        for limit in (0,1,80,2000):
            for delta in (-1,0,1):
                for base in (3,87654):
                    now=base*rate+delta
                    t=base*90000
                    marks=(t-90*limit-1,t-90*limit,t-90*limit+1,t,t,t+1)
                    yield [6,9,3,-1,rate,now,limit,
                           *(v for i,x in enumerate(marks) for v in (22-i,9,3,x))]
    for _ in range(500):
        n=rng.randrange(51)
        rate=rng.choice([44100,48000])
        limit=rng.randint(0,2000)
        tick=rng.randint(0,8000000000)
        last=rng.choice([-1,tick,max(0,tick-9000)])
        played=rng.choice([-1,tick*rate//90000+rng.randint(0,rate//10)])
        frames=[[i,rng.choice([7,8,8,8]),rng.choice([2,2,2,3]),
                 max(0,tick+rng.randint(-100000,100000))] for i in range(n)]
        rng.shuffle(frames)
        yield [n,8,2,last,rate,played,limit,*(x for line in frames for x in line)]
    n=50000
    yield [n,1,1,-1,48000,4800000000,2000,*(x for i in range(n) for x in (n-i,1,1,9000000000))]

def encode(row):
    return " ".join(map(str,row))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("task",choices=["relay","player","restart","confirm"])
    choice=p.add_mutually_exclusive_group()
    choice.add_argument("--student",action="store_true")
    choice.add_argument("--file",type=Path)
    choice.add_argument("--fault",action="store_true",help="check a deliberately wrong boundary")
    p.add_argument("--seed",type=int,default=629)
    p.add_argument("--sanitize",action="store_true")
    p.add_argument("--sample",action="store_true",help="show four examples only")
    p.add_argument("--cxx",default="g++")
    args=p.parse_args()
    folder=ROOT/args.task
    rng=random.Random(args.seed)
    judge,extra={"relay":(relay,relay_rows),"player":(player,player_rows),
                 "restart":(restart,restart_rows),"confirm":(confirm,confirm_rows)}[args.task]
    rows=[list(map(int,line.split())) for line in (folder/"sample.txt").read_text(encoding="utf-8").splitlines()]
    if not args.sample:rows.extend(extra(rng))
    with tempfile.TemporaryDirectory(prefix="final-exam-") as temp:
        binary=Path(temp)/("run.exe" if os.name=="nt" else "run")
        solution=args.file.resolve() if args.file else folder/("start.cpp" if args.student else "answer.cpp")
        if args.fault:
            text=solution.read_text(encoding="utf-8")
            old,new={
                "relay":("if(allowance[i]<0)","if(allowance[i]<0 && budget>0)"),
                "player":("behind>std::int64_t","behind>=std::int64_t"),
                "restart":("if(total>cap","if(total>=cap"),
                "confirm":("now_ms-when>=timeout_ms","now_ms-when>timeout_ms"),
            }[args.task]
            if text.count(old)!=1:raise SystemExit("cannot inject the expected change")
            solution=Path(temp)/"wrong.cpp"
            solution.write_text(text.replace(old,new),encoding="utf-8")
        cmd=[args.cxx,"-std=c++17","-g","-O1","-Wall","-Wextra","-pedantic"]
        if args.sanitize:cmd+=["-no-pie","-fsanitize=address,undefined",
                               "-fno-sanitize-recover=all","-fno-omit-frame-pointer"]
        subprocess.run([*cmd,"-I",str(folder),"runner.cpp",str(solution),"-o",str(binary)],
                       cwd=folder,check=True,timeout=120)
        result=subprocess.run([str(binary)],text=True,capture_output=True,timeout=20,
                              input="\n".join(map(encode,rows))+"\n")
        if result.returncode:
            raise SystemExit(f"FAIL process exit={result.returncode} {result.stderr[-1200:]}")
        lines=result.stdout.splitlines()
        if len(lines)!=len(rows):raise SystemExit(f"FAIL need {len(rows)} rows, got {len(lines)}")
        for index,(line,row) in enumerate(zip(lines,rows),1):
            expected=encode(judge(row))
            if args.sample:print(f"{index}: {line}")
            if expected!=line.strip():
                raise SystemExit(f"FAIL {args.task} row={index} seed={args.seed}\ninput: {encode(row)[:380]}\n"
                                 f"expected: {expected[:380]}\nactual:   {line[:380]}")
    print("PASS",args.task,len(rows),"cases seed",args.seed)

if __name__=="__main__":
    main()
