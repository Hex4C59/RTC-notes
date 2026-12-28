"""在临时目录编译 encode_tail.c，解码每份结果，检查丢失的画面编号。Linux / WSL。"""
import argparse
from pathlib import Path
import os
import re
import shlex
import shutil
import subprocess
import tempfile


def build_args(prefix, sanitize):
    flags = ["cc", "-std=c17", "-O1", "-Wall", "-Wextra", "-Werror"]
    if sanitize:
        flags += ["-fno-pie", "-no-pie", "-fsanitize=address,undefined",
                  "-fno-sanitize-recover=all", "-fno-omit-frame-pointer"]
    flags += [str(Path(__file__).with_name("encode_tail.c").resolve()), "-o", "encoder"]
    if not prefix:
        return flags + shlex.split(subprocess.check_output(
            ["pkg-config", "--cflags", "--libs", "libavcodec", "libavutil"],
            text=True, timeout=15))
    # 给不安装到系统目录的教学构建使用。普通系统安装直接走上面的 pkg-config。
    lib = prefix / "lib"
    flags += ["-I" + str(prefix / "include"), "-L" + str(lib), "-lavcodec"]
    if (lib / "libavcodec.a").exists() and not (lib / "libavcodec.so").exists():
        # 只覆盖本课的静态裁剪构建。其他编译选项可能需要不同的外部库。
        flags += ["-lswresample", "-lavutil", "-l:libx264.so.164", "-l:libopus.so.0",
                  "-pthread", "-lm", "-ldl", "-latomic"]
    else:
        flags += ["-lavutil"]
    return flags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=Path, help="自备 FFmpeg 教学构建根目录")
    parser.add_argument("--sanitize", action="store_true")
    opt = parser.parse_args()
    env = os.environ.copy()
    prefix = opt.prefix.resolve() if opt.prefix else None
    if prefix:
        for name in ["bin/ffmpeg", "bin/ffprobe", "include/libavcodec/avcodec.h", "lib"]:
            if not (prefix / name).exists():
                raise SystemExit("missing from --prefix: " + name)
        env["PATH"] = str(prefix / "bin") + os.pathsep + env["PATH"]
        env["LD_LIBRARY_PATH"] = str(prefix / "lib")
    if not shutil.which("cc") or (not prefix and not shutil.which("pkg-config")):
        raise SystemExit("need a C compiler and pkg-config, or use --prefix with a teaching build")
    with tempfile.TemporaryDirectory(prefix="rtc-encoder-") as directory:
        def run(args, expected=0):
            result = subprocess.run(args, cwd=directory, env=env, timeout=60,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if result.returncode != expected or result.stderr:
                raise RuntimeError(f"{args[0]} exit {result.returncode}\n"
                                   + result.stderr.decode(errors="replace")[-800:]
                                   + result.stdout[:800].decode(errors="replace"))
            return result.stdout

        for binary in ["ffmpeg", "ffprobe"]:
            print(run([binary, "-version"]).decode().splitlines()[0])
        run(build_args(prefix, opt.sanitize))
        for name, option, expected in [
            ("normal", [], 0), ("defer", ["--defer"], 0),
            ("skip", ["--skip"], 1), ("no_tail", ["--no-tail"], 1), ("restored", [], 0)
        ]:
            output = name + ".h264"
            log = run(["./encoder", output, *option], expected).decode()
            lost = [int(x) for x in re.findall(r"missing pts=(\d+)", log)]
            if ("encoder EOF" in log) != (name != "no_tail"):
                raise AssertionError(log)
            if (name == "skip" and len(lost) != 1) or bool(lost) != bool(expected):
                raise AssertionError(log)
            # 既要数帧，也要检查身份。H.264 裸流里的位置不能代替原始输入编号。
            count = int(run(["ffprobe", "-v", "error", "-count_frames",
                             "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", output]))
            raw = run(["ffmpeg", "-nostdin", "-v", "error", "-i", output, "-fps_mode",
                       "passthrough", "-pix_fmt", "yuv420p", "-c:v", "rawvideo", "-f", "rawvideo", "-"])
            area = 160 * 96
            step = area * 3 // 2
            if len(raw) != count * step:
                raise AssertionError("frame count and decoded size disagree")
            # 每张图的亮度由 24 + 8 * 编号给出。取亮度均值，再反推最接近的编号。
            ids = [round((sum(raw[i:i+area]) / area - 24) / 8) for i in range(0, len(raw), step)]
            if ids != [i for i in range(24) if i not in lost]:
                raise AssertionError((ids, lost))
            print(name, log.splitlines()[-1], "decoded=" + str(count), "lost=" + str(lost))
    print("PASS including the two expected failures")


if __name__ == "__main__":
    main()
