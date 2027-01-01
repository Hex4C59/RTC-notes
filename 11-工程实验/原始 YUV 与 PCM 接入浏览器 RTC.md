---
tags: [rtc/learning, rtc/practice]
type: learning-guide
status: growing
---

# 原始 YUV 与 PCM 接入浏览器 RTC

两秒的片子，明明能在播放器里打开，浏览器练习页却说“长度不符合”。先看文件名的末尾。给它的是压过的 `sample.mkv`，还是已经把画面逐张写出来的 `sample.yuv`？

> [!answer]- 核对页面要什么
> 这里选原始画面和声音时，页面直接从文件里按位置取数。它要的是后者和一份 `sample.pcm`。把压缩文件改名没有解码，长度凑对也不保证读法正确。

> [!tip] 阅读提示
> 前置：[[11-工程实验/C 程序阅读与 FFmpeg 构建准备]]、[[11-工程实验/FFmpeg 媒体生成、检查与解码实验]]、[[11-工程实验/浏览器双端通话实验]]。
> 本实验把小段媒体完整解码到文件，再由浏览器读取、循环播放并通过RTC发送。它不是Native实时输入接口，也不保证文件播放与真实采集具有相同延迟。

## 场景与完整数据方向

假设已有两秒测试视频和测试声音，希望把它们送入一次RTC通话。压缩视频不能直接当作像素画到Canvas，原始PCM也不能当作Opus网络包发送。先解码，再把原始数据交给浏览器媒体源，浏览器才编码并传输。

```mermaid
flowchart LR
    A[装有 H.264 视频的 MKV 文件] --> B[FFmpeg C解码]
    B --> C[YUV文件]
    C --> D[浏览器读取并转成RGB]
    D --> E[Canvas视频轨道]
    F[PCM文件] --> G[Web Audio音频轨道]
    E --> H[PeerConnection编码与传输]
    G --> H
    H --> I[另一页接收 解码 播放]
```

上面的箭头表示数据交给谁。先分两条路准备画面和声音，浏览器把它们交给同一条连接后才发向另一页。Canvas 是程序能在网页上逐张画图的画布，Web Audio 负责处理声音。PeerConnection 是两页之间的实时通信对象。

原专题中的“MiniRTC接入”应落实为某个项目的明确入口。库内此前没有一个可直接运行的MiniRTC工程；本页先提供库内的浏览器接入实例。若另选Native MiniRTC项目，需要另核对其帧提交函数、格式、线程、引用寿命和时间戳接口，不把本页Canvas调用冒充该项目的Native API。

## 先固定原始格式

原始文件通常没有容器头。读者必须从旁边的记录知道尺寸、帧率、采样率等；文件名叫 `.yuv` 并不能回答这些问题。本实例明确只读以下格式：

| 文件 | 固定输入约定 | 两秒数据量 |
| --- | --- | --- |
| `sample.yuv` | 320×180，10帧/秒，共20帧；8位yuv420p，Y/U/V顺序，紧密排列；BT.601有限范围 | `320×180×3/2×20 = 1,728,000 B` |
| `sample.pcm` | 48,000采样/秒，单声道，16位有符号小端整数，共96,000个样本 | `48,000×2×1×2 = 192,000 B` |

对于这个偶数尺寸yuv420p，一帧Y平面有57,600字节，U、V各14,400字节，总86,400字节。U、V各代表2×2亮度区域共用的色度样本。NV12使用交错UV，不能用这个平面顺序读取。

## Windows PowerShell 怎样完成四步

先按 [[C 程序阅读与 FFmpeg 构建准备#Windows 开发包]] 找到能同时看到 `bin`、`include`、`lib` 的目录。保留该页设好的 `$ff` 和 `Path`，在知识库根目录运行。需要 8.x 开发包、支持 libx264 的命令行、MinGW 的 GCC。浏览器环节还需要 Go 1.26 及以上和 Python 3。

**先编译，再进入新建的输出目录。** 路径带空格也要保留引号。这里让旧的 C 文件接口只读写简单的相对文件名。

```powershell
$work = Join-Path $env:TEMP ("raw-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $work
gcc -std=c11 -Wall -Wextra -Werror labs/ffmpeg-decode/decode_video.c "-I$ff/include" "-L$ff/lib" -lavformat -lavcodec -lavutil -o "$work/decode_video.exe"
Push-Location -LiteralPath $work
```

**生成两份输入，写出解码画面。** 第一条请工具生成移动测试图并编码，第二条单独生成 440 赫兹的声音。第三条才运行自己编出的程序。

```powershell
ffmpeg -hide_banner -loglevel error -n -f lavfi -i "testsrc2=size=320x180:rate=10:duration=2" -vf "scale=out_color_matrix=bt601:out_range=tv,format=yuv420p" -c:v libx264 -bf 2 -g 20 -color_range tv -colorspace smpte170m -color_primaries smpte170m -color_trc smpte170m sample.mkv
ffmpeg -hide_banner -loglevel error -n -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=2" -ac 1 -ar 48000 -c:a pcm_s16le -f s16le sample.pcm
.\decode_video.exe sample.mkv --yuv sample.yuv
Get-Item sample.yuv,sample.pcm | Select-Object Name,Length
```

**比对内容。** 用 FFmpeg 命令行独立解码同一文件。确认上表的两个长度，再比较下方由文件内容算出的摘要。最后一行回到知识库根目录。

```powershell
ffmpeg -hide_banner -loglevel error -n -i sample.mkv -pix_fmt yuv420p -f rawvideo reference.yuv
(Get-FileHash sample.yuv).Hash -eq (Get-FileHash reference.yuv).Hash
Pop-Location
```

两个文件都成功生成后应得到 `True`。若不同，先查排空后有几张图，再查行跨度和每个像素平面的顺序。要直接定位第一个不同的字节，用 [[FFmpeg 媒体生成、检查与解码实验#和独立检查对照]] 中的程序，把 `$rtc_lab_dir` 换成 `$work`。

**把文件交给本地页面。** 第一次构建需要能取得公开依赖。若不在演练 WebRTC，只做到上一步即可。

```powershell
go version
python -B labs/rtc-local-server/build_local.py "$work/server"
& "$work/server/rtc-local-server.exe" -root "$PWD" -raw-dir "$work"
```

保持服务终端开启，直接去 [[#在浏览器中把图交给另一页]]。接下来第 1 到 4 步中的命令供 WSL、Linux 或 macOS 使用。WSL 中若没有浏览器，也可以在生成文件后，通过文件管理器把这两个原始文件复制到 Windows 的新目录，在 Windows 上把 `$work` 设为这个目录，再回知识库根目录执行上面三行。

## 第一步：生成有明确色彩条件的输入

在知识库根目录的新终端中运行，后续各步都保留这个终端中的变量：

```sh
rtc_lab_dir=$(mktemp -d)
ffmpeg -hide_banner -loglevel error -n \
  -f lavfi -i "testsrc2=size=320x180:rate=10:duration=2" \
  -vf "scale=out_color_matrix=bt601:out_range=tv,format=yuv420p" \
  -c:v libx264 -bf 2 -g 20 -color_range tv \
  -colorspace smpte170m -color_primaries smpte170m -color_trc smpte170m \
  "$rtc_lab_dir/sample.mkv"
ffmpeg -hide_banner -loglevel error -n \
  -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=2" \
  -ac 1 -ar 48000 -c:a pcm_s16le -f s16le "$rtc_lab_dir/sample.pcm"
```

先生成视频，再生成单独声音。视频通过明确的滤镜和元数据约定为本例使用的色彩条件。不要把任意未知文件改个名字就交给固定格式读取器。真实输入应先解码、缩放、像素格式转换、重采样，并保存实际格式记录。

## 第二步：让C程序真正写出像素

如果按 [[C 程序阅读与 FFmpeg 构建准备#Linux 上没有 8.x 开发库时]] 准备了独立开发库，用下面一条代替后面以 `clang` 开始的整条编译命令。编译后继续运行 `decode_video` 和 `wc`。

```bash
gcc -std=c11 -Wall -Wextra -Werror labs/ffmpeg-decode/decode_video.c -I"$FF_ROOT/include" -L"$FF_ROOT/lib" -lavformat -lavcodec -lswresample -lavutil -lm -pthread -o "$rtc_lab_dir/decode_video"
```

已有匹配的开发包时按下面三条运行。

```sh
clang -std=c11 -Wall -Wextra -Werror \
  labs/ffmpeg-decode/decode_video.c -o "$rtc_lab_dir/decode_video" \
  $(pkg-config --cflags --libs libavformat libavcodec libavutil)
"$rtc_lab_dir/decode_video" "$rtc_lab_dir/sample.mkv" \
  --yuv "$rtc_lab_dir/sample.yuv"
wc -c "$rtc_lab_dir/sample.yuv" "$rtc_lab_dir/sample.pcm"
```

程序新增 `--yuv PATH`，默认不带该参数时仍只打印帧信息。输出文件已存在时明确失败，避免覆盖原来的数据。错误退出可能留下不完整文件，不能把它当作成功产物；先检查日志和长度，再另外选择新输出名。

代码通过 `av_image_get_buffer_size(..., align=1)` 计算紧密排列大小，通过 `av_image_copy_to_buffer` 按各平面的 `data` 和 `linesize` 拷贝，再写文件。本例只接受偶数尺寸的yuv420p，后续帧尺寸变化也明确拒绝。

`linesize` 是某平面两行起始位置之间的字节间隔。一个320像素宽的Y平面，内存中行间隔可能大于320，额外部分用于对齐；因此不能直接从 `data[0]` 连续写 `width×height×3/2` 字节。三个平面也不保证紧挨着分配。先按行跨度复制，才能去掉填充并得到文件约定的连续布局。

在解除 `frame` 引用**之前**完成复制和同步写入；复制和写入后文件已经保留相应字节，临时复制数组也已归还，才可以 `av_frame_unref`。若改成后台异步写入，必须持有有效引用或独立拷贝，不能把即将失效的frame地址交给另一线程。

## 第三步：独立比较导出内容

```sh
ffmpeg -hide_banner -loglevel error -i "$rtc_lab_dir/sample.mkv" \
  -pix_fmt yuv420p -f rawvideo "$rtc_lab_dir/reference.yuv"
cmp "$rtc_lab_dir/sample.yuv" "$rtc_lab_dir/reference.yuv"
```

`cmp` 不输出差异且退出值为0，表示两个文件逐字节一致。它检验本次导出路径，不证明视频质量、所有像素格式和所有解码器都正确。这份输入总共输出 20 帧，文件读到末尾（EOF）后仍取出 2 帧；原始输出不能漏掉排空阶段的图像。

## 第四步：提供原始文件与页面

本地教学服务器源码：[main.go](../labs/rtc-local-server/main.go)。先检查 `go version`。本项目 `go.mod` 要求Go **1.26.0或以上**，原记录用 **1.26.2** 构建，本轮还用 **1.26.3** 复测。没有Go时，按 [Go官方安装](https://go.dev/doc/install) 选择当前系统的安装包，安装后开新终端确认版本。`go build` 会按 `go.mod`、`go.sum` 下载固定依赖；下载失败先检查网络，不能把它判成媒体解码失败。

仍在知识库根目录：

```sh
python3 labs/rtc-local-server/build_local.py "$rtc_lab_dir"
"$rtc_lab_dir/rtc-local-server" -root "$PWD" -raw-dir "$rtc_lab_dir"
```

构建脚本在Go项目目录执行 `go build -mod=readonly`，按锁定版本构建，把缓存和产物放在指定输出目录。`-root` 告诉程序页面在哪里，`-raw-dir` 指定刚生成的原始文件目录。服务器提供实验页面、课程静态资产、这一篇公开双端实验说明、两个明确的原始文件和实验API；不把整个知识库设为静态公开目录。它也同时启动本机TURN，为下一项实验做准备。

## 在浏览器中把图交给另一页

同一台电脑打开下面两个地址。

```text
http://127.0.0.1:8090/two-tabs/?side=A
http://127.0.0.1:8090/two-tabs/?side=B
```

A、B 都选择“原始 YUV 与 PCM（需教学服务器）”，传输路径先用“本机直接连接”。按入门实验准备、交换描述。应能看到testsrc2测试画面；接收有效负载字节与解码帧持续增长。声音默认静音，确有需要再点“播放远端声音”。看完后两页都点“停止并释放资源”，回到服务终端按 Ctrl+C。要练故障，把 [[从连接到解码的自动复测]] 的 raw 模式单独跑一遍。它固定 A 发文件、B 发合成图，走本机中继。两次坏文件响应只在测试页内模拟。

## 第五步：理解浏览器中的转换和时间安排

源码：[raw-source.js](../labs/rtc-two-tabs/raw-source.js)。它先读完两个小文件，并检查长度。YUV按本例BT.601有限范围转成RGBA：Y先减16，Cb、Cr先减128，再按相应矩阵转换并限制到0—255。BT.709、全范围、高位深或HDR不能复用这组固定常数。

视频用 `performance.now()` 的经过时间决定当前帧：经过0.35秒应选第3帧（从0编号）。定时器每20 ms检查，但画面按10 fps变化，计时器晚执行时跳到对应位置，而不是把所有晚到帧密集补画。它是教学文件源的呈现安排，不是RTP序列号或服务器Pacing。

PCM用小端16位整数读取，再除以32768转换成Web Audio样本。AudioBuffer声明48 kHz、单声道；音频上下文可能使用其他设备采样率，浏览器负责适配。播放源连接到MediaStreamDestination，取得音频轨道后与Canvas视频轨道一起加入PC。

两个文件均循环两秒。文件没有保留原容器每帧PTS、可变帧率和共同采集时钟，本例也没有测量真实口型同步，所以不能由“同时能看到和听到”认定精确音画同步已验证。

## 失败路径与迁移练习

- 不带 `-raw-dir`：请求返回404，媒体准备失败；不会假装已经产生有效轨道。
- 将文件截成半份：长度校验失败；先重建文件，不继续交换描述。
- 输入不是yuv420p：C导出拒绝；先加明确转换，不以错误平面顺序输出。
- 同一个输出名运行第二次：拒绝覆盖；重新选择目录或确认旧文件后自行处理。

练习：把视频改成640×360，其余条件不变。紧密一帧和20帧各多大？仅修改生成命令能否完成接入？

> [!success]- 参考答案
> 一帧 `640×360×3/2=345,600 B`，20帧6,912,000 B。不能仅改生成命令；当前浏览器读取器固定320×180和长度，需要同步修改格式约定、平面读取、画布尺寸、长度检查，并重新验证。生产接入应使用明确的元数据接口，而不是让接收者猜参数。

## 证据与阅读导航

实际观察：[[12-验证记录/2026-10-13 工程实验验证记录]]。

2026-10-13：FFmpeg8.1、匹配开发库、Apple Clang21.0.0；C导出YUV与命令行解码结果逐字节一致，YUV与PCM长度符合表中数值。浏览器接入结果见本轮验证记录。本例没有原生设备采集、跨设备网络或Native MiniRTC运行证据。

- 下一站：[[11-工程实验/本机 TURN 强制中继与失败对照]]
- 关联：[[01-音视频基础/PCM 与采样|PCM]] · [[YCbCr 与色度抽样]] · [[AVPacket 与 AVFrame]] · [[PTS DTS 与时间基]] · [[采集与渲染]]
- [FFmpeg图像复制API](https://ffmpeg.org/doxygen/8.0/group__lavu__picture.html)、[Web Audio](https://www.w3.org/TR/webaudio/)、[Media Capture from DOM Elements](https://www.w3.org/TR/mediacapture-fromelement/)。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 先完成课前准备；首次使用终端从第一项进入。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/05 音视频数据、采集与播放|05 音视频数据、采集与播放]] · [[10-课程/音视频与RTC/专题讲义/13 RTC 媒体处理与 FFmpeg|13 RTC 媒体处理与 FFmpeg]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

