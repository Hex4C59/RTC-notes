---
tags: [rtc/learning, rtc/tutorial, rtc/project, rtc/go]
type: learning-guide
status: growing
---

# LiveMesh 源码第一课，信令、房间状态与 StreamRelay 适配

用户在客户端点击“申请发言”，服务端需要解析消息、检查身份、更新房间状态、调用媒体服务，并在重试时返回同一结果。今天沿着一条请求走完整链路。

## 源码入口

按下面顺序打开 LiveMesh 工作树中的文件。

1. `server/internal/signaling/codec.go`
2. `server/internal/room/actor.go`
3. `server/internal/room/control.go`
4. `server/internal/room/mic.go`
5. `server/internal/adapters/streamrelay.go`
6. 对应目录中的 `*_test.go`

## 一、信令消息先经过哪些检查

`signaling/codec.go` 的 `DecodeRequest` 先把字节解成 protobuf Envelope，再检查版本、请求编号、事件序号、命令编号和具体消息类型。

检查顺序很重要。

```text
字节
 ↓ protobuf 解码
Envelope
 ↓ 版本和请求编号
命令编号和会话字段
 ↓ 具体动作约束
可以交给房间状态机的 Command
```

例如需要修改状态的动作必须带合法的 32 字符小写十六进制 `CommandID`。查询消息带上命令编号时会被拒绝，避免调用方把不同语义混成一种消息。

这一步只验证消息格式。认证属于 gateway，房间逻辑属于 room。边界清楚后，错误才能定位到正确层。

## 二、房间为什么要串行处理状态

`room/actor.go` 把一个房间的成员、直播状态、麦位状态和请求记录放在 actor 的串行处理路径中。`Peer` 代表一次认证连接，连接地址、用户编号和显示名承担不同作用。

房间状态变化需要满足一个基本条件。一次 turn 内看到的 payload 在发送前不能继续被其他动作修改。这样同一条更新被多个客户端观察时，内容一致。

读 `Command` 结构体时先标出这些字段。

| 字段 | 作用 |
| --- | --- |
| `Action` | 这次请求要做什么 |
| `RoomID` | 请求属于哪个房间 |
| `RequestID` | 一次传输请求的编号 |
| `CommandID` | 可重试业务动作的编号 |
| `LiveID` | 绑定哪场直播 |
| `Target` | 目标用户或目标对象 |

`RequestID` 用于消息层重放，`CommandID` 用于业务动作幂等。两者不能混用。

## 三、重复请求为什么不会重复占用麦位

`Peer.remember` 把请求的动作、目标、直播编号和命令编号保存到 `requests`。再次收到同一个 `RequestID` 时，房间返回之前的 receipt。

如果相同 `RequestID` 搭配了不同的动作、目标、直播编号或命令编号，`receipt.replay` 返回 `REQUEST_CONFLICT`。这阻止客户端把一个已完成请求的编号拿去执行另一项动作。

| 第二次请求 | 预期结果 |
| --- | --- |
| 完全相同 | 重放原结果，不再次修改状态 |
| 只改目标用户 | `REQUEST_CONFLICT` |
| 只改直播编号 | `REQUEST_CONFLICT` |
| 使用新编号但业务已过期 | 根据当前状态返回明确错误 |

## 四、申请发言的状态链

`room/mic.go` 先通过 `micEligibility` 检查停止中的房间、房主身份、直播是否有效、是否观看、主播是否在线和是否支持 RTC。

```text
ApplyMic
  ↓
检查资格
  ↓
提交控制存储
  ↓
等待媒体授权或拒绝
  ↓
生成 MIC_STATUS 和媒体更新
  ↓
撤销、离开或直播结束
```

每个失败原因都是稳定的业务码，例如 `ROOM_BUSY`、`VIEWER_REQUIRED`、`LIVE_NOT_ACTIVE`、`WATCH_REQUIRED`、`HOST_ABSENT` 和 `RTC_UNSUPPORTED`。读代码时要记录产生位置和调用方能看到的结果。

## 五、StreamRelay 适配器怎样跨服务协作

`adapters/streamrelay.go` 把房间里的媒体计划映射成外部 StreamRelay 的发布票据、观看票据和 RTC 票据。

它维护的状态包括：

- `publish` 保存每场直播的发布票据。
- `watchByLive` 保存每场直播的观看票据。
- `rtcByID` 保存 RTC 发布和订阅票据。
- `pendingRevokes` 保存暂时撤销失败、等待重试的票据。

撤销失败时不能简单丢掉结果。适配器把票据放入待重试集合，按间隔重试，同时保留最大待处理数量和单次超时。房间业务已经成功结束时，媒体授权回收仍需要独立确认。

## 六、对应测试怎样读

- `server/internal/signaling/codec_test.go` 检查格式错误、版本和字段约束。
- `server/internal/room/mic_test.go` 检查资格和麦位状态。
- `server/internal/room/recovery_unit_test.go` 检查恢复与重放。
- `server/internal/adapters/streamrelay_control_test.go` 检查票据和控制接口。
- `server/internal/adapters/streamrelay_revoke_retry_test.go` 检查撤销失败后的重试。

每个测试都填写四项内容。

```text
准备了什么状态：
调用了哪个入口：
断言保护了什么规则：
删掉哪一步后应该失败：
```

## 独立练习

1. 找出 `REQUEST_CONFLICT` 的产生位置，写一个动作相同但目标不同的输入。
2. 找出 `ROOM_BUSY` 的产生位置，说明它在停止流程的哪一步返回。
3. 找出 StreamRelay 撤销失败进入 `pendingRevokes` 的位置，写出下一次重试的触发条件。
4. 为“重复申请发言但成功响应丢失”写一条测试场景，只允许一次实际占用。

完成标准是能从入口函数追到状态变化和测试断言，不把“接口返回成功”当成媒体已经开始播放。

下一步回到 [[10-课程/岗位与面试/岗位实战/下一阶段技术优化路线|下一阶段技术优化路线]]，继续阅读 StreamPlaySDK 的 Java、JNI、缓冲和播放状态。
