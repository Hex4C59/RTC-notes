---
tags: [rtc/learning, rtc/practice]
type: learning-guide
status: growing
---

# Native WebRTC 固定源码与线程测试入口

> [!tip] 阅读提示
> 前置：[[11-工程实验/C 程序阅读与 FFmpeg 构建准备]]、[[Native WebRTC 线程模型]]。本页面向macOS arm64，连接“取源码、查目标、构建、跑一个线程测试、解释源码”几个动作。
> **运行证据：** 2026-10-13 已完成固定源码与依赖同步、工具准备、macOS arm64 Debug 构建，并实际通过 3 项线程测试和 5 项 PeerConnection 测试，均未跳过。条件与范围见 [[12-验证记录/2026-10-13 Native WebRTC 构建与运行记录]]。PC 测试使用测试媒体源和模拟网络。

## 场景：把抽象的异步任务变成可检查动作

应用把一个任务交给后台线程，任务执行后发出完成信号，调用方再检查结果。Native WebRTC也大量使用任务投递：应用发起操作，指定序列处理内部对象，再通过接口约定的回调返回结果。

本次先读一个线程测试，弄清“发起者、执行者、完成通知、检查者”分别是谁，再查PC工厂。线程测试本身不发送音视频，也不证明所有PC回调都落在同一线程；它只提供一个小范围、能核对代码和行为的入口。

## 第一步：固定学习版本

depot_tools 是获取源码、同步依赖和调用构建工具的工具集。先取得源码与依赖，再由 GN 生成构建文件、Ninja 执行编译和链接，最后才运行测试；这些步骤的成功分别检查。

| 对象 | 本页固定值 | 为什么记录 |
| --- | --- | --- |
| WebRTC源码 | `9639bc0eecccaae35eeb43f16c3ce3118262a7e0` | 2026-10-13读取到的提交；函数和构建目标以该内容为准 |
| depot_tools | `2fd34a8813b6f34336aad40976cc4223768177f8` | 工具也会更新，不能只记WebRTC版本 |
| 目标平台 | macOS、arm64、Debug | 不把此配置产物当作iOS或其他CPU产物 |
| 构建目录 | `out/rtc-study` | 与其他配置隔离；同一个输出目录不混用多套参数 |
| 测试 | `ThreadPostTaskTest.InvokesOnBackgroundThread` | 固定源码中确认存在的单个GoogleTest测试 |

文档站的一些历史前置页仍提到旧Xcode或Visual Studio版本，不把这些旧数字当作2026年源码的最低要求。macOS SDK与工具链要对照当前选定依赖中的build配置和Chromium macOS说明。

## 第二步：先检查工具和独立目录

```sh
git --version
python3 --version
xcode-select -p
xcodebuild -version
uname -m
```

`uname -m` 在本机为arm64，不能由“macOS”三个字推断所有电脑的CPU。Xcode检查失败时先解决该具体错误，不继续下载源码后期待GN自动修复许可证或SDK问题。需要管理员密码的系统操作，由使用者在自己的终端处理。

WebRTC及其依赖与本知识库不同。单独建立工作目录，不把大规模依赖放进知识库，也不对一个已有且带修改的WebRTC目录执行下面的新建步骤。官方macOS构建说明要求预留较多磁盘空间；所需下载量随revision和依赖变化，开始前查看目标磁盘空间和网络条件。

下面用随笔记提供的脚本建立或继续这个固定版本的环境。在知识库根目录执行：

```sh
python3 labs/native-webrtc/run_study.py sync --root "$HOME/rtc-native-study" --jobs 4
python3 labs/native-webrtc/run_study.py bootstrap --root "$HOME/rtc-native-study"
python3 labs/native-webrtc/run_study.py hooks --root "$HOME/rtc-native-study"
```

`sync` 创建独立的 `depot_tools` 与 `webrtc-checkout`，把两者固定到表中的提交，并按 WebRTC 的 `DEPS` 同步依赖。脚本使用 `--no-history` 和 `--nohooks`：前者减少 Git 历史，后者把依赖同步与 hooks 分成可检查的两步。浅克隆仍会下载所选提交的完整文件树，不是只取本页几个 C++ 文件。

`bootstrap` 调用固定 depot_tools 的 `ensure_bootstrap`，下载工具包装脚本需要的 Python 等程序，不更新 depot_tools 的 Git 提交。禁用自动更新后，已经能运行 `gclient` 不一定意味着 `gn`、`ninja` 的包装程序也准备齐全；若出现 `python3_bin_reldir.txt not found`，完成这一阶段再试，不在源码中随意填一个 Python 路径。

`hooks` 执行源码规定的准备动作，包括工具链和测试资源。只看到主源码的 HEAD 正确，还不能证明第三方代码、GN、编译器或资源已经齐备。这三个阶段都应退出成功，失败先看对应日志，保留现有目录再重试失败阶段；不要重新从零下载来代替诊断。

脚本设置的 `DEPOT_TOOLS_UPDATE=0` 只作用于子进程，防止学习期间 depot_tools 自动更新；依赖编译器仍由固定源码的 DEPS 和 hooks 选择。它不改用户的 Git 或 shell 启动配置，也不覆盖另一个提交的已有源码。若同一路径已有源码修改，先检查差异或另选空目录。

macOS 有时只在系统设置里配置代理，Git、Python 和其他下载工具读取代理的方式可能不同。需要让本次子进程使用已有系统 HTTP/HTTPS 代理时，在相应命令后加 `--use-system-proxy`。脚本不打印代理地址，也不写成全局配置。这个选项不会创建代理服务；已有代理不可用时要先检查连接。

本版本的 vpython 使用 uv 安装指定的 Python 依赖包；uv 负责读取固定需求、从包索引下载并安装这些包。第一次运行 vpython 可能先下载其指定的 Python 与依赖包，随后才出现 gclient 的同步输出。vpython 是 depot_tools 使用的依赖环境工具，不等于电脑上 `python3` 的解释器版本。较长时间没有新日志时，结合下载进程、文件大小是否变化和错误判断；不要仅凭“安静”推断死锁，也不要把重复重试当作成功。

所有阶段把完整日志写在独立目录下的 `logs/study-时间/`，大规模源码与产物都不进入知识库。全流程完成后记录 HEAD、GN 参数、编译器版本和测试结果。

### 区分下载失败、工具缺失与编译失败

本次准备阶段实际遇到过两类错误，处理入口不同：

| 日志或现象 | 错误发生在哪一层 | 下一步 |
| --- | --- | --- |
| `python3_bin_reldir.txt not found` | depot_tools 的 GN 包装程序缺少已初始化的 Python | 完成 `bootstrap`，核对其 Python 能运行，再执行 `configure` |
| UV 报 `tls handshake eof` | Python 包下载连接在 TLS 握手阶段结束 | 检查日志里的目标地址、当前代理与网络；连接恢复后重跑 `hooks` |
| `gn gen` 成功，Ninja 尚未运行 | 只完成构建文件生成 | 继续 `build`，不能记录为编译通过 |
| 二进制存在，但 GN 参数已变 | 可能正在查看上一套配置的产物 | 重新 `configure`、`build`，再执行测试 |

TLS 是 HTTPS 连接建立时协商加密和校验证书的协议。`tls handshake eof` 说明这次连接在握手时结束，单凭这一条不能断定是证书、代理还是目标服务故障。本次对同一官方包索引的访问先失败，随后恢复为 HTTP 200；重跑时另让 UV 使用系统证书来源，命令如下。这是本次尝试的条件，不把随后成功自动解释成已经确定了根因。

```sh
UV_NATIVE_TLS=true python3 labs/native-webrtc/run_study.py hooks \
  --root "$HOME/rtc-native-study" --use-system-proxy
```

`UV_NATIVE_TLS=true` 是所选 UV 支持的环境设置，只传给这条命令和它启动的子进程。已有下载内容会由准备工具检查并复用。重试是否完成仍看 `hooks` 的最终退出结果；不能因部分资源文件已经出现，就假定所有 hooks 成功。

## 第三步：生成构建配置，先查目标

在知识库根目录执行配置阶段：

```sh
python3 labs/native-webrtc/run_study.py configure --root "$HOME/rtc-native-study"
```

它在 `src` 下执行的 GN 配置是：

```sh
gn gen out/rtc-study --args='target_os="mac" target_cpu="arm64" is_debug=true symbol_level=1 rtc_include_tests=true rtc_build_examples=false rtc_build_cc_test_bins=true use_siso=false use_remoteexec=false'
gn desc out/rtc-study '//rtc_base:thread_unittest_bin' outputs
gn desc out/rtc-study '//pc:peer_connection_integrationtest_bin' outputs
```

上面两条 `gn desc` 查的是两个独立测试程序的输出，而不是把所有根测试套件都作为本次学习目标。GN 读取目标和依赖，生成 Ninja 构建文件；成功生成不等于 C++ 已经编译通过。

`rtc_include_tests=true` 开启测试，`rtc_build_cc_test_bins=true` 生成单独的测试可执行文件，`rtc_build_examples=false` 不构建本次未使用的示例。`is_debug=true` 保留 Debug 配置，`symbol_level=1` 使用较少的调试信息以控制产物大小；它不等于把调试构建改成 Release，也不保证能提供全部调试变量信息。`use_siso=false`、`use_remoteexec=false` 在本页使用本地 Ninja 构建。

固定根 `BUILD.gn` 的 `rtc_unittests` 聚合套件仍包含 `rtc_base:thread_unittest`。需要聚合运行时，可先用 `gn desc` 查看它的依赖与输出；本页实际构建范围是上面两个独立目标。

固定提交中 `rtc_cc_test` 模板把 `rtc_base:thread_unittest_bin` 的输出命名为 `rtc_base_thread_unittest_bin`。若目标不存在，保存 HEAD、GN 参数和完整错误，确认提交和依赖，而不是把函数或宏随手改名。脚本会记录生成的配置，构建或测试前检查参数文件是否被改过，避免把另一套产物当成本页产物。

## 第四步：构建并只运行一个测试

在知识库根目录构建：

```sh
python3 labs/native-webrtc/run_study.py build --root "$HOME/rtc-native-study" --jobs 4
```

`--jobs 4` 是本页选择的并行任务数；根据内存与运行资源调整。内存不足时减小任务数并重新构建，比忽略编译失败继续运行旧二进制更容易确认结果。Ninja 会复用当前构建目录里仍有效的产物。

为了单独理解一个线程测试，在源码目录运行：

```sh
cd "$HOME/rtc-native-study/webrtc-checkout/src"
out/rtc-study/rtc_base_thread_unittest_bin --gtest_list_tests
out/rtc-study/rtc_base_thread_unittest_bin \
  --gtest_filter=ThreadPostTaskTest.InvokesOnBackgroundThread
```

`--gtest_list_tests` 先确认二进制含有目标测试。应看到实际匹配 **1 个测试** 并通过；只退出 0、却运行 0 项，不能算完成。记录构建退出值、完整测试名、实际数量与结果，不写成 WebRTC 全部测试通过。

再运行脚本的测试阶段，它选择 3 项线程测试和下一页的 5 项双端 PC 测试，并检查 XML 报告：

```sh
# 回到知识库根目录执行。
python3 labs/native-webrtc/run_study.py test --root "$HOME/rtc-native-study"
```

三个线程测试对应“后台执行、异步执行、按投递顺序执行”。完整名单与结果写在本次日志目录的 `summary.json`。测试阶段只验证已经构建的固定配置，不会静默切换源码或重新生成参数。

## 第五步：逐步解释这一个测试

在 `rtc_base/thread_unittest.cc` 搜索 `InvokesOnBackgroundThread`。按固定代码阅读以下关系：

1. 创建一个后台 `webrtc::Thread` 并启动它。线程启动后能处理投递的任务。
2. 调用方保存一个事件对象和一个布尔结果，准备接收执行完成的信息。
3. 调用 `PostTask` 把任务交给后台线程；这不是在调用点直接执行任务函数。
4. 任务用 `IsCurrent()` 检查当前执行位置是不是该后台线程，将结果保存，再通知事件完成。
5. 调用方等待事件，然后检查保存的结果为真。

### 在这段代码里识别捕获和检查

`TEST(ThreadPostTaskTest, InvokesOnBackgroundThread)` 是 GoogleTest 注册测试的写法：前一个名字表示测试组，后一个表示组中的具体测试。它不是直接定义一个普通 `main()`；测试程序的入口会查找并执行注册项，所以运行命令要保留两个名字，中间用点连接。

`[background_thread_ptr, &was_invoked_on_background_thread, &event]` 是 C++ lambda 的捕获列表。lambda 是这里投递的任务函数：它执行时需要用到外层的线程指针、结果变量和事件。`background_thread_ptr` 复制指针值，两个带 `&` 的名字按引用访问外层对象。复制指针值不会自动复制它指向的对象，更不会自动延长那个对象的寿命。

`EXPECT_TRUE(...)` 是断言，要求检查值为真。断言失败时会记为测试失败，不能删掉断言来让退出成功。`event.Set()` 发出“任务已走到这里”的完成通知；`event.Wait(...)` 等待通知。`Event::kForever` 在这个测试里表示不限等待时间，不是让事件只活到某个固定时刻。随笔记的脚本另对所选测试程序设置 180 秒运行上限，超时会失败；这不是 WebRTC 默认通话超时。

### 再看异步和顺序怎样得到证据

`InvokesAsynchronously` 准备两个事件。投递的任务先等待调用方设置第一个事件，再设置第二个事件。调用方必须能在 `PostTask` 返回后继续设置第一个事件。如果 `PostTask` 在调用点同步执行这个任务，调用方就会困在任务的等待中，无法走到设置第一个事件的下一句。两个事件把这段具体的等待关系显露出来。

`InvokesInPostedOrder` 先投递三个任务：第一个等事件 1 后设置事件 2；第二个等事件 2 后设置事件 3；第三个等事件 3 后设置事件 4。所有任务投递完，调用方才设置事件 1，并等待事件 4。读这里的关键是“前一个任务怎样使后一个任务可以继续”，不是机械记住四个变量名。

这个顺序针对所选 `Thread` 队列。把任务投给不同队列，或者任务内部又启动别的异步动作，结束先后未必与外层投递先后一致。应用需要的如果是“编码完成后才发送”，应等待明确的编码完成结果，不能仅凭两个函数调用先后证明这一点。

事件解决“结果什么时候可读”，线程检查解决“谁执行了任务”，二者不能互相替代。若只读一个初始false变量，不等待完成，就可能在任务尚未执行时得出错误结论。

测试中引用的局部变量保持有效直到完成通知与等待结束。应用中把任务投出去后立刻销毁被引用对象，会变成生命周期问题；引用计数或指针数值仍存在，也不自动允许跨序列访问。

可以继续读同文件的 `ThreadPostTaskTest.InvokesAsynchronously` 和 `ThreadPostTaskTest.InvokesInPostedOrder`，分别检查异步推进和顺序。它们针对该线程对象的具体行为，不推出“所有线程池全局FIFO”。

## 第六步：从线程测试走到工厂和PC

| 固定源码位置 | 要追踪的实际问题 |
| --- | --- |
| `api/create_peerconnection_factory.cc` | 入口接收哪些线程和媒体工厂，如何组成依赖 |
| `pc/peer_connection_factory.cc` | 工厂怎样使用环境和连接上下文 |
| `pc/connection_context.cc` | signaling/network/worker指针怎样解析；哪些操作检查归属 |
| `rtc_base/thread.cc` | 投递、同步调用、线程运行和停止的实际实现 |
| `rtc_base/thread_unittest.cc` | 与上述动作对应的测试和边界条件 |

2026-10-13这个固定提交的工厂入口已有 **network、signaling两个线程参数**的重载，也保留 **network、worker、signaling三个参数**的重载。连接上下文对worker与network不同的配置打印弃用提示，说明正在移除独立worker线程支持。不要把旧资料里的“三线程入口”写成这份源码唯一、长期固定的接口；也不能把弃用提示理解为该提交已经删除全部worker对象。

该版本这些源码位于 `webrtc` 命名空间。旧资料出现 `rtc::Thread` 时，要对照它的revision，不能只改命名空间就认为其他签名、所有权和行为都兼容。

完成线程测试后，继续 [[11-工程实验/Native PeerConnection 双端媒体与状态验证]]，运行真实 Native 媒体代码在模拟网络中的双端测试，理解工厂、源、轨道、协商、Stats 和关闭。测试媒体源与内部信令减小了第一步的环境范围；接到实际应用时还要补平台设备、业务信令、observer 与真实网络验证。线程测试成功不能替代这些步骤。

## 换条件解释

如果投递任务后调用方马上销毁事件和结果变量，即使任务稍后确实在后台线程执行，测试为什么仍不正确？如果 `IsCurrent()` 为真，能否证明声音已经发给另一台设备？

> [!success]- 参考答案
> 后台任务还引用已销毁对象，会失去有效生命周期；执行线程正确不能修复地址失效。`IsCurrent()` 只证明这一任务执行位置，未建立媒体源、协商、网络或接收播放证据，不能证明通话可用。

## 阅读导航与版本来源

- 下一实验：[[11-工程实验/Native PeerConnection 双端媒体与状态验证]]
- 回到实验：[[11-工程实验/实验目录]]
- 接到概念：[[Native WebRTC 线程模型]] · [[MediaStream Track 与 Transceiver]] · [[WebRTC 会话生命周期]]
- [官方Native开发流程](https://webrtc.github.io/webrtc-org/native-code/development/)、[Chromium macOS说明](https://chromium.googlesource.com/chromium/src/+/main/docs/mac_build_instructions.md)。文档站可能更新；以所选提交和本机实际检查为准。
- [固定WebRTC提交](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/)、[线程测试](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/rtc_base/thread_unittest.cc)、[工厂入口](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/api/create_peerconnection_factory.cc)、[连接上下文](https://webrtc.googlesource.com/src/+/9639bc0eecccaae35eeb43f16c3ce3118262a7e0/pc/connection_context.cc)。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 核对固定提交、工具与构建条件后按顺序进行。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/04 WebRTC 应用接入与源码阅读|04 WebRTC 应用接入与源码阅读]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

