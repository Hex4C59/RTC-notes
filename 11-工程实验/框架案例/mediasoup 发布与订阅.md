---
aliases: []
tags: [rtc/practice, rtc/server, rtc/case]
type: learning-guide
status: growing
---

# mediasoup 发布与订阅

> [!tip] 案例范围
> 本篇解释真实框架的对象与消息顺序；数值 ID 是教学设定。版本条件在正文说明，流程讲解不增加运行通过证据。
> 前置：[[SFU]]、[[会议媒体路由与订阅]]、[[Offer Answer]]。

A 用笔记本摄像头发布视频，B 在手机上订阅。业务服务器先确认两人属于同一房间，再把业务发布 ID 与媒体对象关联。下面按 **2026-10-14 归档的 mediasoup v3 官方网页**说明；网页未确认精确 npm 补丁版本，实际 API 签名与可选参数仍需对照项目依赖。

## 哪个对象属于谁

| 对象 | 本例中谁创建／持有 | 作用 |
| --- | --- | --- |
| Worker | 服务端应用创建的媒体处理子进程 | 执行媒体处理；容量须实测 |
| Router | 服务端应用在 Worker 中创建 | 组织 RTP 能力与媒体路由；是否对应一个房间由应用决定 |
| A 的服务端 WebRtcTransport | 服务端应用 | 接收 A 的上行媒体，并维护这一传输的 ICE/DTLS 条件 |
| A 的客户端发送 Transport | A 的 mediasoup-client | 配合服务端传输发布媒体；与服务端对象不是同一内存对象 |
| Producer | 服务端应用通过传输创建；客户端有对应发布对象 | 本例代表 A 的摄像头源；一个视频 Producer 可有多个编码表示 |
| B 的服务端／客户端接收 Transport | 双方各自创建 | 承载 B 的接收；一个接收传输可以承载多个 Consumer |
| Consumer | 服务端应用与 B 客户端分别创建对应对象 | 表示 B 对一个 Producer 的消费及相应 RTP 参数 |

Worker 不等于房间，Transport 不等于用户，Producer ID 不等于 SSRC。应用显式维护 `业务用户 → 发布 ID/代次 → Producer ID → B 的订阅 ID/Consumer ID`，协议和业务标识的边界见 [[RTP 流标识与复用]]。

## 从点击发布到 B 收到视频

1. 服务端完成 A 的业务授权，为 A 准备 WebRTC 传输参数；A 创建本地发送 Transport。
2. A 调用客户端的 `transport.produce()` 发布摄像头。首次需要连接时，客户端产生 `connect` 事件，应用把 DTLS 参数传给服务端；服务端调用相应传输的 `connect()`。
3. 客户端 `produce` 事件携带 kind、RTP 参数等信息。应用把它发到服务端，由服务端传输 `produce()` 创建 Producer，再把生成的 ID 返回给客户端回调。应用的信令消息名由业务定义，不是库规定的协议。
4. B 提交订阅 A 摄像头的意图。服务端检查 B 的授权与 RTP capabilities，并用 `router.canConsume()` 等能力判断确认可消费性。能力检查不能替代业务权限。
5. 服务端在 B 的接收传输上创建 Consumer。官方建议以 `paused: true` 创建，再把 `id`、`producerId`、`kind`、`rtpParameters` 等发送给 B。
6. B 在客户端接收 Transport 上调用 `consume()`。首次消费时也可能触发本地 `connect` 流程。客户端对象创建完成后，由业务信令通知服务端“接收对象已准备好”。
7. 服务端恢复 Consumer。之后继续核对 ICE/DTLS、入站包、出站包、关键帧与 B 的解码／呈现，不能只凭 `consume()` 返回就宣布用户已看见画面。

先暂停、再等待远端对象就绪，可以避免媒体和关键帧过早发往尚未准备完成的接收对象。它不保证网络一定连通，也不替代接收端获得可解码起点。

```text
A 客户端             业务服务器 + mediasoup                 B 客户端
produce 摄像头  →    创建 Producer 并返回 ID
                    验证 B 的订阅权限与能力       ←       请求订阅
                    创建 Consumer(paused=true)
                    发送消费参数                 →       consume 创建本地对象
                    收到应用层就绪消息           ←       对象就绪
                    恢复 Consumer                →       收包、解码、呈现
```

## 关闭与暂停要传播到哪一端

| 触发 | 服务端或应用需要处理 | 订阅端需要看到什么 |
| --- | --- | --- |
| B 取消订阅 | 关闭 B 的 Consumer，撤销对应业务订阅映射 | 关闭对应本地消费对象；A 的 Producer 可继续供他人使用 |
| A 停止发布 | 关闭 Producer，处理关联 Consumer 的 `producerclose` | 显式信令通知 B 关闭对应本地 Consumer |
| 上级传输关闭 | 处理 `transportclose` 等对象事件，结束受影响发布／订阅 | 清理对应本地对象和 UI 状态，按业务策略重建 |
| A 重连 | 建立新传输和对象 ID，增加业务发布代次 | 旧代次的停止／恢复消息不得操作新订阅 |

库对象事件不会自动穿越应用的 WebSocket 或 HTTP 信令。主动 `close()`、暂停、恢复以及由上级对象关闭触发的事件，都需要应用定义对应的跨端状态同步。不要把一次 HTTP 成功响应当作两端对象已经同时关闭。

## 案例验收

[[11-工程实验/框架案例/框架案例验收|按共同问题核对对象就绪、媒体就绪和关闭传播]]。

## 阅读导航

- 实验目录：[[11-工程实验/实验目录]]
- 机制回看：[[会议媒体路由与订阅]]、[[媒体服务器]]
- 返回：[[RTC 知识总览]]

## 参考资料

- mediasoup v3，Communication Between Client and Server、Design、Scalability，网页快照 2026-10-14；本地原文：`90-参考资料/RTC 协议、实现与研究补充/原文/服务端/mediasoup-signaling.html`、`90-参考资料/RTC 协议、实现与研究补充/原文/服务端/mediasoup-design.html`、`90-参考资料/RTC 协议、实现与研究补充/原文/服务端/mediasoup-scalability.html`。精确 npm 补丁版本未确认。
