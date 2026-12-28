"""Deterministic 100 ms accounting. Total decimal kbit/s × milliseconds = bits."""
import argparse
import csv
from dataclasses import dataclass
import sys

@dataclass
class Report:
    arrived_kbps: int
    wait_ms: int
    change_ms: int
    limited: bool

SCENARIOS = ("fixed","adapt","late","extra","reserve","quiet","missing","encode-only","pace-only")
MS=100

def run(controller,mode,count=48):
    sent_queue=path_queue=prior_wait=0
    seen=produced=consumed=0
    reports={}
    targets={-1:800,0:800}
    for step in range(1,count+1):
        # Step k decides from the sample at the end of k-2. During k-1 it travels back.
        stamp=step-2
        feedback=reports.get(stamp)
        if mode=="missing" and 5<=stamp<=17: feedback=None
        target,action=controller.step(feedback,sent_queue)
        if mode=="fixed": target,action=800,"fixed"
        targets[step]=target
        limited=mode=="quiet"
        capacity=1000 if limited or not 5<=step<=27 else 500
        # All rates include the 80 kbit/s of audio and packet overhead in this exercise.
        repair=120 if mode in ("extra","reserve") else 0
        lag=5 if mode=="late" else 2
        encoder=800 if mode=="pace-only" else targets.get(step-lag,800)
        video=min(120 if limited else 1000, encoder-80-(repair if mode=="reserve" else 0))
        incoming=(video+80+repair)*MS
        pace=960 if mode=="encode-only" else target*6//5
        sent_queue+=incoming
        produced+=incoming
        wire=min(sent_queue,pace*MS)
        sent_queue-=wire
        path_queue+=wire
        seen+=wire
        delivered=min(capacity*MS,path_queue)
        consumed+=delivered
        path_queue-=delivered
        # A hypothetical new bit waits behind this backlog if the rate does not change.
        wait=path_queue//capacity
        reports[step]=Report(delivered//MS,wait,wait-prior_wait,limited)
        prior_wait=wait
        if produced-seen!=sent_queue or seen-consumed!=path_queue:
            raise AssertionError("bit counts do not balance")
        yield dict(step=step,end_ms=step*MS,feedback=stamp if feedback is not None else 0,
                   action=action,target_kbps=target,video_kbps=video,extra_kbps=repair,pace_kbps=pace,
                   arrived_kbps=delivered//MS,send_bits=sent_queue,path_bits=path_queue,wait_ms=wait,
                   capacity_kbps=capacity)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=SCENARIOS)
    p.add_argument("--student",action="store_true")
    p.add_argument("--steps",type=int,default=48,choices=range(1,201),metavar="1..200")
    args=p.parse_args()
    if args.student: from start import Controller
    else: from answer import Controller
    rows=iter(run(Controller(),args.mode,args.steps))
    first=next(rows)
    writer=csv.DictWriter(sys.stdout,fieldnames=list(first),lineterminator="\n")
    writer.writeheader()
    writer.writerow(first)
    writer.writerows(rows)

if __name__=="__main__": main()
