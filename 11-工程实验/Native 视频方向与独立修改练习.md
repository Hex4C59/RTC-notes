---
tags: [rtc/learning, rtc/practice]
type: learning-guide
status: growing
---

# Native 视频方向与独立修改练习

> [!tip] 阅读提示
> 前置：[[11-工程实验/Native PeerConnection 双端媒体与状态验证]]。沿用固定WebRTC提交与macOS arm64 Debug构建。先运行有完整代码的步骤，再修改自己复制的文件，最后独立设计实验和解释失败。

## 本页把哪些动作交给读者

A和B都有Native PeerConnection，但“都有连接对象”不等于“都有发送媒体”。第一段让A添加视频轨道、B只接收；第二段让两端各添加一条视频轨道。你要根据这几步预测每端应收到什么，再选择对应断言。

随附 `labs/native-webrtc/practice_cases.inc` 是本库编写的两段C++测试，复用固定源码的官方PeerConnectionIntegrationTest环境（fixture，指为测试统一准备对象和资源的测试环境）。环境提供线程、工厂、生成媒体、内部信令和VirtualSocketServer；本页不是自行从零实现这些组件，也不是带设备和界面的独立Native应用。

这样分步能让读者先写清媒体行为，再回到工厂与线程内部。更完整应用应另实现业务信令、设备输入输出和关闭寿命，不把两个测试通过当作它们已经完成。

## 第一步：确认基线仍可运行

先按前两页完成sync、bootstrap、hooks、configure和build，再执行：

```sh
python3 labs/native-webrtc/run_study.py test --root "$HOME/rtc-native-study"
```

应实际执行选定3项线程和5项PC测试，无失败或跳过。本页脚本要求固定WebRTC提交 `9639bc0eecccaae35eeb43f16c3ce3118262a7e0`、depot_tools提交 `2fd34a8813b6f34336aad40976cc4223768177f8`、相同GN配置且被跟踪源码没有修改；不自动切换其他提交或清除用户改动。

## 第二步：先预测第一段代码

按对象和动作逐行解释：

```cpp
ASSERT_TRUE(CreatePeerConnectionWrappers());
ConnectFakeSignaling();
caller()->AddVideoTrack();
caller()->CreateAndSetAndSignalOffer();
ASSERT_TRUE(WaitUntil([&] { return SignalingStateStable(); }));
```

CreatePeerConnectionWrappers创建两端包装对象；ConnectFakeSignaling连接内部描述/候选交换；AddVideoTrack添加生成视频的轨道；Offer触发协商。等待协商稳定之后，还需要媒体断言，不能停在状态正常。

第一段设置“B应收到新视频，双方不应收到音频，A不应收到视频”。不添加音频不是静音：这个实验没有建立音频发送源，业务静音另有轨道与策略。

第二段多了一次 `callee()->AddVideoTrack()`，并把视频期望改为双向。请先用纸画箭头，再对照代码，不直接把第一段断言复制过去。

## 第三步：运行自己的配套代码

```sh
python3 labs/native-webrtc/run_practice.py --root "$HOME/rtc-native-study" --jobs 4
```

脚本把两段代码临时插入固定官方测试文件，在现有构建目录编译，筛选两个 `/1` Unified Plan用例，校验XML中的确切名字、运行数量、失败和跳过。随后恢复原测试源码，重建基线二进制并更新其摘要标记。

本次实际通过两个用例：StudyVideoOnlyOneWay、StudyVideoOnlyTwoWay。日志里还输出接收的视频帧计数；具体数字以本次新日志为准，不能要求每次调度都得到相同帧数。

每次日志目录保存原文件、实际插入的代码、原/修改后SHA-256、构建日志、测试XML和恢复状态。若执行中别人改变了同一个源码文件，脚本停止自动覆盖并保留原备份。若进程被强制杀死，没有机会执行恢复，先对照manifest核验文件摘要，再手工恢复本次自己的修改，不对整个仓库执行强制重置。

## 第四步：复制代码，故意制造一个能解释的失败

```sh
RTC_NATIVE_PRACTICE="$(mktemp -d)"
cp labs/native-webrtc/practice_cases.inc "$RTC_NATIVE_PRACTICE/cases.inc"
```

用编辑器打开临时cases.inc，只删除第二段中的 `callee()->AddVideoTrack();`，其他步骤和断言保持。再运行：

```sh
python3 labs/native-webrtc/run_practice.py --root "$HOME/rtc-native-study"   --cases "$RTC_NATIVE_PRACTICE/cases.inc" --jobs 4
```

预测：只剩A发送视频，但第二段仍要求双向收到新视频，应该失败。失败是这次练习的预期结果；保存日志，指出缺哪条媒体方向。不要修改等待期限、跳过测试或删除断言来掩盖条件与期望的冲突。

脚本即使测试失败，也会在通常的异常退出路径恢复自己插入的源码并重建基线。确认manifest的restored为true，再讨论实验结果；恢复源文件不表示练习测试通过。

## 第五步：做一次正确的功能改变

任选一项，先写预期，再改临时文件：

1. 把第二段明确改为单向视频：保留A发送，改为B收到视频、A不收到视频，双方没有音频。
2. 恢复第二段双向视频，保持双方音频都不存在，并解释它与双向音视频的区别。
3. 在协商前让两端添加音视频，改成对应媒体断言。每个API名称从固定源码已用过的测试中查找，不能按旧教程猜签名。

测试名称仍保持StudyVideoOnlyOneWay、StudyVideoOnlyTwoWay，以便脚本筛选和精确验收；如果练习3改变语义，在自己的说明里标出名称只是教学入口，真实项目应同步改成符合最终行为的名称。不要增加未被筛选的测试后声称它也已通过。

## 第六步：减少提示，独立交付

只给下面条件，不复制整段参考代码：两端都有PC，只允许A发送视频，不创建音频；需要新接收帧证据，最后两端关闭，并检查信令状态达到closed。你要完成参与者图、创建/轨道/协商/媒体/关闭步骤和对应断言。

复用的fixture仍是实验前置，不能删掉它的建立和内部信令。关闭状态断言证明本次PC状态，不证明所有业务observer都已注销或线程都已销毁；回看 [[WebRTC 会话生命周期]]。

交付包含：自己的代码、修改前后差异、一次正常结果、一次失败结果、XML与恢复状态、未覆盖的条件。能说明“为何这一断言必须成立、为何删掉那一步应该失败”，才完成独立练习。

## 从练习走向独立Native应用

后续做真正独立程序时，逐项替换本页fixture提供的内容：应用自己的线程和工厂所有者、媒体源、PeerConnection observer、描述和候选交换、接收sink以及关闭顺序。先保留生成媒体、同机条件，再增加设备与网络，避免一开始同时引入所有不确定性。

这一项属于进阶项目，不需要在第一遍基础阅读时完成。固定测试入口解决“怎样跑和怎样改”的前置，独立应用的范围与平台能力要另行记录，不能从本页结果补写成已验证。

## 自检与参考答案

1. 双方都有PC，为什么可以只有一个方向有视频？
2. 只等SignalingStateStable为什么不够？
3. 删除B发送轨道却保留双向断言，正确处理是什么？
4. restored=true是否意味着修改后的用例通过？
5. 两个用例通过，是否证明自己的手机摄像头能通话？

> [!answer]- 参考答案
> 1. 发送取决于媒体源、轨道与协商方向，连接对象本身不是媒体源。
> 2. 还需实际媒体接收进展；协商状态与媒体输出不是同一证据。
> 3. 先解释并保存预期失败；若目标变成单向，再调整与目标一致的断言。
> 4. 只说明源码恢复动作完成，测试结果看XML与退出状态。
> 5. 没有，本页使用生成媒体、内部信令和模拟网络。

## 阅读导航与版本来源

- 上一项：[[11-工程实验/音画同步测试源与浏览器观察实验]]
- 下一项：[[11-工程实验/分阶段独立验收与综合练习]]
- 固定源码入口：`pc/peer_connection_integrationtest.cc`、`pc/test/integration_test_helpers.h`，以本页指定提交为准。
- 原实验与构建记录：[[12-验证记录/2026-10-13 Native WebRTC 构建与运行记录]]
- 本次修改和失败对照：[[12-验证记录/2026-10-13 补充实验验证记录]]。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 核对固定提交、工具与构建条件后按顺序进行。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/04 WebRTC 应用接入与源码阅读|04 WebRTC 应用接入与源码阅读]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

