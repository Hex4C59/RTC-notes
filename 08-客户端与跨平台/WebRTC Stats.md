---
aliases: [getStats, WebRTC 统计]
tags: [rtc/concept, rtc/client, rtc/observability]
type: concept
status: growing
---

# WebRTC Stats

> [!tip] 阅读提示
> **前置：** [[RTP]]、[[ICE 候选与候选对]]；排障对照 [[Stats 指标与故障映射]]。
> **初读：** 读到「初读到此为止」就停。弄清：Stats 是累计快照；速率要两点求差；黑屏要按「路径→包→解码→上屏」分层查。
> **深入：** 采集设计与误读清单，接监控或写诊断工具时再读。

## 一句话说明

WebRTC Stats 通过 `RTCPeerConnection.getStats()`（及 Native 对应接口）暴露候选对、传输、RTP、编解码等对象的统计快照，其中既有累计计数，也有已经计算好的速率、时长和状态。它是把“用户看见的现象”关联到协议层的端点证据，不是端到端延迟的直接读数，也不替代服务端 SFU 日志。

## 先记住这三句

1. `getStats()` 给的是候选对/传输/RTP/编解码等对象的统计快照；先区分累计计数与即时值，它不是 E2E 延迟读数。
2. 码率、丢包率、帧率几乎都要 **Δ累计 / Δt**；对象 ID 换代禁止跨代相减。
3. 黑屏先分层：pair/字节 → outbound → inbound → decoded → rendered——两种「都叫黑屏」入口完全不同。

## 问题边界

- **上游：** PC/Sender/Receiver 内部计数、RTCP 带来的远端视角。  
- **下游：** 诊断 UI、监控时序库、告警与实验对比。  
- **易混淆：**
  - 单次快照 ≠ 趋势；多数速率要两点求差。  
  - `currentRoundTripTime` ≠ 媒体 E2E。  
  - 本端 Stats ≠ SFU 选层/丢弃原因全文。

## 核心机制

- 对象靠 `id` 互引：selected candidate pair → transport → inbound/outbound RTP → codec…  
- 码率/丢包率/帧率：Δ累计 / Δt。  
- 字段随浏览器/SDK 演进；采集必须记版本并容忍缺失。

## 报告对象图

```text
candidate-pair (selected)
  -> transport
       -> outbound-rtp / inbound-rtp
            -> codec / media-source ...
remote-inbound-rtp  (via RTCP, partial)
```

- `candidate-pair`：路径、RTT、收发字节。  
- `outbound-rtp` / `inbound-rtp`：一条发送或接收 RTP 流。  
- `remote-inbound-rtp` 等：远端视角，采样更稀、字段更少。  
- `codec` / `media-source`：编码与源侧补充。  

保存原始 `id/type/timestamp/引用`，在派生层建模。只按字段名取数，容易把两条同名流的数据混在一起。

## 常用区间计算

设间隔 `Δt` 秒：

```text
发送码率 = 8 × ΔbytesSent / Δt
接收码率 = 8 × ΔbytesReceived / Δt
窗口丢包率 = max(0, ΔpacketsLost) / (ΔpacketsReceived + max(0, ΔpacketsLost))
帧率 = ΔframesEncoded(or Decoded) / Δt
均帧编码时 = ΔtotalEncodeTime / ΔframesEncoded   (分母>0)
```

对象 ID 更换、计数重置、时间倒退 → **新开序列**，禁止跨代次相减。`packetsLost` 语义按当前规范处理。

## 从路径到画面逐层判断

把“黑屏/无声”拆开：

1. candidate pair 是否 selected，字节/RTT 是否在变。  
2. transport / RTP 是否绑在预期 pair。  
3. outbound packets/frames 是否增长。  
4. inbound packets 是否增长；丢包、jitter、JB 是否异常。  
5. framesDecoded / keyFrames 是否增长。  
6. rendered/dropped 或应用层是否真正上屏/出声。  

| 阶段卡住 | 优先方向 |
| --- | --- |
| 无 outbound 字节 | 采集/编码/发送 pause |
| 有发送无 inbound | 路径、SFU 路由、权限 |
| 有包无 decoded | PT/参数集/参考帧/关键帧 |
| 有 decoded 无画面 | 渲染、页面可见性、设备 |

## 具体例子

`packetsReceived` 持续涨，`framesDecoded` 停，PLI 升 → 查参数集/参考损坏/关键帧是否到。  
若 `packetsReceived` 也不涨 → 先查发送、SFU 订阅、selected pair。  
两种都叫黑屏，入口完全不同。


---

> [!warning] 初读到此为止
> 第一次阅读到这里即可。下文是工程与排障细节，**第二轮或遇到具体问题时再读**；可先点文末「第一次阅读下一站」。

## 工程要点

- 单调采样；同时留原始累计与派生值。  
- 分清：本端测量、远端 RTCP 视图、解码/渲染计数。  
- 与日志/抓包/[[webrtc-internals]] 交叉，不单点定罪。  
- 缺失字段标无效，**不要当 0**。  

## 采集设计

- 前台诊断约 1 s；生产权衡 CPU、隐私、短故障可捕性。  
- 墙上时间做跨系统对齐，单调时间做 Δt。  
- 记浏览器/SDK 版本、网络类型、角色；地址与 SDP 脱敏。  
- 长会话：低频常采 + 故障窗加密采。  

## 常见误读

- `currentRoundTripTime`：选中 pair 路径估计 ≠ 口型/互动 E2E。  
- `jitter`：RTP 到达抖动语义 ≠ UI 卡顿，≠ JB 当前时长。  
- `qualityLimitationReason=bandwidth`：编码受带宽限 ≠ 一定在丢包。  
- 有 bytes 仍可能无解码帧；有解码仍可能因页面/设备不可见。  
- 单端好看不排除 SFU 把你订在底层。  

## 与其它信号的配合

- 服务端：选层原因、丢弃原因、关键帧等待（[[SFU]]）。  
- 本地：设备 underrun、权限、前后台（[[采集与渲染]]）。  
- 体验：卡顿、首帧、主观分（[[QoS 与 QoE]]）。  
- 字段释义总表：[[Stats 指标与故障映射]]。  

## 观测与验证

固定场景录一段 getStats 序列：带宽阶跃、丢包、切层、Mute、ICE restart。人工标注现象，检查分层判断是否指向正确阶段。回归时对比同版本字段可用性。

## 浏览器报告与 Native 内部统计怎样对照

你在浏览器里看到 `bytesSent`，在 Native 日志里看到 `total_bitrate_bps`，两个数都与“发了多少数据”有关，却不能用同一个公式处理。前者是累计字节，后者已经是实现计算好的 bit/s。先确认对象、字段含义与单位，再比较曲线。

本节的 Native 内部字段按提交 `9639bc0eecccaae35eeb43f16c3ce3118262a7e0` 的 `call/video_send_stream.h` 与官方 Video stats 文档核对。它们不是保证所有浏览器或 SDK 都暴露的统一字段。

| 接口／对象 | 主要用途 | 阅读时要核对什么 |
| --- | --- | --- |
| 浏览器 `RTCPeerConnection.getStats()` | 按 W3C 对象模型观测连接与媒体 | 规范版本、浏览器实现、字段是否存在、累计或即时 |
| Native PeerConnection 的 RTCStatsReport | Native 接入同类统计模型 | 当前 SDK 接口与可用字段，不凭字段名推断完全一致 |
| `VideoSendStream::GetStats()` | 查看发送视频内部状态 | `substreams` 按 SSRC 区分，字段可为累计量或已计算的速率 |
| `VideoReceiveStream::GetStats()` | 查看接收视频内部状态 | 组帧、解码和接收统计的更新位置与时间口径 |

### 媒体、RTX、FlexFEC 要分别找到归属

Native `StreamStats` 用 `kMedia`、`kRtx`、`kFlexfec` 标记不同 RTP 流。后两种的 `referenced_media_ssrc` 指向所修复的媒体 SSRC。统计不能只按“视频”二字相加，也不能把 RTX 流误当成另一位用户的摄像头。

下面是假设所有行都采用同一时间窗口与相同计费口径的教学数据：

| SSRC | 类型 | 关联媒体 SSRC | 该独立流的速率 |
| --- | --- | --- | --- |
| `0x1001` | kMedia | 不适用 | 800 kbit/s |
| `0x2001` | kRtx | `0x1001` | 120 kbit/s |
| `0x3001` | kFlexfec | `0x1001` | 80 kbit/s |

三条独立 SSRC 流合计 `800 + 120 + 80 = 1000 kbit/s`；其中修复开销为 200 kbit/s。这个合计是否还缺 RTP 头、RTCP、IP/UDP 或隧道开销，需按字段定义确认，不能直接命名为完整线路速率。

若一个统计对象的 total 已经包含某项 retransmit，再把这个子集加一次就会重复计费。Simulcast、RTX、FEC 是独立流还是同流内统计，也要按实际协商与统计实现判断，不能把这个示例当成所有会话固定有三条流。

### 两种编码时间单位，怎样得到同一个平均值

选定同一媒体子流与同一代次，Native 快照如下：

| 时刻 | `frames_encoded` | `total_encode_time_ms` |
| --- | --- | --- |
| t0 | 1000 | 5000 ms |
| t1 | 1060 | 5300 ms |

区间平均编码耗时为 `(5300−5000)/(1060−1000) = 5 ms/帧`。若浏览器对应窗口的 `totalEncodeTime` 从 5.0 s 增到 5.3 s，除以 60 帧得到的是 0.005 s/帧，再乘 1000 才是 5 ms/帧。累计总耗时、当前一帧耗时和已经平均的耗时也不能混用。

对于 `total_bitrate_bps` 这种已计算好的速率，不再做“相邻值相减再除以时间”。速率从 800,000 变成 600,000 bit/s，说明该口径速率下降，不是发送了负的字节数。

### 延迟字段先问分子累计了什么

`jitterBufferDelay` 是已输出媒体单位的缓冲等待时间累计值，不能把越来越大的原始曲线直接当作当前缓冲越来越深。需按对应规范，用 `ΔjitterBufferDelay / ΔjitterBufferEmittedCount` 形成区间平均，并区分音频样本与视频帧的对象语义；若该窗口没有输出，不计算这个平均。目标延迟、当前队列水位和累计平均是不同对象。

`packetsLost` 也不是保证单调增加的计数：迟到包可改变按 RTP 接收统计计算的丢失量。负增量需要按该字段语义解释，不自动等于对象重置。前面的非负窗口公式只是诊断近似，不能还原全部乱序与迟到过程；原始值应保留以便回看。

> [!question] 自检
> 1. `total_bitrate_bps` 需要再做差分才能变成 bit/s 吗？
> 2. 编码累计耗时增加 300 ms、帧数增加 60，平均是多少？
> 3. RTX SSRC 的 ID 不同，能否把它当成另一条独立业务视频？

> [!answer]- 参考答案
> 1. 不需要，它已是速率。
> 2. 5 ms/帧，前提是同一对象代次且统计窗口对应。
> 3. 不能，要用类型和 `referenced_media_ssrc` 等关联回媒体流。

## 面试追问：接收在增长，屏幕为什么不动

先在 [[11-工程实验/真实统计导出与远端显示故障排查#第六步：换一种观察时重新缩小范围|显示故障对照]] 中找出接收流、代次和时间窗口。若 `framesDecoded` 从增长改为不变，下一步要查的对象有何不同？回到 [[00-知识地图/学习路线/RTC 网络传输学习路线#N2 从获准接入到画面变化|分段排障题]]；若此时连接刚重建，再看 [[00-知识地图/学习路线/C++ 视频工程学习路线#V3 画面停止与异步关闭|旧回调与新会话]]。

## 阅读导航

<!-- vault-nav:start -->
- **上一篇：** [[04-媒体处理与播放器/硬解零拷贝与软硬解回退策略]]（概念主链）
- **下一篇：** [[09-测试与排障/webrtc-internals]]（概念主链）
- **所属专题：** [[00-知识地图/专题说明/04 WebRTC 应用接入与源码阅读]]
- **按课程学习：** [[10-课程/音视频与RTC/专题讲义/04 WebRTC 应用接入与源码阅读|返回本专题讲义，继续当前知识点]]
- **回看：** [[00-知识地图/RTC 知识总览]] · [[00-知识地图/学习路线/学习进度模板|创建本地学习记录]] · [[00-知识地图/学习路线/概念阅读导航链]]

> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。
<!-- vault-nav:end -->

## 图谱关系

- 主题：[[客户端工程地图]]、[[测试与排障地图]]
- 解释层：[[Stats 指标与故障映射]]、[[webrtc-internals]]
- 路径：[[ICE 候选与候选对]]
- 媒体：[[RTP]]、[[RTCP]]
- 体验：[[QoS 与 QoE]]、[[端到端延迟]]

## 参考资料

- W3C WebRTC Statistics API。
- 《WebRTC 实战指南》第 4 章，`90-参考资料/音视频与 WebRTC 书库/webrtc-cookbook/translation/04-debugging-a-webrtc-application.md`
- 同库 [[Stats 指标与故障映射]]。
- Native WebRTC Video stats，固定提交 `9639bc0eecccaae35eeb43f16c3ce3118262a7e0`；本地原文：`90-参考资料/RTC 协议、实现与研究补充/原文/WebRTC/video/g3doc/stats.md`；字段还对照同提交的 `call/video_send_stream.h`。
- W3C WebRTC Statistics，当前库内保存的 2025-09-25 CRD；实现与规范状态见本地 `90-参考资料/官方参考/WebRTC 官方规范与固定源码参考.md`，不要把 Native 内部字段直接当成 W3C 字段。
