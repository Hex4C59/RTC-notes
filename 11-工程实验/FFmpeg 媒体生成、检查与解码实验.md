---
tags: [rtc/learning, rtc/practice, rtc/ffmpeg]
type: learning-guide
status: growing
---

# FFmpeg 媒体生成、检查与解码实验

两秒视频，每秒 10 张。程序打印“输入已结束”，只拿到 18 张。先写一句话，你准备重读文件，还是继续找解码器要图？

> [!answer]- 先查哪一步结束了
> 读文件的人没东西可交了，解码器里面还可能存着图。按要求告诉它输入结束，再把剩余输出取完。若取完共 20 张，这份输入就没有少图。若仍少，核对输入计数、错误和是否丢了一个还没送进去的包。

用合成媒体，不需要摄像头、网络或已有视频文件；程序输出解码证据，暂不渲染与播放。

前置：[[10-课程/音视频与RTC/专题讲义/05 音视频数据、采集与播放]]、[[10-课程/音视频与RTC/专题讲义/06 时间系统与音画同步]]、[[10-课程/音视频与RTC/专题讲义/13 RTC 媒体处理与 FFmpeg]]。构建 C 程序还需能运行编译器；首次接触时先执行命令行部分，再逐行对照库调用。

## Windows PowerShell 的完整操作

从知识库根目录开始。先做 [[C 程序阅读与 FFmpeg 构建准备#Windows 开发包]]，在同一窗口保留 `$ff`。只有命令行工具的读者可以跳过 `gcc` 和 `decode_video.exe`，先生成文件并用 `ffprobe` 核对帧数。以后补完开发包再做直接解码。

```powershell
$rtc_lab_dir = Join-Path $env:TEMP ("read-video-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $rtc_lab_dir
gcc -std=c11 -Wall -Wextra -Werror labs/ffmpeg-decode/decode_video.c "-I$ff/include" "-L$ff/lib" -lavformat -lavcodec -lavutil -o "$rtc_lab_dir/decode_video.exe"
Push-Location -LiteralPath $rtc_lab_dir
ffmpeg -hide_banner -loglevel error -n -f lavfi -i 'testsrc2=size=320x180:rate=10' -t 2 -c:v libx264 -preset medium -bf 2 -g 20 -pix_fmt yuv420p -an sample.mkv
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=codec_name,width,height,r_frame_rate,time_base,nb_read_frames -of json sample.mkv
```

到这里先停一下。`Push-Location` 进入新目录，同时保留原来的位置。这里的文件名都用英文，避免旧的 C 运行库误读其他字符。找 `nb_read_frames`，应为 20。若提示 `Unknown encoder`，用 `ffmpeg -hide_banner -encoders | Select-String libx264` 检查这份工具是否包含示例编码器。

```powershell
.\decode_video.exe sample.mkv
.\decode_video.exe sample.mkv --defer-receive
```

先预测第二次会不会少图。再找 `input_eof`、`send_eagain`、`output_eof`。第一次怎么会先报 18，最后又报 20？答案见 [[#正常解码与输入结束后的输出]]。若只想练读帧，到此执行 `Pop-Location` 返回原目录。继续下面的对照时仍留在临时目录。

**换两个量化参数。** 编码器用量化参数（QP）控制表示误差时的精细程度。这里换 18 和 38，看文件里视频包共占多少字节。每次循环各生成一份视频，读出每个视频包的 `size`，相加后乘 8 得到位数。每份 2 秒，除以 2 再除以 1000 得到每秒千比特。

```powershell
foreach ($q in 18,38) {
 ffmpeg -hide_banner -loglevel error -n -f lavfi -i "testsrc2=size=320x180:rate=10" -t 2 -c:v libx264 -preset medium -bf 2 -g 20 -qp $q -pix_fmt yuv420p -an "qp$q.mkv"
 $doc = ffprobe -v error -select_streams v:0 -show_packets -show_entries packet=size -of json "qp$q.mkv" | ConvertFrom-Json
 $bytes = ($doc.packets | Measure-Object -Property size -Sum).Sum
 Write-Output "QP $q  $bytes B  $($bytes * 8 / 2 / 1000) kbit/s"

}
```

**最后故意让程序失败。** 三次分别给它不存在的文件、无效内容、只有声音的文件。记下每条报错里的 `stage` 和退出码。最后回到知识库根目录。

```powershell
ffmpeg -hide_banner -loglevel error -n -f lavfi -i "sine=frequency=440:sample_rate=48000" -t 1 -c:a pcm_s16le audio.wav
New-Item -ItemType File -Path invalid.bin -Value "not a media file"
foreach ($bad in "missing.mkv","invalid.bin","audio.wav") {
    .\decode_video.exe $bad
    $LASTEXITCODE
}
Pop-Location
```

> [!answer]- Windows 和 Linux 的新一轮对照
> 用 FFmpeg 8.1.1 和本页输入，两边普通模式在文件结束后又取到 2 帧。故意等到送不进去才往外取时，出现 8 次需要重试的提示，最后还有 4 帧要取。两次都是 20 帧。计数可能随构建改变。
>
> QP 18 的视频包合计 56612 B，约 226.448 kbit/s。QP 38 合计 14515 B，约 58.06 kbit/s。它们和下方的历史观察略有不同。判断先检查输入、版本、参数和计数范围，不能拿历史字节数作唯一答案。
>
> 前两次在打开输入时失败，第三次能打开文件，选视频流时才失败。继续按 [[#对照源码理解每一步]] 追踪调用。下方多行命令使用 Bash，不再粘到 PowerShell。

## 环境与版本

以下命令适用于 WSL、Linux 或 macOS。

需要 `ffmpeg`、`ffprobe`、C 编译器，以及匹配的 libavformat/libavcodec/libavutil 头文件和库。具备开发库查询工具 `pkg-config` 时先运行下面几行。若选用了 [[C 程序阅读与 FFmpeg 构建准备#Linux 上没有 8.x 开发库时]] 的 `FF_ROOT`，跳过第三行。

```sh
ffmpeg -version
ffprobe -version
pkg-config --modversion libavformat libavcodec libavutil
```

原始 macOS 记录使用 FFmpeg 8.1，libavformat 62.12.100、libavcodec 62.28.100、libavutil 60.26.100，构建包含 libx264，使用 Clang。下面选项在这一组合运行过。其他版本先核对是否提供这些工具、编码器和 API；本实验不自动安装或升级全局环境。

在知识库根目录建立独立临时目录，后续命令共享同一终端变量：

```sh
rtc_lab_dir=$(mktemp -d)
printf '%s\n' "$rtc_lab_dir"
```

变量保存本轮产物路径，不改变系统的 HOME 或临时目录配置。重新打开终端会丢失这个变量，需按打印的路径重新指定，或创建新一轮目录。

## 生成一段可预测的输入

```sh
ffmpeg -hide_banner -loglevel error -n \
  -f lavfi -i 'testsrc2=size=320x180:rate=10' -t 2 \
  -c:v libx264 -preset medium -bf 2 -g 20 -pix_fmt yuv420p -an \
  "$rtc_lab_dir/sample.mkv"
```

`lavfi` 使用内置滤镜生成源；尺寸 320×180、10 帧/秒、2 秒，所以预期 20 幅视频图像。`libx264` 明确编码器，`-bf 2` 允许本实验使用 B 帧，`-g 20`、preset 和像素格式都是本实验配置。`-an` 不输出音频，`-n` 在目标已存在时拒绝覆盖。它们都不是 RTC 统一默认参数。

输入容器是 Matroska、视频编码是 H.264、像素格式为 yuv420p。用不同名称描述三个层次，别把 `.mkv` 当编码名称。

## 检查流、时间基和帧数

```sh
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=codec_name,width,height,r_frame_rate,time_base,nb_read_frames \
  -of json "$rtc_lab_dir/sample.mkv"
```

应看到 H.264、320×180、`10/1` 帧率和20帧。时间基从实际输出读取，本次为 `1/1000`；不能因为 H.264 RTP 使用90 kHz，就把容器时间基也写死为1/90000。此处没有RTP传输。

`-count_frames` 实际读取并统计，可能比只读头慢。只看头部声明不等于所有图像都能正确解码。

不熟悉C指针、结构体、返回值，或缺少编译器/开发库时，先完成 [[11-工程实验/C 程序阅读与 FFmpeg 构建准备]]。解码状态机跑通后，再做 [[11-工程实验/原始 YUV 与 PCM 接入浏览器 RTC]]；后者才实际导出像素并接到可发送的媒体轨道。

## 构建完整 C 程序

源码见 [decode_video.c](../labs/ffmpeg-decode/decode_video.c)，保留相邻文件夹中的 [new_file.h](../labs/media-file/new_file.h)。用课程独立库时只运行这条命令。

```bash
gcc -std=c11 -Wall -Wextra -Werror labs/ffmpeg-decode/decode_video.c -I"$FF_ROOT/include" -L"$FF_ROOT/lib" -lavformat -lavcodec -lswresample -lavutil -lm -pthread -o "$rtc_lab_dir/decode_video"
```

如果 `pkg-config` 已指向本机准备好的开发包，改用下面这条。

```sh
clang -std=c11 -Wall -Wextra -Werror \
  labs/ffmpeg-decode/decode_video.c -o "$rtc_lab_dir/decode_video" \
  $(pkg-config --cflags --libs libavformat libavcodec libavutil)
```

`pkg-config` 输出这套库的头文件与链接参数，`$(...)` 把其输出交给编译器。编译成功只说明构建通过，下面继续验证运行。

程序调用 `av_find_best_stream` 选择一条视频流；本实验输入只有一条视频流。读取 packet、送给解码器、循环取 frame，并打印时间戳、尺寸和格式。它没有视频显示器，不会因为终端打印“frame=20”就出现播放窗口。

## 对照源码理解每一步

先沿正常路径读，再回头看错误分支。本例使用的 FFmpeg 读包和解码接口用负数报告出错、暂时无法推进或到达结尾。本程序逐项区分 EAGAIN、EOF 和其他错误，不把所有负值都当成媒体结束。

| 顺序与调用 | 对应对象和数据 | 本程序的处理 |
| --- | --- | --- |
| `avformat_open_input`、`avformat_find_stream_info` | 输入上下文、容器与流信息 | 取得输入和可用参数；此时还没有视频帧 |
| `av_find_best_stream` | 一条选定视频流及其解码器 | 本实验只有一条视频流；多流输入的选择规则需核对 |
| `avcodec_alloc_context3`、`avcodec_parameters_to_context`、`avcodec_open2` | 解码器上下文 | 分配、复制参数，再打开解码器 |
| `av_read_frame` | `AVPacket` 中的编码数据及流索引 | 只送选定视频流；其他流的 packet 及时解除引用 |
| `avcodec_send_packet` | 待送入的同一个 packet | 成功后才解除调用方引用；EAGAIN 时保留该输入 |
| `avcodec_receive_frame` | `AVFrame` 中的原始图像 | 循环取当前输出，打印后 unref，继续复用对象 |
| send `NULL`，再循环 receive | 解码器内部延迟输出 | 进入排空，直到输出 EOF |
| `av_frame_free` 等清理调用 | 分配的对象、引用与输入句柄 | 正常结束与错误退出都走清理路径 |

这里的 `AVPacket` 保存文件里拆出的编码数据，`AVFrame` 保存解出的画面。`AVPacket` 不等同于 RTP 网络包，也不保证与 `AVFrame` 一一对应。一个输入可能暂时没有输出，也可能产生多个输出，所以 `receive_available` 使用循环。打印 frame 后调用 `av_frame_unref` 是解除这次图像数据的引用，保留可复用的 frame 对象；最后 `av_frame_free` 才释放这个对象。

send 成功表示解码器接受输入，可以解除调用方持有的 packet 引用；它不表示画面已呈现。需要继续取输出。本实验只立即读取和打印 frame；如果改成异步渲染，就必须为后台使用保留有效引用，不能打印后照搬 unref 时机。

源码的 `stage` 是错误发生阶段的文字标签，不是 FFmpeg 的全局状态。它用于区分“输入打不开”“没有视频流”“解码失败”等情况；`goto done` 让这些退出复用同一清理路径。

## 正常解码与输入结束后的输出

```sh
"$rtc_lab_dir/decode_video" "$rtc_lab_dir/sample.mkv"
```

本次实际输出的关键末尾为：

```text
input_eof frames_before_drain=18
phase=drain frame=19 pts=1800 size=320x180 format=yuv420p
phase=drain frame=20 pts=1900 size=320x180 format=yuv420p
output_eof total_frames=20 frames_after_input_eof=2
```

输入EOF表示容器没有更多packet，输出EOF表示解码器排空完成。两者之间仍有帧，是本例需要drain的直接证据。不同编码配置或版本的排空帧数可以不同，必须核对总输出与输入，不把“2帧”写成所有解码器的保证。

代码打印成 `pts` 的值取自 `frame->best_effort_timestamp`，是库估计的呈现时间戳。按本例选中流的时间基换算，1800 × 1/1000 ＝ 1.8 秒，1900 对应 1.9 秒。最后一张图还要显示 0.1 秒。这里没有测网络或解码耗时。换输入后应先排除未知时间戳。

## 主动观察 send 的 EAGAIN

正常模式每送一个packet后就取尽当前输出，未必触发send方向的EAGAIN。程序另提供教学模式：暂缓主动取输出，直到解码器的 send 接口提示不能继续接受输入。

```sh
"$rtc_lab_dir/decode_video" "$rtc_lab_dir/sample.mkv" --defer-receive
```

应看到类似：

```text
send_eagain phase=input pending_input_preserved=1
```

它表示本次输入没有被接受。程序保留同一个packet，先取出已有frame，再重试原packet。2026-10-13本配置观察到8次该事件，最终仍解出20帧；次数取决于配置，20帧总数与输入保留才是主要检查。

这不是建议生产环境故意积压；教学模式只让状态分支可观察。`receive`方向EAGAIN则表示目前没更多输出，正常流程需继续提供输入。不能将两种返回都处理为“丢包后读下一包”。

## 两组 QP 对照

量化参数（QP）会影响编码时保留多少细节。生成同一输入、同一时长和结构，只改固定 QP。

```sh
for rtc_qp in 18 38; do
  ffmpeg -hide_banner -loglevel error -n \
    -f lavfi -i 'testsrc2=size=320x180:rate=10' -t 2 \
    -c:v libx264 -preset medium -bf 2 -g 20 -qp "$rtc_qp" \
    -pix_fmt yuv420p -an "$rtc_lab_dir/qp${rtc_qp}.mkv"
done
```

查看每个视频packet的编码字节数：

```sh
ffprobe -v error -select_streams v:0 -show_packets \
  -show_entries packet=size -of json "$rtc_lab_dir/qp18.mkv"
```

把所有 `size` 相加，再除以2秒并乘8，得到本样本视频packet数据的平均比特率。原 FFmpeg 8.1 记录中，QP 18 为56,527 B、226.108 kbit/s；QP38为14,373 B、57.492 kbit/s。这里不含容器全部开销，更没有RTP/UDP/IP等网络头。结果仅属于该输入、编码器构建与配置。

不想手加 JSON 中的每个数，可以在同一终端运行以下完整计算。它对两份文件分别调用 ffprobe，只统计选定视频流的 packet 数据：

```sh
python3 - "$rtc_lab_dir/qp18.mkv" "$rtc_lab_dir/qp38.mkv" <<'PYCODE'
import json
import subprocess
import sys

for path in sys.argv[1:]:
    raw = subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_packets', '-show_entries', 'packet=size', '-of', 'json', path
    ], text=True)
    packets = json.loads(raw)['packets']
    total_bytes = sum(int(packet['size']) for packet in packets)
    duration_seconds = 2  # 本实验明确生成 2 秒；换输入时重新确定时长。
    rate_kbps = total_bytes * 8 / duration_seconds / 1000
    print(path, 'bytes=', total_bytes, 'kbit/s=', rate_kbps)
PYCODE
```

接着解码或播放两段，观察边缘与运动细节。字节更少不能单独证明体验更好；本次自动验证了数据与解码，实际屏幕观感和扬声器听感不计作已验证。

## 三种失败输入

先生成音频文件和无效文件：

```sh
ffmpeg -hide_banner -loglevel error -n \
  -f lavfi -i 'sine=frequency=440:sample_rate=48000' -t 1 \
  -c:a pcm_s16le "$rtc_lab_dir/audio.wav"
printf 'not a media file\n' > "$rtc_lab_dir/invalid.bin"
```

分别运行：

```sh
"$rtc_lab_dir/decode_video" "$rtc_lab_dir/missing.mkv"
"$rtc_lab_dir/decode_video" "$rtc_lab_dir/invalid.bin"
"$rtc_lab_dir/decode_video" "$rtc_lab_dir/audio.wav"
```

前两种应在 `open_input` 阶段失败；音频文件能打开，但应在 `select_video` 阶段报告找不到视频流。各次程序返回非零。失败并不都意味着“媒体网络坏了”，也不应继续对未初始化解码器调用send。

## 从空文件写一个外部检查

先用任意一种语言运行两次解码，收集进程退出值和每条 `phase=` 开头的图像记录。只要总帧数相同就算通过吗？再试一次，把副本中某行的帧号改成相邻帧的编号，故意漏一张并重复一张，看看你的检查能否发现。

> [!hint]- 第一层提示
> 先核对退出值，再将每帧的编号、尺寸、像素格式和内容时间按顺序保存。不要把 `input` 和 `drain` 标签要求成相同，因为两种读取方式本就会改变取出时机。

> [!answer]- 验收依据
> 本题固定 20 张、每张相隔 100 毫秒，预期编号从 1 到 20，时间字段从 0 到 1900。两次列表要一致。再按 [[原始 YUV 与 PCM 接入浏览器 RTC]] 导出画面，与命令行解码逐字节比较。相同的编号和时间不保证像素也一样。完整的自动核对见 [[播放器读帧、同步与切换]] 第三轮，它还会用画面本身的图案辨认编号。

### 和独立检查对照

先保存自己的程序。再用 [参考检查](../labs/ffmpeg-decode/check_frames.py) 跑同一份素材。在根目录用本页上面已经定义的输出目录。Windows 若还停在临时目录，先用 `Pop-Location` 返回。

```powershell
python -B labs/ffmpeg-decode/check_frames.py "$rtc_lab_dir/decode_video.exe" "$rtc_lab_dir/sample.mkv"
```

```bash
python3 -B labs/ffmpeg-decode/check_frames.py "$rtc_lab_dir/decode_video" "$rtc_lab_dir/sample.mkv"
```

先查 `OK both orders`。然后分别在对应命令末尾加 `--fault duplicate`、`--fault pixel`，最后不加参数恢复。两种错误只改检查过程中的内存，原文件保持原样。只用于这份无额外画面、固定尺寸和时间基的实验素材。

> [!answer]- 核对第一个错误位置
> 前一种把第 9 张的记录改成第 8 张，20 条的总数没变。第 9 张应该是 800 毫秒，实际得到 700 毫秒。后一种保持全部记录正确，只改变第 9 张图的第一个字节，应报 `frame 9, offset 0`。若你的检查只能找到第一种，补上像素对照。若两种都没找到，先确认自己读的是哪一次输出。

## 自检与答案

1. 为什么读取EOF后不能立即释放解码器？
2. send返回EAGAIN，当前packet可以先unref再换下一个吗？
3. `time_base=1/1000`、PTS=1900是什么意思？能否算网络延迟？
4. 本样本QP38字节更少，能否证明它适合所有RTC设备？
5. 只有音频的文件为什么不是在open_input阶段失败？

> [!answer]- 参考答案与推导
> 1. 解码器可能保存延迟输出，需送结束标记并取到输出EOF。本次最后2帧在输入EOF后才取得。
> 2. 不能，输入未被接受；保留、取输出，再重试原输入。
> 3. 该流时间轴1.9秒。缺少发送接收测量点与时钟映射，不能据此算网络延迟。
> 4. 不能，还需实际质量、处理延迟、资源、网络和互通；这里只控制了一个输入和配置组合。
> 5. 容器和音频有效，只是本程序要求视频，失败发生在选择视频流。

## 收尾与阅读导航

产物保存在本轮临时目录。确认无需保留后，可自行删除打印的这一目录；不要把临时二进制和测试文件加入知识库。

- 回到：[[10-课程/音视频与RTC/专题讲义/13 RTC 媒体处理与 FFmpeg]]
- 视频机制：[[10-课程/音视频与RTC/专题讲义/08 视频编码与 H.264]]
- 深入：[[FFmpeg 解码状态机]] · [[AVPacket 与 AVFrame]] · [[PTS DTS 与时间基]]
- 下一个实验：[[11-工程实验/客户端异步回调与关闭实验]]

## 来源

- [FFmpeg CLI](https://ffmpeg.org/ffmpeg.html)、[ffprobe](https://ffmpeg.org/ffprobe.html)、[libx264选项](https://ffmpeg.org/ffmpeg-codecs.html)。
- [FFmpeg send/receive API 约定](https://ffmpeg.org/doxygen/trunk/group__lavc__encdec.html)与[官方解复用解码示例](https://ffmpeg.org/doxygen/trunk/demux_decode_8c-example.html)。trunk会变化，实际运行版本如上。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 涉及真实库的实验先核对各页固定版本与构建前置。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/08 视频编码与 H.264|08 视频编码与 H.264]] · [[10-课程/音视频与RTC/专题讲义/13 RTC 媒体处理与 FFmpeg|13 RTC 媒体处理与 FFmpeg]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

