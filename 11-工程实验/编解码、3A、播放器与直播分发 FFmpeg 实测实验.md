---
tags: [rtc/lab, ffmpeg, codec, audio, player, live]
type: lab
status: stable
---

# 编解码、3A、播放器与直播分发 FFmpeg 实测实验

本实验用 **FFmpeg 8.1.1（合成测试源）** 在本地一次性验证五个非 RTC 方向的核心现象：B 帧 DTS/PTS 重排与码控画质、混音削波与 `alimiter` / LUFS、播放器快跳 vs 精确 Seek 与 `atempo` 倍速、`-c copy` 转封装与 HLS 切片 GOP 约束、YUV Limited/Full Range 字节值。

> [!note] 范围与环境
> 全部输入为 FFmpeg 内置合成源（`testsrc2`、`sine`、`color`），产物放在临时目录，不污染知识库。本教程只解释可复现命令与观测点；某次具体运行证据见 [[12-验证记录/2027-01-01 编解码、3A、播放器、直播与色彩 FFmpeg 实测记录]]。

## 前置条件

- 已安装含 `libx264`、`libvmaf`、`ebur128`、`alimiter`、`atempo` 的 FFmpeg 与 `ffprobe`（可先运行 `ffmpeg -version` 核对）。
- 准备一个空白临时目录（如 `av-lab/`），以下所有命令均在该目录下执行。

## 实验 1：B 帧重排、CBR/CRF 与 PSNR/SSIM/VMAF

关联笔记：[[02-编解码与画质/B 帧与 DTS-PTS 重排序队列]]、[[02-编解码与画质/码率控制 CBR、VBR、CRF 与 VBV]]、[[02-编解码与画质/画质评估 PSNR、SSIM、VMAF 与 AV1-VP9 对比]]。

```bash
# 1. 生成 3 秒 640x360 30fps 测试源（GOP=60 帧 = 2 秒）
ffmpeg -y -f lavfi -i testsrc2=size=640x360:rate=30:duration=3 -pix_fmt yuv420p src.y4m

# 2. 分别编码：无 B 帧 / 含 B 帧（CRF 23）/ 含 B 帧（CBR 600k）
ffmpeg -y -i src.y4m -c:v libx264 -preset veryfast -g 60 -keyint_min 60 -sc_threshold 0 -bf 0 -crf 23 nob.mp4
ffmpeg -y -i src.y4m -c:v libx264 -preset veryfast -g 60 -keyint_min 60 -sc_threshold 0 -bf 2 -crf 23 b2.mp4
ffmpeg -y -i src.y4m -c:v libx264 -preset veryfast -g 60 -keyint_min 60 -sc_threshold 0 -bf 2 \
  -b:v 600k -maxrate 600k -bufsize 1200k cbr.mp4

# 3. 观察前 6 个包的 dts_time 与 pts_time
ffprobe -v error -select_streams v:0 -show_packets -show_entries packet=pts_time,dts_time,flags -of json b2.mp4

# 4. 对比客观画质（可替换 b2.mp4 / cbr.mp4）
ffmpeg -i b2.mp4 -i src.y4m -lavfi psnr -f null -
ffmpeg -i b2.mp4 -i src.y4m -lavfi ssim -f null -
ffmpeg -i b2.mp4 -i src.y4m -lavfi libvmaf -f null -
```

观察点：
- `-bf 0` 时所有包 `dts_time == pts_time`；`-bf 2` 时 `dts_time` 从负数开始（重排缓冲偏移），且 `pts_time` 出现跳跃（解码顺序 ≠ 显示顺序）。
- 相同 CRF 下开启 B 帧通常更省码流字节；VMAF、PSNR、SSIM 对不同编码参数不一定同幅变化，不可只看单一分数。

## 实验 2：LUFS 响度测量与多路混音防削波

关联笔记：[[03-音频处理与3A/多路音频混音与防爆音限幅]]、[[03-音频处理与3A/响度标准 LUFS 与蓝牙音频模式切换]]。

```bash
# 1. 生成两路 48kHz 浮点测试音（sine 默认幅值 0.125 ≈ -18 dBFS，放大 6 倍后峰值约 -2.5 dBFS）
ffmpeg -y -f lavfi -i sine=frequency=440:duration=4:sample_rate=48000 -af volume=6 -c:a pcm_f32le s1.wav
ffmpeg -y -f lavfi -i sine=frequency=660:duration=4:sample_rate=48000 -af volume=6 -c:a pcm_f32le s2.wav

# 2. 直接叠加 vs 加 alimiter 后转 16 位 PCM
ffmpeg -y -i s1.wav -i s2.wav -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0[m]" -map "[m]" -c:a pcm_s16le mix_clip.wav
ffmpeg -y -i s1.wav -i s2.wav -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.89:attack=5:release=50[m]" -map "[m]" -c:a pcm_s16le mix_lim.wav

# 3. 测综合响度 LUFS 与 True Peak
ffmpeg -i mix_clip.wav -filter_complex ebur128=peak=true -f null -
ffmpeg -i mix_lim.wav -filter_complex ebur128=peak=true -f null -
```

观察点：
- 两路 `-2.5 dBFS` 正弦波不衰减直接相加（`normalize=0`）时，浮点峰值会超过 `0 dBFS`（实测可达 `+3.1 dBTP`），转 `pcm_s16le` 会产生大量削平采样点。
- `alimiter` 能显著压低削波比例，但需留意其默认 `level=true` 自动补增益及 `attack` 窗口对瞬态尖峰的影响。

## 实验 3：播放器快跳 Seek vs 精确 Seek 与 `atempo` 倍速

关联笔记：[[04-媒体处理与播放器/Seek 精确定位与关键帧回退]]、[[04-媒体处理与播放器/倍速播放不变调]]。

```bash
# 1. 生成 4 秒音视频源文件（GOP=60 = 2 秒，关键帧位于 0s 和 2s）
ffmpeg -y -f lavfi -i testsrc2=size=640x360:rate=30:duration=4 \
  -f lavfi -i sine=frequency=440:duration=4:sample_rate=48000 \
  -c:v libx264 -preset veryfast -g 60 -keyint_min 60 -sc_threshold 0 -bf 0 \
  -c:a aac -b:a 96k seek_src.mp4

# 2. 同样从 1.5s 截取 1.0s：输入端快跳 copy vs 解码精确重编码
ffmpeg -y -ss 1.5 -i seek_src.mp4 -t 1.0 -c copy seek_fast.mp4
ffmpeg -y -i seek_src.mp4 -ss 1.5 -t 1.0 -c:v libx264 -preset veryfast -c:a aac seek_acc.mp4

# 3. 核对首包时间与帧数
ffprobe -v error -select_streams v:0 -show_packets -show_entries packet=pts_time,flags -of json seek_fast.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,duration -of json seek_acc.mp4

# 4. 倍速不变调：采样率保持 48000 Hz，时长近似 1/rate
ffmpeg -y -i s1.wav -af atempo=1.5 atempo_1.5.wav
ffmpeg -y -i s1.wav -af atempo=2.0 atempo_2.0.wav
ffprobe -v error -show_entries stream=sample_rate,duration -of json atempo_1.5.wav
```

观察点：
- `-ss` 放在 `-i` 之前配合 `-c copy` 会回退到 `0 s` 关键帧，产生带负时间戳的前缀包（保留给播放器丢弃），因此总包数多于 30 帧。
- `-ss` 放在 `-i` 之后并重编码时，输出恰好 30 帧、首帧为 `I` 帧 `pts_time=0`。
- `atempo` 改变时长但保持 `48000 Hz` 采样率不变。

## 实验 4：`-c copy` 转封装（FLV/MP4/TS）与 HLS 切片 GOP 约束

关联笔记：[[07-直播与流媒体分发/直播录制与转封装 FLV、MP4 与 TS]]、[[07-直播与流媒体分发/HLS、LL-HLS 与 DASH 切片分发]]。

```bash
# 1. 无重编码转封装
ffmpeg -y -i seek_src.mp4 -c copy -f flv remux.flv
ffmpeg -y -i seek_src.mp4 -c copy -f mpegts remux.ts
ffmpeg -y -i seek_src.mp4 -c copy -f mp4 remux.mp4

# 2. 尝试以 1 秒目标时长切片（源 GOP=2 秒）
mkdir -p hls
ffmpeg -y -i seek_src.mp4 -c copy -f hls -hls_time 1 -hls_list_size 0 \
  -hls_segment_filename hls/seg_%02d.ts hls/index.m3u8
cat hls/index.m3u8
```

观察点：
- 三种容器的视频包数保持一致（无重编码），但 MPEG-TS 因 188 字节固定包头开销，体积明显大于 MP4/FLV。
- 虽然指定了 `-hls_time 1`，但源关键帧每 2 秒一个，`-c copy` 不能在非关键帧处切开，因此实际产出 2 秒一片。

## 实验 5：YUV Limited（`tv`）vs Full（`pc`）Range 字节对照

关联笔记：[[08-客户端与跨平台/YUV 转 RGB 着色器与偏色坑]]、[[01-音视频基础/YCbCr 与色度抽样]]。

```bash
ffmpeg -y -f lavfi -i color=black:s=16x16:d=0.1 -vf scale=out_range=tv -frames:v 1 -pix_fmt yuv420p -f rawvideo blk_tv.gray
ffmpeg -y -f lavfi -i color=white:s=16x16:d=0.1 -vf scale=out_range=tv -frames:v 1 -pix_fmt yuv420p -f rawvideo wht_tv.gray
ffmpeg -y -f lavfi -i color=black:s=16x16:d=0.1 -vf scale=out_range=pc -frames:v 1 -pix_fmt yuv420p -f rawvideo blk_pc.gray
ffmpeg -y -f lavfi -i color=white:s=16x16:d=0.1 -vf scale=out_range=pc -frames:v 1 -pix_fmt yuv420p -f rawvideo wht_pc.gray
```

读取 `Y` 平面第 0 字节及 `U`/`V` 平面首字节，确认 `tv` 范围为 `Y ∈ [16, 235]`、`pc` 范围为 `Y ∈ [0, 255]`。渲染着色器若把两者配反，就会直接造成黑发灰或暗部死黑。

## 失败检查清单

- `libvmaf` 报错 → 先用 `ffmpeg -filters | grep vmaf` 确认构建包含该滤镜。
- `sine` 测得 `I=-70.0 LUFS` → 默认幅值仅 `0.125`（`-18 dBFS`），注意别误读为信号静音。
- HLS 切片长度与 `-hls_time` 不一致 → 先检查源流 GOP / 关键帧间隔。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 涉及真实库的实验先核对各页固定版本与构建前置。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题学习入口]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

