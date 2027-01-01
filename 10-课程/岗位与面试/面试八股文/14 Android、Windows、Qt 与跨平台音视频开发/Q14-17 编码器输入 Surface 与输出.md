---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q14-17 编码器输入 Surface 与输出

**面试官通常会怎么问**　手机录制 2 秒无声视频。应用已把 50 张图交给编码器的 Surface，却只写了 33 个 MP4 样本。可以马上关闭文件吗？还要从哪里取数据？

> [!answer]- 30 秒口述
> 还不能关。50 张是交进去的图，33 个是已经写出去的样本。通知编码器输入结束，再取到输出结束。最后一块如果带画面也先写进去。归还缓冲、结束文件封装后，重新解码检查 50 张编号和时间。

> [!example]- 从例子看原理
> 把一张图画进录像用的目标，和把它压缩成文件里的一条记录，是前后两步。Android 的 MediaCodec 在这里负责编码。输入 Surface 接受图。MediaMuxer 把压缩好的样本和时间写进 MP4。本题固定单路 H.264、每秒 25 张、无 B 帧，一张对应一个普通样本。
>
> 同步模式先配置编码器，指定 `COLOR_FormatSurface`，在启动前调 `createInputSurface()`。用 EGL 把绘图接到这个目标，提交前用 `eglPresentationTimeANDROID` 设纳秒时间。每 40 毫秒一张，对应 40000000 纳秒。取到输出时 `presentationTimeUs` 用微秒，间隔是 40000。
>
> 边画边取输出。收到输出格式变化后，单轨文件用带配置的实际格式加轨并启动封装。带 `BUFFER_FLAG_CODEC_CONFIG` 的配置数据不当普通样本再写。按编码器交付次序处理有效数据，逐个归还输出槽。结束时用 `signalEndOfInputStream()`，继续读到输出结束标志。
>
> **容易答错的地方**　“渲染提交成功就等于文件已经写好”跳过了编码和封装。也别给这种 Surface 输入再申请普通的字节输入槽来送图。
>
> **考察点**　能连起画图、编码和封装，正确处理时间单位、格式通知、配置数据、背压与最后一个输出。
>
> [Android · 创建编码输入 Surface](https://developer.android.google.cn/reference/android/media/MediaCodec?hl=zh-cn#createInputSurface()) · [Android · 结束 Surface 输入](https://developer.android.google.cn/reference/android/media/MediaCodec?hl=zh-cn#signalEndOfInputStream()) · [Android · MediaMuxer](https://developer.android.google.cn/reference/android/media/MediaMuxer?hl=zh-cn) · [Khronos · EGL_ANDROID_presentation_time](https://raw.githubusercontent.com/KhronosGroup/EGL-Registry/main/extensions/ANDROID/EGL_ANDROID_presentation_time.txt) · [Khronos · EGL_ANDROID_recordable](https://raw.githubusercontent.com/KhronosGroup/EGL-Registry/main/extensions/ANDROID/EGL_ANDROID_recordable.txt)

> [!experiment]- 动手验证
> 按 [[从六个色块到一段手机录像#在隔离模拟器中复现|独立录像练习]] 跑一遍。对比 `input`、`beforeDrain` 和 `samples`。一次运行从 33 个补到 50 个，读回编号 0 到 49。故意只提交 49 张时，结束标志仍能正常出现，数量检查必须失败。

> [!question]- 追问 1　能不能先画完十分钟再读一次输出？
> 输出缓冲有限。应用一直不拿走，编码器可能不能继续处理输入，提交下一张也可能等待。要持续取走并及时归还，让写盘过慢能被观测和处理。

> [!question]- 追问 2　结束缓冲长度为 0，要补一张黑图吗？
> 不用。没有有效负载就只处理结束。另一个常见情况是最后一块既有数据又带结束标志。应先写有效数据，再结束。要专门指定末样本时长时另查封装器规则。

> [!question]- 追问 3　录制一会儿预览也卡住，先查什么？
> 按同一张图关联画图提交耗时、可用输出、写盘时间和剩余空间。先停止接收新图，限时收尾并提示失败，保护已有文件。把慢写从预览隔开，限制积压。复测慢盘、快速停止和再次开始，回读最后一张。

## 换个条件独立答

若输出间隔读成 40 微秒而期望 40 毫秒，恰好差多少倍，应优先核对什么？

> [!answer]- 参考答案与掌握标准
> 期望是 40000 微秒，实值只有千分之一。先核对是否把 40000 微秒直接交给要求纳秒的接口，再查每步的时间单位和转换位置。
>
> **能独立答清**　能列出从配置到关闭的调用顺序，算对三种时间单位，并用读回编号区分未取完输出和一开始就少送一张。
>
> **答错回看**　[[从六个色块到一段手机录像#从画图到最后一个输出|从画图到最后一个输出]] · [[视频预处理与硬件渲染管线#硬件编码/解码队列|硬件编码/解码队列]] · [[同一段视频在 Android 上交了几张图#怎么读结果|怎么读结果]]

## 复习位置

服务端 P2 · 音视频与 RTC P1 · Go 后台 P2 · 桌面与移动 P0

[[14 Android、Windows、Qt 与跨平台音视频开发 选题|第 14 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
