---
tags: [rtc/learning, rtc/practice, rtc/audio]
type: learning-guide
status: growing
---

# Opus 编解码、PLC 与带内 FEC 实验

接收端少了 20 毫秒讲话，播放设备还在按时要声音。程序交出了整整 20 毫秒。仅凭长度，能告诉同事“原声音找回来了”吗？

> [!answer]- 先问声音从哪儿来
> 解码器可以根据前面的声音补出一小段。这叫丢包隐藏（PLC）。还可以读取下一包里额外带着的恢复信息，这叫带内前向纠错（FEC）。两种方式都可能按时交出足够的数，声音的来源和内容不同。下面要查用过哪个包，以及里面有没有额外信息。

> [!tip] 阅读提示
> 前置：[[10-课程/音视频与RTC/专题讲义/07 音频处理与 Opus]]、[[11-工程实验/C 程序阅读与 FFmpeg 构建准备]]。
> 初读：先看数据方向、样本计算和三条解码路径，再运行。C 代码暂时不懂的行可以结合逐帧 CSV 回看。
> 条件：2026-10-13 在 macOS arm64、Python 3.9.6、libopus 1.6.1 开发库及 C 编译器上实际验证；本页没有录音、联网或声学处理。

## 先知道这次在做什么

语音通话里，发送端编码 PCM，接收端解码 Opus。如果一个包缺失，播放时间仍要往前走；接收端可以请求解码器生成替代声音，或者在后续包携带可用信息时恢复此前声音。这个实验把网络暂时拿开，让你看到编解码接口真正收到什么、返回什么。

程序先生成 2 秒合成有声信号，包含变化的基频、谐波和幅度。它不是人声录音，也不用于证明语音质量。随后分别关闭、开启带内 FEC 编码；主实验的三条解码路径都使用开启组的同一批包，因此接收处理对照没有同时改变编码输入。

```text
同一 PCM → FEC 关闭编码 → 记录编码字节数
         → FEC 开启编码 → 正常解码
                         → 丢包处请求 PLC
                         → 丢包处使用后续包请求 FEC
```

箭头从输入指向处理和记录。每条解码路径拥有自己的持续解码实例。最后得到原始输入和三份输出 WAV，以及逐帧 CSV。WAV 方便播放器读取，PCM 和 Opus 的转换仍由 libopus 完成。

## 输入与参数为什么这样设置

本次固定为 16 kHz、单声道、16 位有符号整数，小端存储，每帧 20 ms：

```text
每帧样本数 = 16000 × 0.020 = 320
每帧 PCM 字节数 = 320 × 1 × 2 = 640 B
2 秒帧数 = 2 ÷ 0.020 = 100
2 秒样本数 = 32000；裸 PCM 大小 = 64000 B
```

设置使用 `OPUS_APPLICATION_VOIP`、24 kbit/s 目标、复杂度 5、语音信号提示、编码带宽最高为宽带语音（wideband），关闭静音期间的间断发送（DTX）、预期丢包 20%。这些是教学选择，不是所有 RTC 应用默认。预期丢包参数是给编码器的输入，不表示本实验随机丢了 20% 的包；默认只让单独指定的一包在两条缺失路径上不可用。

把单位统一，24000 bit/s × 0.020 秒 ÷ 8 ＝ 60 B。这是平均估算，实际编码返回值逐帧记录。不要拿 640 B PCM 或 60 B 估算值覆盖真实输出。Opus RTP 的时钟另按 48 kHz 计算，本实验未生成 RTP 时间戳。

## 第一步：确认工具与开发库

只有十分钟时先打开 [原样例的逐帧记录](../labs/opus-codec/samples/frames.csv)，找 `decode_plc,12,`、`decode_fec_request,12,`、`decode_fec_request,13,` 三行，圈出最后一列，再直接跳到 [[#第三步：逐行读懂第 12、13 帧]]。想亲手生成结果，从知识库根目录运行。不会定位目录时先回看 [[第一次使用终端与本地服务]]。

本实验使用 [libopus 1.6.1 的源码发行包](https://www.opus-codec.org/release/stable/2026/01/14/libopus-1_6_1.html)。它与只有 `ffmpeg` 命令能压 Opus 的情况不同。编译器需要能找到 `opus.h` 和符号定义所在的库。用别的版本时先查有没有 `opus_packet_has_lbrr` 这项检查冗余的接口。

### 电脑已有开发库时

在 Linux 或 macOS 上先运行下面四行。`pkg-config` 是查询开发包位置和链接选项的工具。若能查到匹配的 Opus 版本与参数，只运行这组命令，就可以跳过下一小节。若失败，用下一小节给出的独立目录。

```bash
python3 --version
cc --version
pkg-config --modversion opus
pkg-config --cflags --libs opus
work=$(mktemp -d)
python3 -B labs/opus-codec/run_lab.py --output "$work/main"
python3 -B labs/opus-codec/check.py "$work/main"
```

### 从发行包准备一套独立的库

按 [[准备编程工具]] 准备 Python 3.9 或更新版、GCC 和 CMake。Windows 还要有 Ninja，Linux 要有 Make。先从上面的发布页取得 `opus-1.6.1.tar.gz`，保持这个文件名。下面会把程序编译和安装在本次练习目录。下载以外的步骤都在本地完成。

**Windows PowerShell。** 先查工具，再把下载的文件路径粘到提示后面。检查值是用文件内容计算出来的 SHA-256。只有同一个发行包才用这个值，若不匹配要重新核对下载。

```powershell
Get-Command python,gcc,cmake,ninja,tar
$archive = (Read-Host "opus-1.6.1.tar.gz 的完整路径").Trim('"')
$expected = '6ffcb593207be92584df15b32466ed64bbec99109f007c82205f0194572411a1'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $expected) {throw "请检查源码包"}
$work = Join-Path $env:TEMP ("opus-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $work
tar.exe -xzf "$archive" -C "$work"
$root = "$work/sdk"
cmake -S "$work/opus-1.6.1" -B "$work/build" -G Ninja -DCMAKE_C_COMPILER=gcc -DCMAKE_BUILD_TYPE=Release "-DCMAKE_INSTALL_PREFIX=$root" -DBUILD_SHARED_LIBS=OFF -DOPUS_BUILD_TESTING=OFF
cmake --build "$work/build" --parallel 4
cmake --install "$work/build"
Test-Path "$root/lib/libopus.a"
```

**WSL 或 Linux。** 在 Linux 终端使用 Linux 路径。Ubuntu 可按工具准备页安装 `build-essential`、`cmake` 和 `python3`。下面核对相同文件。检查通过后，继续在同一个终端运行。

```bash
command -v python3 gcc cmake make tar
read -r -p '源码包在 Linux 中的完整路径 ' archive
expected=6ffcb593207be92584df15b32466ed64bbec99109f007c82205f0194572411a1
printf '%s  %s\n' "$expected" "$archive" | sha256sum -c -
```

看到 `OK` 后再往下做。

```bash
work=$(mktemp -d)
tar -xzf "$archive" -C "$work"
root="$work/sdk"
cmake -S "$work/opus-1.6.1" -B "$work/build" -DCMAKE_BUILD_TYPE=Release "-DCMAKE_INSTALL_PREFIX=$root" -DBUILD_SHARED_LIBS=OFF -DOPUS_BUILD_TESTING=OFF
cmake --build "$work/build" --parallel 4
cmake --install "$work/build"
ls "$root/lib/libopus.a"
```

三条 CMake 命令分别选定源码和编译条件、执行构建、把库和头文件整理到 `sdk` 目录。若中间一步失败，停在该步看最早的错误。重做时用新目录。最后能找到 `libopus.a` 才运行下面的独立目录版。

## 第二步：运行并找到输出

Windows PowerShell 使用刚才的变量。

```powershell
python -B labs/opus-codec/run_lab.py --root "$root" --output "$work/main"
python -B labs/opus-codec/check.py "$work/main"
```

WSL 或 Linux 使用独立目录时运行下面两行。Linux GCC 可给第一行加 `--sanitize` 检查教学程序的内存访问和部分未定义行为。这个选项不重新编译库。

```bash
python3 -B labs/opus-codec/run_lab.py --root "$root" --output "$work/main"
python3 -B labs/opus-codec/check.py "$work/main"
```

[运行脚本](../labs/opus-codec/run_lab.py) 先编译 [C 程序](../labs/opus-codec/opus_roundtrip.c)，再用它处理整数样本。`--output` 后是尚不存在的结果目录。新建目录失败就换名字，例如把两行中的 `main` 一起改成 `main2`。复制代码时保留相邻的 `labs/media-file`。脚本会把本机路径写入本地报告，分享前去掉路径等个人信息。

[独立检查](../labs/opus-codec/check.py) 核对两组编码记录和三组解码记录各 100 行，再查每份 WAV 和原始样本。结束时应见 `OK 500 rows`。只对这份两秒、每次编码一帧的配套输出使用它。原有的历史文件没有附带完整音频，不要把历史样本目录传给检查。

| 文件 | 看什么 |
| --- | --- |
| `report.json` | 编译及运行版本、参数、长度、摘要与实际命令 |
| `frames.csv` | 每帧样本数、编码字节数、LBRR 标志、解码动作 |
| `input.wav` | 合成输入 |
| `normal.wav` | 完整输入的正常解码 |
| `plc.wav` | 缺包时间段的替代输出 |
| `fec_request.wav` | 由后续包请求恢复后的输出 |
| 对应 `.s16le` | 不带 WAV 头的原始样本 |

打开四份 WAV 进行对照时，短缺失的差别可能不容易听出。先检查 CSV 中实际执行的处理，不能用“我没听出区别”推断三条路径完全相同。

## 第三步：逐行读懂第 12、13 帧

帧索引从 0 开始。编号为 12 的帧覆盖源媒体位置 240—260 ms，第 13 帧覆盖 260—280 ms。这些是源声音的位置；编码前瞻会影响输出波形的对齐，不是播放设备的墙钟时刻。

| 路径 | 第 12 段输入 | 第 13 段输入 | 本实验两段输出 |
| --- | --- | --- | --- |
| 正常 | 包 12，正常解码 | 包 13，正常解码 | 各 320 样本 |
| PLC | `NULL`，明确缺失 | 包 13，正常解码 | 各 320 样本 |
| FEC 请求 | 包 13，`decode_fec=1` | 同一个包 13，`decode_fec=0` | 各 320 样本 |

FEC 路径先推进缺失时间段，再推进后续时间段。包 13 被提供两次，处理目的不同，不是把它自己的声音重复播放两次。C 源码的 `decode` 循环使用同一个解码实例完成这两个动作。

同时检查 `has_lbrr` 与 `method`。LBRR 是放在后续包中用来恢复此前声音的低码率冗余信息；原记录中包 13 的检查为 1，缺失行标记 `fec_from_next`。如果检查为 0，即使 `opus_decode` 输出了 320 样本，也只能记录 FEC 请求退回丢失隐藏，不能把它写成恢复冗余已使用。

## 第四步：解释实际结果

原 macOS 的 1.6.1 记录中，关闭 FEC 总编码 5482 B，开启组 5456 B；三条解码路径各输出 32000 样本、64000 B 裸 PCM。`OPUS_GET_LOOKAHEAD` 查询的编解码总延迟为 104 个 16 kHz 样本，即 6.5 ms；名称含 LOOKAHEAD，但数值用于完整编解码输入输出的时间对齐。正常、PLC、FEC 输出摘要不同。

开启组略小不表示恢复信息没有成本。在相同目标预算下，编码器可能重新分配主要声音和保护信息；总字节数不说明每一部分占多少。声音是否更好需要适合输入的质量评价，不能仅比较总长度和摘要。

正常输出也通常不与输入逐字节相同。比较波形前还要处理前瞻和时间对齐；本实验没有通过补尾和对齐形成完整质量评分。保存等长结果是为了核对媒体时长，而非证明无损。

## 换条件前先作预测

下面三次各自从主实验出发，只改变一个条件。先算第 25 段声音覆盖哪个时间范围，哪一个包有机会帮它。再猜没有冗余时，输出时长会不会缩短。关闭参考答案后运行。

**Windows PowerShell。**

```powershell
python -B labs/opus-codec/run_lab.py --root "$root" --output "$work/lost25" --loss-index 25
python -B labs/opus-codec/run_lab.py --root "$root" --output "$work/low" --bitrate 16000
python -B labs/opus-codec/run_lab.py --root "$root" --output "$work/off" --decode-source off
foreach ($case in "lost25","low","off") {
    python -B labs/opus-codec/check.py "$work/$case"
}
```

**WSL 或 Linux。** 若第一步采用 `pkg-config`，三条运行命令都去掉 `--root "$root"` 即可。

```bash
python3 -B labs/opus-codec/run_lab.py --root "$root" --output "$work/lost25" --loss-index 25
python3 -B labs/opus-codec/run_lab.py --root "$root" --output "$work/low" --bitrate 16000
python3 -B labs/opus-codec/run_lab.py --root "$root" --output "$work/off" --decode-source off
for name in lost25 low off; do
  python3 -B labs/opus-codec/check.py "$work/$name"
done
```

这里的 `--decode-source off` 切换了三条解码路径共用的那批包。编码器仍分别做两组编码，以便比较。在 `report.json` 里核对 `decode_source` 和 `bitrate_bit_s`，再到 `frames.csv` 的 `encode_fec_off` 或 `encode_fec_on` 行找对应包。

> [!answer]- 2026-12-27 的对照与推导
> 第 25 段从 25 × 20 ＝ 500 毫秒开始，不含终点 520 毫秒。本轮在 Windows 和 Linux 用 1.6.1 的同一份源码构建。合成输入相同，按 24 kbit/s 编码，两组总大小分别为 5475 B（关）和 5441 B（开）。原始记录与这次的字节数略有不同，说明要记录具体构建条件，不要只认文件长度。
>
> | 只改这一项 | 请求恢复时查的包 | 此包大小和冗余 | 与 PLC 路径的样本比较 |
> |---|---|---|---|
> | 主实验，缺 12 号 | 13 | 53 B，有 | 不同 |
> | 改缺 25 号 | 26 | 46 B，无 | 相同 |
> | 缺 12 号，目标改为 16 kbit/s | 13 | 37 B，无 | 相同 |
> | 缺 12 号，解码关闭冗余的那批包 | 13 | 62 B，无 | 相同 |
>
> 这四组每条路径都交出 32000 个样本。没有可用冗余，仍能生成替代段。不能从上表反推出某个固定码率一定启用或关闭恢复，也不能从“不同”推出听起来更好。若命令结果不同，先以本次第 13 或 26 号包的实际 `has_lbrr` 为准。

**独立修改。** 在仓库外的副本里为检查脚本加一条测试，故意把 `decode_fec_request` 路径在第 13 段的最后一列从 13 改成 14。预期检查报错并指出第 13 段应该正常读第 13 包。还原后重跑。有人建议复用第一条正常解码路径的解码器继续做第二条，省一次初始化，为什么会破坏这组比较？

> [!answer]- 先说需要相同的起点
> 正常路径的解码器已经处理到 2 秒末尾。此时再从第 0 包开始，历史状态不同，额外差异就不能只归在第 12 段丢包上。程序让三条路径各自从新解码器开始，同一路内才保持状态。再想一层，若下一包在播放截止后才来，不管有无冗余都没赶上这次播放。回看 [[固定等待缓冲与恢复截止时间实验]]。

## 连续丢三包和晚到的区别

先把纸分成四格，写 12、13、14、15。若前三包都没来，第 15 包有一份给前一段的冗余，哪几格只能估算？再把条件改成第 15 包错过了补第 14 段的时间，仍赶得上第 15 段。两个答案写完再开始。输入文件在本地，`--late` 只控制程序在哪一格可以用下一包，未在网络上排队。

Windows PowerShell 用同一套库。

```powershell
python -B labs/opus-codec/run_lab.py --root "$root" --output "$work/burst" --span 3
python -B labs/opus-codec/run_lab.py --root "$root" --output "$work/burstlate" --span 3 --late
foreach ($case in "burst","burstlate") {
    python -B labs/opus-codec/check.py "$work/$case"
    Select-String -Path "$work/$case/frames.csv" -Pattern '^decode_fec_request,1[2-5],'
}
```

WSL 或 Linux 用下面的命令。若第一步采用 `pkg-config`，去掉 `--root "$root"`。

```bash
python3 -B labs/opus-codec/run_lab.py --root "$root" --output "$work/burst" --span 3
python3 -B labs/opus-codec/run_lab.py --root "$root" --output "$work/burstlate" --span 3 --late
for name in burst burstlate; do
  python3 -B labs/opus-codec/check.py "$work/$name"
  grep -E '^decode_fec_request,1[2-5],' "$work/$name/frames.csv"
done
```

> [!answer]- 看最后两列的动作和取包编号
> 两端本轮第 15 包都是 80 B，带冗余。12 和 13 两格都用 `plc,-1`，没有提供包。第 14 格，及时组是 `fec_from_next,15`，晚到组是 `plc,-1`。到第 15 格，两组都用 `normal,15`。每个格子恰好前进一次。即使同一份额外信息还在文件里，也可能已经错过用途。
>
> 再把连续丢包起点改到 96。末段是 98，仍可查 99。本轮 99 里没有可用冗余，及时组也退回 PLC。改到 97 时会需要不存在的第 100 包，脚本会拒绝。这里固定一包 20 毫秒，只尝试用紧邻的下一包补一段。别把这条策略套到任意多帧包。

## 进阶，把一帧缩短一半

同事想早点把声音发出去。为单独测量编码这一步，让编码器处理主实验的 2 秒输入，接着再给 2 秒全零。每次只改一项设置。假设一帧一包，先算 4 秒会产生几次编码调用，**先别把静音包删掉**。

准备能执行 `g++ --version` 的 C++17 环境。仍在知识库根目录，沿用主实验的变量和输入文件。

```powershell
python -B labs/opus-codec/settings.py --root "$root" --input "$work/main/input.s16le" --out "$work/config"
Get-Content "$work/config/packets.csv" -TotalCount 4
```

WSL 或 Linux 用下面两行。若第一步采用 `pkg-config`，去掉 `--root "$root"`。Linux 可加 `--sanitize` 检查示例，做耗时对照时各组都用普通构建。

```bash
python3 -B labs/opus-codec/settings.py --root "$root" --input "$work/main/input.s16le" --out "$work/config"
head -4 "$work/config/packets.csv"
```

[settings.cpp](../labs/opus-codec/settings.cpp) 里的 `load` 按低字节在前读整数。后半保持零。`run` 为每组每轮创建新编码器。读 `step` 个样本，记时间，调用 `opus_encode`，记结束时间。再问包里代表多少样本、这次是否处在间断发送状态。离开函数时智能指针调用库的销毁函数。若编码出错就停止，不能拿负的错误码当包长。

[settings.py](../labs/opus-codec/settings.py) 检查首样本编号有没有跳过或重复、每轮包长序列和状态是否一致。20 毫秒一帧，每组 200 次。10 毫秒一帧，每组 400 次。一共 5 × 200 ＋ 400 ＝ 1400 次。每组做三轮，应见 `OK 4200 calls`。第一次只看 `summary.json` 里的前两组。

| 组名 | 相对 base 只改什么 | 有测试声的前 2 秒总字节 | 输入全零的后 2 秒总字节 |
|---|---|---:|---:|
| base | 20 毫秒，复杂度 5，按内容分配不同长度，可变码率（VBR） | 5441 | 830 |
| short | 每帧改 10 毫秒 | 6252 | 1232 |
| simple | 复杂度设为 1，减少编码搜索工作 | 5580 | 734 |
| complex | 复杂度设为 10 | 5604 | 827 |
| quiet | 开启间断发送（DTX），允许少传不活跃段 | 5062 | 228 |
| fixed | 每帧按固定码率（CBR）给定字节数 | 6000 | 6000 |

这是 2026-12-27 在 Windows 与 Linux 的 1.6.1 结果。表里全是**编码器交出的字节**，还没有加协议头，也没有真的发送。`base` 前 100 次的长度逐一对过主实验的开启组。若你用了另一个输入文件或版本，先看各自的记录。

1. **每秒多多少包头？** 仅算 IPv4 基本头 20 B、UDP 8 B、RTP 基本头 12 B，共 40 B。每帧都发时，20 毫秒一包，每秒 50 包，额外 50 × 40 × 8 ＝ 16000 bit。10 毫秒一包为每秒 32000 bit。实际网络还可能有扩展、安全保护和链路开销。
2. **每个输入都早了 10 毫秒吗？** 只看头一个刚采到的样本，等这一帧收齐的时间接近帧长。快到帧末才采到的样本等得短。两组查到的编解码延迟都是 104 个样本。编码耗时另看 `ns` 一列，单位是纳秒。三轮分别把每次调用耗时相加，取三个总数的中间值，得到 `median_ms`。Linux 这次复杂度 1 和 10 分别约 5.9 和 26.5 毫秒，都是处理 4 秒输入的累计调用耗时。这里没有测端到端通话延迟。
3. **静音段到底可省多少包？** `in_dtx` 读自 `OPUS_GET_IN_DTX`，其中也包括更新舒适噪声的帧。舒适噪声是用来避免听起来突然断线的低声背景。按 1.6.1 的 `opus.h`，本实验把编码成功且至多 2 B 的输出算作可以省去。后 2 秒里有 91 次处于 DTX，只有 86 次按此条件跳过。前 2 秒的合成信号中还有 9 次也被跳过，从第 21120 个采样位置（1320 毫秒）开始。不能拿这个判断当作真人没说话的证明。

**独立回答。** 若 quiet 组总共省去 95 次发送，站在 4 秒末尾，包头少了多少字节？后面一个实际发出的包，其媒体时间能否只按已发包数推进？

> [!answer]- 再对照程序没有模拟的部分
> 少 95 × 40 ＝ 3800 B。这个模型还保留 105 包，共 4200 B 包头。没有发包的时刻，录音时间仍在前进。Opus 的 RTP 时间戳一秒走 48000 格。假设每帧 20 毫秒，第 0 帧发，第 1、2 帧跳过，第 3 帧又发。两次发送的时间戳应相差 3 × 960 ＝ 2880 格。发包序号才只前进 1。程序只算步长和假设的开销，没生成网络包。混淆时回 [[05-网络与传输协议/Opus RTP 负载格式]]。

## 失败与验收

非法缺失索引由驱动拒绝；C 程序也检查奇数字节、非整帧输入、输出文件已存在及库错误。若输入只有部分 20 ms，就先处理尾部策略，不能假装它仍有完整的 320 个样本。

完成时应能独立解释：320、640、编码返回值分别是什么；为何每条路径都有持续状态；为何 FEC 需要两个解码动作；有连续样本为何仍不等于原包及时恢复。报告中写明后续包在本地已预先准备好，晚到由程序设定，真实接收等待见 [[11-工程实验/固定等待缓冲与恢复截止时间实验]]。

回声消除、降噪和自动增益控制请转 [[回声、底噪和两人同时说话]]。本实验没有测真实人声质量、设备播放、公网丢包或接收端的 NetEQ 调度。实际样例记录保存在 `labs/opus-codec/samples/`。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 涉及真实库的实验先核对各页固定版本与构建前置。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/07 音频处理与 Opus|07 音频处理与 Opus]] · [[10-课程/音视频与RTC/专题讲义/11 接收端 Jitter Buffer 与 NetEQ|11 接收端 Jitter Buffer 与 NetEQ]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

## 参考资料与版本

- 2026-12-27 补测。查 1.6.1 发行包的 `include/opus.h` 看小包可否跳过，`include/opus_defines.h` 看 `OPUS_GET_IN_DTX` 和 `OPUS_GET_LOOKAHEAD`。时间戳按 [RFC 7587 §4.1](https://www.rfc-editor.org/rfc/rfc7587.html#section-4.1)。
- [Opus 1.6 编码接口](https://opus-codec.org/docs/opus_api-1.6/group__opus__encoder.html)。
- [Opus 1.6 解码接口](https://opus-codec.org/docs/opus_api-1.6/group__opus__decoder.html)：缺失、输出容量与 `decode_fec`。
- [Opus 1.6 编码控制](https://opus-codec.org/docs/opus_api-1.6/group__opus__encoderctls.html)。LBRR 检查同时核对所用 1.6.1 的 `opus.h`。
- [RFC 6716](https://www.rfc-editor.org/rfc/rfc6716.html)、[RFC 7587](https://www.rfc-editor.org/rfc/rfc7587.html)。文档核对日期：2026-10-13。
