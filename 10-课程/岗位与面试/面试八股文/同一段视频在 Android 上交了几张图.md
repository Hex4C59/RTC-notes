---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# 同一段视频在 Android 上交了几张图

你点开一段 2 秒的 MP4。按每秒 25 张算，文件里有 50 张图。应用说“我已经交了 50 张”，接收方却说“我只拿到 44 张”。哪一方一定说错了？

## 先划清四个位置

| 在哪里数 | 怎样数 | 还不能证明什么 |
| --- | --- | --- |
| 输入 | 文件内有 50 张带编号的图 | 解码器已交出 50 张 |
| 解码输出 | 读像素和时间，编号应从 0 连到 49 | 这些图都被送往窗口 |
| 提交 | 对有画面的输出请求送到 `Surface` | 接收方逐张取走 |
| 接收 | `ImageReader` 取到图就记一次并及时释放 | 物理屏幕亮过这些像素 |

这里做两次**独立播放**。一次输出给接收图像的目标，另一次把像素交给程序读取。接收端取最新图可以跳过旧图。第二次的像素验证不能当作第一次每张图都送达的证据。

## 测试前先读三处

1. [文件解码与提交](../../../labs/endpoints/android/sdk/FileToSurface.java) 的 `pump`。先发结束输入，再取到输出结束。这段代码尽快提交，没有按电影时钟定时播放。
2. [接收与重建](../../../labs/interview/android/SubmitCheck.java) 的 `play`。每次取到图都关闭它，不让有限的槽一直被占。正常、已释放的目标、开始前取消、重新创建分开看。这里用 `ImageReader`，没有跑真实的页面旋转和窗口回调。
3. [读像素](../../../labs/interview/android/PixelCheck.java) 的 `sample`。在亮度平面上，第 14 行的八个方块表示这张图的二进制编号。从裁剪起点出发，加上行号乘每行字节数，再加列号乘相邻两个亮度样本相隔的字节数。[生成器](../../../labs/playback/source.py) 还让第 10、35 号图的下缘变亮，便于查错。

## 两步复现

从知识库根目录运行 [脚本](../../../labs/interview/android/lesson.py)。构建用 Python 3、JDK 17、提供 `libx264` 的 FFmpeg 8.1.1、Android SDK Platform 35 和 Build Tools 36.0.0。先让 `ANDROID_HOME` 指向本机 SDK。以下使用 PowerShell，输出目录必须是尚未存在的新目录。

```powershell
$out = Join-Path $env:TEMP ("media-check-" + [guid]::NewGuid())
python -B labs/interview/android/lesson.py --out "$out" --build "$env:ANDROID_HOME"
```

这一步只建测试片与 `test.jar`。检查两者都在输出目录。第二步在已有的个人临时 Android 15 模拟器内执行。选一台可丢弃、没有私人数据的 x86_64 Google APIs 模拟器，关闭摄像头、声音和外部网络。把对应 SDK 的 `platform-tools` 加进命令查找路径。用自己启动的模拟器编号替换下方示例。不要在常用设备上做这一步。

```powershell
python -B labs/interview/android/lesson.py --out "$out" --check emulator-5554
```

脚本核对模拟器标记和 API 级别，在模拟器的临时目录中新建独立子目录，推入两个测试文件并在命令行运行。不会安装应用。测试完丢弃本次临时模拟器及其数据。若环境不提供 `app_process`、不支持所需像素格式或没有匹配的软件组件，本项不能据此判为通过。可先跑 [[手机切房与旧回调实验|不需要设备的回调练习]]，两类证据分别记录。

## 怎么读结果

在 Android Emulator 37.3.10、Android 15 API 35 x86_64 的一次隔离测试中，三轮提交和实际取图分别是 50 与 44、0 与 0、50 与 35。第一、三轮均能收到图，中间一轮在开始前取消。已释放的目标被拒绝。取最新图受调度影响，复跑**无需匹配 44 或 35**。

| 同一份无声片 | 第一张时间 | 亮度行距 | 独立核对 |
| --- | --- | --- | --- |
| Android 默认选择 `c2.goldfish.h264.decoder` | 0 微秒 | 160 字节 | 50 张编号和闪光正确 |
| Android 指定软件组件 `c2.android.avc.decoder` | 0 微秒 | 256 字节 | 同上 |
| [[Windows 文件读帧与声音缓冲|Windows 文件读取对照]] | 800000 个 100 纳秒单位，即 80 毫秒 | 192 字节 | 同上，间距相同 |

先分别减去各自第一张图的时间，三者连续两张均相差 40 毫秒。这张表只描述这次组合，不能给某个解码器规定固定行距。模拟器默认组件报告支持硬件加速，也无法证明真机走了哪块芯片或省了多少电。

脚本故意把期望间隔改成 4000 微秒。第 0 号图相对时间是零，仍能通过。第 1 号实际为 40000 微秒，应看见 `spacing at 1`。恢复正确间距后再次检查，再单独要求软件组件。要见到末尾的 `PASS Surface, default decoder, deliberate timing error, recovery, software decoder` 才算整组通过。

> [!question]- 换成每秒 50 张，仍是 2 秒，哪些条件要改？
> 输入改成 100 张，固定间隔改为 20000 微秒，编号范围改到 0 至 99。若还想让闪光出现在 400 和 1400 毫秒，亮图应改为 20 和 70。先改生成器、封装时声明的帧率和各处断言。接收最新图的次数依旧不能事先写死。

[Android MediaCodec](https://developer.android.google.cn/reference/android/media/MediaCodec?hl=zh-cn) · [ImageReader](https://developer.android.google.cn/reference/android/media/ImageReader?hl=zh-cn) · [Image.Plane](https://developer.android.google.cn/reference/android/media/Image.Plane?hl=zh-cn) · [D8](https://developer.android.google.cn/tools/d8?hl=zh-cn) · [ADB](https://developer.android.google.cn/tools/adb?hl=zh-cn)

[[Q14-04 Android MediaCodec|回到解码题]] · [[Q14-05 Surface 重建|窗口失效]] · [[Q14-12 硬件解码与回退|选择解码器]] · [[从六个色块到一段手机录像|接着练预览与录制]] · [[技术面试题库]]
