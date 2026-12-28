"""Observable scheduler contract, with or without real FFmpeg input."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from trace import HERE,WIN,require,build,play,scenario,expected_fixture

def switch(binary,verbose):
    output=play(binary,(HERE/"switch.txt").read_text(encoding="utf-8"))
    if verbose:
        for line in output:print(json.dumps(line))
    want="opened queued wait submit queued opened stale queued stale submit stopped closed".split()
    actual=[e["result"] for e in output]
    require(actual==want,f"switch got {actual} want {want}")
    require(output[5]["cleared"]==1 and output[-1]["depth"]==0,"switch held old pixels")
    require([(e["gen"],e["id"]) for e in output if e["result"]=="submit"]==[(7,1),(8,50)],"stale output")
    print("PASS switch old=discarded clear=1 ids=1,50")

def boundaries(binary,seed):
    actions=[(0,1,"open",0,0),(0,1,"frame",1,100),(1,1,"frame",2,100),
             (1,1,"frame",0,80),(1,1,"tick",0,2879),(2,1,"tick",0,2880),
             (3,1,"frame",3,200),(4,1,"tick",0,13440),(5,1,"frame",4,300),
             (6,1,"tick",0,18241),(7,1,"tick",0,0),(8,1,"open",0,0)]
    output=play(binary,actions,"--early",40)
    require([e["result"] for e in output]=="opened queued order order wait submit queued submit queued empty clock stale".split(),
            f"watch boundary inclusions: {output}")
    require(output[9]["late"]==1,"one sample late")
    many=[(0,4,"open",0,0)]+[(i,4,"frame",i,i*40) for i in range(6)]
    many+=[(7,4,"tick",0,241*48),(8,4,"stop",0,0)]
    o=play(binary,many,"--cap",3)
    require(sum(e["full"] for e in o)==3 and o[-2]["late"]==2 and o[-2]["id"]==5,"full/late")
    # Independently pick one timestamp and one clock. Vary thresholds by a single sample.
    rng=random.Random(seed)
    for _ in range(15):
        cap=rng.randint(1,6)
        late=rng.randint(0,130)
        early=rng.randint(0,50)
        rows=[]
        want=[]
        for i in range(1,25):
            pts=rng.randint(500,5000)
            delta=rng.choice([-late*48-1,-late*48,0,early*48,early*48+1])
            now=i*20
            rows.extend([(now,i,"open",0,0),(now,i,"frame",i,pts),(now+1,i,"tick",0,48*pts-delta)])
            want.append(("wait",-1,0) if delta>early*48 else (("empty",-1,1) if delta < -late*48 else ("submit",i,0)))
        out=play(binary,rows,"--cap",cap,"--late",late,"--early",early)
        require([(e["result"],e["id"],e["late"]) for e in out[2::3]]==want,"single-sample test")
    print("PASS boundaries cases=360 seed",seed)

def scenarios(binary,meta,verbose):
    for mode in ["normal","loss","freeze","start","black","audio-pause"]:
        result,rows,events=scenario(binary,mode,meta)
        print(json.dumps(result))
        if verbose and mode in ("freeze","loss","audio-pause"):
            for e in events:
                if e["full"] or e["late"] or (e["result"]=="submit" and 380<=e["at"]<=900):
                    print("event",json.dumps(e))
        require(result["peak"]<=3 and events[-1]["depth"]==0,"queue limit or stop")
        if mode=="normal":
            require((result["count"],result["first_submit_ms"],result["longest_gap_ms"])==(50,60,40),"normal")
            require(result["audio_minus_video_ms"]==[a-b for a,b in zip(meta["audio_ms"],[400,1400])],"offset")
        if mode=="loss":
            require((result["count"],result["fault_to_next_ms"],result["longest_gap_ms"])==(40,400,440),"loss")
            require(result["audio_minus_video_ms"][0] is None,"missing flash")
        if mode=="black":
            require(result["count"]==0 and result["first_submit_ms"] is None and result["longest_gap_ms"] is None,"black")
        if mode=="freeze":
            require(result["longest_gap_ms"]==220 and result["fault_to_next_ms"]==200 and result["full"]>0,"freeze")
        if mode=="start":require(result["first_id"] is None and result["late"]==50,"permanent delay")
        if mode=="audio-pause":
            # The arrival at 820 ms runs BEFORE its equal-time tick. It evicts the due frame.
            require((result["longest_gap_ms"],result["full"],result["count"])==(1320,30,20),
                    "the deliberate capacity-three fault did not reproduce")
            at820=[e for e in events if e["at"]==820]
            require(at820[0]["full"]==1 and at820[1]["result"]=="wait","wrong tie ordering")
    for flags in [("--cap",4),("--early",20)]:
        revised,_,_=scenario(binary,"audio-pause",meta,flags)
        print("recovery",flags,json.dumps(revised))
        require((revised["longest_gap_ms"],revised["full"],revised["count"])==(120,0,50),
                "pause recovery")
        if meta["audio_ms"]==[400,1400]:
            expected=[0,0] if flags[0]=="--cap" else [20,20]
            require(revised["audio_minus_video_ms"]==expected,"early presentation offset")
    slower,_,_=scenario(binary,"start",meta,("--late",120))
    require(slower["count"]==50 and slower["first_submit_ms"]==160,"more tolerant of late video")
    print("PASS model start with late=120",json.dumps(slower))

def silent(binary,seed,verbose):
    from fractions import Fraction
    output=play(binary,(HERE/"silent.txt").read_text(encoding="utf-8"))
    if verbose:
        for line in output:print(json.dumps(line))
    want=("opened queued ignored wait clock switched ignored unchanged wait submit queued "
          "opened stale stale queued ignored submit stopped closed opened switched queued submit").split()
    require([e["result"] for e in output]==want,"clock switch and stale callbacks")
    require(output[11]["cleared"]==1 and
            [(e["gen"],e["id"]) for e in output if e["result"]=="submit"]==[(7,2),(8,50),(9,61)],
            "restored audio, cleared old queue, initial silent stream")
    rng=random.Random(seed)
    inputs=[]
    cases=[]
    for g in range(1,301):
        origin=g*1000000000
        pts=rng.randint(200,8000000000)
        delay=rng.randint(2,110)
        margin=rng.choice([-1,0,1,48*80-1,48*80,48*80+1])
        last=(pts-delay)*48+margin
        inputs.extend([(origin,g,"open",0,0),(origin+1,g,"tick",0,last),
                       (origin+31,g,"video",0,0),(origin+32,g,"frame",g,pts),
                       (origin+33,g,"video",0,0),(origin+33,g,"tick",0,0),
                       (origin+31+delay,g,"wall",0,0)])
        position=Fraction(last,48)+delay
        cases.append(("wait",-1,0) if position<pts else
                     (("empty",-1,1) if position>pts+80 else ("submit",g,0)))
    out=play(binary,inputs)
    for i,expected in enumerate(cases):
        e=out[i*7+6]
        actual=(e["result"],e["id"],e["late"])
        require(actual==expected,f"video-only generation {i+1} got {actual}, wanted {expected}")
    print("PASS silent 23 transitions, 300 sample boundaries seed",seed)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("case",nargs="?",choices=["all","switch","boundaries","models","silent"],default="all")
    choice=p.add_mutually_exclusive_group()
    choice.add_argument("--student",action="store_true")
    choice.add_argument("--source",type=Path)
    choice.add_argument("--binary",type=Path)
    p.add_argument("--sanitize",action="store_true")
    p.add_argument("--verbose",action="store_true")
    p.add_argument("--seed",type=int,default=517)
    p.add_argument("--metrics",type=Path)
    p.add_argument("--cxx",default="g++")
    args=p.parse_args()
    if args.sanitize and args.binary:p.error("--sanitize requires a build")
    meta=json.loads(args.metrics.read_text(encoding="utf-8")) if args.metrics else expected_fixture()
    print("input:", "decoded timestamps" if args.metrics else "model")
    with tempfile.TemporaryDirectory(prefix="play-test-") as d:
        path=args.binary.resolve() if args.binary else Path(d)/("play.exe" if WIN else "play")
        if not args.binary:build(path,args.student,args.source,args.sanitize,args.cxx)
        if args.case in ("switch","all"):switch(path,args.verbose)
        if args.case in ("boundaries","all"):boundaries(path,args.seed)
        if args.case in ("models","all"):scenarios(path,meta,args.verbose)
        if args.case=="silent":silent(path,args.seed,args.verbose)
    print("PASS",args.case)
if __name__=="__main__":
    try:main()
    except (AssertionError,ValueError,KeyError,subprocess.SubprocessError,IndexError) as e:
        print("FAIL",e,file=sys.stderr)
        sys.exit(1)
