"""Finite offline RTP fixtures, no network or private captures."""
import argparse
from itertools import permutations
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
WIN=os.name=="nt"
def require(ok,message):
    if not ok:raise AssertionError(message)
def build(path,student=False,source=None,sanitize=False,cxx="g++"):
    flags=["-std=c++17","-Wall","-Wextra","-Wpedantic"]
    if student:flags+=["-DPRACTICE"]
    if sanitize:
        if WIN:raise ValueError("Use Linux for --sanitize.")
        flags+=["-g","-O1","-fsanitize=address,undefined","-fno-omit-frame-pointer",
                "-fno-sanitize-recover=all","-fno-pie","-no-pie"]
    else:flags+=["-O2"]
    subprocess.run([cxx,*flags,str(source or HERE/"receive.cpp"),"-o",str(path)],check=True,timeout=90)

def header(seq,pic,mark):
    return struct.pack("!BBHII",128,96+(128 if mark else 0),seq&65535,
                       (0xfffff800+3600*pic)&0xffffffff,0x01020304)
def one(seq,pic,body):
    return header(seq,pic,True)+body
def pieces(seq,pic,nal,n=3):
    require(2<=n<=48 and len(nal)>n,"need nonempty fragments")
    head=nal[0]
    data=nal[1:]
    result=[]
    for pos in range(n):
        payload=data[len(data)*pos//n:len(data)*(pos+1)//n]
        mark=pos==n-1
        h=bytes([(head&224)|28,(head&31)|(128 if pos==0 else 0)|(64 if mark else 0)])
        result.append(header(seq+pos,pic,mark)+h+payload)
    return result

def text(events):
    return "".join(f"{at} P {data.hex()}\n" if data is not None else f"{at} T\n"
                   for at,data in sorted(events,key=lambda item:item[0]))
def run(binary,inputs,*options):
    cmd=[str(binary),*map(str,options)]
    proc=subprocess.run(cmd,input=inputs if isinstance(inputs,str) else text(inputs),text=True,
                        capture_output=True,timeout=10)
    require(proc.returncode==0,f"exit {proc.returncode} {proc.stderr[:450]}")
    return proc.stdout.splitlines()
def of(lines,what):
    return [s for s in lines if s.split(" ")[0] in what.split()]

def sample(binary,verbose):
    inputs=(HERE/"case.txt").read_text(encoding="ascii")
    log=run(binary,inputs)
    if verbose:print("\n".join(log))
    want=["PACKET 0 0 65534","PACKET 1 0 65536","PACKET 2 0 duplicate","NACK 9 0 65535",
          "PACKET 30 0 65535","PACKET 43 1 65537","FRAME 80 0 65010203040506",
          "PACKET 83 2 65538","FRAME 120 1 4107","FRAME 160 2 6508"]
    require(log==want,f"expected {want} got {log}")
    print("PASS sample: wrap, reordering, duplicate, one request, three pictures")

def recovery(binary):
    group=pieces(65534,0,bytes.fromhex("65010203040506"))
    fixed=[(0,group[0]),(1,group[2]),(8,None),(9,None),(10,None),
           (43,one(1,1,b"\x41\x07")),(83,one(2,2,b"\x65\x08")),(160,None)]
    for when,cost in [(30,32),(80,71),(81,71),(None,72),(None,32)]:
        events=fixed+([] if when is None else [(when,group[1])])
        log=run(binary,events,"--repair",cost)
        require(of(log,"NACK")==(["NACK 9 0 65535"] if cost<=71 else []),"request budget/repeat")
        if when is None or when>80:
            require(of(log,"DROP PLI FRAME")==["DROP 80 0 incomplete","PLI 80 0 refresh",
                                                "DROP 120 1 dependency","FRAME 160 2 6508"],"bad recovery")
            require(("PACKET 81 0 late" in log)==(when==81),"deadline handling")
        else:require(len(of(log,"FRAME"))==3 and not of(log,"PLI DROP"),"valid repair")
    # An entirely omitted picture has no inferable fragment range.
    silent=run(binary,[(160,None)])
    require(len(of(silent,"DROP"))==3 and len(of(silent,"PLI"))==1 and not of(silent,"NACK"),"silent stream")
    print("PASS deadline: 80 accepted, 81 late, 71 vs 72, missing picture, refresh 160")

def malformed(binary):
    key=pieces(65534,0,bytes.fromhex("65010203040506"))
    ok=key[0]
    def change(s,index,x):return s[:index]+bytes([x])+s[index+1:]
    bad=[b"\x80",ok[:13],change(ok,0,0x90),change(ok,1,97),change(ok,8,0x88),
         change(ok,7,7),change(ok,12,0xfc),change(ok,13,0xc5),
         change(ok,1,224),change(key[2],1,96),change(ok,12,0x78)]
    for blob in bad:
        result=run(binary,[(0,blob),(80,None)],"--frames",1)
        require(result[0]=="PACKET 0 -1 bad" and not of(result,"FRAME"),"bad header "+blob.hex())
    for lost in range(3):
        left=[(i,item) for i,item in enumerate(key) if i!=lost]+[(80,None)]
        require(not of(run(binary,left,"--frames",1),"FRAME"),f"missing {lost}")
    changed=change(key[1],14,11)
    conflicting=[(0,key[0]),(1,key[1]),(2,changed),(3,key[2]),(80,None)]
    log=run(binary,conflicting,"--frames",1)
    require("PACKET 2 0 conflict" in log and "DROP 80 0 conflict" in log,"conflicting duplicate")
    too_far=run(binary,[(0,one(3000,0,b"\x65\xaa")),(80,None)],"--frames",1)
    require("PACKET 0 0 window" in too_far,"sequence window")
    # A ninth future frame is outside the exercise window.
    future=run(binary,[(0,one(65534,8,b"\x65\xaa")),(400,None)],"--frames",9)
    require(future[0]=="PACKET 0 8 window","picture window")
    reused=run(binary,[(0,one(65534,0,b"ea")),(80,None),
                       (81,one(65534,1,b"eb")),(120,None)],"--frames",2)
    require("PACKET 81 1 window" in reused and len(of(reused,"FRAME"))==1,"retired sequence reused")
    bulk=[(0,header(65534+i,0,False)+bytes([124,133 if i==0 else 5,13])) for i in range(49)]
    limited=run(binary,bulk+[(80,None)],"--frames",1)
    require("PACKET 0 0 limit" in limited and not of(limited,"FRAME"),"part capacity")
    print("PASS shape bad=11 omissions=3 conflicts=1 window=3 part_limit=1")

def varied(binary,seed):
    rng=random.Random(seed)
    trial=0
    for seq in [0,7,20010,65533,65534,65535]:
        for perm in permutations(range(3)):
            data=bytes([0x65])+bytes(rng.randrange(256) for _ in range(30))
            fragments=pieces(seq,0,data)
            events=[(i,fragments[k]) for i,k in enumerate(perm)]+[(80,None)]
            result=run(binary,events,"--first",seq,"--frames",1)
            require(of(result,"FRAME")==["FRAME 80 0 "+data.hex()],"permutation")
            require(not of(result,"NACK PLI DROP"),"within grace")
            trial+=1
    for size in (2,7,19,48):
        data=bytes([0x65])+bytes(rng.randrange(256) for _ in range(size*120))
        packets=pieces(65532,0,data,size)
        rng.shuffle(packets)
        result=run(binary,[(i//8,v) for i,v in enumerate(packets)]+[(80,None)],
                   "--first",65532,"--frames",1)
        require(of(result,"FRAME")==["FRAME 80 0 "+data.hex()],"fragment order")
        trial+=1
    print("PASS permutations",trial,"seed",seed)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("case",nargs="?",choices=["all","sample","recovery","malformed","varied"],default="all")
    which=p.add_mutually_exclusive_group()
    which.add_argument("--student",action="store_true")
    which.add_argument("--source",type=Path)
    which.add_argument("--binary",type=Path)
    p.add_argument("--sanitize",action="store_true")
    p.add_argument("--verbose",action="store_true")
    p.add_argument("--seed",type=int,default=612)
    p.add_argument("--cxx",default="g++")
    args=p.parse_args()
    if args.binary and args.sanitize:p.error("--sanitize requires a build")
    with tempfile.TemporaryDirectory(prefix="rx-") as d:
        binary=args.binary.resolve() if args.binary else Path(d)/("receive.exe" if WIN else "receive")
        if not args.binary:build(binary,args.student,args.source,args.sanitize,args.cxx)
        if args.case in ("all","sample"):sample(binary,args.verbose)
        if args.case in ("all","recovery"):recovery(binary)
        if args.case in ("all","malformed"):malformed(binary)
        if args.case in ("all","varied"):varied(binary,args.seed)
    print("PASS",args.case)
if __name__=="__main__":
    try:main()
    except (AssertionError,ValueError,subprocess.SubprocessError) as e:
        print("FAIL",e,file=sys.stderr)
        sys.exit(1)
