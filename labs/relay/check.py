"""Black-box checks on an independent C++ program and optional in-process C++ unit tests."""
import argparse
import json
from pathlib import Path
import socket
import struct
import subprocess
import sys
import tempfile
from harness import HERE,WIN,Session,build,frame,pass_through,recv_one,require
from load import load,verify

def wire(binary):
    # Force a 1-byte read limit. TCP can otherwise combine adjacent writes.
    sample=[bytes.fromhex(line) for line in (HERE/"cases.txt").read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")]
    with Session(binary,"--read",1,"--piece",2) as s:
        normal=s.connect(b"N")
        publisher=s.connect(b"P")
        for piece in sample:publisher.sendall(piece)
        publisher.shutdown(socket.SHUT_WR)
        units=[]
        while True:
            message=recv_one(normal)
            if message is None:break
            units.append(message)
        end=s.finish()
        require(units==[frame(1,b"hi"),frame(2)],f"expected two complete frames, got {len(units)}")
        record=s.peers("N")[0]
        require(end["reads"]==18 and record["forced"]>0,"short-write adapter not exercised")
        require(record["remaining"]==0 and record["complete"]==2,"failed to drain")
        print("wire frames=2 reads=18 forced=",record["forced"],"kernel_short=",record["short"])
    units=[frame(0),frame(0xffffffff,bytes(range(256))*255+bytes(252))]
    got,_=pass_through(binary,units,211,407)
    require(len(got)==2 and len(got[1][0])==65540,"max-body frame")
    with Session(binary) as s:
        viewer=s.connect(b"N")
        p=s.connect(b"P")
        payload=[frame(i,bytes([i%251])*(i%137)) for i in range(320)]
        p.sendall(b"".join(payload))
        p.shutdown(socket.SHUT_WR)
        for item in payload:require(recv_one(viewer)==item,"merged stream")
        require(recv_one(viewer) is None,"extra")
        require(s.finish()["frames"]==320,"merged count")
    print("merged=320 boundary=65536")

def errors(binary):
    for blob,reason in [(b"\0","truncated"),(frame(5,b"abc")[:-1],"truncated"),
                         (struct.pack("!I",65537),"invalid_length"),
                         (struct.pack("!I",3),"invalid_length")]:
        with Session(binary) as s:
            viewer=s.connect(b"N")
            pub=s.connect(b"P")
            pub.sendall(blob)
            if reason=="truncated":pub.shutdown(socket.SHUT_WR)
            require(recv_one(viewer) is None,"bad input forwarded")
            end=s.finish()
            require(end["end"]==reason and end["frames"]==0,f"wanted {reason}, got {end}")
    print("truncated=2 bad_length=2")

def disconnect(binary):
    with Session(binary) as s:
        viewer=s.connect(b"N")
        publisher=s.connect(b"P")
        for n in range(12):
            bad=s.connect(b"S")
            bad.setsockopt(socket.SOL_SOCKET,socket.SO_LINGER,struct.pack("HH" if WIN else "ii",1,0))
            bad.close()
            data=frame(n,b"x"*6000)
            publisher.sendall(data)
            require(recv_one(viewer)==data,"normal affected by abrupt close")
        publisher.shutdown(socket.SHUT_WR)
        require(recv_one(viewer) is None,"extra after abrupt close")
        end=s.finish()
        require(end["opened"]==14 and len(s.peers("S"))==12,"lost client accounting")
        require(any(row["reason"] not in ("drained","limit") for row in s.peers("S")),"no early close")
        print("abort opened=14 closed=14 active=0 reasons=",sorted(set(row["reason"] for row in s.peers("S"))))

def slow(binary):
    for policy in ("hold","cut","latest"):
        row=load(binary,policy)
        print(json.dumps(row),flush=True)
        verify(row)
    row=load(binary,"hold",count=80,drain=120,timeout_probe=True)
    print("stalled",row["slow"]["reason"],"normal",row["fast_rx"])
    verify(row,True)

def turn(binary):
    # One record per connection. Record the requested size even if the OS accepts fewer bytes.
    for limit,piece in [(65536,65540),(32768,65540),(8191,1000),(32768,512),(5003,117)]:
        with Session(binary,"--turn",limit,"--trace-turn",1,"--piece",piece) as s:
            a=s.connect(b"N")
            b=s.connect(b"S")
            source=s.connect(b"P")
            data=frame(8,b"x"*(49152-8))
            source.sendall(data)
            source.shutdown(socket.SHUT_WR)
            for viewer in (a,b):
                require(recv_one(viewer)==data and recv_one(viewer) is None,"changed or missing bytes")
            s.finish()
            log=[r for r in s.rows if "turn" in r]
            ids={p["peer"] for p in s.peers("N")+s.peers("S")}
            require({r["connection"] for r in log}==ids and len(ids)==2,"missing turn trace")
            last=-1
            remaining={i:len(data) for i in ids}
            for r in log:
                i=r["connection"]
                if r["turn"]!=last:
                    require(r["turn"]>last,"event order")
                    owner=i
                    left=limit
                    last=r["turn"]
                    calls=0
                    ended=False
                require(not ended and owner==i,"continued a blocked turn or changed its owner")
                calls+=1
                require(calls<=64 and left>0,"exceeded calls or bytes")
                ask=min(piece,remaining[i],left)
                require(0<ask==r["ask"],f"limit={limit} expected ask {ask} got {r}")
                actual=r["wrote"]
                require(actual==-1 or 0<actual<=ask,"invalid write count")
                if actual<0:
                    ended=True
                else:
                    remaining[i]-=actual
                    left-=actual
            require(not any(remaining.values()),"unaccounted payload")
        print("PASS turn",limit,"piece",piece,"each 49152 bytes",
              "events",len({r["turn"] for r in log}),"calls",len(log))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("case",choices=["unit","wire","errors","disconnect","slow","turn","all"],nargs="?",default="all")
    which=ap.add_mutually_exclusive_group()
    which.add_argument("--student",action="store_true")
    which.add_argument("--source",type=Path,help="independent server.cpp")
    which.add_argument("--binary",type=Path)
    ap.add_argument("--sanitize",action="store_true")
    ap.add_argument("--cxx",default="g++")
    args=ap.parse_args()
    if args.case=="unit" and (args.source or args.binary):
        ap.error("unit tests use the supplied C++ class interface only")
    if args.binary and args.sanitize:ap.error("supply an instrumented binary, or compile with --sanitize")
    with tempfile.TemporaryDirectory(prefix="relay-") as folder:
        do_unit=args.case in ("all","unit") and not (args.source or args.binary)
        if do_unit:
            unit=Path(folder)/("unit.exe" if WIN else "unit")
            build(unit,student=args.student,sanitize=args.sanitize,unit=True,compiler=args.cxx)
            subprocess.run([str(unit)],check=True,timeout=30)
        if args.case!="unit":
            binary=args.binary.resolve() if args.binary else Path(folder)/("relay.exe" if WIN else "relay")
            if not args.binary:build(binary,args.source,args.student,args.sanitize,False,args.cxx)
            for case in (wire,errors,disconnect,slow):
                if args.case in ("all",case.__name__):case(binary)
            if args.case=="turn" or (args.case=="all" and do_unit):turn(binary)
    print("PASS",args.case,"class+network" if args.case=="all" and do_unit else "selected checks")

if __name__=="__main__":
    try: main()
    except (OSError,ValueError,subprocess.SubprocessError,AssertionError,EOFError) as e:
        print("FAIL",e,file=sys.stderr)
        sys.exit(1)
