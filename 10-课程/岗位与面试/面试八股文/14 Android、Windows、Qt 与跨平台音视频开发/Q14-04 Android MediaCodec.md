---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q14-04 Android MediaCodec

**面试官通常会怎么问**　Android 手机从一段只有 H.264 视频的 MP4 读完最后一个压缩样本，马上关闭 MediaCodec 会少几张图。怎样把数据送进去，再把尾帧取完？交给窗口的次数等于实际显示次数吗？

> [!answer]- 30 秒口述
> 文件读完只表示没有新输入。给解码器送入结束标志，继续取输出。最后一个输出也可能带图，要先处理再归还，看到输出结束才能正常收尾。交给窗口只是请求显示，接收方可能只取最新图，还要单独看它实际取走和显示了多少。

> [!example]- 从例子看原理
> 手机从文件里取出压缩过的画面交给解码器。MediaExtractor 负责选轨道、读样本，MediaCodec 在这里把压缩内容还原成图，Surface 是接收图的目标。解码器为了按观看顺序交图，可能还留着最后几张。
>
> 以 Android 15 同步字节输入为例。按轨道格式配置并启动。用 `dequeueInputBuffer` 借一个输入槽，写入一个完整压缩样本，把实际长度和显示时间一起交还。显示时间用微秒。读完后可提交长度为零、带 `BUFFER_FLAG_END_OF_STREAM` 的输入。之后只取输出。取到非负索引才持有槽，格式变化就读取新尺寸，暂时无结果就稍后再试。正常结束要看输出标志，最后一次可以有内容，也可以是空标记。对有效的输出索引调用一次 `releaseOutputBuffer`，传给 Surface 时按内容和播放计划决定是否绘制。
>
> **容易答错的地方**　“发了结束标志就关闭”只处理了输入端。还有一种错误是先看到输出结束就跳出，漏掉同一个输出上带的最后一张图，甚至没归还它。
>
> **考察点**　能分别判断文件读完、解码器输出结束、交给目标与用户看到画面。
>
> [Android · MediaCodec](https://developer.android.google.cn/reference/android/media/MediaCodec?hl=zh-cn) · [Android · MediaCodec · dequeueInputBuffer](https://developer.android.google.cn/reference/android/media/MediaCodec?hl=zh-cn#dequeueInputBuffer(long)) · [Android · MediaCodec · flush](https://developer.android.google.cn/reference/android/media/MediaCodec?hl=zh-cn#flush()) · [Android · ImageReader](https://developer.android.google.cn/reference/android/media/ImageReader?hl=zh-cn)

> [!experiment]- 动手验证
> 读 [提交循环](../../../../labs/endpoints/android/sdk/FileToSurface.java) 和 [独立接收端](../../../../labs/interview/android/SubmitCheck.java)。示例一轮在 API 35 模拟器提交 50 张，接收端用 `acquireLatestImage` 拿到 46 张。该调用能跳过较旧的图，次数随调度而变。这里没有物理屏幕测量，不能据此报告丢了四帧网络包。

> [!question]- 追问 1　连续两次等 5000 微秒都没拿到输出，要当成坏流吗？
> 先检查有没有送够输入、是否占着旧输出、接收端是否仍在取、格式事件是否已处理。单次等待时间只限制这次调用。另设总的无进展时限，区分取消与异常。

> [!question]- 追问 2　改成异步回调后，定位进度调用 flush，还能继续用原来的槽号吗？
> 不能。刷新使以前的槽号失效，已经排队的旧回调也可能到达。异步模式刷新后需再次调用 `start` 恢复。不要同时用同步取槽方法，先隔离旧回调再接收新一轮。

> [!question]- 追问 3　用户跳到片尾，时长走完但最后画面没变怎么查？
> 对同一轮定位，依次记最后输入时间、输出图和结束标志、是否选择绘制、接收时间。先避免提前销毁接收端。用最后一张带编号的短片，分别复测正常结束和主动取消。

## 换个条件独立答

返回三次结果，依次为暂不可用、一张正常图、一张同时带结束标志的有效图。按尽快交图且没有取消的要求，交几张、归还几个槽？

> [!answer]- 参考答案与掌握标准
> 交两张，归还两个有效输出槽。第一次没有取到槽。第三次处理有效内容并归还之后才结束。
>
> **能独立答清**　能按顺序标出两端的结束标志，识别无索引与空结束槽的差别，并说清提交、接收和屏幕显示各自的证据。
>
> **答错回看**　[[Android 的一次播放怎样安全结束#一张图从文件到目标分几步|一张图从文件到目标分几步]] · [[同一段视频在 Android 上交了几张图#两步复现|两步复现]] · [[手机切房与旧回调实验#按岗选做，编译真实接口|按岗选做，编译真实接口]]

## 复习位置

服务端 P2 · 音视频与 RTC P0 · Go 后台 P2 · 桌面与移动 P0

[[14 Android、Windows、Qt 与跨平台音视频开发 选题|第 14 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
