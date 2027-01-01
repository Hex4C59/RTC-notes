---
aliases: [MediaStreamTrack, RTCRtpTransceiver]
tags: [rtc/concept, rtc/media, rtc/signaling]
type: concept
status: growing
---

# MediaStream Track 与 Transceiver

> [!tip] 阅读提示
> **前置：** [[Offer Answer]]、[[WebRTC 会话生命周期]]。
> **初读：** 读到「初读到此为止」就停。弄清 Track / Stream / Transceiver / Sender-Receiver 各管哪一层。
> **深入：** 生命周期操作差异、replaceTrack 边界，联调时再读。

## 一句话说明

`MediaStream` 是用于分组媒体轨道的容器；`MediaStreamTrack` 表示一个音频或视频源的逻辑输出；`RTCRtpSender` 和 `RTCRtpReceiver` 分别连接发送、接收媒体；`RTCRtpTransceiver` 则把同一个 `m=` 媒体段的发送器和接收器及其方向绑定起来。它们不是同一层的“流”对象。

## 先记住这三句

1. **Track** = 一条音或视频逻辑源；**MediaStream** = 把若干 Track 捆在一起的容器（分组/msid）。
2. **Transceiver** = PeerConnection 里一个收发单元（常带 mid + 方向），下面挂着 Sender / Receiver。
3. `replaceTrack` 常用来换摄像头/屏幕且不一定重协商；改方向、增删媒体段通常仍要重新 Offer/Answer。静音用 `enabled`，真正结束源用 `stop()`。

## 用一句话说清

`MediaStreamTrack` 是一条媒体轨（一路音或一路画）；`Transceiver` 是协商里「这一路怎么进/出」的座位。`addTrack` / `ontrack` 是挂上与收到；换同类摄像头常用 `replaceTrack`，改方向或能力仍要再协商。

**第一次：** Track 是媒体，Transceiver 是协商座位——两者一起才完整。

（时序图在初读；mid/direction 细节在折叠线后。）

```mermaid
sequenceDiagram
    participant L as 本端应用
    participant PC as 本端 PC
    participant Sig as 信令
    participant R as 对端 PC/应用
    L->>PC: addTrack / addTransceiver
    Note over PC: 绑定 Sender + mid/direction
    PC->>PC: createOffer + setLocalDescription
    PC->>Sig: Offer（含 m= / msid）
    Sig->>R: 转发 Offer
    R->>R: setRemote + Answer
    R->>Sig: Answer
    Sig-->>PC: Answer
    PC->>PC: setRemoteDescription
    Note over R: ontrack → 远端 Track
    opt 换摄像头/屏幕（同类源）
        L->>PC: sender.replaceTrack(新 Track)
        Note over PC,R: 常可不动协商；能力/方向变则再 Offer
    end
```

---

> [!warning] 初读到此为止
> 第一次阅读到这里即可。下文进一步解释概念和工程细节，第二轮再读；**可先点文末「第一次阅读下一站」。**


## 初读展开（原初读区深文，第二轮再读）

> 下文进一步解释概念，适合第二轮阅读。

## 核心机制

- `addTrack(track, stream)` 将轨道交给 PeerConnection，并把轨道与一个或多个 `MediaStream` 的 `msid` 关系带入协商；`ontrack` 在远端轨道可用时通知接收端。
- `addTransceiver(kind)` 或 `addTransceiver(track)` 显式创建一个收发单元。`direction` 可为 `sendrecv`、`sendonly`、`recvonly` 或 `inactive`，它对应 SDP 媒体段的意图。
- `sender.replaceTrack()` 可在同一发送单元内更换相同媒体类型的源，常用于换摄像头或屏幕源；若改变方向、编码能力或需要新增/移除媒体段，仍要重新协商。
- `track.enabled` 适合暂时静音/停画；`track.stop()` 结束底层源。停止本地轨道、移除发送器和关闭 Transceiver 是不同的生命周期操作。

**图在说什么：** 源变成 Track，经 Sender/Transceiver（mid+方向）对应 SDP 媒体段；Receiver 再给出远端 Track。

```mermaid
flowchart LR
    SRC["摄像头、麦克风或屏幕源"] --> T["MediaStreamTrack<br/>一条逻辑媒体轨道"]
    T -. "分组关系 msid" .-> MS["MediaStream<br/>轨道容器"]
    T --> S["RTCRtpSender"]
    S --> X["RTCRtpTransceiver<br/>mid + direction"]
    X --> R["RTCRtpReceiver"]
    R --> RT["远端 MediaStreamTrack"]
    X -. "对应" .-> M["SDP m= 媒体段"]
```

这是一张对象关系图，不代表媒体字节必须依次复制经过所有 JavaScript 对象。`MediaStream` 主要提供轨道分组，真正的发送关系由 sender、transceiver、协商结果和底层 transport 共同决定。

**图在说什么：** 左本端把 Track 挂到 Transceiver/Sender，经中间协商把描述交给右对端；远端 `ontrack` 拿到接收轨。换同类源可用 `replaceTrack`，改方向/能力仍要再协商。


> （本图已上移到初读区，此处不重复。）


## 示例场景

视频会议中用户从摄像头切换到屏幕共享。应用保留原视频 transceiver，调用 replaceTrack 仅适用于同类源且编码约束兼容；若方向或能力变化触发协商，则通过新的 Offer/Answer 更新媒体段，并在远端收到 ontrack/首帧后确认切换完成。

- 会话承载：[[WebRTC 会话生命周期]]管理轨道和收发单元的创建、更新与销毁。
- 协商表达：[[Offer Answer]]把方向、媒体能力和 `mid` 写入双方描述。
- 描述字段：[[SDP]]承载 `m=`、方向、编解码和 `msid` 等协商结果。
- 本地设备：[[采集与渲染]]提供轨道源并负责播放端输出。
- 时间关系：[[音视频同步]]处理不同轨道到达和播放时的时钟对齐。


---

## 工程要点

- 业务层同时保存 `track.id`、sender、receiver、transceiver 和 `mid`，不要仅凭 `MediaStream.id` 判断传输关系。
- 用 `replaceTrack` 做设备切换时检查 `readyState`、编码器兼容性和权限；换成不同媒体类型不能绕过协商约束。
- `transceiver.direction`、新增轨道和停用媒体段会触发协商需求。应用必须处理 `negotiationneeded` 与同时 Offer 冲突。
- 远端 `ontrack` 的到达不等于首帧已渲染，播放、解码和渲染状态应由客户端另行观测。

## 阅读导航

<!-- vault-nav:start -->
- **上一篇：** [[06-RTC实时通信/会话与安全/SDP]]（概念主链）
- **下一篇：** [[06-RTC实时通信/会话与安全/信令与 PeerConnection 状态机]]（概念主链）
- **所属专题：** [[00-知识地图/专题说明/02 信令与 SDP 协商]]
- **按课程学习：** [[10-课程/音视频与RTC/专题讲义/02 信令与 SDP 协商|返回本专题讲义，继续当前知识点]]
- **回看：** [[00-知识地图/RTC 知识总览]] · [[00-知识地图/学习路线/学习进度模板|创建本地学习记录]] · [[00-知识地图/学习路线/概念阅读导航链]]

> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。
<!-- vault-nav:end -->

## 图谱关系

## 解决的问题

把本地媒体源、轨道、RTP 发送/接收器和 SDP 媒体段区分开，使加轨、换设备、静音、方向变更和停止操作可预测。

## 工作流程或状态流

1. 设备或其他源产生 MediaStreamTrack，应用决定是否启用、分组和发送。
2. addTrack 或 addTransceiver 建立 sender/transceiver，并产生需要协商的媒体意图。
3. Offer/Answer 为 transceiver 分配或确认 mid、方向和编解码能力；sender 根据协商参数发送。
4. 对端创建 receiver 并触发 ontrack，轨道进入远端应用的播放或处理链。
5. replaceTrack、set direction、remove/stop 或关闭连接时更新对应状态；不再使用的源和接收器要释放。

## 关键对象、字段与报文

- MediaStreamTrack 的 id、kind、enabled、muted、readyState 和 source 状态描述轨道本身。
- MediaStream 的 id 和 msid 关系用于把多个轨道分组，不等于 RTP 连接或网络会话。
- RTCRtpSender 的 track、parameters、encodings 和 transport 影响发送；Receiver 的 track、jitter/codec 状态影响接收。
- Transceiver 的 mid、direction、currentDirection、sender、receiver 和 stopped 对应一个协商媒体段。

## 原理细节

Track 是媒体源的逻辑输出，Sender/Receiver 是 RTP 方向的端点，Transceiver 是协商上的收发单元。enabled 更像发送/播放内容开关，stop 会结束源；direction 改变则表达协商意图，通常需要重新协商。replaceTrack 适合同类型源替换，但编码能力、分辨率或安全策略变化可能仍触发协商或失败。

## 工程实现与取舍

- 业务模型同时保存 track、sender、receiver、transceiver、mid 和业务订阅 ID，避免只用 stream ID 查找。
- 摄像头切换优先评估 replaceTrack，以减少协商和画面中断；屏幕共享、媒体类型变化和方向变化要走明确协商流程。
- 远端 track 到达后，播放设备、解码器和渲染线程要有独立生命周期；停止发送不应误杀其他共享同一源的轨道。
- 对多路轨道采用稳定的 transceiver/mid 映射，避免反复加减 m-line 导致 SDP 漂移和远端状态混乱。

## 常见误区与失败表现

- 把 MediaStream 当成网络流：它只是轨道分组容器，网络状态要看 PeerConnection/transport。
- 调用 track.stop 就期待对端收到“停止消息”：远端需要通过协商、轨道事件或业务信令感知变化。
- replaceTrack 后分辨率或编码器能力不兼容：可能静默降级、发送失败或需要重新协商。
- 看到 ontrack 就认为用户已看到画面：解码、自动播放策略和渲染仍可能阻塞。

## 可观测指标与验证

- 记录每条轨道的 id/kind/readyState/enabled、sender/receiver/transceiver 的 mid 和 direction。
- 关联 negotiationneeded、Offer/Answer 版本、ontrack 时间、首个解码帧、首帧渲染和 replaceTrack 结果。
- 观察发送/接收 SSRC、编码层、帧率、分辨率、解码失败和渲染状态，区分轨道停用与传输失败。
- 测试加轨、静音、换摄像头、屏幕共享、移除、网络重连和关闭，验证重复操作的幂等性。

## 参考资料

- 《WebRTC 权威指南》第 5 章“对等媒体”：`90-参考资料/音视频与 WebRTC 书库/webrtc-authoritative-guide-zh/content/05-peer-media.md`
- 《WebRTC 权威指南》第 6 章“对等连接与 Offer/Answer”：`90-参考资料/音视频与 WebRTC 书库/webrtc-authoritative-guide-zh/content/06-peer-connection-offer-answer.md`
- 《WebRTC 权威指南》第 3 章“本地媒体”：`90-参考资料/音视频与 WebRTC 书库/webrtc-authoritative-guide-zh/content/03-local-media.md`
- 《Learning WebRTC》第 3 章“创建基本的 WebRTC 应用”：`90-参考资料/音视频与 WebRTC 书库/learning-webrtc/translation/03-creating-a-basic-webrtc-application.md`
