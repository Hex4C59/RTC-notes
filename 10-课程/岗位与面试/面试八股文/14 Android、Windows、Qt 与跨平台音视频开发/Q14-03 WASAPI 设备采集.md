---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q14-03 WASAPI 设备采集

**面试官通常会怎么问**　在 Windows 上，会议要录本人的发言，演示时还想分享电脑正在播放的声音。这两路从哪儿取？采集回调拿到 480 帧却全是静音，要删掉这包吗？

> [!answer]- 30 秒口述
> 发言从选定的麦克风采集，分享电脑声音可在用户授权的播放设备上开共享模式环回。两路分开计时。若设备明确标了静音，这段时间仍然存在。每秒 48000 帧时，480 帧就是 10 毫秒，按该时长处理后归还整包。

> [!example]- 从例子看原理
> 主持人戴着耳机说话。麦克风接收他的声音，耳机播放演示片。Windows 用一个音频端点代表一个采集或播放目标。WASAPI 是应用和这些端点交换音频的接口。环回采集读取某个播放端点的混音，可能包含不想分享的声音，要核对录制范围，避免把远端发言又发回去。
>
> 用 `IAudioClient` 按协商格式初始化。收到可读通知后，从 `IAudioCaptureClient` 逐包取到当前没有数据为止。`GetBuffer` 成功取得非空包后，在同一线程处理并配对 `ReleaseBuffer`。读完传整包帧数，一帧都没取才传 0。`SILENT` 标志表示忽略数据值，按该格式产生静音。连续性中断和时间戳不可信另看各自标志。不要把借来的指针传出去让后台随时读。
>
> **容易答错的地方**　“有 480 帧就一定有说话声”不成立。设备可送静音，也可能只是有环境声。是否有人说话与业务是否允许发言还要另外判断。
>
> **考察点**　能选择正确的音频设备，解释帧数、静音标志、缓冲归还和设备切换。
>
> [Microsoft · 音频采集](https://learn.microsoft.com/zh-cn/windows/win32/coreaudio/capturing-a-stream) · [Microsoft · IAudioCaptureClient GetBuffer](https://learn.microsoft.com/zh-cn/windows/win32/api/audioclient/nf-audioclient-iaudiocaptureclient-getbuffer) · [Microsoft · IAudioCaptureClient ReleaseBuffer](https://learn.microsoft.com/zh-cn/windows/win32/api/audioclient/nf-audioclient-iaudiocaptureclient-releasebuffer) · [Microsoft · 音频缓冲标记](https://learn.microsoft.com/zh-cn/windows/win32/api/audioclient/ne-audioclient-_audclnt_bufferflags) · [Microsoft · 环回录音](https://learn.microsoft.com/zh-cn/windows/win32/coreaudio/loopback-recording) · [Microsoft · 设备失效处理](https://learn.microsoft.com/zh-cn/windows/win32/coreaudio/recovering-from-an-invalid-device-error) · [Microsoft · 默认设备改变](https://learn.microsoft.com/zh-cn/windows/win32/api/mmdeviceapi/nf-mmdeviceapi-immnotificationclient-ondefaultdevicechanged)

> [!experiment]- 动手验证
> 设输入是紧密排列的有符号 16 位双声道，480 帧占 `480 × 2 × 2 = 1920` 字节。依次收到正常 480、静音 480、暂无数据、正常 480。应累计 1440 帧即 30 毫秒。分别记下静音帧与实际送进编码器的帧。另做声音缓冲练习区分播放侧补零。

> [!question]- 追问 1　编码器每次只收 320 帧，能直接归还 320 吗？
> 这一包有 480 帧时不能这样归还。复制到应用自己的有界缓冲，再完整归还。先交 320，留下 160 与下一包拼接，并维护第一帧对应的时间。

> [!question]- 追问 2　换了默认耳机，必须跟着切吗？
> 先问产品约定。跟随默认端点时响应相应角色的变化。用户固定选了某一设备时，默认变化不代表原设备已失效。原设备失效则停旧流、释放、按选择策略重新协商。

> [!question]- 追问 3　拔耳机后别人突然听到了电脑里的私人声音，怎么处理？
> 先停发相关音轨。查端点标识、方向、用户授权、是否误开环回和切换记录。恢复时单独核对每一路的采集来源。用两种可分辨的合成信号验证，禁止在未授权时自动扩大分享范围。

## 换个条件独立答

现在只有单声道，每秒 16000 帧。收到 320 帧静音，随后设备失效。应记多久，能继续使用旧缓冲吗？

> [!answer]- 参考答案与掌握标准
> 记 20 毫秒静音。成功借到的非空包在有效期内按约归还，处理失效后结束旧流。新流重新确认采样率和声道，不能继续使用旧指针。
>
> **能独立答清**　能算对帧数、字节与时长，分清静音、暂无数据和失效，并说明麦克风与播放环回各自能收到什么。
>
> **答错回看**　[[音频路由与设备热插拔#工作流程|工作流程]] · [[Windows 上怎样交接声音和画面#为什么换耳机后会忽快忽慢|为什么换耳机后会忽快忽慢]] · [[Windows 文件读帧与声音缓冲#B 写一个分得清补静音和真正播放的程序|B 写一个分得清补静音和真正播放的程序]]

## 复习位置

服务端 P2 · 音视频与 RTC P1 · Go 后台 P2 · 桌面与移动 P0

[[14 Android、Windows、Qt 与跨平台音视频开发 选题|第 14 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
