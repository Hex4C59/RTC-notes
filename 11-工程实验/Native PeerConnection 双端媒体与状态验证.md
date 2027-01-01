---
tags: [rtc/learning, rtc/practice, rtc/webrtc]
type: learning-guide
status: growing
---

# Native PeerConnection 双端媒体与状态验证

> [!tip] 阅读提示
> 前置：[[11-工程实验/Native WebRTC 固定源码与线程测试入口]]、[[信令与 PeerConnection 状态机]]、[[MediaStream Track 与 Transceiver]]。
> 本页沿用 WebRTC 提交 `9639bc0eecccaae35eeb43f16c3ce3118262a7e0`，面向 macOS arm64 Debug。先运行官方集成测试，再沿实际调用解释媒体源、Offer/Answer、候选、接收统计和关闭。本页不需要摄像头或麦克风。
> **运行证据：** 本页所选 5 项 PC 测试已在固定配置实际运行并通过，记录见 [[12-验证记录/2026-10-13 Native WebRTC 构建与运行记录]]。

## 场景：一个进程里放两个通话端

设想两个人互相看见画面、听见声音。普通应用中，他们各自的手机有媒体源和 PeerConnection，信令服务器转交协商消息，网络负责传输媒体。这里把两端都放进一个测试进程：`caller` 是主动发 Offer 的一端，`callee` 是接收 Offer 并发 Answer 的一端。两端都有各自的 PeerConnection 和媒体对象。

测试用生成的视频帧与测试音频代替设备，用程序内部消息转交代替信令服务器，用 `VirtualSocketServer` 代替操作系统网络。`VirtualSocketServer` 是源码中的模拟 socket 服务：它让两个端点交换网络数据，便于测试控制网络条件，不会把这里的虚拟地址变成电脑真实网卡地址。

这样的安排保留了 Native WebRTC 内部的协商、编解码和加密媒体处理，缩小了设备与网络环境带来的不确定性。它适合先学内部流程；浏览器之间的本机真实连接仍看 [[11-工程实验/原始 YUV 与 PCM 接入浏览器 RTC]]，真实本机 TURN 路径看 [[11-工程实验/本机 TURN 强制中继与失败对照]]。

```mermaid
flowchart LR
  AS[caller 测试音视频源] --> AP[caller Native PeerConnection]
  BS[callee 测试音视频源] --> BP[callee Native PeerConnection]
  AP <-->|内部转交 Offer、Answer、ICE candidate| BP
  AP <-->|加密媒体经 VirtualSocketServer| BP
  AP --> AR[caller 测试音频接收与视频渲染计数]
  BP --> BR[callee 测试音频接收与视频渲染计数]
```

图里的协商消息和媒体数据用途不同。`ConnectFakeSignaling()` 负责把协商消息交给另一端；它不把解码后的视频直接交给对方。测试接收到新媒体帧，才说明媒体路径也向前推进了。

## 第一步：先让两个测试程序都能运行

回到知识库根目录，使用随笔记提供的 `labs/native-webrtc/run_study.py`。脚本把源码与产物保存在知识库之外；下面的 `$HOME/rtc-native-study` 与上一实验一致。Python 路径、工具链和所选平台先按上一页检查。

```sh
python3 labs/native-webrtc/run_study.py configure --root "$HOME/rtc-native-study"
python3 labs/native-webrtc/run_study.py build --root "$HOME/rtc-native-study" --jobs 4
python3 labs/native-webrtc/run_study.py test --root "$HOME/rtc-native-study"
```

如果尚未取源码和依赖，先完成上一页的 `sync`、`bootstrap` 与 `hooks`，再执行上述步骤。脚本不会把另一个提交的已有目录强制切换到本页版本；遇到版本不符或已修改源码会停止，让使用者先查看差异。

本次生成两个可执行文件：`rtc_base_thread_unittest_bin` 和 `pc_peer_connection_integrationtest_bin`。第一个用于理解任务投递，第二个用于下面的双端媒体验证。构建目标分别是 `//rtc_base:thread_unittest_bin` 与 `//pc:peer_connection_integrationtest_bin`，文件名由固定源码的 `rtc_cc_test` 模板生成。

脚本每次运行都在独立的 `logs/study-时间/` 下保存日志。测试阶段先列出测试，再使用完整名称筛选，输出 GoogleTest XML，并检查实际数量、名称、失败和跳过情况。**预期是 3 个线程测试、5 个 PeerConnection 测试，全部运行且没有跳过**。只有匹配 0 个测试的退出成功不算完成。

## 第二步：单独运行最小双向通话测试

为了看清一项测试的输出，在源码根目录执行：

```sh
cd "$HOME/rtc-native-study/webrtc-checkout/src"
out/rtc-study/pc_peer_connection_integrationtest_bin \
  --gtest_color=no \
  --gtest_filter='PeerConnectionIntegrationTest/PeerConnectionIntegrationTest.EndToEndCallWithDtls/1'
```

这里的 `TEST_P` 表示同一个测试会按不同参数运行。固定文件把参数依次设为旧 `Plan B`、`Unified Plan`，所以 `/1` 对应第二个参数，即 Unified Plan。它是本提交的参数编号，不是协议版本号。换提交后应重新查看 `INSTANTIATE_TEST_SUITE_P` 和 `--gtest_list_tests`，不能假定后缀永远含义相同。

通过时应看到实际运行 **1 项测试**。没有窗口、没有麦克风权限弹窗是本测试使用测试媒体源的结果；不能因为缺少 UI 就判断媒体没有处理，也不能因此判断真实设备权限已经验证。

## 第三步：把六行调用读成完整流程

在 `pc/peer_connection_integrationtest.cc` 找到 `EndToEndCallWithDtls`，再按下表读 `pc/test/integration_test_helpers.cc`。别一开始跳入所有编解码实现，先弄清两端怎样启动一次会话。

| 测试中的动作 | 现实中对应什么 | 在辅助代码里继续找什么 |
| --- | --- | --- |
| `CreatePeerConnectionWrappers()` | 准备两端的工厂、线程、媒体能力和 PC | `Init`、`PeerConnectionFactoryDependencies`、`CreatePeerConnectionOrError` |
| `ConnectFakeSignaling()` | 让 caller 和 callee 能转交协商消息 | 两端的 `set_signaling_message_receiver` |
| 两端 `AddAudioVideoTracks()` | 每端都准备发送音频和视频 | `CreateLocalAudioTrack`、`CreateLocalVideoTrackInternal`、`AddTrack` |
| caller `CreateAndSetAndSignalOffer()` | 主动端生成 Offer，设置本地描述并发给另一端 | `CreateOfferAndWait`、`SetLocalDescriptionAndSendSdpMessage` |
| 等待 `SignalingStateStable()` | Offer/Answer 协商状态回到 stable | callee 的 `HandleIncomingOffer` 与 caller 的 Answer 处理 |
| `ExpectNewFrames()` | 检查双方确实收到新音频和新视频 | 音频计数、每条视频轨道的接收计数、等待条件 |

### 创建工厂时先读清对象，不急着背 C++ 写法

`PeerConnectionIntegrationWrapper` 是一个 C++ 类，集中保存“一端通话需要的对象和操作”。`caller()` 与 `callee()` 返回两端各自的包装对象；`caller()->pc()` 取得 caller 保存的 PeerConnection。这里的 `->` 是通过指针调用对象方法，不意味着“通过网络发请求”。

`PeerConnectionFactoryDependencies` 把创建工厂所需的对象集中起来。在固定源码中，测试把网络线程、当前 signaling 线程、模拟 socket 服务、网络管理器、音频模块和媒体工厂交给它，再创建真实 Native 工厂与 PC。`Dependencies` 的意思是“这个对象运行所依赖的其他对象”，不是收到远端的媒体数据。

`std::unique_ptr` 表达单一所有者；`std::move` 常用于把所有权交出去。交出之后要按该接口的约定使用原对象，不能继续假定它还由原变量拥有。`scoped_refptr` 用引用计数维持对象存活，最后一个引用消失后才可释放；它仍不允许随意跨线程调用对象。关联的线程与寿命问题回看 [[Native WebRTC 线程模型]]。

这些含义足以支持本页阅读。遇到更复杂的模板先记录实际对象类型与调用方向，不需要先学完所有 C++ 语法才看这一个测试。

### 测试媒体源到底替换了什么

测试音频模块是 `FakeAudioCaptureModule`，视频使用 `FakePeriodicVideoTrackSource`。后者按周期生成帧，辅助代码把视频帧间隔设为 **100 ms**，即每秒生成约 **10 帧**，用于降低测试时序波动。这个生成频率不等于任意设备的采集频率，也不保证接收端每秒一定渲染 10 帧。

测试源替换的是输入设备；编码器、传输和接收处理仍走 Native 媒体路径。视频接收侧的 `FakeVideoTrackRenderer` 用接收到的帧更新计数，便于程序断言；它不表示屏幕上已经显示出一个应用窗口。

想判断一份“通话成功”证据覆盖到了哪里，可依次问：源头是否产生新数据？发送端是否编码？接收端是否收到和解码？是否交给渲染入口？是否真在设备上播放或显示？本实验把前面的内部流程与测试接收观察连起来，最后的真实设备体验仍需对应应用验证。

### Offer/Answer 与 ICE candidate 为什么分两条消息

Offer/Answer 描述媒体与传输的协商结果；candidate 则描述某个可尝试的连接地址。测试先设置两端的消息接收对象，随后 `OnIceCandidate` 把候选转交给另一端，接收端创建对应对象并调用 `AddIceCandidate`。

因此，Offer 已生成不代表对端已经收到它；本地描述已设置不代表远端描述已设置；协商稳定也不等于收到媒体。测试把这些动作依次完成，再用新帧检查媒体。实际业务信令还要处理断线、重复消息、过期会话和候选到达时机，本页内部转交方式没有覆盖这些问题。

DTLS 是两端协商安全传输所使用的握手协议；SRTP 用于保护 RTP 媒体。`EndToEndCallWithDtls` 验证采用 DTLS-SRTP 的媒体收发，不是“向另一端发送明文 YUV/PCM”。输入的原始媒体与线上发送的媒体格式之间还有编解码和打包处理。

## 第四步：确认收到的是新帧

如果检查条件只是“累计视频帧数大于 0”，一次旧会话留下的计数也可能使它成立。固定辅助函数 `ExpectNewFrames` 会先读取各端现有计数，再在需要新媒体的方向加上期望增量，等待达到目标。

用一个教学数字说明：检查前 caller 已收到 7 帧，需要再收 3 帧，目标就是至少 10 帧。等到 8 帧还不够；原先的 7 帧也不能直接当作这次检查成功。本例的 7 与 3 用于说明累计值和新增值的关系，实际测试的默认增量以 `MediaExpectations` 源码为准。

音频与视频分开计数。多条视频轨道还要看每条轨道的最少接收帧数，避免“其中一条一直有画面，另一条完全没有”被总数掩盖。这种思路也适用于浏览器 Stats：按目标 track/SSRC 找对象，比较两次快照，而不是只看某个累计字段非零。

## 第五步：用四项对照把边界讲清楚

脚本除最小双向通话，还选择以下四项。表里的 `outbound` 表示这一端发出的 RTP 流统计，`inbound` 表示这一端收到的 RTP 流统计；同一条媒体到两端后，会分别出现在发送端的 outbound 与接收端的 inbound 中。每一项只推出它实际检查的结论。

| 测试名，均选择 Unified Plan `/1` | 改变的条件或观察对象 | 应读出的结论与边界 |
| --- | --- | --- |
| `OneWayMediaCall` | caller 添加音视频，callee 不添加发送轨道 | 验证 callee 收到媒体，caller 不应收到音频；通话端存在不等于双方都有发送源 |
| `NewGetStatsManyAudioAndManyVideoStreams` | caller 添加 2 条音频与 2 条视频轨道 | 检查 4 项 outbound 与 4 项 inbound RTP 统计、字节数和视频编解码帧；不能混成一条“总媒体流” |
| `MediaContinuesFlowingAfterIceRestart` | 添加媒体轨道并完成 ICE 连接后触发 ICE restart | 验证新 ICE 凭据和重协商之后仍有新媒体；范围是测试设置的模拟网络条件 |
| `RtcEventLogOutputWriteCalledOnClose` | 停止点改成 `Close()` | 用调用顺序断言检查关闭时日志写出；它没有证明所有业务 observer 已注销或全部线程都已退出 |

### Stats：连接一条轨道和对应的统计对象

在四轨道 Stats 测试中，发送侧的 `RTCOutboundRtpStreamStats` 必须有正的 `bytes_sent`，视频还要有正的 `key_frames_encoded`，并满足 `frames_encoded >= key_frames_encoded`。接收侧对应检查 `bytes_received`、`key_frames_decoded` 和 `frames_decoded`。这些是固定测试中的断言，可以直接追到源码。

测试通过 `media_source_id` 找到发送侧媒体源，再用 `track_identifier` 与原来的四个 track ID 比对。这说明“统计值属于谁”要靠对象之间的 ID 关系确认，不能只取报告里的第一项。Stats 中某个 ID 是报告内部关联键，不应直接当成远端业务用户 ID。

字节累计值为正说明发生了数据传输；它不直接给出瞬时码率。若一次读取是 120,000 B，2 秒后是 180,000 B，则这个区间平均字节码率为 `(180000 - 120000) × 8 / 2 = 240000 bit/s`。这个教学例子必须同时保留两次时间与相同统计对象，真实字段统计范围仍以 [[WebRTC Stats]] 和所选版本为准。

### ICE restart：换连接凭据，仍要检查媒体

固定测试先添加双向音视频轨道并等待 ICE 连接状态，保存重启前的候选与 `ice_ufrag`，再发起 ICE restart。它比较前后候选与 `ice_ufrag`、检查候选对变更，最后等待双方新增媒体帧。这个测试没有在重启前单独调用 `ExpectNewFrames`；读测试名时仍要以实际断言范围为准。ICE restart 不是重新创建全部应用对象，也不是重新调用一次采集权限。它处理的是连接层的重新建立，具体触发与时序回看 [[ICE Restart]]、[[信令与 PeerConnection 状态机]]。

成功结果不能推出“所有 NAT、网络切换、服务器失效场景都已通过”。想检验某个故障，需要明确改变哪个地址、凭据、路由或端点，并确认测试确实覆盖它。

### Close：先检查一个明确效果，再检查完整寿命

关闭测试用 mock 对象记录事件日志输出的 `Write` 调用。mock 在这里是“可记录并断言调用的测试对象”。它把“执行 Close 前后到底发生了什么”转成可检查的顺序。

测试基类析构还会销毁两端 PC，固定源码注释说明 PC 要先于 `TurnCustomizer` 销毁，因为内部存在对后者的原始指针。这个例子说明：只看到变量都有指针值，无法判断释放顺序是否安全；必须找谁引用谁、谁需要比谁活得久。

把它迁移到自己的客户端时，还要另查采集停止、业务回调注销、在途任务、PC 释放、工厂和线程停止。测试程序正常退出也不能单独代替资源泄漏或竞态检测。

## 失败时按所在阶段排查

| 失败位置 | 先检查什么 | 为什么这样查 |
| --- | --- | --- |
| 没有测试二进制 | Ninja 完整日志、目标、输出目录与 GN 参数 | GN 生成成功不代表目标编译成功 |
| GoogleTest 运行 0 项 | `--gtest_list_tests` 的实际完整名称、提交、参数后缀 | 参数化测试名称比源码中的短名称长 |
| 创建工厂或 PC 失败 | 固定版本的依赖、线程与媒体工厂注入 | 还没有进入协商阶段，不先归因于网络 |
| signaling 一直不 stable | Offer/Answer 的生成、两端 local/remote description 与消息转交 | stable 是协商状态，先看协商链 |
| stable 但没有新帧 | source、sender、候选处理、加密传输、receiver 与计数 | 需要逐步确定媒体在哪一步停止 |
| 字节非零但视频断言失败 | 统计对象对应的 track、关键帧和解码计数 | 字节包括哪些数据与是否解码是不同问题 |
| Close 测试失败 | 日志写出和检查点的顺序、完整断言信息 | 不用增加固定 sleep 掩盖顺序问题 |

本测试使用内部模拟网络。它失败时，不先去改家用路由器或申请摄像头权限。只有证据说明所用测试确实依赖真实设备或操作系统网络，才沿那些路径排查。

## 换条件练习

1. 两端 signaling 都已 stable，callee 的视频帧仍不增加。哪些已经得到证据，哪些还需检查？
2. 把四轨道报告里任意一个 `bytes_sent` 非零当成“4 条轨道都在发送”，哪里不成立？
3. GoogleTest 退出 0，但显示 `0 tests`，为什么不能记录通过？
4. `RtcEventLogOutputWriteCalledOnClose` 通过，能否把自己的应用标成“所有线程和设备关闭验证完成”？
5. 视频源每隔 100 ms 生成帧，为什么不能由此断言远端屏幕上每秒显示 10 帧？

> [!success]- 参考答案
> 1. 已检查协商状态到达 stable；仍需检查媒体源、发送轨道、候选与传输、解码和接收观察。协商状态不能替代媒体证据。
> 2. 一项统计只属于相应对象。必须检查 4 项各自的计数和 ID 关系，不能以一条正常代替其他三条。
> 3. 没有匹配到预期测试，没有执行对应断言。记录要同时包含完整名称、实际数量、失败与跳过情况。
> 4. 不能。该测试检查的是关闭时的日志写出顺序；业务回调、设备、工厂和线程寿命需要分别建立证据。
> 5. 生成、编码、传输、解码、渲染之间可能有等待或丢弃；这里的渲染也是测试观察对象，还没有真实屏幕显示证据。

## 阅读导航与版本来源

- 上一实验：[[11-工程实验/Native WebRTC 固定源码与线程测试入口]]
- 回到实验：[[11-工程实验/实验目录]]
- 接到知识点：[[10-课程/音视频与RTC/专题讲义/04 WebRTC 应用接入与源码阅读]] · [[Native WebRTC 线程模型]] · [[WebRTC 会话生命周期]] · [[WebRTC Stats]]
- 运行脚本：`labs/native-webrtc/run_study.py`。
- 固定源码： [PeerConnection 集成测试](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/pc/peer_connection_integrationtest.cc)、[测试辅助实现](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/pc/test/integration_test_helpers.cc)、[媒体期望与辅助声明](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/pc/test/integration_test_helpers.h)、[测试视频源](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/pc/test/fake_periodic_video_source.h)。源码位置与 API 条件均以这个提交为准。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 核对固定提交、工具与构建条件后按顺序进行。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/04 WebRTC 应用接入与源码阅读|04 WebRTC 应用接入与源码阅读]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

