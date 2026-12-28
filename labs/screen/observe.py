"""Estimate intervals from synthetic observations on ONE clock."""
from pathlib import Path
import argparse
from collections import Counter
import csv

def evaluate(rows):
    expected = ["id","metric","status","src_before_ms","src_seen_ms","dst_before_ms","dst_seen_ms"]
    table=csv.DictReader(rows)
    if table.fieldnames != expected:
        raise ValueError("check column names")
    stats = {key:Counter() for key in ("display","response")}
    events = {}
    for row in table:
        token,kind,status=(row[k] for k in expected[:3])
        if None in row or None in row.values() or not token.strip() or token in events:
            raise ValueError("need a unique event ID and seven fields")
        if kind not in stats or status not in ("valid","failed","unreadable","timeout"):
            raise ValueError("unknown metric/status")
        stats[kind][status] += 1
        parts=[row[k] for k in expected[3:]]
        if status != "valid":
            if any(parts):
                raise ValueError("keep incomplete timing notes separate")
            events[token] = None
            continue
        a,b,c,d=map(int,parts)
        if a<0 or c<0 or a>=b or c>=d or d<=a:
            raise ValueError("impossible brackets, recheck frame times")
        # Intersect the possible delay with nonnegative time; enclose in closed bounds.
        events[token]=(max(0,c-b),d-a)
    if not events: raise ValueError("no observations")
    return stats,events

def tests():
    rows=Path(__file__).with_name("events.csv").read_text(encoding="utf-8-sig").splitlines()
    stats,events=evaluate(rows)
    if stats["display"] != Counter(valid=2,timeout=1,unreadable=1) or events != {
        "a":(59,75), "b":(36,61), "c":None, "d":None, "e":(149,167), "f":None}:
        raise SystemExit("FAIL time bounds/counts")
    if evaluate([rows[0],"n,display,valid,10,13,12,15"])[1]["n"] != (0,5):
        raise SystemExit("FAIL overlap")
    for extra in (rows[1],"k,display,valid,4,4,8,10","k,display,valid,10,12,4,7",
                  "k,display,timeout,10,,,","k,display,valid,5,6,7",
                  "k,display,new,,,,","k,other,valid,1,2,3,4"):
        try:evaluate([*rows,extra])
        except ValueError:continue
        raise SystemExit(f"FAIL accepted {extra}")
    print("PASS bounds, overlap and seven invalid inputs")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path,nargs="?",default=Path(__file__).with_name("events.csv"))
    p.add_argument("--test",action="store_true")
    args=p.parse_args()
    if args.test:
        tests()
        return
    try:
        with args.file.open(encoding="utf-8-sig",newline="") as stream:
            stats,events=evaluate(stream)
    except (ValueError,OSError) as ex:
        p.error(str(ex))
    for id,bounds in events.items():
        print(id, "unmeasured" if bounds is None else f"{bounds[0]}..{bounds[1]} ms")
    for metric,counts in stats.items():
        print(metric,"total",sum(counts.values()),"valid",counts["valid"],
              "timeout",counts["timeout"],"failed",counts["failed"],"unreadable",counts["unreadable"])

if __name__=="__main__":
    main()
