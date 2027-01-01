---
aliases: [SRT, Secure Reliable Transport, 弱网推流]
tags: [live/concept, network/udp, streaming]
domain: live
tracks: [live, network]
type: concept
status: stable
---

# SRT 弱网推流协议

> [!tip] 阅读提示
> **前置：** [[UDP IP Socket 与 MTU]]、[[TCP]]、[[RTMP 推流与拉流]]。
> **初读：** 弄清“为什么户外/跨国推流越来越多用 SRT 替代 RTMP”，以及 SRT 的核心参数 `latency` 怎么决定抗丢包能力。
> **深入：** 涉及 Caller/Listener/Rendezvous 建连角色、ARQ 重传边界或对比 WebRTC 时再看取舍表。

## 一句话说明

**SRT（Secure Reliable Transport）**是一种跑在 **UDP** 上的可靠低延迟直播传输协议：它用**有界重传（ARQ）+ 可选 FEC + AES 加密**解决了传统 RTMP 基于 TCP 在弱网跨公网下“一丢包就全线卡死（队头阻塞）”的痛点，常用于主播/广电信号**第一公里推流**或**跨洲源站回传**。

## 先看实际场景

一场跨国电竞赛事，要把现场摄像机画面稳定推回国内云端直播中心，路上公网 RTT 约 `120 ms`、偶尔丢 `5%` 的包：

- **用 RTMP（跑在 TCP 上）**：丢一包就触发 TCP 降速和队头阻塞，后面的新画面全被堵在后面排队，推流码率剧烈跳水、直播间疯狂转圈。
- **用 WebRTC**：虽然抗丢包好、延迟极低，但它的目标偏向“几百毫秒双向互动”，在纯单向高质量广播推流场景里，工程上往往需要更稳定可控的固定缓冲与传输参数。
- **用 SRT**：底层走 UDP，自己设定一个例如 **`480 ms`（约 4 倍 RTT）** 的接收缓冲窗口：丢包了立刻发 NAK 请求重传，**只要在 `480 ms` 内补回来，就平滑还原、绝不降速抖动！**

> [!example] 生活化理解：给快递留“可控缓冲仓库”
> RTMP/TCP 像“一辆货车缺了一个包裹，后面所有车全堵在收费站不准过”；SRT 像提前约定“先等 4 倍路程时间，缺的包裹立刻补寄，补到了照常按顺序上架，真补不到到了时间线再果断跳过（Too-Late Packet Drop）”。

## 核心机制

```mermaid
flowchart LR
    A["编码器 / OBS 推流端<br/>（打包为 SRT/UDP）"] -->|"TS 媒体包 + 可选 AES/FEC"| B["公网弱网传输<br/>（丢包 / 抖动）"]
    B --> C["接收端 SRT 缓冲<br/>（等待窗口 latency ≈ 4×RTT）"]
    C -->|"发现缺口发 NAK 重传<br/>过期未到直接丢弃"| D["输出平滑 TS 码流<br/>（转 RTMP / HLS / FLV 分发）"]
```

### 1. 三大关键机制
- **ARQ 有界重传 + `TLPKTDROP`（Too-Late Packet Drop）**：接收端按 `latency`（TSBPD 播放时间对齐延迟）等重传；超时仍没补回来的旧包直接放弃，避免像 TCP 一样无限拖慢整条流。
- **TSBPD（Timestamp-Based Packet Delivery）**：利用包里携带的时间戳，让接收端**还原发送端的原始节奏**吐出数据，抹平公网抖动。
- **AES-128 / 256 加密 + 三种连接角色**：
  - `Caller`：主动发起连接（如户外推流端）；
  - `Listener`：被动监听端口（如公网云端接入服务器）；
  - `Rendezvous`：两端都在 NAT 后时对称握手建连。

### 2. SRT vs RTMP vs WebRTC 一眼对比

| 维度 | RTMP | SRT | WebRTC |
| --- | --- | --- | --- |
| **底层协议** | TCP | **UDP**（自定义可靠层） | **UDP**（RTP/RTCP/DTLS/SRTP） |
| **弱网跨公网抗丢包** | 差（TCP 队头阻塞 + 易降速） | **极强**（可控重传窗口 + TSBPD） | 强（拥塞控制 + NACK/FEC/PLC） |
| **典型端到端延迟** | 约 `1–3 s` | 约 `0.3–2 s`（取决于 `latency`） | `< 0.5 s` |
| **常见位置** | 传统主播推流 | **专业推流 / 跨区回源 / 广电传输** | **双向连麦 / 互动会议** |
| **加密** | 默认明文（RTMPS 走 TLS） | 内置 AES 加密 | **强制 DTLS + SRTP** |

## 工程要点与取舍

1. **`latency` 经验起点**：SRT 官方通常建议把 `latency` 设为 **至少 `3–4 × RTT`**，让重传有足够时间跑完来回；设太小重传来不及，设太大则白白增加直播延迟。常见场景参考：
   - 同城/区域专线（`RTT = 20 ms`）→ 起点约 `80 ms`（`80000 us`），可再按抖动留余量到 `120 ms`；
   - 跨省/普通公网（`RTT = 50 ms`）→ 起点约 `200 ms`（`200000 us`）；
   - 跨洲回源（`RTT = 180 ms`）→ 起点约 `720 ms`（`720000 us`），若丢包高常配到 `1000 ms` 以上。
2. **注意两端取最大值**：SRT 协商最终使用的接收缓冲延迟是 **推流端与接收端两者 `latency` 中的较大值**。
3. **常见负载是 MPEG-TS**：SRT 本身只是传输通道，里面最常装的是抗切分/容错较好的 `MPEG-TS` 码流，接入云端后再转封装成 [[HTTP-FLV 拉流服务|FLV]] / [[HLS、LL-HLS 与 DASH 切片分发|HLS]] 分发。

## 常见误区与故障表现

- **误区 1：“SRT 不会丢包，把 `latency` 设成 20 ms 就又快又稳”** → 如果实际 RTT 是 `60 ms`，`20 ms` 连一次重传往返都等不起，结果就是大量包超时作废（`TLPKTDROP`）、画面花屏。
- **误区 2：“SRT 可以直接塞进浏览器 `<video>` 标签播放”** → 浏览器目前原生不支持 SRT，SRT 主要用于**推流上行与服务器间回源**，观众侧通常转成 HLS / HTTP-FLV / WebRTC。

## 观测与验证

- 用带 SRT 支持的 FFmpeg 体验推拉流（URL 格式示例，需本地编译 `--enable-libsrt`）：
  ```bash
  # 监听端
  ffmpeg -i "srt://0.0.0.0:9000?mode=listener&latency=200000" -c copy out.ts
  # 发送端（latency 单位是微秒，200000 = 200 ms）
  ffmpeg -re -i input.mp4 -c copy -f mpegts "srt://127.0.0.1:9000?mode=caller&latency=200000"
  ```
- 排障重点看 3 个统计：`RTT`、`pktRcvLoss` / `pktRetrans`（重传率）以及 `pktRcvDrop`（超过 `latency` 截止时间放弃的包数）。

## 阅读导航

<!-- vault-nav:start -->
- **上一篇：** [[07-直播与流媒体分发/HLS、LL-HLS 与 DASH 切片分发]]（概念主链）
- **下一篇：** [[07-直播与流媒体分发/CDN 回源与 GOP 首帧秒开缓存]]（概念主链）
- **所属专题：** [[00-知识地图/专题说明/09 RTP 打包、解析与传输]]
- **按课程学习：** [[10-课程/音视频与RTC/专题讲义/09 RTP 打包、解析与传输|返回本专题讲义，继续当前知识点]]
- **回看：** [[00-知识地图/RTC 知识总览]] · [[00-知识地图/学习路线/学习进度模板|创建本地学习记录]] · [[00-知识地图/学习路线/概念阅读导航链]]

> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。
<!-- vault-nav:end -->

## 图谱关系

- 上游：[[UDP IP Socket 与 MTU]]、[[TCP]]、[[RTMP 推流与拉流]]
- 同层：[[HLS、LL-HLS 与 DASH 切片分发]]、[[CDN 回源与 GOP 首帧秒开缓存]]、[[直播录制与转封装 FLV、MP4 与 TS]]
- 下游：[[HTTP-FLV 拉流服务]]、[[WHIP 与 WHEP]]

## 参考资料

- Haivision SRT Protocol Specification / GitHub 开源文档（以实际版本为准）
- FFmpeg `srt` 协议文档
