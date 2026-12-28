"""Join independent teaching programs. Local adapter, no real identities, devices or network peers."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid
from time import perf_counter_ns

HERE=Path(__file__).resolve().parent
LABS=HERE.parent
sys.path.insert(0,str(LABS/"relay"))
sys.path.insert(0,str(LABS/"playback"))
import harness
import source
import media

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj
clock=module("studio_clock",LABS/"playback"/"trace.py")
WIN=os.name=="nt"
CASES=["normal","ack-lost","no-join","no-bytes","truncated","no-submit","freeze","recovered"]

def mode(practice,source=None):
    return "file" if source is not None else ("practice" if practice else "reference")

def configuration(args):
    return dict(run=uuid.uuid4().hex,codec=args.codec,version=args.version,
                room=mode(args.room_practice),
                relay=mode(args.relay_practice,args.relay_source),
                player=mode(args.player_practice,args.player_source),
                adapter=mode(args.student,args.file))

def executables(work,args):
    ext=".exe" if WIN else ""
    room=work/("roomtrace"+ext)
    relay=work/("relay"+ext)
    player=work/("play"+ext)
    env={**os.environ,"GOWORK":"off","GOPROXY":"off","GOTOOLCHAIN":"local"}
    tag=["-tags","practice"] if args.room_practice else []
    subprocess.run(["go","build",*tag,"-o",str(room),"./cmd/roomtrace"],cwd=LABS/"room",
                   env=env,timeout=180,check=True)
    harness.build(relay,source=args.relay_source,student=args.relay_practice,sanitize=args.sanitize)
    clock.build(player,source=args.player_source,student=args.player_practice,sanitize=args.sanitize)
    return room,relay,player

def lines(path):
    return [json.loads(item) for item in path.read_text(encoding="utf-8-sig").splitlines() if item.strip()]
def append(path,observations):
    with path.open("x",encoding="utf-8") as fp:
        for row in observations:fp.write(json.dumps(row,separators=(",",":"))+"\n")

def control(exe,scene,case,code,version):
    trace=[]
    last=-1
    actions=[]
    for step in scene:
        if step["at"]<last:raise ValueError("event time moved backwards")
        last=step["at"]
        body={k:v for k,v in step.items() if k!="at"}
        if body.get("action")=="video":body={"id":body["id"]}
        if case=="ack-lost" and body.get("fault")=="gate_down":body["fault"]="ack_lost"
        if case=="no-join" and body["id"]=="watch1":body["action"]="resume"
        actions.append(body)
    text="".join(json.dumps(row)+"\n" for row in actions)
    result=subprocess.run([str(exe)],input=text,text=True,capture_output=True,timeout=20,check=True)
    records=[json.loads(line) for line in result.stdout.splitlines()]
    if len(records)!=len(scene):raise ValueError("wrong count from roomtrace")
    api=code.Camera(version)
    for step,actual,request in zip(scene,records,actions):
        arg={k:v for k,v in step.items() if k!="at"} if step.get("action")=="video" else None
        view=actual["current"]
        camera=api.update(dict(view),arg)
        trace.append({"at":step["at"],"request":step["id"],"action":step.get("action","observe")
                      if arg else request.get("action","observe"),"session":view["session"],
                      "room":"r8","stream":f"r8/s{view['session']}/host",
                      "command_session":step.get("session"),"fault":request.get("fault",""),
                      "go":actual["result"],"watch":view["watch"],"voice":view["publish"],
                      "phase":view["phase"],"grant":view["grant"],"changes":actual["changes"],
                      "title_from":view["profile_source"],"video_adapter":camera})
    return trace

def video_source(work,codec):
    folder=work/"source"
    source.raw(folder)
    if codec=="raw":return folder,(folder/"ids.yuv").read_bytes(),"ids.yuv"
    file,_=media.encode(folder,codec)
    return folder,(folder/file).read_bytes(),file

def pipeline(folder,case,view,source_data,codec,relay,player):
    src,body,name=source_data
    result={"room":"r8","session":view["session"],"request":view["request"],"stream":view["stream"],
            "watch":view["watch"],"received_B":0,"verified_pictures":0,"submitted":0,"codec":codec,
            "first_submit_ms":None,"longest_gap_ms":None,"real_screen":"unmeasured",
            "received_first_us":None,"first_memory_copy_us":None,"payload_verified":False,
            "modeled_join_ms":view["at"]}
    if not view["watch"] or case=="no-bytes":return result
    data=body[:12] if case=="truncated" else body
    units=[harness.frame(i//24576,data[i:i+24576]) for i in range(0,len(data),24576)]
    received,stats=harness.pass_through(relay,units,4096,1500)
    rebuilt=b"".join(arrival[0][8:] for arrival in received)
    if rebuilt!=data: raise AssertionError("byte mismatch after relay")
    append(folder/"relay.jsonl",stats)
    append(folder/"chunks.jsonl",[
          {"n":harness.identifier(frame),"payload_B":len(frame)-8,
           "from_send_us":(end-start)//1000,"received_us":(end-received[0][1])//1000}
          for frame,start,end in received])
    result.update(received_B=len(rebuilt),payload_verified=rebuilt==body,
                  received_first_us=(received[0][2]-received[0][1])//1000)
    (folder/name).write_bytes(rebuilt)
    if codec=="raw":
        if len(rebuilt)!=source.COUNT*source.FRAME_BYTES:
            if case!="truncated": raise ValueError("unexpected source length")
            result["decoder"]="raw_length_rejected"
            return result
        meta={"points":[],"audio_ms":[]}
        for i in range(source.COUNT):
            n,flash=source.identify(rebuilt[i*source.FRAME_BYTES:(i+1)*source.FRAME_BYTES])
            if n!=i:raise ValueError("id mismatch")
            meta["points"].append({"id":i,"flash":flash,"pts_ms":i*40})
        result["decoder"]="raw_ids_only"
    else:
        try:stamps,info=media.inspect(folder,name)
        except subprocess.CalledProcessError:
            if case!="truncated":raise
            result["decoder"]="probe_rejected"
            return result
        if case=="truncated":raise AssertionError("expected the intentionally incomplete file to fail")
        for original in ("ids.yuv","pulse.pcm"):
            (folder/original).write_bytes((src/original).read_bytes())
        points,pulses=media.decode(folder,name,codec)
        for p,stamp in zip(points,stamps):p["pts_ms"]=stamp
        meta={"points":points,"audio_ms":pulses}
        result["decoder"]="ffmpeg_"+info["stream"]["codec_name"]
        result["first_memory_copy_us"]=points[0]["surface_us"]
    result["verified_pictures"]=len(meta["points"])
    mode={"no-submit":"start","freeze":"audio-pause","recovered":"audio-pause"}.get(case,"normal")
    settings=("--cap",4) if case=="recovered" else ()
    timing,inputs,output=clock.scenario(player,mode,meta,settings)
    append(folder/"player.jsonl",[dict(row,scene_ms=view["at"]+row["at"],input_value=inp[4],
                                    stream=view["stream"],session=view["session"],request=view["request"])
                                   for row,inp in zip(output,inputs)])
    result.update(submitted=timing["count"],first_submit_ms=timing["first_submit_ms"],
                  longest_gap_ms=timing["longest_gap_ms"],late=timing["late"],full=timing["full"],
                  audio_minus_video_ms=timing["audio_minus_video_ms"],policy=mode,
                  queue_cap=4 if settings else 3)
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--case",choices=["all",*CASES],default="normal")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--version",type=int,choices=[1,2],default=2)
    p.add_argument("--codec",choices=["raw","ffv1","h264"],default="ffv1")
    p.add_argument("--scene",type=Path,default=HERE/"scene.jsonl")
    p.add_argument("--sanitize",action="store_true")
    code=p.add_mutually_exclusive_group()
    code.add_argument("--student",action="store_true")
    code.add_argument("--file",type=Path)
    p.add_argument("--room-practice",action="store_true",help="build Go room/student with -tags practice")
    for name in ("relay","player"):
        selection=p.add_mutually_exclusive_group()
        selection.add_argument(f"--{name}-practice",action="store_true",help="build the C++ practice header")
        selection.add_argument(f"--{name}-source",type=Path,help="compile your own C++17 program")
    args=p.parse_args()
    config=configuration(args)
    impl=module("adapter",args.file or HERE/("student.py" if args.student else "reference.py"))
    scene=lines(args.scene)
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out/"studio.json").write_text(json.dumps(config,indent=2),encoding="utf-8")
    print("components",json.dumps(config),flush=True)
    with tempfile.TemporaryDirectory(prefix="studio-") as work:
        room,relay,player=executables(Path(work),args)
        prepared=video_source(Path(work),args.codec)
        for case in CASES if args.case=="all" else [args.case]:
            target=out/case
            target.mkdir()
            trace=control(room,scene,case,impl,args.version)
            append(target/"room.jsonl",trace)
            view=next(item for item in trace if item["request"]=="watch1")
            result=pipeline(target,case,view,prepared,args.codec,relay,player)
            result.update(case=case,run=config["run"],version=args.version,stage=impl.diagnose(dict(result)))
            (target/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
            print(case,result["stage"],"bytes",result["received_B"],"pictures",result["verified_pictures"],
                  "submitted",result["submitted"],"gap_ms",result["longest_gap_ms"])
if __name__=="__main__":main()
