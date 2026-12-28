"""Prove that independent tests notice each small error. No application repositories."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent.parent
# name: relative folder, source file, exact change, test target, diagnostic required
TASKS = {
    "write": ("relay","reference.hpp","locked=offset_?1:0","locked=0",
              "unit","partial head lost"),
    "turn": ("relay","server.cpp","Turn budget(config_.turn);","Turn budget(65536);",
             "turn","limit=32768 expected ask 32768"),
    "grant": ("room","reference/room.go","c.Grant != s.Grant || ","",
              "TestOldGrantAndCallback","want stale"),
    "seek": ("endpoints/android","Reference.java",'if (e.epoch() != epoch) return "stale";',
             "// intentionally skipped", "java","FAIL step 6 "),
    "late": ("playback","reference.hpp","ahead < -cfg_.late_ms","ahead <= -cfg_.late_ms",
             "boundaries","watch boundary inclusions"),
    "silent": ("playback","reference.hpp","now=anchor_+","now=",
               "silent","clock switch and stale callbacks"),
    "open": ("screen","answer.hpp"," || s.epoch != done.epoch","",
             "screen","expected stale, got output"),
    "pitch": ("screen","answer.hpp","view + y * Source::pitch","view + y * 3",
              "screen","wrong output expected"),
}

def run(cwd, args, env):
    proc = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          env=env, timeout=120)
    return proc.returncode,proc.stdout.decode("utf-8","replace")

def test(cwd, task):
    env = dict(os.environ, GOWORK="off",GOTOOLCHAIN="local",GOPROXY="off",
               PYTHONDONTWRITEBYTECODE="1",GOTELEMETRY="off")
    if task == "java":
        rc, text = run(cwd,["javac","-encoding","UTF-8","--release","17","-d",".",
                             "Event.java","Port.java","Reference.java","Start.java","Check.java"],env)
        if rc != 0:
            raise SystemExit(f"FAIL compile Java\n{text}")
        return run(cwd,["java","-cp",".","Check"],env)
    if task.startswith("Test"):
        return run(cwd,["go","test","-count=1","-timeout","20s","-run","^"+task+"$","./checks"],env)
    return run(cwd,[sys.executable,"-B","check.py"] + ([] if task=="screen" else [task]),env)

def trial(name):
    folder,filename,old,new,target,diagnostic = TASKS[name]
    with tempfile.TemporaryDirectory(prefix="read-source-") as tmp:
        cwd = Path(tmp) / "exercise"
        def omit(path,names):
            return [n for n in names if (Path(path)/n).is_symlink() or
                    (not (Path(path)/n).is_dir() and
                     Path(n).suffix not in {".hpp",".cpp",".py",".java",".go",".mod",".txt"}) or
                    n in ("sdk","__pycache__",".git")]
        shutil.copytree(BASE/folder,cwd,ignore=omit)
        file=cwd/filename
        original=file.read_bytes()
        if original.count(old.encode())!=1:
            raise SystemExit(f"FAIL {filename} changed. Check the teaching code first.")
        for stage in ("before","changed","restored"):
            if stage == "changed":file.write_bytes(original.replace(old.encode(),new.encode()))
            if stage == "restored":file.write_bytes(original)
            rc,output = test(cwd,target)
            if stage == "changed":
                if rc != 1 or diagnostic not in output:
                    raise SystemExit(f"FAIL {name} expected {diagnostic}, exit={rc}\n{output[:1800]}")
                detail=next(line.strip() for line in output.splitlines() if diagnostic in line)
                print(f"{name} EXPECTED FAILURE: {detail[:200]}",flush=True)
            elif rc or (target.startswith("Test") and ("[no tests to run]" in output or "ok" not in output)):
                raise SystemExit(f"FAIL {name} {stage} exit={rc}\n{output[:1800]}")
            else:
                print(f"{name} PASS {stage}",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name",choices=[*TASKS,"all"])
    args=parser.parse_args()
    try:
        for name in (TASKS if args.name=="all" else [args.name]):
            trial(name)
    except (OSError,subprocess.TimeoutExpired) as ex:
        sys.exit(f"FAIL environment: {ex}")
