"""Check the process output without loading a solution."""
import csv
import subprocess
import sys
from pathlib import Path

expected = {
    "keep": [(25,20,0,5,160,20,0), (50,40,0,10,360,40,0),
             (75,60,0,15,560,60,0), (100,80,0,20,760,80,0)],
    "fast": [(25*i,25*i,0,0,-1,25*i,0) for i in range(1,5)],
    "cap": [(25,20,0,5,160,20,0),(50,40,1,9,320,41,0),
            (75,60,6,9,320,66,0),(100,80,11,9,320,91,0)],
    "expire": [(25*i,20*i,5*(i-1),5,160,25*i-5,0) for i in range(1,5)],
    "refresh": [(25,20,0,5,160,20,0),(50,39,11,0,-1,39,0),
                (75,59,11,5,160,70,1),(100,78,22,0,-1,89,1)],
    "catch": [(25,20,0,5,160,20,0),(50,40,0,10,360,40,0),
              (75,75,0,0,-1,75,0),(100,100,0,0,-1,100,0)],
}
if len(sys.argv) not in (2,3) or (len(sys.argv)==3 and sys.argv[2]!='keep'):
    sys.exit("usage: check.py path-to-executable [keep]")
exe = str(Path(sys.argv[1]).resolve(strict=True))
for mode in (['keep'] if len(sys.argv)==3 else expected):
    lines = subprocess.check_output([exe,mode], timeout=5, text=True).splitlines()
    if len(lines)!=5 or lines[0]!="sec,in,out,drop,left,oldest_ms,last_id,resumes":
        sys.exit("Expected the CSV header and four rows.")
    for i,row in enumerate(csv.reader(lines[1:]),1):
        want = (i,)+expected[mode][i-1]
        if tuple(map(int,row)) != want:
            sys.exit(f"FAIL {mode} t={i}s expected={want} got={','.join(row)}")
    print("PASS", mode)
