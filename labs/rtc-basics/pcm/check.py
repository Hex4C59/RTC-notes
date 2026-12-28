"""C++17 block assembly. Only generated PCM and the course's one-second sample."""
import argparse
import os
from pathlib import Path
import random
import shutil
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def invoke(binary, hz, channels, calls):
    data = [f"{hz} {channels}"]
    for chunk in calls:
        if chunk is None:
            data.append("finish")
        else:
            data.append("push " + str(len(chunk)) + " " + " ".join(map(str, chunk)))
    result = subprocess.run([str(binary)], input="\n".join(data)+"\n", text=True,
                            stdout=subprocess.PIPE, timeout=15, check=True)
    return result.stdout.splitlines()


def check(binary, rate, channels, calls, tag):
    # Independent oracle. Use the entire input prefix at each boundary.
    lines = iter(invoke(binary, rate, channels, calls))
    complete = []
    position = 0
    saved = []
    unit = (rate * 20 // 1000) * channels
    stopped = False
    for number, chunk in enumerate(calls, 1):
        step = f"{tag}: call {number}"
        error = None
        if chunk is None:
            stopped = True
        elif stopped:
            error = "closed"
        elif len(chunk) % channels:
            error = "invalid"
        else:
            complete.extend(chunk)
        end = len(complete) if stopped else (len(complete)//unit) * unit
        if error:
            require(next(lines, "") == error, f"{step} expected {error}")
        while position < end:
            line = next(lines, "").split()
            first = position // channels
            require(len(line) >= 2 and line[:2] == ["block", str(first)],
                    f"{step} expected a block at {first}, got {line[:2]}")
            values = list(map(int, line[2:]))
            to = min(end, position+unit)
            want = complete[position:to]
            require(len(values) == len(want),
                    f"{step} first={first} expected {len(want)} values, got {len(values)}")
            if values != want:
                idx = next(i for i, value in enumerate(values) if value != want[i])
                raise ValueError(f"{step} first={first} offset={idx} want {want[idx]} got {values[idx]}")
            saved.append((first, values))
            position = to
        require(next(lines, "") == "done", f"{step} extra output or missing end")
    require(next(lines, None) is None, f"{tag} extra result")
    return saved


def one_second(binary, root, path):
    if path:
        require(path.is_file() and path.stat().st_size == 96000,
                "expected a one-second 48000 Hz mono s16le file, exactly 96000 bytes")
        raw = path.read_bytes()
    else:
        raw = struct.pack("<48000h", *(i % 2000 - 1000 for i in range(48000)))
    x = struct.unpack("<48000h", raw)
    calls, offset = [], 0
    for n in [300, 180, 480, 2031, 199, 683] * 13:
        if offset >= len(x):
            break
        calls.append(x[offset:offset+n])
        offset += n
    require(offset >= len(x), "short fixture")
    rows = check(binary, 48000, 1, calls+[None, None, []], "one-second")
    require(len(rows) == 50, "expected fifty blocks")
    body = ["file,first_sample,ms,bytes"]
    for i, (first, values) in enumerate(rows):
        blob = struct.pack("<960h", *values)
        name = f"part-{i:02}.s16le"
        (root/name).write_bytes(blob)
        body.append(f"{name},{first},{first*1000//48000},{len(blob)}")
    (root/"index.csv").write_text("\n".join(body)+"\n", encoding="utf-8")
    back = b"".join(p.read_bytes() for p in sorted(root.glob("part-*.s16le")))
    require(back == raw, "reassembled bytes differ")
    print("50 x 1920 B, t=0..980 ms, byte comparison OK")


def test(binary, seed):
    x = list(range(980))
    check(binary,48000,1,[x[:300], x[300:480], x[480:960], x[960:], None, None, []], "300+180+480")
    check(binary,16000,2,[[10,20],[-1],[1,-1]*319,None,[]],"stereo")
    for rate,ch in [(0,1),(44100,2),(48000,0),(16000,3)]:
        require(invoke(binary,rate,ch,[])==["format"], "expected format rejection")
    rng = random.Random(seed)
    for rate in (16000,48000):
        for ch in (1,2):
            step=rate//50
            for n in [0,1,step-1,step,step+1,2*step,9*step+7]:
                samples=[rng.randint(-32768,32767) for _ in range(n*ch)]
                calls=[[]]
                at=0
                while at<len(samples):
                    size=rng.randint(1,3*step)*ch
                    calls.append(samples[at:at+size])
                    at+=size
                    if ch==2:
                        calls.append([123])
                check(binary,rate,ch,calls+[None,None,[1]*ch],f"{rate}/{ch}/{n}")
    print(f"OK 2 fixed, 4 format, 28 boundary cases, seed={seed}")


def main():
    ap=argparse.ArgumentParser()
    choice=ap.add_mutually_exclusive_group()
    choice.add_argument("--student",action="store_true")
    choice.add_argument("--source",type=Path)
    choice.add_argument("--fault",action="store_true")
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--pcm",type=Path)
    ap.add_argument("--seed",type=int,default=2209)
    ap.add_argument("--cxx",default="g++")
    ap.add_argument("--sanitize",action="store_true")
    args=ap.parse_args()
    selected=args.source or HERE/("start.hpp" if args.student else "answer.hpp")
    root=args.out.resolve()
    root.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        wd=Path(temp)
        source=selected.read_text(encoding="utf-8-sig")
        if args.fault:
            require("first_ += count;" in source,"fault target missing")
            source=source.replace("first_ += count;","first_ += count * channels_;")
        (wd/"chosen.hpp").write_text(source,encoding="utf-8")
        for name in ("run.cpp","contract.hpp"):
            shutil.copyfile(HERE/name,wd/name)
        binary=wd/("blocks.exe" if os.name=="nt" else "blocks")
        cmd=[args.cxx,"-std=c++17","-Wall","-Wextra","-Wpedantic","-O1","-g","run.cpp","-o",binary.name]
        if args.sanitize:
            cmd+=["-fsanitize=address,undefined","-fno-omit-frame-pointer","-fno-sanitize-recover=all"]
        subprocess.run(cmd,check=True,cwd=wd)
        test(binary,args.seed)
        one_second(binary,root,args.pcm)
    print("BLOCKS OK",selected.name)


if __name__=="__main__":
    try:
        main()
    except FileExistsError:
        raise SystemExit("Choose a new --out directory.")
    except (OSError,ValueError,subprocess.SubprocessError) as error:
        raise SystemExit(f"FAIL: {error}")
