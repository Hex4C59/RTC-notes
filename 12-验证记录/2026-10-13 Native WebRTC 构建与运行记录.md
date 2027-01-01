---
tags: [rtc/learning, rtc/practice, rtc/verification]
type: learning-guide
status: growing
---

# 2026-10-13 Native WebRTC 构建与运行记录

本页记录一次已经执行的 macOS arm64 Native 构建与测试。前一阶段的 [[12-验证记录/2026-10-13 工程实验验证记录]] 仅核对 Native 源码；这次继续完成依赖同步、工具准备、构建和所选测试。两份记录的范围分开保留。

## 源码、平台与实际工具

| 对象 | 本次实际值 |
| --- | --- |
| WebRTC HEAD | `9639bc0eecccaae35eeb43f16c3ce3118262a7e0` |
| depot_tools HEAD | `2fd34a8813b6f34336aad40976cc4223768177f8` |
| build 依赖 HEAD | `8f4d213ca23327067940282e2e896084844aa7a8` |
| buildtools 依赖 HEAD | `61df5d8b18e317ea9fbf5e55d86e865388200fca` |
| WebRTC DEPS SHA-256 | `d060df2421433efe13a0ab4f227174676f0b07f3c10a4be13b81d8dbe761a86f` |
| 运行系统 | macOS 27.0.1 arm64，Build 26A434 |
| Xcode / macOS SDK | Xcode 27.0，Build 27A266a / SDK 27.0 |
| Native C++ 编译器 | Clang 24.0.0git，LLVM 提交 `86922d51225db089fffb99475eefc4904f79e3c8` |
| GN | `2576 (56c22442ee36)` |
| 实际使用的 Ninja | `1.12.1` |
| depot_tools 包装程序的 Python | `3.11.8` |
| 编译配置 | macOS、arm64、Debug、`symbol_level=1`，本地构建、4 个并行任务 |

Xcode 提供这里使用的 Apple SDK，固定依赖选择 Native 编译器和构建工具。所用 Clang 与 Ninja 并非由电脑上另一个同名命令的版本推断；已经分别运行实际工具核对版本。vpython 会根据自己的环境说明使用相应 Python，其版本也不能由包装程序的 Python 推断。

GN 参数实际为：

```text
target_os="mac" target_cpu="arm64" is_debug=true symbol_level=1
rtc_include_tests=true rtc_build_examples=false rtc_build_cc_test_bins=true
use_siso=false use_remoteexec=false
```

源码和产物保存在知识库之外的独立 Native 学习目录。没有把依赖树、二进制或包含本机路径的原始日志放入公开笔记。

## 准备与构建结果

| 阶段 | 实际结果 |
| --- | --- |
| 固定源码与 DEPS 同步 | `gclient sync --no-history --nohooks` 完成；主源码与工具 HEAD 对应固定值 |
| 工具 bootstrap | `ensure_bootstrap` 完成，所需 Python 可以运行 |
| GN 配置 | 成功生成，实际查询并确认两个独立测试目标输出 |
| 源码 hooks | 第一次遇到包下载 TLS 错误；恢复连接并重跑后完成 |
| Ninja 构建 | 退出 0，完成 4,107 个构建步骤，两个目标均链接成功 |
| 两个输出文件 | 均核对为 `Mach-O 64-bit executable arm64` |
| 配置和二进制检查 | 脚本记录配置及二进制摘要；测试前对应当前构建 |

输出文件是 `out/rtc-study/rtc_base_thread_unittest_bin` 与 `out/rtc-study/pc_peer_connection_integrationtest_bin`。GN 生成成功与 Ninja 构建成功分别记录；构建步骤数包括编译、生成、归档与链接，不等于源文件数量。

## 实际运行 8 项，全部通过

测试日志与 GoogleTest XML 中实际运行 **3 项线程测试、5 项 PeerConnection 测试**，失败 0，跳过 0。PeerConnection 项使用完整参数化名称的 Unified Plan `/1`。本提交的实例化顺序已核对，不把后缀当成跨版本固定的语义。

| 已运行测试 | 通过的实际检查 |
| --- | --- |
| `ThreadPostTaskTest.InvokesOnBackgroundThread` | 任务在目标后台线程执行，并在完成通知后检查结果 |
| `ThreadPostTaskTest.InvokesAsynchronously` | 投递之后调用方能继续推进，并收到后台完成事件 |
| `ThreadPostTaskTest.InvokesInPostedOrder` | 所选线程上的事件依赖按投递顺序推进 |
| `EndToEndCallWithDtls/1` | 两个 Native PC 完成协商，DTLS-SRTP 路径有双向新增音视频帧 |
| `OneWayMediaCall/1` | caller 有发送轨道，callee 收到音视频，caller 不应收到音频 |
| `NewGetStatsManyAudioAndManyVideoStreams/1` | 2 条音频、2 条视频对应 4 项 outbound 与 4 项 inbound；检查字节、视频关键帧、编解码帧与 track 关联 |
| `MediaContinuesFlowingAfterIceRestart/1` | 重启前后候选与 `ice_ufrag` 改变，候选对记录推进，之后仍有双向新增媒体帧 |
| `RtcEventLogOutputWriteCalledOnClose/1` | 用调用顺序断言检查关闭时事件日志写出 |

PC 项完整前缀是 `PeerConnectionIntegrationTest/PeerConnectionIntegrationTest.`，完整名称同时保存在脚本生成的 `summary.json`。最后 5 项表格省略共同前缀以便阅读，没有减少实际运行项。

Stats 行描述所选测试中已经执行并通过的断言。没有额外记录全部运行时 Stats 数值，也不把某次计数当成所有机器必须相同的常量。

## 失败路径与检查方法

第一次 GN 调用报 `python3_bin_reldir.txt not found`。当时 `gclient` 已可运行，但 GN 包装程序的 Python 尚未初始化。运行固定工具的 `ensure_bootstrap` 后，实际 GN 配置生成成功。这个准备步骤已加入操作页与脚本。

第一次 hooks 在生成测试元数据所需的 vpython 环境中报 `tls handshake eof`，多次重试后仍退出失败。直接请求同一官方包索引也先发生 TLS 错误，稍后恢复 HTTP 200。重跑阶段时设置 `UV_NATIVE_TLS=true` 并借用已有系统代理，之后 hooks 退出成功。这是失败、恢复与重跑的记录，不能仅由成功推断已经确定了网络故障的根因。

还实际使用一个不存在的 GoogleTest 筛选名称运行线程程序：程序退出 0，但 XML 里没有预期测试。报告检查函数拒绝了它。另用构造的 XML 检查失败项和跳过项，同样拒绝。正常的 8 项 XML 则通过数量、完整名称、运行状态与失败/跳过检查。

## 日志怎样对应证据

在本次独立目录下保留原始同步日志、每阶段日志和实际依赖记录。测试阶段的 `logs/study-20261013-170519-081497/` 包含：

- `thread-list.log`、`peer-connection-list.log`：实际二进制列出的完整测试名称。
- `thread-run.log`、`peer-connection-run.log`：所选测试的运行和断言结果。
- `thread-results.xml`、`peer-connection-results.xml`：实际执行项、失败与跳过检查输入。
- `summary.json`：固定提交、GN 参数、平台和检查后的名称/数量。

这些原始日志留在本次运行目录。以后重新执行时使用新的日志目录，不能把旧记录当成新源码的通过证据。测试结束后，本次测试程序已退出，没有留下通话端进程；源码与构建缓存保留供后续学习。

## 覆盖范围

PeerConnection 测试运行实际 Native WebRTC 媒体处理，但使用测试音视频源、内部信令和 `VirtualSocketServer` 模拟网络。结果支持本次所选内部流程与断言，不建立摄像头、麦克风、扬声器、真实屏幕播放、操作系统 UDP 路径、公网 NAT、业务信令或完整客户端产品的验收证据。

线程与关闭测试覆盖各自具体关系，未执行完整 WebRTC 测试套件、资源泄漏检查、竞态检测或长期稳定性测试。使用者能运行这些材料，也不等于已学会全部知识；学习状态仍按实际复述、作答和实验记录判断。

## 阅读导航

- 操作起点：[[11-工程实验/Native WebRTC 固定源码与线程测试入口]]
- 媒体流程：[[11-工程实验/Native PeerConnection 双端媒体与状态验证]]
- 回到入口：[[11-工程实验/实验目录]] · [[10-课程/音视频与RTC/专题学习入口]]
- 相关机制：[[Native WebRTC 线程模型]] · [[WebRTC Stats]] · [[ICE Restart]] · [[WebRTC 会话生命周期]]
