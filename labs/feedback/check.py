"""Independent scenario results, threshold tests, and per-window conservation."""
import argparse
from trace import run,SCENARIOS,Report

def require(ok,name):
    if not ok:raise SystemExit("FAIL "+name)

def judge(Controller):
    normal=Report(800,0,0,False)
    growing=Report(500,60,10,False)
    c=Controller()
    require(c.step(growing,0)==(800,"rising"),"one 10 ms increase is a warning")
    require(c.step(growing,0)==(400,"cut"),"two 10 ms increases")
    require(c.step(Report(200,15,0,True),0)==(400,"source"),"source-limited")
    for _ in range(7):require(c.step(Report(400,15,0,False),1)[0]==400,"pending")
    for _ in range(3):require(c.step(Report(400,16,0,False),0)[0]==400,"over 15")
    for _ in range(2):require(c.step(normal,0)[0]==400,"no early increase")
    require(c.step(Report(400,15,0,False),0)==(440,"try"),"third quiet window")
    for _ in range(3):require(c.step(None,0)==(440,"wait"),"gap")
    require(c.step(None,0)==(400,"stale"),"missing four")
    for _ in range(2):c.step(Report(100,120,40,False),0)
    require(c.target==320,"minimum")
    for _ in range(2):c.step(Report(900,30,20,False),0)
    require(c.target==320,"decrease must not increase")
    for _ in range(63):c.step(normal,0)
    require(c.target==800,"maximum")
    changed=Controller()
    for _ in range(2):changed.step(Report(350,20,10,False),0)
    for _ in range(4):changed.step(None,0)
    for _ in range(6):changed.step(normal,1)
    require(changed.target==320,"a single pending bit still matters")
    for _ in range(2):require(changed.step(normal,0)==(320,"hold"),"post-drain wait")
    require(changed.step(normal,0)==(360,"try"),"post-drain trial")
    print("PASS decision boundaries")
    expected={
        # peak sender bits, peak path bits, peak waiting estimate ms, last target kbit/s
        "fixed":(0,690000,1380,800),
        "adapt":(64000,90000,180,680),
        "late":(160000,90000,180,600),
        "extra":(244000,126000,252,400),
        "reserve":(64000,90000,180,680),
        "quiet":(0,0,0,800),
        "missing":(64000,150000,300,640),
        "encode-only":(0,150000,300,680),
        "pace-only":(1312000,90000,180,400),
    }
    for mode in SCENARIOS:
        rows=list(run(Controller(),mode))
        total=0
        for row in rows:
            total+=100*(row["video_kbps"]+80+row["extra_kbps"]-row["arrived_kbps"])
            require(total==row["send_bits"]+row["path_bits"],"unexplained bits")
        result=tuple(max(row[key] for row in rows) for key in ("send_bits","path_bits","wait_ms"))+(rows[-1]["target_kbps"],)
        require(result==expected[mode],f"{mode}: {result}")
        print("PASS",mode,*result)
        if mode=="adapt":
            for step,values in {5:(800,720,0,30000),8:(400,720,32000,88000),
                                10:(400,320,56000,84000),17:(400,320,0,70000),
                                24:(400,320,0,0),28:(440,320,0,0)}.items():
                row=rows[step-1]
                actual=tuple(row[key] for key in ("target_kbps","video_kbps","send_bits","path_bits"))
                require(actual==values,f"step={step} actual={actual}")
    print("PASS 9 x 48 simulated windows, not a real transport test")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--student",action="store_true")
    args=parser.parse_args()
    if args.student:from start import Controller
    else:from answer import Controller
    judge(Controller)
