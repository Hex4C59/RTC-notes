"""Build a silent test in a new directory, then run only in a named disposable API 35 emulator."""
import argparse
from pathlib import Path
import re
import secrets
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LABS = HERE.parents[1]


def run(cmd, *, cwd, code=0, needle=None):
    done = subprocess.run(list(map(str, cmd)), cwd=cwd, timeout=90, capture_output=True)
    out = (done.stdout + done.stderr).decode("utf-8", errors="replace").strip()
    print(out, flush=True)
    if done.returncode != code or (needle is not None and needle not in out):
        raise RuntimeError(f"{cmd[0]} exit={done.returncode}, expected {code}, text {needle!r}")
    return done.stdout.decode("utf-8", errors="replace").strip()


def build(folder, sdk):
    sdk = sdk.resolve()
    api = sdk / "platforms/android-35/android.jar"
    d8 = sdk / "build-tools/36.0.0/lib/d8.jar"
    if not (api.is_file() and d8.is_file()):
        raise ValueError("need SDK Platform 35 and Build Tools 36.0.0")
    folder.mkdir(parents=True, exist_ok=False)
    run([sys.executable, "-B", LABS / "playback/source.py", "--out", "raw"], cwd=folder)
    run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "rawvideo", "-framerate", "25",
         "-video_size", "160x96", "-pixel_format", "yuv420p", "-i", "raw/ids.yuv", "-an",
         "-c:v", "libx264", "-crf", "14", "-g", "25", "-bf", "2", "-threads:v", "1",
         "-x264-params", "b-adapt=0:scenecut=0:keyint=25:min-keyint=25",
         "-video_track_timescale", "90000", "lesson.mp4"], cwd=folder)
    run(["javac", "-encoding", "UTF-8", "-source", "8", "-target", "8", "-bootclasspath", api,
         "-d", "cls", LABS / "endpoints/android/sdk/FileToSurface.java",
         HERE / "SubmitCheck.java", HERE / "PixelCheck.java",
         HERE / "PreviewCheck.java", HERE / "EncodeCheck.java"], cwd=folder)
    run(["java", "-cp", d8, "com.android.tools.r8.D8", "--lib", api, "--min-api", "35",
         "--output", "test.jar", *sorted((folder / "cls").glob("*.class"))], cwd=folder)
    print("Built lesson.mp4 and test.jar. No device contacted.")


def check(folder, serial, record=False):
    # No fallback to a physical device or to whichever endpoint happens to be connected.
    if not re.fullmatch(r"emulator-[0-9]+", serial):
        raise ValueError("specify an ephemeral local emulator, for example emulator-5554")
    if not all((folder / f).is_file() for f in ["lesson.mp4", "test.jar"]):
        raise ValueError("build the lesson first")

    def adb(*args, **kwargs):
        return run(["adb", "-s", serial, *args], cwd=folder, **kwargs)

    if (adb("shell", "getprop", "ro.kernel.qemu") != "1"
            or adb("shell", "getprop", "ro.build.version.sdk") != "35"):
        raise ValueError("expected an Android 15 API 35 emulator")
    # Unique private fixture names. Files disappear when the disposable emulator is discarded.
    dest = "/data/local/tmp/lesson" + secrets.token_hex(6) + "/"
    adb("shell", "mkdir", dest)
    for name in ("lesson.mp4", "test.jar"):
        adb("push", name, dest + name)
    adb("shell", "chmod", "444", dest + "test.jar")
    entry = ("shell", "CLASSPATH=" + dest + "test.jar", "app_process", dest)
    if record:
        # 限定为内存图案。只在新建的测试目录写入，绝不打开相机或麦克风。
        adb(*entry, "PreviewCheck", needle="PASS preview")
        adb(*entry, "PreviewCheck", "--double", code=1, needle="unexpected preview at 0")
        adb(*entry, "PreviewCheck", needle="PASS preview")
        adb(*entry, "EncodeCheck", dest + "first.mp4", needle="PASS encode and read back")
        adb(*entry, "EncodeCheck", dest + "short.mp4", "--short", code=1,
            needle="expected 50 samples")
        adb(*entry, "EncodeCheck", dest + "last.mp4", needle="PASS encode and read back")
        print("PASS preview, rotation error, recording, short input, recovery")
        return

    movie = dest + "lesson.mp4"
    adb(*entry, "SubmitCheck", movie, needle="PASS no display")
    good = "PASS pixels=0..49 spacing_us=40000 flashes=10,35"
    adb(*entry, "PixelCheck", movie, needle=good)
    adb(*entry, "PixelCheck", movie, "--wrong-time", code=1, needle="spacing at 1")
    adb(*entry, "PixelCheck", movie, needle=good)
    adb(*entry, "PixelCheck", movie, "--software", needle=good)
    print("PASS Surface, default decoder, deliberate timing error, recovery, software decoder")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", type=Path, metavar="SDK")
    mode.add_argument("--check", metavar="EMULATOR")
    mode.add_argument("--record", metavar="EMULATOR", help="synthetic rotation and Surface encoding")
    args = parser.parse_args()
    if args.build:
        build(args.out.resolve(), args.build)
    else:
        check(args.out.resolve(), args.check or args.record, bool(args.record))
