"""Exercise the FFmpeg 8.x library reader with local lesson clips only."""
import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
from trace import HERE,require

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument("fixture",type=Path,help="directory made by media.py")
    ap.add_argument("--root",type=Path,help="Linux static FFmpeg 8.x or Windows MinGW shared development kit")
    ap.add_argument("--sanitize",action="store_true")
    ap.add_argument("--verbose", action="store_true", help="show all frames in the first read")
    opt=ap.parse_args()
    base=opt.fixture.resolve()
    expected=json.loads((base/"metrics.json").read_text(encoding="utf-8"))
    name=expected["clip"]
    require(name in ("clip.mkv","clip.mov"),"expected the lesson's own movie")
    win = os.name == "nt"
    if win and not opt.root:
        ap.error("On Windows supply --root with bin/, include/ and lib/ for FFmpeg 8.x")
    if win and opt.sanitize:
        ap.error("the --sanitize settings here are for Linux GCC only")
    if win:
        prefix = opt.root.resolve()
        for entry in ("bin/avcodec-62.dll", "bin/avformat-62.dll", "bin/avutil-60.dll",
                      "include/libavcodec/avcodec.h", "lib/libavcodec.dll.a"):
            require((prefix / entry).is_file(), "incomplete development kit: " + entry)
        os.environ["PATH"] = str(prefix / "bin") + os.pathsep + os.environ["PATH"]
        extra = ["-I" + str(prefix / "include"), "-L" + str(prefix / "lib"),
                 "-lavformat", "-lavcodec", "-lavutil"]
    elif opt.root:
        prefix=opt.root.resolve()
        extra=["-I"+str(prefix/"include"),"-L"+str(prefix/"lib"),"-lavformat","-lavcodec",
               "-lswresample","-lavutil","-pthread","-lm","-ldl"]
    else:
        subprocess.run(["pkg-config","--atleast-version=62","libavcodec"],check=True)
        subprocess.run(["pkg-config","--max-version=62.999.999","libavcodec"],check=True)
        extra=shlex.split(subprocess.check_output(
            ["pkg-config","--cflags","--libs","libavformat","libavcodec","libavutil"],text=True))
    flags=["-Wall","-Wextra","-g","-O1"]
    if opt.sanitize:
        flags+=["-fsanitize=address,undefined","-fno-sanitize-recover=all","-fno-pie","-no-pie"]
    with tempfile.TemporaryDirectory(prefix="ff-native-", dir=base if win else None) as work:
        player=Path(work)/("native.exe" if win else "native")
        ctest=Path(work)/("decode.exe" if win else "decode")
        for cc,std,src,binary in [("g++","c++17",HERE/"native.cpp",player),
                          ("gcc","c17",HERE.parent/"ffmpeg-decode"/"decode_video.c",ctest)]:
            subprocess.run([cc,"-std="+std,*flags,str(src),*extra,"-o",str(binary)],check=True,timeout=160)
        for t in [0,1221,1960]:
            result=subprocess.run([str(player),name,str(t)],cwd=base,stdout=subprocess.PIPE,
                                  text=True,check=True,timeout=25)
            lines=result.stdout.splitlines()
            if opt.verbose and t == 0:
                print("\n".join(lines[:-2]))
            video=[list(map(int,row.split()[1:])) for row in lines if row.startswith("V ")]
            require([(v[0],v[1],bool(v[4])) for v in video]==
                    [(v["id"],v["pts_ms"],v["flash"]) for v in expected["points"]],"different video")
            summary=dict(item.split("=",1) for item in lines[-2].split()[1:])
            pulses=[int(x) for x in summary["pulse_samples"].split(",")]
            require(pulses==[round(t*48) for t in expected["audio_ms"]],"different sound")
            require(f" id={(t+39)//40} " in lines[-1],"seek mismatch")
            print(*lines[-2:],sep="\n")
        saved=Path(work)/"out.yuv"
        # Keep the C filename relative and ASCII even with a non-ASCII fixture directory.
        output_name=str(saved.relative_to(base)) if win else str(saved)
        c_run=subprocess.run([str(ctest),name,"--defer-receive","--yuv",output_name],cwd=base,
                             capture_output=True,text=True,check=True,timeout=25)
        require(saved.read_bytes()==(base/"decoded.yuv").read_bytes(),"different output bytes")
        print(c_run.stdout.splitlines()[-1])
        duplicate=subprocess.run([str(ctest),name,"--yuv",output_name],cwd=base,capture_output=True,timeout=25)
        require(duplicate.returncode!=0 and b"open_yuv_output" in duplicate.stderr,"must refuse existing file")
        require(saved.read_bytes()==(base/"decoded.yuv").read_bytes(),"existing file changed")
        print("PASS native video audio seek export refusal")

if __name__=="__main__":
    run()
