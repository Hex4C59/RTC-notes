---
tags: [rtc/learning, rtc/lab, rtc/signaling]
type: learning-guide
status: growing
---

# SDP 逐行阅读与协商时序观察

> [!tip] 阅读提示
> 先读 [[10-课程/音视频与RTC/专题讲义/02 信令与 SDP 协商]]，知道信令消息与媒体分别往哪里走。本页按“准备方案 → 阅读字段 → 应用描述 → 处理冲突”继续讲，再运行浏览器观察。不会使用终端时，先看 [[11-工程实验/第一次使用终端与本地服务]]。

## 从一通电话理解描述交换

小林用电脑邀请小周，小周接受。业务服务已经确认谁可以入会，但两台电脑还需要说明：准备收发什么媒体、支持哪些编码格式、怎样检查网络路径、用什么信息建立安全传输。这些协商信息写进 SDP。SDP 是描述文本；麦克风采到的声音不会直接塞进这段文本。

下面把小林的浏览器称为 A，小周的称为 B。“本地描述”总是指当前浏览器自己的描述：A 的 Offer 在 A 上是本地描述，在 B 上是远端描述。记住这个视角，后面的 API 就不容易混淆。

本实验把 A、B 放在同一页面中，直接交付 JavaScript 对象，省去信令服务器。真实应用仍需消息路由、会话身份、鉴权与重连等业务机制。第一组观察只声明音视频收发意图，没有打开麦克风或摄像头；后面的轨道观察另用 Canvas 合成视频。

## 怎样逐行读本次生成的 SDP

打开仓库中的 `labs/rtc-basics/samples/offer-redacted.sdp.txt` 与 `answer-redacted.sdp.txt`。它们来自 2026-10-13 的 Chrome 155.0.8059.40 实际生成结果，已经移除候选并替换地址、ICE 凭据、指纹与源标识。**它们是阅读样本，不能拿去建立连接。** 以下再摘取其中几行，不代表完整 SDP。

```sdp
a=group:BUNDLE 0 1
m=audio 9 UDP/TLS/RTP/SAVPF 111 63 9 0 8 13 110 126
a=ice-ufrag:<redacted>
a=ice-pwd:<redacted>
a=fingerprint:sha-256 <redacted>
a=setup:actpass
a=mid:0
a=sendrecv
a=rtcp-mux
a=rtpmap:111 opus/48000/2
m=video 9 UDP/TLS/RTP/SAVPF 96 97 102 103 104 107 108 109 114 115 116 117 39 40 45 46 98 99 100 101 118 119 49 50 122 123 124
a=mid:1
a=sendrecv
a=rtpmap:96 VP8/90000
```

读 SDP 时先找到 `m=`。它开启一个媒体段，后面的属性在相应作用范围内解释。不要把音频段的 PT 111 映射套到任意视频包上；PT 是 Payload Type，即 RTP 负载类型编号，其含义要结合本轮协商与媒体上下文判断。

| 行或字段 | 在本例中表达什么 | 初学时容易误判的地方 |
| --- | --- | --- |
| `a=group:BUNDLE 0 1` | MID 为 0、1 的媒体段属于同一个 BUNDLE 组 | 共享传输不表示音视频合成一个编码流 |
| `m=audio ... 111 ...` | 音频媒体段及本轮列出的 PT | PT 列表不是每种格式都已经在发送 |
| 端口 `9` | 本例使用的占位值，实际路径要结合 ICE 检查 | 不能直接写成“媒体一定发到远端 UDP 9 端口” |
| `a=mid:0` | 标识这个媒体段 | 它不是用户 ID，也不是所有会话中永久不变的轨道 ID |
| `a=sendrecv` | Offer 提出本段可发送也可接收 | 它不证明已有采集源，也不保证最终收发方向相同 |
| `a=rtpmap:111 opus/48000/2` | PT 111 对应 Opus，RTP 时钟 48 kHz，映射声道参数为 2 | `/2` 不能证明物理麦克风采了双声道；Opus RTP 映射按 RFC 7587 约定书写 |
| `a=rtpmap:96 VP8/90000` | PT 96 对应 VP8，RTP 时钟 90 kHz | `90000` 不是视频每秒播放 90000 帧 |
| `a=rtcp-mux` | 协商 RTP 与 RTCP 的复用 | RTCP 仍有不同的报文类型与反馈职责 |
| ICE 的 ufrag、pwd | 本代 ICE 检查使用的凭据 | 它们不是业务账户密码；不能拿旧代候选随意接入新代检查 |
| DTLS fingerprint | 校验对端 DTLS 证书身份所需的信息 | 文本中出现指纹不表示握手已经成功 |
| `a=setup:actpass` | Offer 允许后续确定 DTLS 主动/被动角色 | 它不是谁发起业务邀请，也不是音频发送方向 |

本次 Answer 的两个媒体段都是 `recvonly`，即 B 在这些段上接受接收方向；`a=setup:active` 表达其 DTLS 角色选择。不能直接照抄 Offer 的 `sendrecv` 来解释已完成协商后的收发方向。支持格式、双方约束及最终方向还应结合两份描述和对应 Transceiver 的状态一起读，详见 [[SDP]]、[[Offer Answer]]、[[MediaStream Track 与 Transceiver]]。

> [!example] 把字段放回实际动作
> A 声明“我准备提供视频，也允许接收”，B 回应“这段我接收”。双方回到协商 `stable` 后，A 仍要有有效视频源，路径仍要连通，B 仍要接收、解码和显示。描述完成只是这条数据流中的一个条件。

## 每一个 API 完成后，状态怎样变化

`createOffer()` 产生方案；`setLocalDescription()` 把方案应用到本端；信令交付把它送给另一端；`setRemoteDescription()` 让另一端应用取得的方案。这是四个动作。实验在每个有依赖的异步 API 完成后再读取 `signalingState`。

| 已完成的动作 | A | B | 应该怎样解释 |
| --- | --- | --- | --- |
| 创建 PC | stable | stable | 没有待完成的这轮交换 |
| A.createOffer | stable | stable | 得到文本，还没有应用 |
| A.setLocalDescription(offer) | have-local-offer | stable | A 已有待回应的本地 Offer |
| B.setRemoteDescription(offer) | have-local-offer | have-remote-offer | B 已接受本轮远端 Offer |
| B.createAnswer | have-local-offer | have-remote-offer | 得到回应文本，还未应用 |
| B.setLocalDescription(answer) | have-local-offer | stable | B 的描述交换完成 |
| A.setRemoteDescription(answer) | stable | stable | A 的描述交换也完成 |
| 关闭两个 PC | closed | closed | 这两个 PC 不再用于下一轮交换 |

这是本页程序的串行路径，不是全部合法转换的穷举。`signalingState` 还包括 provisional answer 等状态；生产代码需按规范和使用场景处理，不能只写“只要不是 stable 就失败”。

`stable` 也不等于 ICE 的 `connected`，更不等于远端已经播放。分别记录业务状态、协商状态、ICE/连接状态、媒体统计和输出表现，才能知道过程到了哪一步。详细状态边界见 [[信令与 PeerConnection 状态机]]。

## 两种顺序错误为什么是同一个错误名称

程序单独执行两项对照：

1. 在关闭的 PC 上设置描述，本次得到 `InvalidStateError`。
2. 在还没有远端描述的 PC 上调用 `addIceCandidate()`，本次也得到 `InvalidStateError`。

错误名称相同，原因不同。日志应保留调用动作、会话编号、协商状态、远端描述是否存在与 ICE 代次，而不是看到名称就统一“重试三次”。

真实信令中候选消息可能先于描述送达。应用可以先按会话与 ICE 代次暂存，待对应远端描述成功应用后再交付。队列需要上限和清理规则；应用描述失败或会话结束时，不能继续把这批候选交给另一个连接。忽略冲突 Offer 时，与它相关的候选也要遵守一致策略。本页合成媒体连接包含一个候选暂存队列，但没有业务信令重连、ICE Restart 或跨会话消息路由的完整实现。

## 双方同时提出新方案时，怎样结束冲突

想象两个人同时决定增加屏幕共享。A、B 都创建并应用自己的 Offer，于是都在 `have-local-offer`。若没有共同策略，两端都可能坚持自己的方案，无法形成同一轮 Offer/Answer。

本页用固定、串行的教学安排：A 忽略这次冲突的 B Offer；B 先显式 rollback，撤回待完成的本地 Offer，然后接受 A Offer 并回答。rollback 撤回的是这轮待完成的协商，不等于把房间踢掉或销毁整个 PC。

| 操作后 | A | B |
| --- | --- | --- |
| 双方应用各自的本地 Offer | have-local-offer | have-local-offer |
| A 忽略冲突消息 | have-local-offer | have-local-offer |
| B 显式 rollback | have-local-offer | stable |
| B 应用 A 的 Offer | have-local-offer | have-remote-offer |
| 完成本轮 Answer 交换 | stable | stable |

这个观察帮助理解 polite/impolite 的角色取舍，**没有实现完整 Perfect Negotiation**。真实异步实现还要处理正在创建或应用 Offer 的时段、`negotiationneeded`、消息顺序、候选归属及错误处理。角色是一种冲突策略，与“谁是房主”没有规范上的必然对应；应用可选择如何分配，但两端必须一致。实现前阅读 W3C 示例与 [[Offer Answer]]，不要把这张串行表直接当成并发保护代码。

## 自己运行并保存结果

在仓库根目录执行：

```sh
python3 -m http.server 8092 --bind 127.0.0.1
```

浏览器打开 `http://127.0.0.1:8092/labs/rtc-basics/`，点击“运行观察”，等待报告出现，再点击“保存 JSON”。端口占用时换一个空闲端口，并相应修改地址。完成后在启动服务的终端按 `Ctrl+C`。只通过回环地址提供页面即可。

本页还会运行 [[11-工程实验/开始、切换、中断、恢复与挂断案例]] 中的红色 → 蓝色合成视频。它需要当前浏览器支持 Canvas `captureStream()`、`requestVideoFrameCallback()` 与 WebRTC。页面不请求麦克风、摄像头权限；保存的 SDP 已脱敏。浏览器、策略或网络环境不同，结果应按自己的运行记录解释，不能只复制样本。

先看报告的 `exchange`、`collision` 和 `errors`，再看 `media` 与 `cleanup`。样本放在 `labs/rtc-basics/samples/browser-observations.json`，本次版本与验证条件见 [[12-验证记录/2026-10-13 信令、媒体布局与生命周期补充验证记录]]。源码 `browser_observe.js` 中的 `await` 顺序能与上述状态表一一对应。

如果运行失败，记录浏览器版本、失败 API 和页面报告。`InvalidStateError` 要回看调用时的状态；等待视频超时要继续检查连接、接收与输出阶段。程序在 `finally` 中关闭本次创建的 PC、停止源轨道、清除绘制定时器，并移除播放器引用。没有运行成功时，不应填写已观察到远端换色。

## 不看前文再完成三道题

1. A.createOffer 完成后，A 是否已经进入 `have-local-offer`？下一步哪个 API 改变本例状态？
2. SDP 中出现 Opus `/48000/2`，能否断定麦克风硬件双声道、音频一定已传到 B？各缺什么证据？
3. A、B 同时有本地 Offer，B rollback 后接受 A 的 Offer。B 此刻应处于什么状态？为什么不能直接拿 B 原来的 Offer 当 Answer？

> [!answer]- 参考答案与推导
> 1. 本例仍是 stable；成功应用本地 Offer 后才进入 have-local-offer。产生文本、应用文本、传达文本分别判断。
> 2. 不能。Opus RTP 映射的声道参数不证明真实采集布局；硬件与轨道设置需单独检查。媒体到达还需路径与接收、解码证据，播放又需输出证据。
> 3. 应用 A 的远端 Offer 后为 have-remote-offer。Offer、Answer 是不同角色的描述，B 要根据接受的这一轮 Offer 创建并应用 Answer，再交给 A；不能任意改一个类型标签代替生成正确回应。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 先理解 Offer/Answer、候选与相应报文格式。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/02 信令与 SDP 协商|02 信令与 SDP 协商]] · [[10-课程/音视频与RTC/专题讲义/03 ICE、STUN、TURN 与传输安全|03 ICE、STUN、TURN 与传输安全]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

## 参考资料与版本条件

API 行为对照 W3C WebRTC 与 Media Capture 规范；实际输出固定为本页记录的 Chrome 版本，不声称所有浏览器输出相同 SDP。RTP 负载编号是本次协商值，不是编码格式的永久编号。示例数值与实际运行值在正文中分别标明。

- [W3C WebRTC：状态、描述与协商](https://www.w3.org/TR/webrtc/)
- [W3C Media Capture and Streams：轨道](https://www.w3.org/TR/mediacapture-streams/)
- [RFC 3264：Offer/Answer](https://www.rfc-editor.org/rfc/rfc3264.html)
- [RFC 7587：Opus RTP 负载格式](https://www.rfc-editor.org/rfc/rfc7587.html)
- [RFC 9429：JSEP](https://www.rfc-editor.org/rfc/rfc9429.html)，替代 RFC 8829；阅读旧资料时注意更新关系。
