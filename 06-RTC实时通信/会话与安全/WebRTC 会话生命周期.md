---
aliases: [RTCPeerConnection 会话生命周期, WebRTC 建连流程]
tags: [rtc/concept, rtc/session, rtc/signaling]
type: concept
status: growing
---

# WebRTC 会话生命周期

> [!tip] 阅读提示
> **前置：** [[数据面与控制面]]、[[Offer Answer]]（可并行扫一眼）。
> **初读：** 读到「初读到此为止」就停。弄清：一通电话分哪几段状态，为什么 ICE connected ≠ 已经能看。
> **深入：** 分隔线后的状态字段、glare/重连与观测，联调排障时再读。

## 一句话说明

WebRTC 会话生命周期描述一个 `RTCPeerConnection` 从创建、协商和连通，到媒体/数据收发、网络变化、失败恢复及关闭的完整状态演进。它把业务层的呼叫状态、信令状态、ICE 状态、DTLS 状态和媒体收发状态分开观察；任何一层成功，都不能单独证明用户已经可以正常通话。

## 先记住这三句

1. 会话生命周期 = PeerConnection 从创建 → 协商 → 连通 → 收发 → 关闭（或失败恢复）的整段故事。
2. 业务「已接通」、信令状态、ICE 状态、媒体是否在播——是**几层不同的状态**，任一层成功都不能单独证明画面出来了。
3. 挂断要可重复：先停采集/发送，再关通道、清信令订阅，避免重连时旧回调捣乱。

## 核心机制

1. **准备**：应用创建连接，配置 STUN/TURN，添加 Track 或 Transceiver，并按需创建 DataChannel。
2. **协商**：发起方创建 Offer，设置本地描述；信令服务器转发描述和候选；对端设置远端描述、创建 Answer 并返回。候选可以随描述发送，也可以用 Trickle ICE 增量发送。
3. **连通与安全**：ICE 收集候选并检查候选对，选出可达路径；随后在该路径上完成 DTLS。媒体使用 SRTP，数据通道使用 SCTP over DTLS。
4. **收发与维护**：连接进入 connected/completed 后仍需处理同意性检查、统计采样、轨道变化和重新协商。网络切换或路径失效时，可能触发 ICE restart。
5. **结束**：业务挂断或不可恢复失败时停止轨道、关闭 DataChannel、关闭 PeerConnection，并清理定时器、信令订阅和服务端会话状态。

**图在说什么：** 左发起方与右对端经信令走完协商 → ICE → DTLS → 媒体；任一层「成功」都不能单独证明画面已出。

```mermaid
sequenceDiagram
    participant A as 发起方（左）
    participant Sig as 信令
    participant B as 对端（右）
    A->>Sig: Offer + 候选（可 Trickle）
    Sig->>B: 转交
    B-->>Sig: Answer + 候选
    Sig-->>A: 转交
    A->>B: ICE Binding 检查
    B-->>A: 检查响应 / 提名
    Note over A,B: selected pair
    A->>B: DTLS 握手
    B-->>A: Finished
    A->>B: SRTP 媒体 / 数据通道
    Note over A,B: 挂断：停轨 → 关通道 → 清信令订阅
```

## 示例场景

用户看到“已连接”但远端黑屏。时间线显示 signaling/ICE/DTLS 都成功，RTP bytesReceived 增长，然而 decoder 无输出；进一步发现 Offer 中视频 codec 参数与解码器能力不匹配。连接生命周期日志避免把问题错误归因于 NAT。


---

> [!warning] 初读到此为止
> 第一次阅读到这里即可。下文是工程与排障细节（字段、指标、状态流），**第二轮或遇到具体问题时再读**；可先点文末「第一次阅读下一站」。

## 工程要点

- 分开记录业务状态、`signalingState`、`iceGatheringState`、`iceConnectionState`、`connectionState` 和媒体实际收发状态，避免把 `connected` 当成“画面已播放”。
- 处理描述和候选的异步到达顺序；候选应绑定 `sdpMid`/`mLineIndex` 和 ICE generation，不能用全局队列混用不同会话。
- 协商、重连和挂断消息应带会话版本或幂等键；同时发起 Offer 时处理 glare、回滚和重试，超时后释放旧会话。
- 关闭路径必须可重复执行：先停止业务发送，再解除事件和信令引用，最后释放连接对象，避免重连遗留回调。

## 解决的问题

把业务呼叫、协商、ICE、DTLS、媒体收发和关闭过程分层管理，使“连接已建立但不能播放”“重连后旧消息污染”等问题可以定位和恢复。

## 工作流程或状态流

1. **new**：创建 PeerConnection、配置 ICE server，添加 Track/Transceiver 或创建 DataChannel。
2. **signaling/gathering**：创建并设置 Offer，交换描述和候选；本地收集状态可与远端描述交错推进。
3. **checking**：候选对执行 STUN 检查，选定路径后进入 connected/completed；DTLS 同步推进。
4. **media/data**：SRTP/RTP、SRTCP 和 SCTP 开始收发，轨道、解码、渲染和 DataChannel 各自有可观测状态。
5. **disconnected/restart/failed/closed**：网络变化可触发 ICE restart；不可恢复时停止源、关闭通道和释放信令/计时器。

**图在说什么：** 从建 PC/加轨，到 Offer·Answer、ICE、DTLS，再到媒体与反馈，最后挂断清理——会话按阶段前进。

```mermaid
flowchart LR
    A["创建 PeerConnection<br/>添加 Track / Transceiver / DataChannel"] --> B["Offer / Answer<br/>交换 SDP 与候选"]
    B --> C["ICE gathering 与候选对检查<br/>选出可达路径"]
    C --> D["DTLS 握手<br/>建立安全上下文"]
    D --> E["SRTP / SRTCP / SCTP 收发"]
    E --> F["首包、首帧、播放与业务可用证据"]
    F --> G["持续 consent、统计与轨道维护"]
    G --> H{"网络或协商条件变化？"}
    H -- "可恢复" --> I["ICE restart 或重新协商<br/>隔离新旧 generation"]
    I --> C
    H -- "无需恢复" --> G
    H -- "挂断或不可恢复" --> J["停止生产与发送<br/>关闭通道并幂等清理"]
```

> [!note] 图的边界
> 箭头表示主要因果依赖，不表示所有步骤在时间上完全串行。候选收集可以与 SDP 交换交错，DTLS 与部分 ICE 状态也会重叠推进；“业务可用”仍要由首包、首帧、音频播放或 DataChannel 事件分别证明。

## 关键对象、字段与报文

- PeerConnection 的 signalingState、iceGatheringState、iceConnectionState 和 connectionState 是不同状态机。
- local/remote/pending description、candidate generation、selected pair、DTLS state 和 transceiver/mid 串起协商与传输。
- RTP/RTCP 的 SSRC/序列号/时间戳、Track 的 readyState、解码/渲染首帧和 DataChannel readyState 描述媒体可用性。
- 业务会话 ID、连接 ID、协商版本和关闭原因用于跨组件幂等与排障。

## 原理细节

状态机可能重叠而非严格串行：ICE gathering 可以在 Offer 设置后继续，DTLS 可在 ICE 选路后握手，媒体状态又受编码器和渲染线程影响。connectionState 反映连接聚合结果，不替代具体的轨道、首帧或音频播放状态。重连时新 generation 与旧描述/候选必须隔离。

## 工程实现与取舍

- 每个状态转换记录原因、版本和时间；用单一连接所有者协调协商、restart、挂断和资源清理。
- 控制消息幂等，候选按 session/mid/generation 缓存；重连后只回放仍属于当前连接的消息。
- 恢复期间保持音频和控制面优先，视频按带宽和队列逐步恢复；设定最大重试和关闭超时。
- close 路径可重复调用，停止采集/生产、关闭 DataChannel、解除回调和信令订阅后再释放 PeerConnection。

## 常见误区与失败表现

- signalingState stable 就认为媒体可用：可能没有 selected pair、DTLS 或首帧。
- ICE completed 就认为所有轨道正常：某个 m-line、codec 或渲染路径仍可能失败。
- 只监听 disconnected 不做退避：会发生 restart 风暴和 Offer 冲突。
- 挂断只调用 close：业务房间、远端订阅、定时器和本地采集可能泄漏。

## 可观测指标与验证

- 记录每个状态机的状态变更、持续时长、原因、版本和错误；将会话/连接/track/SSRC 关联。
- 记录候选收集、检查、DTLS 握手、首个 RTP/RTCP、首个解码帧、首帧渲染、DataChannel open/close。
- 通过 getStats、日志和抓包分层确认控制、路径、安全、媒体和播放是否分别成功。
- 测试正常挂断、信令断线、网络切换、旧 candidate 延迟、双方并发 Offer、设备停止和重复 close。

## 阅读导航

<!-- vault-nav:start -->
- **上一篇：** [[01-音视频基础/数据面与控制面]]（概念主链）
- **下一篇：** [[06-RTC实时通信/服务端与转发/WebRTC 拓扑选择]]（概念主链）
- **所属专题：** [[00-知识地图/专题说明/01 RTC 系统与低延迟目标]]
- **按课程学习：** [[10-课程/音视频与RTC/专题讲义/01 RTC 系统与低延迟目标|返回本专题讲义，继续当前知识点]]
- **回看：** [[00-知识地图/RTC 知识总览]] · [[00-知识地图/学习路线/学习进度模板|创建本地学习记录]] · [[00-知识地图/学习路线/概念阅读导航链]]

> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。
<!-- vault-nav:end -->

## 图谱关系

- 业务入口：[[信令服务器]]负责路由会话和协商消息。
- 协商阶段：[[Offer Answer]]确定媒体、方向和安全参数。
- 网络阶段：[[ICE 连通性检查与选路]]选出实际可达路径。
- 媒体保护：[[DTLS]]导出密钥并支撑后续安全传输。
- 媒体承载：[[SRTP]]保护 RTP/RTCP 媒体报文。

## 参考资料

- 《Learning WebRTC》第 3 章“创建基本的 WebRTC 应用”：`90-参考资料/音视频与 WebRTC 书库/learning-webrtc/translation/03-creating-a-basic-webrtc-application.md`
- 《Learning WebRTC》第 5 章“连接客户端”：`90-参考资料/音视频与 WebRTC 书库/learning-webrtc/translation/05-connecting-clients-together.md`
- 《WebRTC 权威指南》第 6 章“对等连接与 Offer/Answer”：`90-参考资料/音视频与 WebRTC 书库/webrtc-authoritative-guide-zh/content/06-peer-connection-offer-answer.md`
- 《WebRTC 权威指南》第 9 章“NAT 与防火墙穿越”：`90-参考资料/音视频与 WebRTC 书库/webrtc-authoritative-guide-zh/content/09-nat-firewall-traversal.md`
