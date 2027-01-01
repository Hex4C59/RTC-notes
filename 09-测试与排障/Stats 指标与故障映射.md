---
aliases: [Stats Fault Mapping, 指标故障映射]
tags: [rtc/concept, rtc/troubleshooting, rtc/observability]
type: concept
demo: stats-metrics-lab
status: stable
---

# Stats 指标与故障映射

> [!tip] 阅读提示
> **前置：** [[测试与排障地图]]、[[WebRTC Stats]]；入口见 [[RTC 故障树]]。
> **初读：** 读到「初读到此为止」就停。弄清：累计 Stats → 区间时间序列 → 映射到采集/编码/发送/路径/接收/解码/呈现；指标只缩小范围。
> **深入：** 现象组合判断、仪表盘与验证边界，做监控或线上归因时再读。

## 一句话说明

把累计 Stats 转成可解释的时间序列，再将接通失败、无声、黑屏、卡顿和高延迟映射到候选路径、发送、接收、解码或渲染阶段。指标异常用于**缩小范围**；根因仍需状态、日志、报文或设备证据确认。

## 先记住这三句

1. 先把累计计数变成 **Δ/Δt** 时间序列，再谈故障阶段——累计丢包 ≠ 最近窗口丢包率。
2. 「bytes 涨但 framesDecoded 不涨」与「packets 不涨」是**不同阶段**，别混成一种黑屏。
3. 指标异常用于缩小范围；根因仍要状态/日志/报文/设备证据确认。

## 问题边界

- **上游：** 周期性 `getStats` / 导出序列、对象 ID 与引用、采样时钟。
- **下游：** 区间速率/比率、阶段假设、告警与仪表盘上的可操作结论。
- **易混淆：**
  - 累计 `packetsLost` ≠ “最近 5 秒丢包率”。  
  - 发送端口径 ≠ 接收端口径。  
  - 单点 RTT 升高 ≠ 一定拥塞（可能路径切换或噪声）。  
  - framesDecoded 涨 ≠ 用户一定看见（还可能卡在渲染/布局）。

## 核心机制

1. 沿对象 ID 关联 candidate-pair、transport、RTP、codec、media-source。  
2. 对累计计数求**区间增量**，再除以真实采样间隔。  
3. “bytes 涨但 framesDecoded 不涨”与“packets 不涨”属于不同阶段。  
4. 用组合指标提出假设，再用日志/抓包证伪。

## 建立可计算时间序列

1. 保存每次报告的原始时间戳、对象 ID、类型及引用。  
2. 按 PeerConnection + 对象 ID 配对相邻样本。  
3. 累计计数求差 ÷ 真实 Δt。  
4. 对象更换、计数重置、缺字段 → 标记断点，不输出假值；负增量要按字段语义处理，不能把可因迟到包而减少的 `packetsLost` 一律判成重置。
5. 与应用事件、切网、前后台写入同一时间轴。

```text
bitrate_bps = 8 * Δbytes / Δseconds
packet_loss_ratio = Δlost / (Δreceived + Δlost)
fps = Δframes / Δseconds
mean_encode_time = ΔtotalEncodeTime / ΔframesEncoded
mean_decode_time = ΔtotalDecodeTime / ΔframesDecoded
```

分母为零、重置或代次变化时不输出。

## 故障阶段映射

| 阶段 | 关键变化 | 可提出的假设 |
| --- | --- | --- |
| 采集 | audioLevel、frames/samples captured | 设备、权限或 source 未产数 |
| 编码 | framesEncoded、bytesSent、encode time | 未启动、过载或被码率限制 |
| 发送 | outbound packets/bytes、retransmission | 未发送、队列或传输受限 |
| 路径 | pair bytes、RTT、available bitrate | 选路、排队或容量异常 |
| 接收 | inbound packets/bytes、lost、jitter | 未到包、丢包、乱序或抖动 |
| 解码 | framesDecoded、keyFramesDecoded、decode time | 参数、参考帧或解码资源 |
| 呈现 | framesDropped、jitter buffer、应用渲染 | 截止、同步或 UI/设备 |


---

> [!warning] 初读到此为止
> 第一次阅读到这里即可。下文是工程与排障细节，**第二轮或遇到具体问题时再读**；可先点文末「第一次阅读下一站」。

## 常见现象的组合判断

### 有声音、无画面

- `video packetsReceived` 不涨 → 远端发送 / SFU 订阅 / 路径。  
- packets 涨、`framesDecoded` 不涨 → PT、关键帧、参数集、参考帧。  
- decoded 涨但不可见 → 渲染、页面状态、尺寸/纹理、布局。

### 声音断续

- 丢包 + concealedSamples 同涨 → 网络损伤已进音频恢复。  
- 丢包平稳但 jitterBufferDelay / late discard 涨 → 抖动或缓冲目标。  
- 网络正常、设备 underrun 涨 → 音频线程/设备/系统负载。

### 延迟持续增长

- 发送队列 / pacing 延迟涨 → 目标超容量或突发注入。  
- RTT 与队列同涨 → 瓶颈队列可能膨胀。  
- jitter buffer 持续涨而 RTT 稳 → 接收调度、时钟漂移或恢复策略。

## 工程要点

- 每项派生指标写清：公式、单位、方向、采样周期、重置规则。  
- 不混用收发口径；不用累计丢包当窗口丢包率。  
- 建立基线与版本字段，避免浏览器升级后误判字段变化。  
- 告警窗口 ≥ 数个采样间隔，避免单点噪声。

## 仪表盘设计

- 按方向 × 媒体类型拆分，勿把音视频汇总成一个码率。  
- 展示趋势、分位数与状态事件。  
- 保留 selected pair、候选类型、编码层、质量受限原因等上下文。  
- 服务端转发指标与端点 Stats 用稳定订阅 ID 关联；存储遵守隐私策略。

## 验证边界

Stats 是端点观测面：可能延迟更新或缺少可选字段。结论注明浏览器/SDK 版本与字段来源。协议争议用[[抓包分析]]；路由决策用服务端日志；设备问题用平台音视频诊断。

## 观测与验证

- **最小证据：** 原始 Stats 序列（或导出）+ 派生公式说明 + 同窗状态事件。  
- **自检：** 是否对象代次错位；Δt 是否异常大；是否把对端指标当本端。  
- **回归：** 修复后同一脚本重算窗口指标与体验是否同向改善。


## 派生指标清单（建议产品化）

| 名称 | 公式要点 | 用途 |
| --- | --- | --- |
| send_bitrate | 8·ΔbytesSent/Δt | 上行是否真在发 |
| recv_bitrate | 8·ΔbytesReceived/Δt | 下行是否真在收 |
| loss_ratio_win | Δlost/(Δrecv+Δlost) | 窗口丢包，非累计 |
| encode_ms | ΔtotalEncodeTime/ΔframesEncoded | 编码是否过载 |
| decode_ms | ΔtotalDecodeTime/ΔframesDecoded | 解码是否过载 |
| jb_delay | jitterBufferDelay 或其增量形态 | 接收缓冲是否膨胀 |

每个指标附：方向、媒体类型、对象代次、采样周期、缺测策略。

## 生命周期（监控侧）

```text
sample getStats
  -> join by object id
  -> delta / gate resets
  -> stage classifier
  -> alert or ticket hint
  -> attach raw window on page
```

## 联合案例：带宽下降后，卡顿发生在哪一步

下面是一组教学设定，用来练习证据之间的关系，不能当作实际复现结果。A 向 B 发视频，测试在 `t=5.0 s` 限制 A→B 的网络容量；所有 A 端时刻来自同一单调时钟。

| A 端时刻／窗口 | 看到的事实 | 当前能判断什么 |
| --- | --- | --- |
| t=5.0 s | 仿真控制器应用容量下降，路由计数确认媒体经过损伤点 | 损伤作用于被测媒体，而非只改了闲置接口 |
| t=5.2 s | BWE target 已由 1.5 降到 0.8 Mbit/s | 控制器已输出新目标，还不能证明编码器已应用 |
| t=5.2–5.8 s | 编码实际产出仍接近旧目标，Pacer 队列等待上升 | 需要检查目标到编码执行的延迟 |
| t=5.8 s 之后 | 编码目标应用事件出现，实际产出开始降低 | 再观察队列排空与接收恢复，不用单点宣布结束 |

B 端若出现卡顿，需要独立查看接收、重组、解码与呈现；不能直接把 B 的某个时间戳减去 A 的 t=5.2 s，除非另有跨端时钟对齐证据。

按下面顺序补齐证据：

1. 原始 Stats 算区间速率与编码／解码变化，区分累计计数与已有速率。Native 与浏览器字段的单位及修复流归属见 [[WebRTC Stats#浏览器报告与 Native 内部统计怎样对照]]。
2. 发送端应用日志确认新目标何时产生、何时应用；RTC Event Log 查看反馈、探测和控制事件，见 [[RTC Event Log]]。
3. Pacer 读数区分队列等待、预计排空和 TTL 丢弃。若本地队列降而 RTT 升，再排除加快出队把积压转到网络的情况，见 [[Pacing#队列时间、TTL 与播放截止时间]]。
4. 在 B 或 SFU 的对应订阅上核对包是否到达、是否等关键帧、是否有解码帧与呈现。发送事件本身不能证明对端已经看见画面。

### 对照表比单一“弱网分数”更有用

| 组合事实 | 合理的下一步 | 尚不能直接断言 |
| --- | --- | --- |
| 新 target 已产生，编码仍按旧值产出 | 查目标应用回调、队列和代次 | 拥塞控制完全没有响应 |
| Native 的 total_bitrate 已含重传，又另加同一子集 | 修正计费与流关联 | 线路真实负载一定超出两倍 |
| SRTP 通过，SFrame Key ID 未找到 | 查密钥分发与切换顺序 | 网络丢包或解码器损坏 |
| 事件日志为空，但启动返回失败 | 先修复记录流程 | 该窗口没有 RTP 或反馈 |
| 仿真参数已填，但路由计数不动 | 检查被测媒体是否接入仿真端点 | 控制器在此损伤下表现良好 |

自检时，应能为每个判断指出证据的产生位置、对象、单位与时间范围。缺少证据就保留为待验证假设，不把教学案例中的预期结果写成产品通过记录。

## 阅读导航

<!-- vault-nav:start -->
- **上一篇：** [[08-客户端与跨平台/音频路由与设备热插拔]]（概念主链）
- **下一篇：** [[08-客户端与跨平台/视频预处理与硬件渲染管线]]（概念主链）
- **所属专题：** [[00-知识地图/专题说明/14 RTC 终端设备与生命周期]]
- **按课程学习：** [[10-课程/音视频与RTC/专题讲义/14 RTC 终端设备与生命周期|返回本专题讲义，继续当前知识点]]
- **回看：** [[00-知识地图/RTC 知识总览]] · [[00-知识地图/学习路线/学习进度模板|创建本地学习记录]] · [[00-知识地图/学习路线/概念阅读导航链]]

> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。
<!-- vault-nav:end -->

## 图谱关系

- 主题：[[测试与排障地图]]
- 数据源：[[WebRTC Stats]]、[[webrtc-internals]]
- 诊断入口：[[RTC 故障树]]
- 体验映射：[[QoS 与 QoE]]
- 互证：[[抓包分析]]、[[WebRTC 状态机诊断]]

## 参考资料

- W3C WebRTC Statistics API
- 《WebRTC 实战指南》第 4 章，`90-参考资料/音视频与 WebRTC 书库/webrtc-cookbook/translation/04-debugging-a-webrtc-application.md`
- 本批固定提交的 Video stats、RTC event log 与 Network Emulation Framework；具体版本和本地原文见 [[WebRTC Stats]]、[[webrtc-internals]]、[[网络仿真]]。
