"""只检查本脚本合成的一路无声视频。验证两种 HLS 分片能还原哪 25 张图。"""
import argparse
from pathlib import Path
import subprocess
import tempfile


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def ff(folder, *args):
    result = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-n",
                             *args], cwd=folder, check=True, timeout=60, stdout=subprocess.PIPE)
    return result.stdout


def pixels(folder, name):
    # 输出紧密排列的 8 位 YUV 4:2:0。按解码后图像顺序比较，不补帧或丢帧。
    return ff(folder, "-i", name, "-map", "0:v:0", "-pix_fmt", "yuv420p",
              "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1")


def number(data):
    return int.from_bytes(data, "big")


def table(packets, pid, expected_id):
    # 教学文件里每张表都能装在一个包里。实际 TS 解析还要处理跨包、版本和 CRC。
    for p in packets:
        if (number(p[1:3]) & 0x1fff) != pid or not (p[1] & 0x40):
            continue  # 跳过其他 PID 和没有新单元起点的包。
        control = (p[3] >> 4) & 3
        if control not in (1, 3):
            continue
        start = 4 if control == 1 else 5 + p[4]  # 带有适配字段时，先跳过它。
        start += 1 + p[start]  # 再按指针找到表头。
        data = p[start:]
        expect(data[0] == expected_id, "表的标识不符")
        end = 3 + (number(data[1:3]) & 0xfff)
        expect(end <= len(data), "这里只接受单包容纳的表")
        return data[:end - 4]  # 去掉末尾 CRC，本例不校验其值。
    raise ValueError(f"这里没有找到 PID={pid} 的表")


def inspect_ts(data):
    expect(len(data) % 188 == 0, "TS 长度异常")
    packets = [data[i:i + 188] for i in range(0, len(data), 188)]
    expect(all(p[0] == 0x47 for p in packets), "TS 同步字节异常")
    # 节目关联表给出节目号和节目映射表的位置。这里只选第一个非零节目。
    pat = table(packets, 0, 0)
    pos = next(i for i in range(8, len(pat), 4) if number(pat[i:i+2]) != 0)
    pmt_pid = number(pat[pos+2:pos+4]) & 0x1fff
    pmt = table(packets, pmt_pid, 2)
    # 跳过节目描述，读取本例唯一的视频流。0x1b 表示 AVC 视频。
    pos = 12 + (number(pmt[10:12]) & 0xfff)
    expect(pmt[pos] == 0x1b, "第一个流不是预期的 AVC")
    video_pid = number(pmt[pos+1:pos+3]) & 0x1fff
    expect(any((number(p[1:3]) & 0x1fff) == video_pid for p in packets), "未收到视频包")
    return f"packets={len(packets)} PMT_PID={pmt_pid} video_PID={video_pid}"


def boxes(data):
    # 只读当前层。生成的短片中各块只用普通的 32 位长度。
    pos = 0
    while pos < len(data):
        size = number(data[pos:pos+4])
        expect(8 <= size <= len(data) - pos, "块长度错误或这里未支持的长度格式")
        name = data[pos+4:pos+8].decode("ascii")
        yield name, data[pos+8:pos+size]
        pos += size


def inspect_mp4(init, segment):
    expect([name for name, _ in boxes(init)][:2] == ["ftyp", "moov"], "缺少适用的初始化段")
    parts = dict(boxes(segment))
    expect("moof" in parts and "mdat" in parts, "缺少片段说明或媒体数据")
    traf = dict(boxes(parts["moof"]))["traf"]  # 这个片段只有一条轨道。
    tfdt = dict(boxes(traf))["tfdt"]
    expect(tfdt[0] in (0, 1) and len(tfdt) == (8 if tfdt[0] == 0 else 12), "tfdt 版本或长度")
    return number(tfdt[4:])  # 前四字节为版本和标志。单位为此轨道的时间刻度。


def run(folder, omit_init):
    ff(folder, "-f", "lavfi", "-i", "testsrc2=size=160x96:rate=25", "-frames:v", "50",
       "-an", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-threads", "1",
       "-g", "25", "-keyint_min", "25", "-sc_threshold", "0", "-bf", "0", "source.mp4")
    original = pixels(folder, "source.mp4")
    per_segment = 160 * 96 * 3 // 2 * 25
    expect(len(original) == 2 * per_segment, "输入应有 50 张图")
    for kind, ext in (("mpegts", "ts"), ("fmp4", "m4s")):
        init_flags = ["-hls_fmp4_init_filename", "init.mp4"] if kind == "fmp4" else []
        ff(folder, "-i", "source.mp4", "-map", "0:v:0", "-c:v", "copy", "-f", "hls",
           "-hls_time", "1", "-hls_list_size", "0", "-hls_flags", "independent_segments",
           "-hls_segment_type", kind, *init_flags, "-hls_segment_filename", "v%02d." + ext,
           kind + ".m3u8")
        rows = (folder / (kind + ".m3u8")).read_text(encoding="utf-8").splitlines()
        names = [s for s in rows if s and not s.startswith("#")]
        expect(names == ["v00." + ext, "v01." + ext], "分片名称或数量不符")
        expect('#EXT-X-INDEPENDENT-SEGMENTS' in rows, "这里要求可独立起播")
        print(kind, "segments=2", [row for row in rows if row.startswith("#EXT-X-MAP")])
        previous = -1
        if kind == "fmp4":
            expect('#EXT-X-MAP:URI="init.mp4"' in rows, "缺少初始化说明")
        for index, name in enumerate(names):
            data = (folder / name).read_bytes()
            use = name
            if kind == "mpegts":
                details = inspect_ts(data)
            else:
                init = b"" if omit_init else (folder / "init.mp4").read_bytes()
                start = inspect_mp4(init, data)
                expect(start > previous, "本例解码起点应递增")
                previous = start
                details = f"tfdt={start} ticks"
                # 单独测试每一段。模拟刚加入的播放器先取适用的初始化段。
                use = f"join{index}.mp4"
                (folder / use).write_bytes(init + data)
            actual = pixels(folder, use)
            expected = original[index * per_segment:(index + 1) * per_segment]
            expect(actual == expected, "图像字节或顺序不符")
            print(name, details, "frames=25 equal=True")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--omit-init", action="store_true", help="让脚本在读首个 fMP4 分片时拒绝缺失的初始化段")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="segments-") as root:
        run(Path(root), options.omit_init)
