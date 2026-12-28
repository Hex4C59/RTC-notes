"""One AVC slice per picture. Reuse the vault's independent Annex B splitter and pixel fixture."""
import argparse
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
from check import HERE, WIN, require, build, pieces, run, of, text
sys.path.insert(0,str(HERE.parent/"h264-rtp"))
sys.path.insert(0,str(HERE.parent/"playback"))
from run_lab import nals
from source import COUNT,FRAME_BYTES,picture,identify

def av(root,*args):
    return subprocess.run(["ffmpeg","-v","error","-nostdin","-n",*args],cwd=root,
                          check=True,capture_output=True,timeout=45).stdout

def split(root,encoded):
    if encoded is None:
        with (root/"source.yuv").open("xb") as fp:
            for i in range(COUNT):fp.write(picture(i))
        av(root,"-f","rawvideo","-pixel_format","yuv420p","-video_size","160x96",
           "-framerate","25","-i","source.yuv","-frames:v","50","-c:v","libx264",
           "-threads","1","-refs","1","-crf","14","-bf","0","-g","10",
           "-x264-params","slices=1:aud=1:repeat-headers=1:scenecut=0:keyint=10:min-keyint=10",
           "-f","h264","source.264")
    else:
        require(encoded.is_file() and encoded.name=="source.264" and encoded.stat().st_size<1000000,
                "use the unmodified lesson source.264")
        shutil.copyfile(encoded,root/"source.264")
    groups=[]
    for n in nals((root/"source.264").read_bytes()):
        if n[0]&31==9:groups.append([])
        require(groups,"need AUD delimiters")
        groups[-1].append(n)
    require(len(groups)==50,"need 50 groups")
    prefixes=[]
    slices=[]
    for i,g in enumerate(groups):
        vcl=[j for j,n in enumerate(g) if n[0]&31 in (1,5)]
        require(vcl==[len(g)-1],"one final slice required")
        require((g[-1][0]&31)==(1 if i%10 else 5),"need IDR every ten pictures")
        require(4<=len(g[-1])<=4200,"slice size outside test profile")
        prefixes.append(g[:-1])
        slices.append(g[-1])
    return prefixes,slices

def replay(binary,root,prefixes,slices,mode):
    events=[]
    for i,nal in enumerate(slices):
        start=i*40
        first,middle,last=pieces(65534+3*i,i,nal)
        events+=[(start,first),(start+1,last),(start+9,None)]
        middle_time=4
        if i==4:middle_time={"order":4,"repair":30,"loss":None,"late":81}[mode]
        if middle_time is not None:events.append((start+middle_time,middle))
    events.append((2040,None))
    body=text(events)
    (root/(mode+".txt")).write_text(body,encoding="ascii")
    lines=run(binary,body,"--frames",COUNT)
    (root/(mode+".log")).write_text("\n".join(lines)+"\n",encoding="ascii")
    frames=of(lines,"FRAME")
    ids=[]
    restored=bytearray()
    for line in frames:
        _,deadline,index,data=line.split()
        i=int(index)
        nal=bytes.fromhex(data)
        require(nal==slices[i] and int(deadline)==i*40+80,"receiver changed bytes or decision time")
        ids.append(i)
        for part in [*prefixes[i],nal]:restored+=b"\0\0\0\1"+part
    path=mode+".264"
    (root/path).write_bytes(restored)
    raw=av(root,"-f","h264","-i",path,"-an","-fps_mode","passthrough","-pix_fmt","yuv420p",
           "-threads","1","-f","rawvideo","pipe:1")
    require(len(raw)%FRAME_BYTES==0,"short decoded screen")
    actual=[identify(raw[i:i+FRAME_BYTES])[0] for i in range(0,len(raw),FRAME_BYTES)]
    lost=mode in ("loss","late")
    wanted=[i for i in range(50) if not (lost and 4<=i<10)]
    require(wanted==actual==ids,"decoded ids differ")
    require(len(of(lines,"NACK"))==int(mode!="order"),"unexpected requests")
    require(len(of(lines,"PLI"))==int(lost),"unexpected refresh requests")
    require(("PACKET 241 4 late" in lines)==(mode=="late"),"missing late record")
    report={"mode":mode,"nack":of(lines,"NACK"),"pli":of(lines,"PLI"),
            "dropped":of(lines,"DROP"),"decoded_ids":actual,
            "longest_content_gap_ms":max((b-a)*40 for a,b in zip(actual,actual[1:])),
            "deadline_to_refresh_ms":(10-4)*40 if lost else None}
    (root/(mode+".json")).write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(mode,"decoded",len(actual),"near loss",actual[2:7],"nack",len(report["nack"]),
          "pli",len(report["pli"]),"gap_ms",report["longest_content_gap_ms"])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--encoded",type=Path,help="lesson source.264 instead of invoking x264")
    ap.add_argument("--mode",choices=["order","repair","loss","late","all"],default="all")
    ap.add_argument("--sanitize",action="store_true")
    group=ap.add_mutually_exclusive_group()
    group.add_argument("--student",action="store_true")
    group.add_argument("--source",type=Path)
    a=ap.parse_args()
    root=a.out.resolve()
    root.mkdir(parents=True,exist_ok=False)
    prefixes,slices=split(root,a.encoded)
    with tempfile.TemporaryDirectory(prefix="rtp-video-") as d:
        executable=Path(d)/("receive.exe" if WIN else "receive")
        build(executable,a.student,a.source,a.sanitize)
        for mode in ["order","repair","loss","late"]:
            if a.mode in ("all",mode):replay(executable,root,prefixes,slices,mode)
    print("PASS real slice bytes and decoded picture ids; packet events simulated, configuration supplied separately")

if __name__=="__main__":
    try:main()
    except subprocess.CalledProcessError as err:
        raise SystemExit(f"{err}\n{(err.stderr or b'').decode('utf8','replace')[-800:]}") from err
