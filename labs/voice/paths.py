"""Synthetic local voice processing. No devices, speech recording or network."""
import argparse
import csv
import json
import math
from pathlib import Path
import random
import shlex
import subprocess
import sys
import wave
from array import array
from tempfile import TemporaryDirectory

RATE, BLOCK, COUNT, DELAY = 16000, 160, 1200, 640
# Use the last second of each two-second stage. Intervals are [start, end).
WINDOWS = [("quiet", 1), ("echo", 3), ("both", 5), ("noise", 7), ("soft", 9), ("loud", 11)]
HERE = Path(__file__).resolve().parent


def check(ok, why):
    if not ok:
        raise ValueError(why)


def rms(x):
    return math.sqrt(sum(v*v for v in x)/len(x))


def history(samples, at):
    # An extra, weaker path returns 80 samples (5 ms) later.
    return ((samples[at-DELAY] if at >= DELAY else 0) // 2
            + (samples[at-DELAY-80] if at >= DELAY+80 else 0) // 8)


def generate(seed):
    rng = random.Random(seed)
    ref, near, noise, mic = [], [], [], []
    x = 0
    # Filtered artificial noise on the far side. The near side is an amplitude test.
    for i in range(RATE*12):
        x = (3*x + rng.randint(-15500, 15500)) // 4
        ref.append(x if RATE*2 <= i < RATE*6 else 0)
        phase = 2*math.pi*193*i/RATE
        tone = (math.sin(phase) + 0.3*math.sin(2*phase)) * (0.65 + 0.3*math.sin(2*math.pi*i*4/RATE))
        amplitude = (4000 if RATE*4 <= i < RATE*6 else
                     650 if RATE*8 <= i < RATE*10 else 20000 if i >= RATE*10 else 0)
        near.append(round(amplitude*tone))
        noise.append(rng.randint(-1000, 1000) if RATE*6 <= i < RATE*10 else 0)
        mic.append(near[-1] + noise[-1] + history(ref, i))
    check(min(mic) >= -32768 and max(mic) < 32768, "sample out of range")
    return ref, mic, near, noise


def model(ref, mic, delay):
    # This is an oracle with exactly known taps, not a real echo estimator.
    used = [history(ref, i+DELAY-delay) for i in range(len(mic))]
    return [v-e for v,e in zip(mic,used)]


def save(root, name, samples):
    pcm = array("h", samples)
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(root/(name+".wav")), "wb") as f:
        f.setparams((1,2,RATE,0,'NONE','not compressed'))
        f.writeframes(pcm.tobytes())


def apm_runs(root, ref, mic, opts):
    check(sys.platform.startswith("linux"), "Use Ubuntu 24.04 for --apm")
    if opts.root:
        sdk=opts.root.resolve()
        extra=["-DWEBRTC_AUDIO_PROCESSING_ONLY_BUILD", "-DWEBRTC_POSIX",
               "-isystem", str(sdk/"include/webrtc_audio_processing"),
               str(sdk/"lib/x86_64-linux-gnu/libwebrtc_audio_processing.a"), "-pthread"]
    else:
        name="webrtc-audio-processing"
        version=subprocess.check_output(["pkg-config","--modversion",name],text=True).strip()
        check(version=="0.3.1","use the separate 0.3.1 package for this example")
        extra=shlex.split(subprocess.check_output(["pkg-config","--cflags","--libs",name],text=True))
    lines=[]
    for i in range(0, len(mic), BLOCK):
        lines.append(" ".join(map(str,ref[i:i+BLOCK]+mic[i:i+BLOCK])))
    full="\n".join(lines)+"\n"
    with TemporaryDirectory(dir=root) as work:
        exe=Path(work)/"apm"
        cmd=["g++","-std=c++17","-O1","-g","-Wall","-Wextra",str(HERE/"apm.cpp"),*extra,"-o",str(exe)]
        if opts.sanitize:
            cmd+=["-fsanitize=address,undefined","-fno-pie","-no-pie","-fno-sanitize-recover=all"]
        subprocess.run(cmd,check=True,timeout=120)
        bad=subprocess.run([str(exe),"all"],input="",capture_output=True,text=True,timeout=15)
        check(bad.returncode!=0 and "short reference" in bad.stderr,"missing input not rejected")
        for mode in ("vad","aec","wrong","ns","agc","all"):
            result=subprocess.run([str(exe),mode],input=full,text=True,stdout=subprocess.PIPE,
                                  timeout=90,check=True)
            audio, voice=[],[]
            for index,line in enumerate(result.stdout.splitlines()):
                row=list(map(int,line.split()))
                check(len(row)==162 and row[0]==index and row[1] in (0,1), mode+" block")
                voice.append(row[1])
                audio.extend(row[2:])
            check(len(voice)==COUNT and len(audio)==len(mic), mode+" duration")
            yield mode, audio, voice


def measure(name, audio, vad):
    for stage, sec in WINDOWS:
        chunk=audio[sec*RATE:(sec+1)*RATE]
        yield dict(mode=name,stage=stage,second=sec,
                   rms=round(rms(chunk),2), peak=max(map(abs,chunk)),
                   at_limit=sum(v in (-32768,32767) for v in chunk),
                   flagged=sum(vad[sec*100:(sec+1)*100]) if vad else None)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--seed",type=int,default=580)
    parser.add_argument("--apm",action="store_true")
    parser.add_argument("--root",type=Path,help="Ubuntu 24.04 x86-64 extracted SDK usr/ directory")
    parser.add_argument("--sanitize",action="store_true")
    args=parser.parse_args()
    if not args.apm and (args.root or args.sanitize):
        parser.error("--root and --sanitize require --apm")
    root=args.out.resolve()
    root.mkdir(exist_ok=False)
    ref,mic,near,noise=generate(args.seed)
    clean=model(ref,mic,DELAY)
    wrong=model(ref,mic,DELAY+BLOCK)
    doubled=[max(-32768,min(32767,v*2)) for v in mic]
    check(clean==[n+x for n,x in zip(near,noise)],"exact path")
    check(rms(wrong[3*RATE:4*RATE])>0,"wrong delay should leave echo")
    check(32767 in doubled and -32768 in doubled,"missing clipping")
    save(root,"reference",ref)
    save(root,"local",near)
    samples=[("mic",mic,None),("known",clean,None),("delay50",wrong,None),("gain2",doubled,None)]
    if args.apm:
        samples.extend(apm_runs(root,ref,mic,args))
        by={k:v for k,v,_ in samples}
        check(by["vad"]==mic,"VAD-only should preserve PCM here")
        for key in ("aec","ns","agc","all"):
            check(by[key]!=mic,key+" unexpectedly unchanged")
        check(by["wrong"]!=by["aec"], "reference did not affect output")
    rows=[]
    for key,data,voice in samples:
        save(root,key,data)
        rows.extend(measure(key,data,voice))
    with (root/"levels.csv").open("x",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (root/"summary.json").write_text(json.dumps({"scope":"generated input, no real speech or devices",
        "apm":args.apm,"rate":RATE,"seed":args.seed,"stages":rows},indent=2)+"\n",encoding="utf-8")
    print("RMS in PCM units", " ".join(x for x,_ in WINDOWS))
    for name,_,_ in samples:
        print(name,*[r["rms"] for r in rows if r["mode"]==name])
    print("PASS",len(rows),"windows, 12 s per path, model" + (" and APM" if args.apm else ""))


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,subprocess.SubprocessError) as error:
        raise SystemExit(f"FAIL: {error}")
