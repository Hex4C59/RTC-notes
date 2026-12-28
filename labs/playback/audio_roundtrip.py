"""Check the effect of two lossy audio codec/container pairs on test pulses."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from source import audio,onsets,SAMPLES
from media import call,version

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--codec",choices=["aac","opus","both"],default="both")
    p.add_argument("--threshold",type=int,default=4000)
    args=p.parse_args()
    if not 500<=args.threshold<=7000:p.error("threshold 500..7000")
    original=audio()
    print(version("ffmpeg"))
    print("source",len(original),"B onset samples",onsets(original,args.threshold))
    with tempfile.TemporaryDirectory(prefix="pulses-") as d:
        root=Path(d)
        (root/"sound.pcm").write_bytes(original)
        for kind in ["aac","opus"]:
            if args.codec not in (kind,"both"):continue
            filename="lesson.m4a" if kind=="aac" else "lesson.ogg"
            choice=["-c:a","aac","-profile:a","aac_low","-f","mp4"] if kind=="aac" else [
                    "-c:a","libopus","-application","voip","-frame_duration","20"]
            call(["ffmpeg","-v","error","-nostdin","-n","-f","s16le","-ar",str(SAMPLES),"-ac","1",
                  "-i","sound.pcm",*choice,"-b:a","48k",filename],root)
            stream=json.loads(call(["ffprobe","-v","error","-select_streams","a:0",
                "-show_entries","stream=sample_rate,codec_name,profile,channels,time_base,duration",
                "-of","json",filename],root))["streams"][0]
            decoded=call(["ffmpeg","-nostdin","-v","error","-i",filename,"-ar","48000","-ac","1",
                          "-f","s16le","pipe:1"],root)
            points=onsets(decoded,args.threshold)
            delta=[a-b for a,b in zip(points,onsets(original,args.threshold))]
            print(json.dumps({"name":filename,"file_B":(root/filename).stat().st_size,"stream":stream,
                    "output_samples":len(decoded)//2,"positions":points,"shift_samples":delta,
                    "threshold":args.threshold}))
            if len(points)!=2 or stream["codec_name"]!=kind or max(map(abs,delta))>480:
                raise ValueError("inspect priming, container timestamps, silence and threshold")
    print("PASS pulse checks, tolerance=10ms, no physical playback")

if __name__=="__main__":
    try:main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc}\n{(exc.stderr or b'').decode('utf-8','replace')[-600:]}") from exc
