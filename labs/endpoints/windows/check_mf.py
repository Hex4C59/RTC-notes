"""Build from a Visual Studio x64 shell, run with one generated H.264 file only."""
import argparse
from pathlib import Path
import subprocess
import sys

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/"playback"))
from source import raw

def ensure(cond,msg):
    if not cond:raise AssertionError(msg)

def decode(folder,flags,stem):
    proc=subprocess.run([str(folder/"read_mf.exe"),*flags],cwd=folder,capture_output=True,timeout=20)
    (folder/(stem+".txt")).write_bytes(proc.stdout+proc.stderr)
    rows=[tuple(map(int,line.split()[1:])) for line in proc.stdout.splitlines() if line.startswith(b"frame ")]
    return proc,rows

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    opts=parser.parse_args()
    folder=opts.out.resolve()
    raw(folder)
    subprocess.run(["cl.exe","/nologo","/std:c++17","/EHsc","/W4","/WX","/utf-8","/O2",
                    str(here/"read_mf.cpp"),"/link","mfplat.lib","mfreadwrite.lib","mfuuid.lib",
                    "ole32.lib"],cwd=folder,check=True,timeout=90)
    bad,_=decode(folder,[],"missing")
    ensure(bad.returncode==1 and b"expected a local" in bad.stderr,"missing file not rejected")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-f","rawvideo","-framerate","25",
                    "-video_size","160x96","-pixel_format","yuv420p","-i","ids.yuv","-an",
                    "-c:v","libx264","-crf","14","-g","25","-bf","2","-threads:v","1",
                    "-x264-params","b-adapt=0:scenecut=0:keyint=25:min-keyint=25",
                    "-video_track_timescale","90000","lesson.mp4"],cwd=folder,check=True,timeout=40)
    ok,rows=decode(folder,[],"proper")
    ensure(ok.returncode==0 and b"end 50" in ok.stdout,"see proper.txt for failed step and HRESULT")
    ensure([n for n,_,_,_ in rows]==list(range(50)),"incorrect luma ID")
    start=rows[0][1]
    ensure([t-start for _,t,_,_ in rows]==[400000*i for i in range(50)],"time delta in 100 ns")
    ensure([n for n,_,_,flash in rows if flash]==[10,35],"pulse locations")
    print("PASS missing file, ids=0..49 start_100ns=",start,"interval_100ns=400000",
          "pitches=",sorted(set(row[2] for row in rows)),"flashes=10,35 end=50")
    broken,naive=decode(folder,["--ignore-pitch"],"ignored-pitch")
    if all(pitch==160 for _,_,pitch,_ in rows):
        ensure(broken.returncode==0 and naive==rows,"no-padding input changed")
        print("SKIP pitch fault invisible on this tightly packed output")
    else:
        mismatches=[i for i in range(min(len(rows),len(naive))) if rows[i]!=naive[i]]
        ensure(broken.returncode!=0 or bool(mismatches),"naive offset did not change any ID or flash")
        print("FAULT using width instead of pitch, complete rows",len(naive),
              "wrong rows",len(mismatches),"first wrong row",mismatches[:1],"exit",broken.returncode)
    recovered,last=decode(folder,[],"recovered")
    ensure(recovered.returncode==0 and last==rows,"recovery differs")
    print("PASS restored rows, decode to memory only")

if __name__=="__main__":main()
