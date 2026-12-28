"""Paced publisher with independent readers. One S reader deliberately stops reading."""
import concurrent.futures
import json
import math
import socket
from pathlib import Path
import tempfile
import time
from harness import WIN,Session,build,frame,identifier,recv_one,require

def percentile(data,n):
    return sorted(data)[math.ceil(len(data)*n/100)-1] if data else None

def load(binary,policy,count=160,size=16384,interval=3,cap=196608,viewers=1,
         piece=65540,drain=6000,timeout_probe=False,turn=None):
    require(16<=count<=512 and 64<=size<=65540 and 0<interval<=10,"invalid count/size/interval")
    require(1<=viewers<=12 and count*size<=7*1024*1024,"exercise safety limits")
    payload=[frame(i,bytes([i%251])*(size-8)) for i in range(count)]
    submitted=[None]*count
    target=[]
    options=[] if turn is None else ["--turn",turn]
    with Session(binary,"--policy",policy,"--cap",cap,"--piece",piece,"--drain",drain,*options) as run:
        fast=[run.connect(b"N") for _ in range(viewers)]
        slow=run.connect(b"S",16384)
        source=run.connect(b"P")
        def collect(sock,allow_partial):
            got=[]
            times=[]
            ending="eof"
            try:
                while True:
                    data=recv_one(sock)
                    at=time.perf_counter_ns()
                    if data is None:break
                    i=identifier(data)
                    require(i<len(payload) and data==payload[i],f"bad frame {i}")
                    require(not got or i>got[-1],"duplicate or reversed frame")
                    got.append(i)
                    times.append(at)
            except (EOFError,ConnectionResetError,ConnectionAbortedError) as exc:
                if not allow_partial:raise
                ending=type(exc).__name__
            return got,times,ending
        with concurrent.futures.ThreadPoolExecutor(max_workers=viewers+1) as pool:
            readers=[pool.submit(collect,s,False) for s in fast]
            begun=time.perf_counter_ns()
            cpu=time.process_time_ns()
            for i,data in enumerate(payload):
                target.append(begun+int(i*interval*1e6))
                left=(target[-1]-time.perf_counter_ns())/1e9
                if left>0:time.sleep(left)
                submitted[i]=time.perf_counter_ns()
                source.sendall(data)
            source.shutdown(socket.SHUT_WR)
            last_send=time.perf_counter_ns()
            if timeout_probe:
                time.sleep((drain+150)/1000)
            released=time.perf_counter_ns()
            other=pool.submit(collect,slow,policy=="cut" or timeout_probe)
            normal=[future.result(timeout=12) for future in readers]
            slow_ids,slow_time,ending=other.result(timeout=12)
            done=time.perf_counter_ns()
            cpu_ns=time.process_time_ns()-cpu
        final=run.finish()
        require(final["end"]=="eof" and final["frames"]==count, str(final))
        fast_packets=run.peers("N")
        require(len(fast_packets)==viewers,"normal reader count")
        late=[(t-submitted[i])/1e6 for ids,times,_ in normal for i,t in zip(ids,times)]
        gaps=[(b-a)/1e6 for _,times,_ in normal for a,b in zip(times,times[1:])]
        slow_latency=[(t-submitted[i])/1e6 for i,t in zip(slow_ids,slow_time)]
        p=run.peers("S")[0]
        def rnd(n):return round(n,3) if n is not None else None
        elapsed=done-begun
        result=dict(policy=policy,viewers=viewers,count=count,unit_B=size,interval_ms=interval,cap_B=cap,
             publisher_ms=rnd((last_send-begun)/1e6),test_ms=rnd(elapsed/1e6),
             launch_late_p95_ms=rnd(percentile([(s-t)/1e6 for s,t in zip(submitted,target)],95)),
             driver_cpu_one_core_pct=rnd(100*cpu_ns/elapsed),
             fast_rx=[len(ids) for ids,_,_ in normal],fast_reason=[p["reason"] for p in fast_packets],
             fast_peak_B=max(p["peak"] for p in fast_packets),
             fast_p95_ms=rnd(percentile(late,95)),fast_max_gap_ms=rnd(max(gaps,default=None)),
             slow_pause_ms=rnd((released-begun)/1e6),slow_rx=len(slow_ids),
             slow_last=slow_ids[-1] if slow_ids else None,slow_read_end=ending,
             slow_p95_ms=rnd(percentile(slow_latency,95)),
             last_frame_delay_ms=rnd(slow_latency[-1]) if slow_ids and slow_ids[-1]==count-1 else None,
             resume_to_last_ms=rnd((slow_time[-1]-released)/1e6) if slow_ids and slow_ids[-1]==count-1 else None,
             slow=p,process_peak_KiB=final["peak_kib"],server_cpu_us=final.get("cpu_us"),
             active=final["active"],connections=final["opened"])
        return result

def verify(row,timeout_probe=False):
    policy=row["policy"]
    count=row["count"]
    require(all(n==count for n in row["fast_rx"]),f"normal reader lost bytes: {row}")
    require(all(why=="drained" for why in row["fast_reason"]),"normal not drained")
    slow=row["slow"]
    if timeout_probe:
        require(slow["reason"]=="drain_timeout","paused receiver did not block until deadline")
        return
    if policy=="hold":
        require(slow["peak"]>row["cap_B"] and slow["reason"]=="drained","slow pressure not reproduced")
        require(row["slow_rx"]==count,"diagnostic hold lost a frame")
    else:
        require(slow["peak"]<=row["cap_B"] and row["fast_peak_B"]<=row["cap_B"],"overflow")
        if policy=="cut":
            require(slow["reason"]=="limit" and row["slow_rx"]<count,"cut not exercised")
        else:
            require(slow["skipped"]>0 and slow["reason"]=="drained","no recovery")
            require(row["slow_last"]==count-1 and row["slow_rx"]+slow["skipped"]==count,
                    "recovery lost the latest frame or broke a frame")

def main():
    import argparse
    ap=argparse.ArgumentParser()
    choice=ap.add_mutually_exclusive_group()
    choice.add_argument("--binary",type=Path)
    choice.add_argument("--source",type=Path,help="compile an independent C++17 server")
    choice.add_argument("--student",action="store_true",help="compile the supplied student interface")
    ap.add_argument("--policy",choices=["hold","cut","latest","all"],default="all")
    ap.add_argument("--count",type=int,default=160)
    ap.add_argument("--size",type=int,default=16384)
    ap.add_argument("--interval",type=float,default=3)
    ap.add_argument("--cap",type=int,default=196608)
    ap.add_argument("--viewers",type=int,default=1)
    ap.add_argument("--piece",type=int,default=65540)
    ap.add_argument("--turn",type=int,help="per-viewer bytes per writable event")
    ap.add_argument("--repeat",type=int,choices=range(1,11),default=1)
    ap.add_argument("--strict",action="store_true",help="Require actual pressure and uninterrupted normal readers")
    args=ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="relay-load-") as work:
        binary=args.binary.resolve() if args.binary else Path(work)/("relay.exe" if WIN else "relay")
        if not args.binary:build(binary,source=args.source,student=args.student)
        for n in range(args.repeat):
            for policy in (["hold","cut","latest"] if args.policy=="all" else [args.policy]):
                row=load(binary,policy,args.count,args.size,args.interval,args.cap,args.viewers,args.piece,turn=args.turn)
                row["turn_B"]=args.turn
                row["trial"]=n+1
                row["implementation"]=("binary" if args.binary else "source" if args.source else
                                       "practice" if args.student else "reference")
                print(json.dumps(row),flush=True)
                if args.strict:verify(row)

if __name__=="__main__":main()
