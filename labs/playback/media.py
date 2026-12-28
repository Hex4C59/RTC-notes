"""Generate and check a 2 s synthetic movie. All input stays local to the new directory."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import time
from source import W,H,RATE,SAMPLES,COUNT,FRAME_BYTES,FLASHES,raw,onsets,identify

def verify(cond,message):
    if not cond:raise AssertionError(message)

def call(args,folder):
    return subprocess.run(args,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          timeout=40,check=True).stdout

def version(name):
    return subprocess.check_output([name,"-version"],timeout=15).decode("utf-8","replace").splitlines()[0]

def encode(root,mode):
    fmt={"ffv1":["-c:v","ffv1","-level","3","-g","10"],
         "h264":["-c:v","libx264","-crf","14","-g","25","-bf","2",
                 "-x264-params","b-adapt=0:scenecut=0:keyint=25:min-keyint=25"],
         "h265":["-c:v","libx265","-crf","16","-g","25","-bf","2",
                 "-x265-params","pools=none:frame-threads=1:b-adapt=0:scenecut=0:log-level=error"]}[mode]
    name="clip.mkv" if mode=="ffv1" else "clip.mov"
    args=["ffmpeg","-nostdin","-hide_banner","-v","error","-n",
          "-f","rawvideo","-pixel_format","yuv420p","-video_size",f"{W}x{H}","-framerate",str(RATE),
          "-i","ids.yuv","-f","s16le","-ar",str(SAMPLES),"-ac","1","-i","pulse.pcm",
          "-map","0:v:0","-map","1:a:0",*fmt,"-threads:v","1","-pix_fmt","yuv420p",
          "-c:a","pcm_s16le"]
    if mode!="ffv1":args+=["-video_track_timescale","90000"]
    if mode=="h265":args+=["-tag:v","hvc1"]
    args.append(name)
    call(args,root)
    return name,args

def inspect(root,name):
    def probe(*options):
        return json.loads(call(["ffprobe","-v","error","-select_streams","v:0",*options,
                                "-of","json",name],root))
    details=probe("-show_streams","-show_entries","stream=codec_name,time_base,width,height")
    frames=probe("-show_frames","-show_entries",
                 "frame=key_frame,pict_type,best_effort_timestamp")["frames"]
    packets=probe("-show_packets","-show_entries","packet=pts,dts,duration,flags")["packets"]
    stream=details["streams"][0]
    base=Fraction(stream["time_base"])
    stamp=[Fraction(int(f["best_effort_timestamp"]))*base*1000 for f in frames]
    verify(stamp==[i*40 for i in range(COUNT)],f"unexpected presentation times: {stamp[:5]}")
    info={"stream":stream,"frames":frames,"packets":packets}
    (root/"probe.json").write_text(json.dumps(info,indent=1),encoding="utf-8")
    return [int(v) for v in stamp],info

def decode(root,name,mode):
    # The timestamp marks delivery to the program, including child process startup and pipe time.
    args=["ffmpeg","-nostdin","-v","error","-threads","1","-i",name,
          "-map","0:v:0","-an","-fps_mode","passthrough","-pix_fmt","yuv420p","-f","rawvideo","pipe:1"]
    points=[]
    raw_input=(root/"ids.yuv").read_bytes()
    with (root/"decoded.yuv").open("xb") as outfile, (root/"decoder.log").open("xb") as log:
        start=time.perf_counter_ns()
        with subprocess.Popen(args,cwd=root,stdout=subprocess.PIPE,stderr=log) as proc:
            try:
                for frame_id in range(COUNT):
                    data=proc.stdout.read(FRAME_BYTES)
                    got=time.perf_counter_ns()
                    verify(len(data)==FRAME_BYTES,"truncated raw frame, see decoder.log")
                    surface=bytearray(data[:W*H])
                    number,flash=identify(surface)
                    submitted=time.perf_counter_ns()
                    verify(number==frame_id and flash==(frame_id in FLASHES),f"unexpected pixels at {frame_id}")
                    if mode=="ffv1": verify(data==raw_input[frame_id*FRAME_BYTES:(frame_id+1)*FRAME_BYTES],
                                              "lossless check failed")
                    points.append({"id":number,"flash":flash,"read_us":(got-start)//1000,
                                   "surface_us":(submitted-start)//1000})
                    outfile.write(data)
                verify(proc.stdout.read(1)==b"","extra video frame")
                verify(proc.wait(timeout=10)==0,"decoder failed")
            finally:
                if proc.poll() is None:proc.kill()
    pcm=call(["ffmpeg","-nostdin","-v","error","-i",name,"-vn","-map","0:a:0",
              "-acodec","pcm_s16le","-ar",str(SAMPLES),"-ac","1","-f","s16le","pipe:1"],root)
    verify(pcm==(root/"pulse.pcm").read_bytes(),"decoded sound differs")
    (root/"decoded.pcm").write_bytes(pcm)
    return points,[n*1000/SAMPLES for n in onsets(pcm)]

def make(root,mode="ffv1",offset=0,drift=0):
    root=root.resolve()
    raw(root,offset,drift)
    name,args=encode(root,mode)
    stamps,info=inspect(root,name)
    points,pulses=decode(root,name,mode)
    for p,t in zip(points,stamps):p["pts_ms"]=t
    flashes=[p["pts_ms"] for p in points if p["flash"]]
    differences=[a-v for a,v in zip(pulses,flashes)]
    verify(differences==[offset,offset+drift],"wrong pulse timing")
    b=sum(f.get("pict_type")=="B" for f in info["frames"])
    if mode!="ffv1":verify(b>0,"this encoder did not emit B pictures")
    metrics={"clip":name,"codec":mode,"version":version("ffmpeg"),"probe_version":version("ffprobe"),
             "timeline_ms":stamps,"flash_ms":flashes,"audio_ms":pulses,
             "audio_minus_video_ms":differences,"b_pictures":b,
             "first_read_us":points[0]["read_us"],"first_memory_surface_us":points[0]["surface_us"],
             "decode_gap_max_us":max(y["surface_us"]-x["surface_us"] for x,y in zip(points,points[1:])),
             "real_screen":"unmeasured","commands":{"encode":args},"points":points}
    (root/"metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    return metrics

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--codec",choices=["ffv1","h264","h265"],default="ffv1")
    p.add_argument("--offset",type=int,default=0)
    p.add_argument("--drift",type=int,default=0)
    a=p.parse_args()
    try:
        result=make(a.out,a.codec,a.offset,a.drift)
    except ValueError as exc:raise SystemExit(str(exc)) from exc
    except FileExistsError as exc:raise SystemExit("Choose a NEW --out directory.") from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc}\n{(exc.stderr or b'').decode('utf-8','replace')[-1000:]}") from exc
    print(json.dumps({k:v for k,v in result.items() if k not in ("points","commands","timeline_ms")}))
if __name__=="__main__":main()
