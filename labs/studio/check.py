"""Grade the externally observable decisions of the additional joint-lab adapter."""
import argparse
import importlib.util
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
expected={
    "normal":("submitted_screen_unknown",50,40),
    "ack-lost":("submitted_screen_unknown",50,40),
    "no-join":("watch_denied",0,None),
    "no-bytes":("no_bytes",0,None),
    "truncated":("no_verified_picture",0,None),
    "no-submit":("no_submission",0,None),
    "freeze":("submission_gap",20,1320),
    "recovered":("submitted_screen_unknown",50,120),
}
def require(ok,why):
    if not ok:raise SystemExit("FAIL "+str(why))

def load(file):
    spec=importlib.util.spec_from_file_location("student_task",file)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def flags(module,seed):
    rng=random.Random(seed)
    for attempt in range(24):
        camera=module.Camera(2)
        session=rng.randint(1,10000)
        grant=rng.randint(10,500)
        view={"watch":True,"publish":True,"phase":"speaking","holder":"a","grant":grant,"session":session}
        cmd={"id":f"r{attempt}","actor":"a","session":session,"grant":grant,"action":"video",
             "revision":rng.randint(2,40),"enabled":True}
        def expect(snapshot,request,code,enabled,rev,replay=False):
            copy=dict(request) if request is not None else None
            got=camera.update(dict(snapshot),copy)
            want={"code":code,"camera":enabled,"revision":rev,"replay":replay}
            require(got==want,f"view={snapshot} request={request} got={got} want={want}")
        base=cmd["revision"]
        expect(view,None,"observe",False,0)
        expect(view,dict(cmd,actor="b"),"denied",False,0)
        expect(view,dict(cmd,enabled=1),"invalid",False,0)
        expect(view,dict(cmd,grant=True),"invalid",False,0)
        expect(view,cmd,"ok",True,base)
        expect(view,cmd,"ok",True,base,True)
        expect(view,dict(cmd,enabled=False),"conflict",True,base)
        expect(view,dict(cmd,id="next",enabled=False,revision=base+1),"ok",False,base+1)
        expect(view,cmd,"ok",False,base+1,True)
        expect(view,dict(cmd,id="late"),"stale",False,base+1)
        expect(view,dict(cmd,id="latest",revision=base+3),"ok",True,base+3)
        expect(dict(view,phase="revoking"),dict(cmd,id="during"),"stale",False,0)
        renewed=dict(view,grant=grant+2)
        expect(renewed,None,"observe",False,0)
        expect(renewed,dict(cmd,id="old",revision=base+5),"stale",False,0)
        expect(renewed,dict(cmd,id="fresh",grant=grant+2,revision=1),"ok",True,1)
        expect(dict(view,session=session+1),dict(cmd,id="old2"),"stale",False,0)
        expect(dict(view,watch=False),dict(cmd,id="left"),"stale",False,0)
        legacy=module.Camera(1).update(view,cmd)
        require(legacy=={"code":"unsupported","camera":False,"revision":0,"replay":False},"legacy")
    print("PASS permissions 24 variants x 18 observations seed",seed)

def stages(module):
    base={"watch":True,"received_B":1,"verified_pictures":3,"submitted":2,"longest_gap_ms":40}
    for change,want in [
        ({"watch":False},"watch_denied"),({"received_B":0},"no_bytes"),
        ({"verified_pictures":0},"no_verified_picture"),({"submitted":0},"no_submission"),
        ({"longest_gap_ms":None,"submitted":1},"submitted_screen_unknown"),
        ({"longest_gap_ms":200},"submitted_screen_unknown"),({"longest_gap_ms":201},"submission_gap")]:
        got=module.diagnose({**base,**change})
        require(got==want,(got,want))
    print("PASS diagnostic boundaries 7")

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
def grade(folder,case,config):
    path=folder/"result.json"
    require(path.is_file(),f"{case} missing result.json, run all cases in one new folder")
    result=read(path)
    for name in ("run","codec","version"):
        require(name in config and result.get(name)==config[name],f"{case} different {name} from studio.json")
    require(result["case"]==case and result["session"]==1 and result["request"]=="watch1",case)
    actual=(result["stage"],result["submitted"],result["longest_gap_ms"])
    require(actual==expected[case],f"{case} got {actual} want {expected[case]}")
    require(result["real_screen"]=="unmeasured","no physical evidence")
    trace=rows(folder/"room.jsonl")
    def at(t):
        return next(e for e in trace if e["at"]==t)
    if case=="no-join":
        require(not at(20)["watch"] and result["received_B"]==0,"denied must not subscribe")
        return
    require(at(120)["go"]["code"]=="reply_lost" and at(140)["go"]["replay"] and at(140)["changes"]==1,
            "grant replay")
    require(at(600)["go"]["code"]=="pending" and at(600)["voice"]==(case!="ack-lost"),"pending ambiguous")
    require(at(700)["phase"]=="revoking","restart lost intent")
    require(at(800)["watch"] and not at(800)["voice"] and at(800)["changes"]==2,"repair")
    require(at(840)["go"]["replay"] and not at(840)["voice"],"historical result")
    require(at(1000)["title_from"]=="store" and at(1160)["grant"]==3,"rejoin")
    require(at(1600)["watch"] and not at(1600)["voice"],"second revoke")
    require(not at(2400)["watch"] and at(2520)["session"]==2 and at(2520)["go"]["code"]=="stale","old session")
    if result["version"]==2:
        for t,truth,code in [(200,True,"ok"),(340,False,"ok"),(380,False,"ok"),(400,False,"stale"),
                 (1160,False,"observe"),(1180,False,"stale"),(1200,False,"denied"),
                 (1240,True,"ok"),(1600,False,"observe")]:
            check=at(t)["video_adapter"]
            require((check["camera"],check["code"])==(truth,code),f"v2 at {t}: {check}")
    else:require(all(e["video_adapter"]["camera"] is False for e in trace),"v1 enabled")
    if case=="no-bytes":
        require(result["received_B"]==0,"no source")
        return
    network=rows(folder/"relay.jsonl")
    chunks=rows(folder/"chunks.jsonl")
    require(network[-1]["active"]==0 and sum(c["payload_B"] for c in chunks)==result["received_B"],"relay evidence")
    if case=="truncated":
        require(result["received_B"]==12 and not result["payload_verified"],"truncated")
        return
    require(result["payload_verified"] and result["verified_pictures"]==50,"media")
    actual=[e for e in rows(folder/"player.jsonl") if e["result"]=="submit"]
    require(len(actual)==result["submitted"] and all(e["gen"]==7 and e["stream"]==result["stream"] for e in actual),
            "player identity")
    if case in ("normal","ack-lost","recovered"):
        require([e["id"] for e in actual]==list(range(50)),"playout IDs")
        require(any(600<e["scene_ms"]<800 for e in actual) and any(e["scene_ms"]>1600 for e in actual),
                "must keep watching during and after revoke")
    if case=="no-submit":require(result["late"]==50,"look for late drops")

def main():
    p=argparse.ArgumentParser()
    which=p.add_mutually_exclusive_group()
    which.add_argument("--student",action="store_true")
    which.add_argument("--file",type=Path)
    p.add_argument("--seed",type=int,default=124)
    p.add_argument("--report",type=Path,help="grade a default scene run with --case all")
    p.add_argument("--require",choices=["room","relay","player","adapter"],action="append",default=[],
                   help="require a practice or external implementation in the report; repeat for several")
    args=p.parse_args()
    if args.require and not args.report:p.error("--require needs --report")
    program=load(args.file or HERE/("student.py" if args.student else "reference.py"))
    flags(program,args.seed)
    stages(program)
    if args.report:
        manifest=args.report/"studio.json"
        require(manifest.is_file(),"missing studio.json, run the updated run.py first")
        config=read(manifest)
        for name in args.require:
            require(config.get(name) in ("practice","file"),f"{name} did not use practice or file")
        mode="file" if args.file else ("practice" if args.student else "reference")
        require(config.get("adapter")==mode,"run and check must use the same adapter option")
        for name in expected:
            grade(args.report/name,name,config)
            print("PASS",name)

if __name__=="__main__":main()
