"""Check a synthetic MOV by content and timestamps. Run with --out NEW_DIR."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

# 使用播放器实验的造片器，输入只有两秒编号画面和两声测量脉冲。
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "playback"))
from media import make, call, verify
from source import identify, onsets, FRAME_BYTES, SAMPLES, RATE, COUNT


def times(folder, name):
    # 不用 float 比较时间。读出每个时间戳所用的秒数，再还原到毫秒。
    def probe(option, fields):
        raw = call(["ffprobe", "-v", "error", "-select_streams", "v:0",
                    option, "-show_entries", fields, "-of", "json", name], folder)
        return json.loads(raw)

    base = probe("-show_streams", "stream=time_base")["streams"][0]["time_base"]
    frames = probe("-show_frames", "frame=best_effort_timestamp")["frames"]
    pts = [int(f["best_effort_timestamp"]) for f in frames]
    return base, pts, [n * Fraction(base) * 1000 for n in pts]


def check(folder):
    made = make(folder, "h264", 0, 0)
    src = made["clip"]
    raw = (folder / "decoded.yuv").read_bytes()
    pcm = (folder / "pulse.pcm").read_bytes()

    def run(name, *options):
        return call(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", name, *options], folder)

    def pictures(name):
        return run(name, "-map", "0:v:0", "-fps_mode", "passthrough",
                   "-pix_fmt", "yuv420p", "-f", "rawvideo", "pipe:1")

    def samples(name, *options):
        return run(name, "-map", "0:a:0", *options, "-c:a", "pcm_s16le",
                   "-f", "s16le", "pipe:1")

    # 改容器，保留两条流。容器里的时间整数可以改变。
    run(src, "-map", "0:v:0", "-map", "0:a:0", "-c", "copy", "copy.mkv")
    before, pts1, t1 = times(folder, src)
    after, pts2, t2 = times(folder, "copy.mkv")
    verify(t1 == t2 == [Fraction(i * 1000, RATE) for i in range(COUNT)], "copy timing")
    verify(pictures("copy.mkv") == raw, "copy pixels")
    verify(samples("copy.mkv") == pcm, "copy samples")

    # 视频需要新的像素，声音则能直接转装。检查输出尺寸、总数、时间和声音。
    run(src, "-map", "0:v:0", "-map", "0:a:0", "-vf", "scale=80:48",
        "-c:v", "ffv1", "-c:a", "copy", "small.mkv")
    dims = json.loads(call(["ffprobe", "-v", "error", "-select_streams", "v:0",
                           "-show_entries", "stream=width,height", "-of", "json",
                           "small.mkv"], folder))["streams"][0]
    verify((dims["width"], dims["height"]) == (80, 48), "scaled dimensions")
    verify(len(pictures("small.mkv")) == 80 * 48 * 3 // 2 * COUNT, "scaled length")
    verify(times(folder, "small.mkv")[2] == t1, "scaled timing")
    verify(samples("small.mkv") == pcm, "scaled: audio changed")

    # 两路共同从零开始，本例的 440、1480 ms 正好落在画面和样本边界。
    # 逐路减 STARTPTS 只在这个前提下能保持原来的相对位置。
    run(src, "-map", "0:v:0", "-map", "0:a:0",
        "-vf", "trim=start=0.44:end=1.48,setpts=PTS-STARTPTS",
        "-af", "atrim=start_sample=21120:end_sample=71040,asetpts=PTS-STARTPTS",
        "-c:v", "ffv1", "-c:a", "pcm_s16le", "cut.mkv")
    out = pictures("cut.mkv")
    sound = samples("cut.mkv")
    ids = [identify(out[p:p+FRAME_BYTES]) for p in range(0, len(out), FRAME_BYTES)]
    verify(ids == [(i, i == 35) for i in range(11, 37)], f"cut ids: {ids}")
    verify(out == raw[11*FRAME_BYTES:37*FRAME_BYTES], "cut pixels")
    verify(sound == pcm[21120*2:71040*2], "cut samples")
    verify(onsets(sound) == [46080], "cut pulse")
    _, _, stamps = times(folder, "cut.mkv")
    verify(stamps == [40*i for i in range(26)], "cut timing")
    verify(stamps[35-11] == Fraction(onsets(sound)[0] * 1000, SAMPLES), "pulse/flash")

    # atempo 以短段为单位处理，不能假定样本总数正好减半。
    fast = samples(src, "-af", "atempo=2.0")
    seconds = len(fast) / 2 / SAMPLES
    verify(abs(seconds - 1.0) < 0.1, f"unexpected duration {seconds}")
    report = dict(version=made["version"], mov_time_base=before, mkv_time_base=after,
                  second_frame_pts=[pts1[1], pts2[1]], copy_frames=len(t1), scaled=dims,
                  cut_first=ids[0][0], cut_last=ids[-1][0], cut_frames=len(ids),
                  cut_samples=len(sound)//2, flash_and_pulse_ms=int(stamps[24]),
                  double_speed_samples=len(fast)//2, double_speed_s=seconds)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    (folder / "comparison.json").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    try:
        check(parser.parse_args().out)
    except FileExistsError as exc:
        raise SystemExit("Choose a NEW --out directory.") from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc}\n{(exc.stderr or b'').decode('utf-8', 'replace')[-1200:]}") from exc
