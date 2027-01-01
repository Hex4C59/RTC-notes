---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q14-02 Media Foundation 与变换

**面试官通常会怎么问**　在 Windows 读一个 H.264 文件，要求输出未压缩视频。一次读取成功却没拿到图，能判定读完了吗？自己驱动解码器时，一个输入总能换一张输出吗？

> [!answer]- 30 秒口述
> 先看返回状态，再看事件标志和样本指针。成功也可能只报告时间间隙或格式变化，看到流结束标志才按结束处理。读文件可让 Source Reader 组织解码。自己驱动同步变换时，按它能否收输入、是否还有输出来推进，最后还要取完尾帧。

> [!example]- 从例子看原理
> 剪辑工具要从文件生成缩略图。应用向 Windows Media Foundation 请求一条视频流，并协商可支持的像素格式。Source Reader 帮忙从文件取得数据并按配置安排转换。它给应用的一个样本叫 `IMFSample`，里面可以有一个或多个存放媒体数据的缓冲区。
>
> 同步 `ReadSample` 先检查 `HRESULT`，再处理 `ENDOFSTREAM`、`CURRENTMEDIATYPECHANGED`、`STREAMTICK` 等标志。后两种分别提示当前输出类型改变、时间线上有空隙。不要解引用空样本。较底层的媒体变换组件简称 MFT。对已协商的常规同步 MFT，`ProcessInput` 报 `MF_E_NOTACCEPTING` 时保留未收下的样本，先尝试取输出。`ProcessOutput` 报 `MF_E_TRANSFORM_NEED_MORE_INPUT` 表示当前取不到更多输出。输出类型变化先重谈类型和缓冲要求。正常收尾按接口发送输入结束与排空消息，再取剩余结果。
>
> **容易答错的地方**　“读到 50 个样本就证明画面对了”遗漏了内容和时间。锁定二维缓冲取得的行距按字节计算，甚至可能为负，要以第一条显示行的起点和有符号行距逐行访问。
>
> **考察点**　分清负责读文件的上层接口和执行一次媒体处理的组件，能解释空结果、格式变化与尾帧。
>
> [Microsoft · 用 Source Reader 处理数据](https://learn.microsoft.com/zh-cn/windows/win32/medfound/processing-media-data-with-the-source-reader) · [Microsoft · ReadSample](https://learn.microsoft.com/zh-cn/windows/win32/api/mfreadwrite/nf-mfreadwrite-imfsourcereader-readsample) · [Microsoft · 源读取标志](https://learn.microsoft.com/zh-cn/windows/win32/api/mfreadwrite/ne-mfreadwrite-mf_source_reader_flag) · [Microsoft · 基本 MFT 处理](https://learn.microsoft.com/zh-cn/windows/win32/medfound/basic-mft-processing-model) · [Microsoft · ProcessInput](https://learn.microsoft.com/zh-cn/windows/win32/api/mftransform/nf-mftransform-imftransform-processinput) · [Microsoft · ProcessOutput](https://learn.microsoft.com/zh-cn/windows/win32/api/mftransform/nf-mftransform-imftransform-processoutput) · [Microsoft · 异步 MFT](https://learn.microsoft.com/zh-cn/windows/win32/medfound/asynchronous-mfts) · [Microsoft · Lock2D](https://learn.microsoft.com/zh-cn/windows/win32/api/mfobjects/nf-mfobjects-imf2dbuffer-lock2d)

> [!experiment]- 动手验证
> 跑 [[Windows 文件读帧与声音缓冲#A 让系统解码一段你知道答案的视频|读帧对照]]。合成片宽 160，亮度每像素 1 字节。示例一次返回相邻两行起点相差 192 字节。按 160 读满 50 张，有 49 张的编号或闪光结果不符。改回系统返回的行距，编号应从 0 连到 49。检查同一台机器实际返回值。

> [!question]- 追问 1　间隔 400000，是多少毫秒？
> 这里的样本时间单位为 100 纳秒，间隔为 40 毫秒，相当于每秒 25 帧。首时间可以不为零，比较间距应先减去第一张的时间。

> [!question]- 追问 2　异步 MFT 也一直循环拉输出吗？
> 按异步事件推进。`METransformNeedInput` 通知送入，`METransformHaveOutput` 通知取出，排空还要等对应完成事件。应用使用的读取方式与内部组件是否异步要分别确认。

> [!question]- 追问 3　分辨率切换后画面斜了，怎么查？
> 记录改变前后的实际输出类型、裁剪范围、每面行距和缓冲容量。先暂停使用旧布局并清除旧的绘制任务。按新类型重建，再用四角不同的图和两种行距复测，把文件解出内容与屏幕显示分开验证。

## 换个条件独立答

读取成功，只有时间间隙标志，样本为空。下一次才给出新类型，随后给图。应在哪一步绘制，哪一步重新查看尺寸？

> [!answer]- 参考答案与掌握标准
> 先记录间隙并继续。收到新类型时查询当前类型并更新布局，有有效图且布局匹配后才送绘制。空结果本身不等于结束。
>
> **能独立答清**　能分别讲清上层读样本和同步变换的推进条件，指出一种空样本原因，并能用像素和时间检验结果。
>
> **答错回看**　[[Windows 上怎样交接声音和画面#先在文件里找到一张图|先在文件里找到一张图]] · [[Windows 文件读帧与声音缓冲#A 让系统解码一段你知道答案的视频|A 让系统解码一段你知道答案的视频]]

## 复习位置

服务端 P2 · 音视频与 RTC P1 · Go 后台 P2 · 桌面与移动 P0

[[14 Android、Windows、Qt 与跨平台音视频开发 选题|第 14 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
