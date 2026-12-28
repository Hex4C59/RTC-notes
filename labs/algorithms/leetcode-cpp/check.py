"""Build and launch standalone C++17 programs. All checks and oracles run in C++."""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent


def cache():
    custom = os.environ.get("CACHE_ROOT")
    if custom:
        return Path(custom).resolve()
    if os.name == "nt" and Path("E:/Cache").is_dir():
        return Path("E:/Cache")
    return Path(tempfile.gettempdir())


def folder(root, kind):
    directory = (root / kind / "RtcCppTraining").resolve()
    if directory == HERE or HERE in directory.parents:
        raise ValueError("choose a cache outside the exercise folder")
    directory.mkdir(exist_ok=True, parents=True)
    return directory


def expand(path, selected=None):
    """Inline quoted local includes only, so a learner can also compile one file."""
    def include(match):
        source = (path.parent / match[1]).resolve()
        if selected is not None and source.parent == HERE / "submit":
            return selected.read_text(encoding="utf-8").rstrip()
        return expand(source, selected).rstrip()

    return re.sub(r'^#include "([^"]+)"', include, path.read_text(encoding="utf-8"), flags=re.M)


def is_msvc(cxx):
    return Path(cxx).name.lower() in {"cl", "cl.exe"}


def compiler_version(cxx, work):
    version = invoke([cxx] if is_msvc(cxx) else [cxx, "--version"], work, 10)
    output = version["out"] + "\n" + version["err"]
    if is_msvc(cxx):
        match = re.search(r"\b19\.\d+\.\d+(?:\.\d+)?", output)
        return "MSVC " + (match[0] if match else "cl.exe")
    return next((line for line in output.splitlines() if line.strip()), cxx)


def command(args, name, program, exe):
    if is_msvc(args.cxx):
        return [args.cxx, "/nologo", "/std:c++17", "/permissive-", "/utf-8",
                "/EHsc", "/O2", "/W3", program.name, "/Fe:" + exe.name,
                "/link", "/STACK:33554432"]
    flags = ["-std=c++17", "-pthread", "-pedantic-errors", "-Wall", "-Wextra", "-O1"]
    if args.sanitize:
        flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                  "-fno-omit-frame-pointer", "-no-pie", "-fno-pie", "-g"]
    if os.name == "nt" and "g++" in Path(args.cxx).name:
        flags.append("-Wl,--stack,33554432")
    return [args.cxx, *flags, program.name, "-o", exe.name]


def invoke(cmd, cwd, timeout):
    proc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True,
                          encoding="utf-8", errors="replace", timeout=timeout,
                          env=dict(os.environ, TMPDIR=str(cwd), TEMP=str(cwd), TMP=str(cwd)))
    return dict(exit=proc.returncode, out=proc.stdout[:10000], err=proc.stderr[:14000])


def run_one(args, key, work):
    start = time.monotonic()
    row = {"id": key, "compiled": False, "passed": False}
    try:
        directory = work / key
        directory.mkdir()
        selected = HERE / "practice" / (key + ".hpp") if args.student else args.file
        sources = ["tests"] if selected or args.tests_only else ["examples", "tests"]
        expected = (HERE / "expected" / (key + ".txt")).read_text(encoding="utf-8").strip()
        for kind in sources:
            program = directory / (kind + ".cpp")
            exe = directory / (kind + (".exe" if os.name == "nt" else ""))
            content = expand(HERE / kind / program.with_name(key + ".cpp").name, selected)
            program.write_text(content, encoding="utf-8")
            step = row[kind] = {"source_sha256": hashlib.sha256(content.encode()).hexdigest()}
            build = command(args, key, program, exe)
            step["command"] = build
            step["build"] = invoke(build, directory, 180)
            if step["build"]["exit"]:
                return row
            if kind == "tests":
                row["compiled"] = True
            step["run"] = invoke([str(exe), str(args.seed)], directory, args.timeout)
            result = step["run"]
            if result["exit"] or result["err"]:
                return row
            if kind == "examples":
                if result["out"].strip() != expected:
                    row["error"] = "example expected " + repr(expected)
                    return row
            else:
                match = re.fullmatch(r"PASS ([1-9]\d*) checks seed=" + str(args.seed),
                                     result["out"].strip())
                if not match:
                    row["error"] = "missing test summary"
                    return row
                row["checks"] = int(match[1])
        row["passed"] = True
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        row["error"] = str(exc)
    finally:
        row["seconds"] = round(time.monotonic() - start, 3)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keys", nargs="*", default=["all"])
    parser.add_argument("--seed", type=int, default=20261227)
    parser.add_argument("--jobs", type=int, default=min(os.cpu_count() or 1, 4))
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--cxx", default="g++", help="g++, clang++, or cl (MSVC developer shell)")
    parser.add_argument("--cache", type=Path, default=cache())
    parser.add_argument("--tests-only", action="store_true")
    parser.add_argument("--sanitize", action="store_true", help="Linux GCC/Clang ASan + UBSan")
    parser.add_argument("--keep", action="store_true", help="keep expanded single-file programs")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--file", type=Path, help="one C++17 submission, without main")
    source.add_argument("--student", action="store_true")
    args = parser.parse_args()
    if not 0 <= args.seed < 2**32 or args.jobs < 1 or args.timeout < 1:
        parser.error("seed must fit uint32, jobs and timeout must be positive")
    if args.sanitize and os.name == "nt":
        parser.error("use Linux or WSL for --sanitize")
    available = {p.stem for p in (HERE / "tests").glob("*.cpp")}
    keys = sorted(available, key=lambda k: k.zfill(8)) if args.keys == ["all"] else args.keys
    if not keys or set(keys) - available or len(set(keys)) != len(keys):
        parser.error("specify all or unique IDs from tests/: " + ", ".join(sorted(available)))
    if args.file and (not args.file.is_file() or len(keys) != 1):
        parser.error("--file requires a readable file and one ID")
    if not shutil.which(args.cxx):
        parser.error("missing C++ compiler: " + args.cxx)
    if is_msvc(args.cxx) and (os.name != "nt" or not os.environ.get("INCLUDE")):
        parser.error("for cl.exe use a Visual Studio developer shell with INCLUDE and LIB")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    work = folder(args.cache, "Build") / stamp
    work.mkdir()
    report = folder(args.cache, "TestResults") / (stamp + ".json")
    mode = "student" if args.student else "custom" if args.file else "reference"
    record = {"utc": stamp, "mode": mode, "seed": args.seed,
              "compiler": compiler_version(args.cxx, work),
              "sanitize": args.sanitize, "tests_only": args.tests_only, "results": []}
    print("report", report, flush=True)
    if args.keep:
        print("programs", work, flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        pending = [pool.submit(run_one, args, key, work) for key in keys]
        for future in concurrent.futures.as_completed(pending):
            row = future.result()
            record["results"].append(row)
            if row["passed"]:
                print("PASS", row["id"], row["checks"], "checks", flush=True)
            else:
                print("FAIL", row["id"], row.get("error", ""), flush=True)
                for kind in ("examples", "tests"):
                    for phase in ("build", "run"):
                        item = row.get(kind, {}).get(phase, {})
                        if item.get("exit") or item.get("err"):
                            print(item.get("out", ""), item.get("err", ""), flush=True)
            report.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
    passed = sum(row["passed"] for row in record["results"])
    print(f"{mode}: {passed}/{len(keys)} passed, seed={args.seed}")
    if not args.keep and passed == len(keys):
        # Only remove the unique, just-created build directory.
        if work.parent == folder(args.cache, "Build") and work.name == stamp:
            shutil.rmtree(work)
    else:
        print("retained", work)
    return 0 if passed == len(keys) else 1


if __name__ == "__main__":
    sys.exit(main())
