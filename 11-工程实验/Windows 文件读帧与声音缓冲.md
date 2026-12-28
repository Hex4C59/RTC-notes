---
tags: [rtc/learning, rtc/tutorial]
type: learning-guide
status: growing
---

# Windows 文件读帧与声音缓冲

测试同事能复现两件事。第一件，视频一直在读，画面编号却不变。第二件，换了耳机，旧声音又被交给新设备。先选一件做。画面练习需要 Windows，声音练习在 Windows 和 Linux 都能运行。两者都不用外接设备。

先做 [[Windows 上怎样交接声音和画面]] 的两分钟检查。能说出“第几行乘什么”和“系统借给我多少个音频帧”再来。A 约 30 分钟，B 先手算 10 分钟，再花 60 到 90 分钟独立实现。

## A 让系统解码一段你知道答案的视频

**Windows 专项。** 使用含桌面 C++ 工具和 Windows SDK 的 Visual Studio 构建环境。SDK 是操作系统提供的开发文件。按 [微软的命令行工具说明](https://learn.microsoft.com/en-us/cpp/build/building-on-the-command-line) 打开已配置 x64 的开发者终端。如果打开的是 x64 Native Tools 命令提示符，可在里面输入 `powershell -NoProfile` 进入继承这些设置的 PowerShell。进入知识库根目录，路径方法见 [[第一次运行程序]]。以下命令只在 PowerShell 中用。

```powershell
Get-Command cl.exe, link.exe, python, ffmpeg
$env:INCLUDE
ffmpeg -hide_banner -encoders | Select-String libx264
$work = Join-Path $env:TEMP ("mf-" + [guid]::NewGuid())
python -B labs/endpoints/windows/check_mf.py --out $work
Get-Content "$work/proper.txt" -TotalCount 11
Get-Content "$work/ignored-pitch.txt" -TotalCount 11
```

`cl.exe` 负责编译，`link.exe` 把程序和库连起来。两者要来自同一套微软工具。若找不到 `mfapi.h`，先核对 `INCLUDE` 里是否有 Windows Kits 的 `um` 目录。系统缺媒体组件、无 H.264 解码器，或者解码器不给二维接口时，打开 `proper.txt`，交接失败步骤、返回码、操作系统与文件格式。先用 [[播放器读帧、同步与切换]] 做可移植的文件实验，不能把这部分记成 MF 已通过。

[check_mf.py](../labs/endpoints/windows/check_mf.py) 建一个新目录，调用 [source.py](../labs/playback/source.py) 生成灰度图，再编译 [read_mf.cpp](../labs/endpoints/windows/read_mf.cpp)。测试在目录里依次做四次独立调用。

| 次序 | 行为与预期 | 为什么要看 |
|---|---|---|
| 一 | 故意还没生成 MP4，`missing.txt` 报缺文件 | 先确认能区分路径错误和解码失败 |
| 二 | 用 FFmpeg 8.1.1 和 libx264 做一个无声音的 MP4。程序请求 NV12，`proper.txt` 的 frame 行要有 0 到 49 | 每行从左往右是图编号、100 纳秒为单位的时间、字节行距、底部闪白与否。闪白只在 10 和 35 号 |
| 三 | 加 `--ignore-pitch`。当行距不等于宽度时，核对错误的编号或闪白 | 故障分支把落到填充区的点当黑色，避免真的读取保留区。行距恰为 160 时此错不可见，记作 SKIP |
| 四 | 回到正确行距，`recovered.txt` 再比所有行 | 防止只在一次解码中碰巧正确 |

本次 MSVC 19.51、Windows SDK 10.0.28000.0 读到行距 192。程序的第二次和第三次调用都正常退出并报告 50 张。第三次从第 1 号图开始，49 张的编号或闪白信息与正常结果不同。两次相邻画面相差 400000 格，即 40 毫秒。实际时间起点可变。这里没有打开真实显示器或测量硬解耗电。

**独立改动。** 复制整个 `labs/endpoints/windows` 和 `labs/playback`，保持相对层级。把检查脚本里的首帧条件改成“缺 0 号允许通过，但必须明确记录缺失原因”。先写反例，让输出少第一张、少中间一张、全部错位三种情况各跑一次。不要因为允许缺首张，就让其他两种也通过。

> [!answer]- 验收边界
> 应在核对函数中传入模拟的行列表和是否有证据允许缺首张。只在有明确原因时接受恰好 1 到 49，仍要验证原编号对应的时间间隔和 10、35 两处闪白。没有原因或少了 13 号都拒绝。若真在解码器里跳过了首张，还要改末尾张数校验。原脚本和输入留着当严格基线。

## B 写一个分得清补静音和真正播放的程序

这里模拟共享模式输出的借还，不调用 WASAPI。要求 C++17、g++、Python 3.9 以上。复制到自己的目录练习，先看 [输入样本](../labs/endpoints/audio/pull.txt)、[字段声明](../labs/endpoints/audio/audio.hpp)、[起步文件](../labs/endpoints/audio/start.hpp)。测试只根据控制台输出评分。

PowerShell 从根目录运行。

```powershell
$work = Join-Path $env:TEMP ("samples-" + [guid]::NewGuid())
Copy-Item -Recurse labs/endpoints/audio $work
Set-Location $work
python -B check.py --student --verbose
notepad start.hpp
```

WSL 或 Linux 从根目录运行。

```bash
work=$(mktemp -d)
cp -R labs/endpoints/audio "$work/audio"
cd "$work/audio"
python3 -B check.py --student --verbose
nano start.hpp
```

起步版第一行会报 `FAIL ... received TODO`。在 `start.hpp` 的 `Output::run` 里一次处理一个事件，状态存在对象成员里。每次保存后重跑相同命令。默认每帧是左右各一个 16 位整数。填入 480 帧真实声音就复制 `480 × 4 = 1920` 字节。测试不要求真的写入声音。

### 先照着算四行

一行输入按顺序给出动作、会话编号、数量 a、数量 b。

| 输入 | 排队的内容，最左边先播放 | 需要输出的关键数 |
|---|---|---|
| `open 7 960 0` | 空 | 还有 960 帧空间 |
| `fill 7 720 480` | 480 帧原声，240 帧静音 | 复制 1920 字节，本次补 240 帧 |
| `fill 7 480 480` | 原声 480，静音 240，原声 240 | 空间只剩 240，复制 960 字节 |
| `tick 7 600 0` | 静音 120，原声 240 | 还排着 360 帧，累计播出原声 480 帧 |

样本在最后两行之间额外试了 `abort`。空间已满，无须借用，所以不改变表中结果。

### 独立重写时遵守的约定

字段顺序为 `action space queued bytes_copied silent played_content acquired returned`。含义依次为动作结果、当前空余帧、排队帧、本次复制原声字节、本次补静音或缺口帧、当前会话已播原声帧、进程累计借用次数、累计归还次数。未发生复制或补静音时相应字段为 0。所有数字从 0 起算。

1. a 或 b 超出 0 到 96000 就 `invalid`。`open` 只接收比历史最大有效会话号大的正数，旧的回 `old`。a 为容量，0 无效。成功 `opened` 时清空队列和已播原声。全程借还次数保留。
2. 其余动作编号不等于当前号回 `old`，相同但已关回 `offline`。`lose` 和 `stop` 一样回 `closed`，清队列和容量，暂留已播数。
3. `fill` 希望写 a 帧，手上有 b 帧原声。实际借 a 和空余两者中较小的数。为 0 回 `skip`，否则借还各一次，先写原声，缺多少补多少，回 `sent`。`abort` 按同一规则尝试借，借到就原样退回，回 `cancel`，队列不变。
4. `tick` 消耗 a 帧，按进入顺序取。原声才推进 `played_content`。够用回 `played`，不够回 `gap`，本次缺的帧数写入 `silent`。已经排队的静音在填入时统计过，消耗时不重复统计。不认识的动作在有效会话回 `invalid`。

> [!hint]- 第一层提示
> 只记总共排了多少帧，无法知道下一个播的是原声还是静音。可先用一个布尔值记录一帧。每次从最前面取，取到真才增加已播原声。
>
> [!hint]- 第二层提示
> 试把相邻的同类帧合为一段，只记“是否原声”和“这段剩几帧”。消耗可能跨过多段，注意段长刚好用完的边界。

> [!success]- 比对参考实现
> [answer.hpp](../labs/endpoints/audio/answer.hpp) 按段处理，[check.py](../labs/endpoints/audio/check.py) 用逐帧序列独立核对。Windows 运行 `python -B check.py --verbose`。Linux 运行 `python3 -B check.py --sanitize --verbose`。参考结果为 `PASS sample 15` 和 `PASS cases 1726`。第 7 步本轮还缺 120 帧，累计原声播放 720 帧。第 11 步是旧会话，借用次数仍为 3。若少还一次，先看 `abort` 获得空间的路径。样本的分段容器会动态分配，适合演示，实时音频线程应预留容量并控制最坏耗时。

合上答案，保留 `Output` 和 `run` 的签名，另起文件重写。用 `--student --seed 4101` 换一批输入。最后请回答“如果连续缺声 500 毫秒，还保持旧画面还是跳到直播的当前位置”，写出需要产品确认的选择和两项回归观察。对照 [[怎样按已经播出的声音安排画面]] 和 [[音频路由与设备热插拔]]。

接口原文可看 [Lock2DSize](https://learn.microsoft.com/en-us/windows/win32/api/mfobjects/nf-mfobjects-imf2dbuffer2-lock2dsize) 的四个返回量与 [ReleaseBuffer](https://learn.microsoft.com/en-us/windows/win32/api/audioclient/nf-audioclient-iaudiorenderclient-releasebuffer) 的共享模式用法。
