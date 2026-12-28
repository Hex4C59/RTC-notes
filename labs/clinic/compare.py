"""Constructed fault traces. No devices, network or service. Times are virtual."""
from argparse import ArgumentParser
from collections import deque
import gc
import weakref

def check(value, wanted):
    if value != wanted:
        raise SystemExit(f"FAIL observed {value!r} expected {wanted!r}")

def config():
    # One independent decoder configuration is required for every change of format.
    # Every 'key' is a complete independent picture when the configuration matches.
    source=[("config",2),("key",2),("delta",2),("key",2)]
    for deliver in (False,True):
        known,decodable = 1,False
        audio,pictures,skipped = 0,0,0
        for kind,version in source:
            if kind=="config":
                if deliver:
                    known=version
                    decodable=False
                continue
            audio+=2
            if kind=="key":
                decodable=(known==version)
            if not decodable:skipped+=1
            else:pictures+=1
        got=audio,known,pictures,skipped
        check(got,(6,2,3,0) if deliver else (6,1,0,3))
        print("refresh_config",deliver,"audio_records",audio,"known",known,"pictures",pictures,"skipped",skipped)

def join():
    # The last refresh is available at t=0, next at t=2000. The client asks at t=840.
    # Oldest through latest are delivered as one batch with no transfer or extra decode cost.
    for keep in (False,True):
        request=840
        next_key=2000
        ready=20
        refresh=ready if keep else next_key-request
        submit=refresh+25
        old=((request-1)//40)+1 if keep else 0
        check((refresh,submit,old),(20,45,21) if keep else (1160,1185,0))
        print("cache",keep,"key_after_request_ms",refresh,"first_submit_ms",submit,"earlier_pictures",old)

def gap():
    for pause in (True,False):
        # 25 pictures/s; decoder releases the delayed pictures in a burst.
        decoded=[max(t,800) if pause and 400<=t<800 else t for t in range(0,2000,40)]
        intervals=[b-a for a,b in zip(decoded,decoded[1:])]
        value=len(decoded)//2,max(intervals),decoded.count(800)
        check(value,(25,440,11) if pause else (25,40,1))
        print("paused",pause,"avg_per_second",value[0],"max_gap_ms",value[1],"at_800ms",value[2])

def serial():
    # Sender tries B then A; B blocks between 80ms inclusive and 320ms exclusive.
    for split in (False,True):
        ready=0
        delivery=[]
        held=deque()
        to_b=[]
        for i in range(12):
            arrival=i*40
            now=max(arrival,ready)
            if not split and 80<=now<320:
                ready=now=320
            if split and 80<=now<320:
                held.append(i)
            else:
                while held:to_b.append((held.popleft(),now))
                to_b.append((i,now))
            delivery.append(now)
        check(len(to_b),12)
        worst=max(b-a for a,b in zip(delivery,delivery[1:]))
        check((delivery[2],worst),(80,40) if split else (320,280))
        print("separate",split,"A_first_four_ms",delivery[:4],"max_gap_ms",worst,"B_after_pause_ms",to_b[2][1])

class Frame:
    def __init__(self):
        self.contents=bytearray(65536)

def memory():
    for unhook in (False,True):
        registrations={}
        samples=[]
        after=[]
        for session in range(10):
            frame=Frame()
            registrations[session]=lambda saved=frame:len(saved.contents)
            samples.append(weakref.ref(frame))
            del frame
            if unhook:del registrations[session]
            gc.collect()
            after.append(sum(ref() is not None for ref in samples))
        check(after,[0]*10 if unhook else list(range(1,11)))
        print("unhook",unhook,"active_subscribers",len(registrations),
              "live_payload_B_at_1_5_10",[after[i]*65536 for i in (0,4,9)])
        registrations.clear()
        gc.collect()
        check(sum(ref() is not None for ref in samples),0)

def duplicate():
    for protect in (False,True):
        accepted={}
        changes=[]
        # Two deliveries of a successful request (first answer lost), one different request.
        for actor,req,user in [("host","p1","a"),("host","p1","a"),("host","p1","b")]:
            key=("r8",1,actor,req)
            if protect and key in accepted:
                reply="replay" if accepted[key]==user else "conflict"
            else:
                changes.append((len(changes)+1,user))
                accepted[key]=user
                reply="ok"
            print("receipt",protect,req,user,reply,"changes",len(changes))
        check(changes,[(1,"a")] if protect else [(1,"a"),(2,"a"),(3,"b")])

def restore():
    for ordered in (False,True):
        state=(1,0,"none")
        applied=0
        for event in [(1,2,"none"),(1,2,"none"),(1,1,"a"),(2,1,"b"),(1,2,"none")]:
            if not ordered or event[:2]>state[:2]:
                state=event
                applied+=1
        check((state,applied),((2,1,"b"),2) if ordered else ((1,2,"none"),5))
        print("newer_only",ordered,"session",state[0],"revision",state[1],"holder",state[2],"updates",applied)

def release():
    for early in (True,False):
        # Classify only operations whose two-second observation margin has elapsed.
        rows=[("v1",500 if i>=99 else 2500,5000) for i in range(9900)]
        rows += [("v2",500 if i>=10 else 2500,5000) for i in range(100)]
        rows += [("v2",None,500) for i in range(20)]
        for label in ("v1","v2","all"):
            group=[latency for version,latency,age in rows if (early or age>=2000) and label in (version,"all")]
            missed=sum(t is None or t>2000 for t in group)
            if not early:
                check((len(group),missed),dict(v1=(9900,99),v2=(100,10),all=(10000,109))[label])
            print("include_fresh",early,label,"n",len(group),"missed",missed,"pct",round(100*missed/len(group),3))

def drift():
    for extra in (20,0):
        times=[400,1400,2400]
        errors=[80+i*extra for i in range(3)]
        audio=[t+e for t,e in zip(times,errors)]
        residual=[a-80-t for t,a in zip(times,audio)]
        check(residual,[0,20,40] if extra else [0,0,0])
        print("additional_ms_per_second",extra,"audio_ms",audio,"constant_correction_ms",residual)

CASES={"config":config,"join":join,"gap":gap,"serial":serial,"memory":memory,
       "duplicate":duplicate,"restore":restore,"release":release,"drift":drift}

if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("case",choices=["all",*CASES])
    args=parser.parse_args()
    for name in (CASES if args.case=="all" else [args.case]):
        CASES[name]()
        print("PASS",name)
