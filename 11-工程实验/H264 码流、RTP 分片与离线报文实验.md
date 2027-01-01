---
tags: [rtc/learning, rtc/practice, rtc/video, rtc/rtp]
type: learning-guide
status: growing
---

# H264 码流、RTP 分片与离线报文实验

> [!tip] 阅读提示
> 前置：[[10-课程/音视频与RTC/专题讲义/08 视频编码与 H.264]]、[[H264 RTP 负载格式]]、[[11-工程实验/FFmpeg 媒体生成、检查与解码实验]]。
> 本次实际使用 FFmpeg 8.1 的 libx264 与软件解码，Python 3.9.6。原始输入、编码和解码是真实运行；RTP 和 pcap 是离线构造。
> 先认清图像、NALU 和 RTP 包，再看缺片结果。这里没有建立 WebRTC、发送网络包或处理 SRTP。

## 从原始图像一直看到解码结果

会议里的一幅摄像头图像，编码后可能产生多个 NALU，一个较大的 NALU 又可能占多个 RTP 包。这个实验用固定短片逐层保存数据，让你能指出每一层的边界。

```text
20 幅原始 YUV 图像 → 三组 H.264 Annex B 码流
                   → 基线码流按 NALU 分析 → RTP 单 NAL/FU-A
                                          → 全部重组 → 软件解码
                                          → 删除一片 → 拒绝不完整 NAL → 软件解码
```

不完整 NALU 不能把剩余字节直接拼起来冒充完整数据。程序用同一个重组逻辑处理正常和损伤组，不通过手工修复内容来制造成功。

## 第一步：固定输入与比较条件

输入是 FFmpeg `testsrc2` 的 320×180、10 帧/s、20 帧 YUV420p，共 2 秒。原始大小应为：

```text
每帧 = 320 × 180 × 1.5 = 86400 B
20 帧 = 1728000 B
```

原始输入只生成一次，三组编码读取同一个文件：

| 组 | 目标码率 | 关键帧间隔 | 与基线相比 |
| --- | --- | --- | --- |
| baseline | 120 kbit/s | 10 帧 | 基线 |
| lower_rate | 60 kbit/s | 10 帧 | 只改变码率及对应 VBV 预算 |
| shorter_gop | 120 kbit/s | 5 帧 | 只改变关键帧间隔 |

编码使用 libx264、`veryfast`、`zerolatency`、单线程、无 B 图像、关闭场景切换，重复参数集并插入 AUD，禁用开放 GOP。具体完整参数写入报告和编码日志。这些是简化实验的选择，不能推广为所有客户端建议。

目标码率与 `maxrate`、`bufsize` 共同组成该组控制配置；实验不宣称只改其中一个整数就能单独定位所有控制效果。GOP 组保留相同码率控制条件。

## 第二步：运行并检查文件

在知识库根目录执行：

```sh
ffmpeg -version
ffmpeg -hide_banner -h encoder=libx264
RTC_OUTPUT=$(mktemp -d)
python3 labs/h264-rtp/run_lab.py --output "$RTC_OUTPUT/result"
```

需要 FFmpeg、ffprobe 以及实际可用的 libx264 编码器。驱动拒绝已有输出目录；缺少编码器时，保存 FFmpeg 首个错误，不把它记为码流已经损坏。

| 输出 | 用途 |
| --- | --- |
| `source.yuv` | 确认三组使用相同原始输入 |
| 三个 `.h264` | 保存 Annex B 码流 |
| 三个 `-frames.json` | ffprobe 给出的帧类型、关键标志与包大小 |
| 三个 `-encode.log` | 编码器与参数信息 |
| `packets.json` | 逐包序号、时间戳、标记、原 NALU 与 RTP 十六进制 |
| `reassembled.h264`、`damaged.h264` | 正常与损伤重组结果 |
| 对应 `.yuv`、`-decode.log` | 实际解码长度与错误 |
| 两个 `-synthetic.pcap` | 离线构造的 IPv4/UDP/RTP 记录 |
| `report.json` | 条件、源码摘要、命令与结果 |

## 第三步：识别 SPS、PPS、IDR 与图像数

NALU 的第一个字节包含类型，程序取其低 5 位。类型 7 为 SPS，8 为 PPS，5 为 IDR 切片，9 为 AUD；类型 1 是非 IDR 切片，不应一般化为全部 P 图像。

AUD 是访问单元分隔符，本实验明确要求每幅主要图像前有 AUD。程序据此分出 20 个访问单元；不把每个 NALU 都数成一帧。这个边界方法只适用于本实验生成的条件，通用码流分析不能假定 AUD 永远存在。

基线实际包含 20 个 AUD、2 个 SPS、2 个 PPS、2 个 IDR 切片、18 个类型 1 切片和 1 个 SEI。ffprobe 给出 `I + 9P + I + 9P`。将 GOP 改为 5 后，IDR、SPS、PPS 各出现 4 次，图像总数仍为 20。

SPS/PPS 告诉解码器如何解释内容，IDR 提供刷新内容；两者不是同一个对象。SEI 是补充信息，本实验不把它当图像输出。

## 第四步：从一个 NALU 看分片

本次 RTP 有效负载上限为 600 B。较小 NALU 直接装进一个包；较大 NALU 使用 FU-A，FU indicator 和 FU header 共占 2 B，每片最多携带 598 B 原 NALU 内容。原 NALU 的头字节由分片头信息还原。

| 字段 | 本实验条件 | 含义 |
| --- | --- | --- |
| payload type | 96 | 教学动态类型，未进行 SDP 协商 |
| SSRC | `0x12345678` | 单一教学来源 |
| RTP 序号 | 从 1000 开始 | 每发一个构造包递增 |
| 时间戳 | 每访问单元增加 9000 | 90 kHz ÷ 10 帧/s |
| Marker | 每访问单元最后一包置位 | 此负载格式下的访问单元结束提示 |
| FU-A 起止标记 | 首片 Start、尾片 End | NALU 的分片边界，和 Marker 分别检查 |

一幅图像的多个包通常共享媒体时间戳，却各有序号。序号缺口提示少了一个包，时间戳帮助关联媒体位置；仅靠 Marker 不保证中间字节完整。

600 B 不包括 RTP 固定头及更外层头。本实验没有 RTP 扩展、CSRC、padding、STAP-A、乱序恢复和 SRTP；遇到不支持的格式应拒绝或另行实现，不能把这份重组器用作通用产品解析器。

## 第五步：删除指定分片并解释结果

程序先验证正常 RTP 重组的每个 NALU 与原内容一致，再删除第一个 IDR NALU 的一个中间 FU-A 包。本次删除序号 1006。它不是删除整个视频帧文件，也不是随机丢一个加密数据报。

中间片缺失后，后续片的序号不符合预期。程序丢弃这次未完成的 NALU，剩余尾片无法自行建立起点；其他完整 NALU 继续保留。本次恰好拒绝一个 NALU。

| 路径 | 实际解码帧数 | YUV 字节数 | 需要解释的现象 |
| --- | --- | --- | --- |
| 正常重组 | 20 | 1728000 | 完整 NALU 可解码 |
| 删除指定片 | 10 | 864000 | 第一个 IDR 缺失，之后直到下一个刷新点才有输出 |

损伤组的原始 YUV 与正常组第 10—19 帧逐字节一致，补充确认了恢复起点。两次 FFmpeg 退出码均为 0，但输出数量不同。成功退出并不表示每个输入图像都有输出；要同时读帧数和解码日志。其他解码器、错误隐藏策略、参考结构或缺失位置可能产生不同表现。

## 第六步：读取离线报文

`normal-synthetic.pcap` 与 `loss-synthetic.pcap` 使用 DLT_RAW，保存 IPv4、UDP 和 RTP 数据，没有 Ethernet 头。地址和端口均为教学构造值，时间戳从 Unix epoch 0 开始按 1 ms 间隔填写。它们不是抓包工具记录的发送时刻或到达时刻，不能据此算网络抖动、RTT 或 Pacer 调度。

可以用 Wireshark 打开文件并过滤 `udp.port == 50002`，对照 `packets.json` 中的 RTP 字节与序号。若未自动识别 RTP，先依据已知构造条件确认协议，再用工具的 Decode As 辅助，解析能力以所用版本为准。

本次另用 tcpdump 验证 pcap 可以读取，无需管理员权限读取这个离线文件：

```sh
tcpdump -nn -r "$RTC_OUTPUT/result/normal-synthetic.pcap" -c 3
```

实际通话抓包还要选择接口、记录抓包位置和丢包计数，并与真实端点事件及 Stats 对齐。SRTP 环境下不能从本实验明文负载推断实际抓包一定能看见 H.264 内容。继续看 [[抓包分析]]。

## 另做一轮画质与排队对照

上一轮只改变码率和 GOP。现在把同一份 `source.yuv` 交给 [compare.py](../labs/h264-rtp/compare.py)，每次独立生成码流和解码 YUV。它比较运动画面与重复首帧，QP 18 与 38，再留一组带 B 图像的默认前置。Y 误差只看亮度平面。它不是主观听看评分。

**Windows PowerShell。**

```powershell
$work = Join-Path $env:TEMP ("h264-compare-" + [guid]::NewGuid())
python -B labs/h264-rtp/compare.py --input "$RTC_OUTPUT/result/source.yuv" --out "$work" --budget 120
python -B labs/h264-rtp/check.py "$RTC_OUTPUT/result"
```

**WSL 或 Linux。**

```bash
work=$(mktemp -d)
python3 -B labs/h264-rtp/compare.py --input "$RTC_OUTPUT/result/source.yuv" --out "$work" --budget 120
python3 -B labs/h264-rtp/check.py "$RTC_OUTPUT/result"
```

`summary.json` 的 `bytes` 是码流文件长度，`Y_psnr_dB` 是本次输入和对齐方式下的亮度指标，`remaining_at_2s_bit` 是每 100 ms 注入一次、按指定预算扣除的模型队列。它没有发送网络。`frame-07.png` 上排为两种 QP 的第 7 帧，下排为相对源的放大误差。你可以在 Obsidian 中打开 [帧对照图](../assets/images/rtc-h264-error-07.png)。

本轮 120 kbit/s 模型中，运动画面 QP 18 为 65649 B、亮度 PSNR 53.0804 dB，QP 38 为 19206 B、35.5818 dB；重复首帧分别为 13128 B、56.8370 dB 和 5584 B、38.3060 dB。Linux 与 Windows 的编码字节和亮度结果一致，进程耗时受机器负载影响。把这些数字当作本次固定输入的证据，不要写成编码器普遍保证。

独立把 `normal-synthetic.pcap`、`baseline.h264`、`damaged.yuv` 各改一个字节，再运行 `check.py`。应分别看到报文组变化、码流组装不一致和解码字节不一致。恢复后再通过。`check.py` 只接受本实验的 RAW IPv4/UDP/RTP 构造和 20 帧输入，不能用来检查真实 SRTP 抓包。

## 数据量与验收

本次三组 Annex B 文件为 36559、18916、37565 B，按 2 秒换算为 146236、75664、150260 bit/s。这个口径包含文件中的参数和起始码，不含网络封装。`access_unit_bytes` 另只累计 NALU 内容，比较时不要混用。

验收时独立说清：20 帧为什么对应多个 NALU 和 95 个 RTP 包；两个分片标记各管什么；为何删除一片要拒绝整个 NALU；为何解码退出成功仍可能缺帧；为什么本页 pcap 不能证明真实网络故障。

可从 `labs/h264-rtp/samples/` 直接查看本次离线报文与摘要。真实抓包、NACK/RTX 时序、硬件与公网表现尚未由本实验建立。

带着两个结果回到 [[00-知识地图/学习路线/C++ 视频工程学习路线#V1 收到尾包能交付吗|分片与组帧题]]：如果中间片只是迟到而不是被删，哪些结论会变？

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 涉及真实库的实验先核对各页固定版本与构建前置。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/08 视频编码与 H.264|08 视频编码与 H.264]] · [[10-课程/音视频与RTC/专题讲义/09 RTP 打包、解析与传输|09 RTP 打包、解析与传输]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

## 参考资料与版本

- [RFC 6184](https://www.rfc-editor.org/rfc/rfc6184.html)：§5.1、§5.3、§5.6、§5.8、§6，类型、Marker、单 NAL、FU-A 与 packetization mode。
- [FFmpeg 编码器文档](https://ffmpeg.org/ffmpeg-codecs.html)：libx264 选项，同时核对本机 8.1 的帮助输出。
- H.264 标准版本另见 [[H264]]；本实验只覆盖其明确的编码与打包条件。文档核对日期：2026-10-13。
