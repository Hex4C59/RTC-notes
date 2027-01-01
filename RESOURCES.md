# 参考资料与核对来源

本页集中保留本项目教学材料引用过的协议标准（RFC / W3C / 草案）、官方文档与本机实验出处，供查阅和溯源。具体代码实验与操作步骤见 [[11-工程实验/实验目录|实验目录]]，历史运行证据与版本条件见 [[12-验证记录/2026-10-13 工程实验验证记录]]。

> 文中标注“教学假设/教学设定”的数值仅用于推导和建立直觉，不是协议默认值或真实测量结果；涉及具体产品实现时，请以对应版本文档与实测为准。

## 一、实时媒体基础、时延与播放时序

- [RFC 8836：交互式实时媒体的拥塞控制要求，§1](https://www.rfc-editor.org/rfc/rfc8836.html#section-1)
  IETF Informational RFC（2021）。用于第 1 课：说明实时生成、及时消费的数据为何不同于文件传输；迟到媒体通常失去当前播放价值。不把文中时延描述当作所有产品的统一阈值。已于 2026-09-22 核对原文。
- [[06-RTC实时通信/RTC]]
  本知识库 RTC 入门阅读入口；首次只看初读区。
- [RFC 3550 §2.1](https://www.rfc-editor.org/rfc/rfc3550.html#section-2.1)
  用于第 2、7 课：音频分块封装、序列号与时间戳，以及接收端在网络延迟变化下重建播放时序；不据此假设固定缓冲时长。2026-09-27 核对原文 §2.1。
- [RFC 3550 §5.1](https://www.rfc-editor.org/rfc/rfc3550.html#section-5.1)
  用于第 3 课：同一 RTP 流的序列号逐包递增，帮助检测缺口和恢复顺序；时间戳表达媒体采样时刻。观察到缺口不能单独证明网络永久丢包。
- [[01-音视频基础/端到端延迟]]
  用于第 5 课：按采集处理、发送排队、网络、接收缓冲和播放分段记录单向延迟。
- [RFC 3550 §6.4.1](https://www.rfc-editor.org/rfc/rfc3550.html#section-6.4.1)
  用于第 5 课区分 RTCP 可估算的往返传播时延（RTT）与单向端到端时延；前者不能替代后者。
- [RFC 7679 §1.1](https://www.rfc-editor.org/rfc/rfc7679.html#section-1.1) 与 [§3.4](https://www.rfc-editor.org/rfc/rfc7679.html#section-3.4)
  用于第 5、13 课：去程与回程路径和排队可能不对称（RTT/2 的局限）；单向延迟定义为源端线上首比特发出至目的端末比特收到，应用记录点可能包含额外本机处理。§1.1 已于 2026-09-26 核对原文。

## 二、音频编码、RTP 负载与弱网恢复

- [RFC 7587 §4](https://www.rfc-editor.org/rfc/rfc7587.html#section-4)
  用于第 4 课：Opus 的 RTP 负载格式规定一个 RTP payload 恰好包含一个完整 Opus packet。
- [RFC 6716 §2.1.1、§2.1.8：Opus 码率](https://www.rfc-editor.org/rfc/rfc6716.html#section-2.1.1)
  用于第 11 课：码率与声音质量、目标与可变输出的区别；Opus 输出内含的带内 FEC 不重复计数。已核对本地保存的 RFC 原文。
- [RFC 6716 §4.4：Packet Loss Concealment](https://www.rfc-editor.org/rfc/rfc6716.html#section-4.4)
  用于第 8 课：PLC 是解码侧功能，参考实现利用此前解码信号生成替代输出，实现方式可以不同。2026-09-27 核对原文。
- [RFC 7587 §3.3：Opus 带内 FEC](https://www.rfc-editor.org/rfc/rfc7587.html#section-3.3) 与 [RFC 6716 §2.1.7](https://www.rfc-editor.org/rfc/rfc6716.html#section-2.1.7)
  用于第 10 课：Opus 语音模式可在后续包中携带前一包音频的恢复信息（可能采用较低码率再编码，不等同逐字节找回原 RTP 包）。2026-09-28 核对原文。
- [RFC 4585 §6.2.1：Generic NACK](https://www.rfc-editor.org/rfc/rfc4585.html#section-6.2.1)
  用于第 9 课：RTCP Generic NACK 标明缺失 RTP 包，PID 引用其 RTP 序列号；反馈不等于重传成功。2026-09-27 核对原文。
- [RFC 4588 §3、§7：RTP 重传](https://www.rfc-editor.org/rfc/rfc4588.html)
  用于第 9 课：重传受可等待时间限制，并消耗额外发送能力。2026-09-27 核对原文；不据此声称所有音频会话默认启用重传。

## 三、发送节奏、拥塞控制与反馈

- [WebRTC 官方：Paced Sending](https://webrtc.googlesource.com/src/+/refs/heads/main/modules/pacing/g3doc/index.md)
  用于第 6 课：说明 RTP 包入队、等待调度再发送，以及集中发包的影响。2026-09-26 核对 main 文档；本库只引用机制，不将教学数值当默认参数。
- [RFC 8836 §2、§3：适应网络条件与利用反馈](https://www.rfc-editor.org/rfc/rfc8836.html#section-2)
  用于第 12、14 课：§2 第 4、7 项讨论初始适应与可用观测信号，§3 说明只依赖丢包信号可能忽视排队延迟。
- [GCC 历史草案 draft-ietf-rmcat-gcc-02 §5.1](https://www.ietf.org/archive/id/draft-ietf-rmcat-gcc-02.html#section-5.1) 与 [§5.4](https://datatracker.ietf.org/doc/html/draft-ietf-rmcat-gcc-02#section-5.4)
  用于第 13 课（到达间隔减发送间隔）与第 14 课（过载检测结合变化幅度、持续时间与后续样本，避免把单次尖峰当拥塞）。2026-10-10 核对 2016 年第 02 版原文；**属历史草案**，不是现行 WebRTC 实现或默认参数依据。

## 四、WebRTC 连接、安全、浏览器 API 与观测

- **连接与安全**：[W3C WebRTC](https://www.w3.org/TR/webrtc/)、[RFC 3264（Offer/Answer）](https://www.rfc-editor.org/rfc/rfc3264.html)、[RFC 8445（ICE）](https://www.rfc-editor.org/rfc/rfc8445.html)、[RFC 5764（DTLS-SRTP）](https://www.rfc-editor.org/rfc/rfc5764.html)。
- **浏览器媒体源**：[Media Capture and Streams](https://www.w3.org/TR/mediacapture-streams/)、[Media Capture from DOM Elements](https://www.w3.org/TR/mediacapture-fromelement/)、[Web Audio](https://www.w3.org/TR/webaudio/)、[Secure Contexts](https://www.w3.org/TR/secure-contexts/)。
- **统计观测**：[W3C WebRTC Statistics](https://www.w3.org/TR/webrtc-stats/)。实验按 RTP 有效负载字节、解码帧与选中候选对分开观察；候选对 RTT 不等于声音端到端延迟。

## 五、配套课程与本机实验出处

- [[10-课程/音视频与RTC/零基础自学指南]]：14 节零基础入门讲义与配套互动页面入口。
- [[10-课程/音视频与RTC/专题学习入口]]：16 个专题、64 个知识组、196 个学习条目的讲解、算例、独立题与答案；各讲义内保留对应官方资料与版本条件。
- [[11-工程实验/FFmpeg 媒体生成、检查与解码实验]]：2026-10-13 使用 FFmpeg 8.1 与匹配库生成、检查和解码合成媒体，验证 `EAGAIN`、EOF 排空与三种失败输入；源码位于 `labs/ffmpeg-decode/decode_video.c`。
- `labs/rtc-models/`：四项确定性合成数据模型实验，分别演示预测量化、客户端异步结果、SFU 订阅与选层、统计增量与长尾（不充当真实线程、设备或服务端容量验证）。
- 待补来源：后续新增直播分发（HLS/LL-HLS/SRT）、播放器内核、音频 3A（NS/AGC/VAD/LUFS）及跨平台框架的原始规范与核对日期，随课程扩充逐步登记到本页。
