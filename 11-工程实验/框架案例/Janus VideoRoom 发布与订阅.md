---
aliases: []
tags: [rtc/practice, rtc/server, rtc/case]
type: learning-guide
status: growing
---

# Janus VideoRoom 发布与订阅

> [!tip] 案例范围
> 本篇解释真实框架的对象与消息顺序；数值 ID 是教学设定。版本条件在正文说明，流程讲解不增加运行通过证据。
> 前置：[[SFU]]、[[会议媒体路由与订阅]]、[[Offer Answer]]。

同样是 A 发布、B 订阅，Janus 的对象与消息流程不同。本节来自 **2026-10-14 归档的 Janus multistream 文档**，未确认服务端精确发行版本或提交；不能套用 legacy 0.x 的单流示例。页面的 Doxygen 版本只表示文档生成器。

| 标识／对象 | 在本例中表示什么 | 不能混同什么 |
| --- | --- | --- |
| Session ID | Janus 核心会话，用于承载和管理 Handle | VideoRoom 房间 ID |
| Handle ID | 这次会话附着到某个插件的交互对象 | 发布者的 feed ID 或业务用户 ID |
| Room ID | VideoRoom 的媒体房间 | Janus Session ID |
| Publisher/feed ID | 房间内可订阅的发布者标识 | RTP SSRC |
| Stream MID | 该发布者的某条媒体流标识 | 当前订阅 Handle 的全局身份 |
| `transaction` | 关联请求与相关响应／事件 | “已经开始传输媒体”的成功证明 |

A 先创建 Janus Session，再 attach `janus.plugin.videoroom` 得到 Handle，通过插件 `join` 以 publisher 身份进房，之后以 `publish` 或相应配置请求携带 JSEP Offer 完成发布协商。JSEP 在这里是 Janus 消息中承载 SDP Offer/Answer 的部分，不是房间成员通知。

B 为订阅附着插件 Handle，并使用 multistream 的 `streams` 列表选择发布者的媒体。下面只是教学设定的插件消息 body；不是完整 Janus 请求，也不是默认房间或真实 ID：

```json
{
  "request": "join",
  "ptype": "subscriber",
  "room": 9001,
  "streams": [
    {"feed": 5007, "mid": "1"}
  ]
}
```

这里房间 9001、feed 5007、MID `1` 必须来自实际房间与发布者信息。multistream 的一个订阅 Handle 可以包含多个被订阅流，不能机械地为每条 SSRC 推导一个新的 Handle。

本路径中插件返回供 B 处理的 JSEP Offer。B 设置远端描述、生成 Answer，再把 Answer 与 `start` 请求一起发送。收到 `started` 事件后，还需等待 PeerConnection 的连接与媒体路径就绪。异步操作的 `ack` 通常只表示请求已接收，业务要继续关联后续插件事件、SDP 结果和媒体计数。

发布者停止、Handle detach、Session destroy 与网络超时是不同触发，分别关联插件通知、核心会话状态和业务订阅回收。应用应记录“哪个 Session/Handle、哪次 transaction、哪个 room/feed/MID、哪一代业务订阅”，不要仅凭显示名查找要关闭的流。

## 案例验收

[[11-工程实验/框架案例/框架案例验收|按共同问题核对对象就绪、媒体就绪和关闭传播]]。

## 阅读导航

- 实验目录：[[11-工程实验/实验目录]]
- 机制回看：[[会议媒体路由与订阅]]、[[媒体服务器]]
- 返回：[[RTC 知识总览]]

## 参考资料

- Janus multistream，REST/API 与 VideoRoom 文档，网页快照 2026-10-14；本地原文：`90-参考资料/RTC 协议、实现与研究补充/原文/服务端/janus-api.html`、`90-参考资料/RTC 协议、实现与研究补充/原文/服务端/janus-videoroom.html`。精确 Janus 版本未确认。
