"""生成三个独立的 H.264 小样，核对 SPS、帧数和两项级别约束。只用合成图。"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import tempfile


def call(*cmd):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, timeout=60).stdout


def cost(width, height, fps):
    # 本例全为逐行画面。先把宽与高各自向上取整到 16 的倍数。
    per_picture = ((width + 15) // 16) * ((height + 15) // 16)
    return per_picture, per_picture * fps


def sample(folder, name, profile, level, fps):
    movie = str(folder / (name + ".mp4"))
    stream = str(folder / (name + ".h264"))
    call("ffmpeg", "-hide_banner", "-v", "error", "-nostdin", "-n",
         "-f", "lavfi", "-i", f"testsrc2=size=1280x720:rate={fps}",
         "-an", "-frames:v", "6", "-pix_fmt", "yuv420p", "-c:v", "libx264",
         "-threads", "1", "-preset", "veryfast", "-crf", "28",
         "-profile:v", profile, "-level:v", level, "-f", "mp4", movie)
    call("ffmpeg", "-v", "error", "-nostdin", "-n", "-i", movie, "-map", "0:v:0",
         "-c:v", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "h264", stream)

    # 此处只面对刚才生成的 Annex B 字节流。起始码后先读 NAL 头，类型 7 是 SPS。
    # 在 SPS 内，紧随 NAL 头的三字节是 profile_idc、约束等标志和 level_idc。
    parts = re.split(b"\x00\x00(?:\x00)?\x01", Path(stream).read_bytes())
    sps = next(p for p in parts if len(p) >= 4 and p[0] & 31 == 7)
    profile_idc, flags, level_idc = sps[1:4]
    # 先用 MP4 的显示时刻求实际间隔。短裸流的 r_frame_rate 不足以代表播放帧率。
    report = json.loads(call("ffprobe", "-v", "error", "-select_streams", "v:0",
                             "-show_frames", "-show_streams", "-show_entries",
                             "stream=profile,level,width,height,time_base:frame=best_effort_timestamp",
                             "-of", "json", movie))
    info = report["streams"][0]
    width, height = info["width"], info["height"]
    seconds = Fraction(info["time_base"])
    pts = [int(row["best_effort_timestamp"]) * seconds for row in report["frames"]]
    if (width, height, len(pts)) != (1280, 720, 6):
        raise ValueError(info)
    gaps = {b - a for a, b in zip(pts, pts[1:])}
    if gaps != {Fraction(1, fps)}:
        raise ValueError(f"unexpected display timestamps {pts}")
    rate = 1 / (pts[1] - pts[0])
    if level_idc != int(level.replace(".", "")) or info["level"] != level_idc:
        raise ValueError("level mismatch")
    if profile == "baseline":
        if profile_idc != 66 or (flags & 0x4f) != 0x40:
            raise ValueError("unexpected baseline variant")
    elif profile_idc != 100 or flags != 0:
        raise ValueError("unexpected high profile")
    blocks, per_second = cost(width, height, rate)
    fits = blocks <= 3600 and per_second <= 108000
    print(f"{name} frames=6 fps={rate} SPS={sps[1:4].hex()} "
          f"profile={info['profile']} level={level} "
          f"blocks={blocks} blocks/s={per_second} fits_size_rate_3.1={fits}")
    return fits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--accept-60", action="store_true",
                        help="故意要求 720p60 也通过 3.1 的两个上限，程序应当拒绝")
    opt = parser.parse_args()
    if cost(1920, 1080, 30) != (8160, 244800) or cost(17, 17, 1) != (4, 4):
        raise AssertionError("round width and height separately")
    with tempfile.TemporaryDirectory(prefix="rtc-avc-") as tmp:
        folder = Path(tmp)
        result = [sample(folder, "base30", "baseline", "3.1", 30),
                  sample(folder, "base60", "baseline", "3.2", 60),
                  sample(folder, "high30", "high", "3.1", 30)]
    if result != [True, opt.accept_60, True]:
        raise SystemExit("720p60 needs 216000 blocks/s, above 108000")
    print("PASS only picture size and macroblock rate, not full device compatibility")


if __name__ == "__main__":
    main()
