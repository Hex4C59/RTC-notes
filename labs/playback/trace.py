"""Construct a virtual 48 kHz audio clock from decoded fixture timestamps, then test a player."""
from pathlib import Path
import json
import os
import subprocess

HERE=Path(__file__).resolve().parent
WIN=os.name=="nt"

def require(ok,reason):
    if not ok:raise AssertionError(reason)

def build(path,student=False,source=None,sanitize=False,cxx="g++"):
    flags=["-Wall","-Wextra","-Wpedantic","-std=c++17"]
    if student:flags+=["-DPRACTICE"]
    if sanitize:
        if WIN:raise ValueError("Sanitizer option targets Linux.")
        flags+=["-g","-O1","-fno-omit-frame-pointer","-fsanitize=address,undefined",
                "-fno-sanitize-recover=all","-fno-pie","-no-pie"]
    else:flags+=["-O2"]
    subprocess.run([cxx,*flags,str(source or HERE/"play.cpp"),"-o",str(path)],check=True,timeout=90)

def play(binary,rows,*flags):
    text=rows if isinstance(rows,str) else "".join(" ".join(map(str,e))+"\n" for e in rows)
    process=subprocess.run([str(binary),*map(str,flags)],input=text,capture_output=True,
                           text=True,timeout=10)
    require(process.returncode==0,"player did not finish: "+process.stderr[:500])
    out=[json.loads(line) for line in process.stdout.splitlines()]
    messages=[line.split() for line in text.splitlines() if line.strip() and not line.startswith("#")]
    require(len(out)==len(messages),f"wanted {len(messages)} result lines, got {len(out)}")
    for data,parsed in zip(out,messages):
        require((data["at"],data["gen"],data["event"])==(int(parsed[0]),int(parsed[1]),parsed[2]),
                "result lost its input identity")
        require(data["depth"]>=0 and min(data["full"],data["late"],data["cleared"])>=0,"counts")
        if data["result"]!="submit":
            require((data["id"],data["pts"])==(-1,-1),"non-display event has picture")
    return out

def make_events(metadata,mode):
    rows=[(0,7,"open",0,0)]
    for p in metadata["points"]:
        t=p["pts_ms"]
        if mode=="loss" and 400<=t<800: continue
        if mode=="black":continue
        due=t+20
        if mode=="start":due+=140
        rows.append((due,7,"frame",p["id"],t))
    for t in range(60,2241,20):
        if mode=="freeze" and 600<=t<800:continue
        samples=(t-60)*48
        if mode=="audio-pause":
            samples-=max(0,min(80,t-700))*48
        rows.append((t,7,"tick",0,samples))
    rows.sort(key=lambda e:e[0])   # if times tie, frame first
    rows.append((2260,7,"stop",0,0))
    return rows

def summarize(rows,out,metadata,mode):
    shown=[e for e in out if e["result"]=="submit"]
    gaps=[b["at"]-a["at"] for a,b in zip(shown,shown[1:])]
    ids=[e["id"] for e in shown]
    stamp={e["id"]:e["pts_ms"] for e in metadata["points"]}
    require(ids==sorted(set(ids)) and all(e["pts"]==stamp.get(e["id"]) for e in shown),"wrong frame/PTS")
    flashes=[p["id"] for p in metadata["points"] if p["flash"]]
    offsets=[]
    for pulse,id_ in zip(metadata["audio_ms"],flashes):
        # Find the instant the model's audio playback counter passes the pulse.
        # Video tick suppression (freeze) does NOT pause audio.
        at=60+pulse
        if mode=="audio-pause" and pulse>640:at+=80
        submitted=next((e["at"] for e in shown if e["id"]==id_),None)
        offsets.append(at-submitted if submitted is not None else None)
    onset={"loss":460,"freeze":600,"start":0}.get(mode)
    after=None if onset is None else next((e["at"]-onset for e in shown if e["at"]>=onset),None)
    return {"mode":mode,"count":len(ids),"first_id":ids[0] if ids else None,
            "first_submit_ms":shown[0]["at"] if shown else None,
            "longest_gap_ms":max(gaps) if gaps else None,
            "audio_minus_video_ms":offsets,"fault_to_next_ms":after,
            "late":sum(e["late"] for e in out),"full":sum(e["full"] for e in out),
            "peak":max(e["depth"] for e in out),"real_screen":"unmeasured"}

def expected_fixture(delay=0,drift=0):
    return {"audio_ms":[400+delay,1400+delay+drift],
            "points":[{"id":i,"pts_ms":40*i,"flash":i in (10,35)} for i in range(50)]}

def scenario(binary,mode,meta=None,config=()):
    data=meta if meta is not None else expected_fixture()
    rows=make_events(data,mode)
    out=play(binary,rows,*config)
    return summarize(rows,out,data,mode),rows,out
