---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q14-01 Windows 桌面采集

**面试官通常会怎么问**　Windows 远程桌面每次等 16 ms 取一张新图。静止时连续超时，切换显示模式时却报访问丢失。两种情况都要重建吗？拿到的图交给编码线程后，谁负责归还？

> [!answer]- 30 秒口述
> 等了 16 毫秒还没有新图，可以检查退出信号后继续等。显示模式改变使原采集对象失效，才按新配置重建。成功取到的桌面图是借来的。采集线程安排好向自有纹理的复制，归还桌面帧，下游只接管自己能保留的那份。

> [!example]- 从例子看原理
> 你把电脑桌面分享给同事。停在一张静止幻灯片时，对方可以继续看上一张。光标移动也可能产生更新，不代表幻灯片像素一定变了。Windows 的桌面复制接口按显示输出提供更新，显卡上存放一张图的数据对象叫纹理。
>
> DXGI 的 `AcquireNextFrame` 返回 `DXGI_ERROR_WAIT_TIMEOUT`，本次没借到帧。返回 `DXGI_ERROR_ACCESS_LOST`，要释放旧复制对象，重新枚举或确认目标输出再创建。成功后所有离开路径都要配对 `ReleaseFrame`，下次获取前归还。归还后不能再拿原表面安排新操作。`CopyResource` 可异步提交，目标还要满足格式和尺寸条件。跨设备或跨队列使用目标前按相应接口等待完成，编码器读完前也不能覆盖。
>
> **容易答错的地方**　“我多持有一个接口引用就能一直读桌面图”混淆了对象引用和桌面帧的使用期限。只释放引用也不能代替归还帧。
>
> **考察点**　能把没有新内容、采集对象失效和下游仍在读图分开处理。
>
> [Microsoft · 桌面复制 API](https://learn.microsoft.com/zh-cn/windows/win32/direct3ddxgi/desktop-dup-api) · [Microsoft · AcquireNextFrame](https://learn.microsoft.com/zh-cn/windows/win32/api/dxgi1_2/nf-dxgi1_2-idxgioutputduplication-acquirenextframe) · [Microsoft · ReleaseFrame](https://learn.microsoft.com/zh-cn/windows/win32/api/dxgi1_2/nf-dxgi1_2-idxgioutputduplication-releaseframe) · [Microsoft · CopyResource](https://learn.microsoft.com/zh-cn/windows/win32/api/d3d11/nf-d3d11-id3d11devicecontext-copyresource)

> [!experiment]- 动手验证
> 画两列。采集线程先超时两次，第三次成功取得 A，向空闲槽 B 排入复制，归还 A。编码线程在复制完成后读 B，结束时还 B。成功借帧次数与归还次数均为 1。再把第三步改成复制前发现格式错误，仍应归还 A。

> [!question]- 追问 1　只传变化的区域，移动窗口时怎么处理？
> 双方先有同一张完整旧图。先用旧内容处理移动矩形，再覆盖新绘制的脏矩形，也就是像素变化的区域。底图不一致时重建整图，还要按需单独处理光标和屏幕旋转。

> [!question]- 追问 2　编码器慢，两个槽都占用怎么办？
> 对低延迟桌面预览可以跳过本次提交，并计数。若按局部更新传输，要把漏掉的变化累积进去或重发完整图。把每次变化都排队会越看越晚。

> [!question]- 追问 3　拔掉第二块屏幕后同事一直看到旧图，先查什么？
> 查选中输出是否还存在、最后一次成功时间、超时和失效分别出现几次。先明确提示共享中断，避免把静止图当实时内容。按用户原先授权重新选定输出，复测热插拔和主动停止，不能静默改采另一块屏幕。

## 换个条件独立答

顺序为成功、超时、成功后编码队列满、访问丢失。最多需要归还几次桌面帧，何时重建？

> [!answer]- 参考答案与掌握标准
> 对两次成功分别归还一次，共两次。队列满也要归还。超时不归还也无需据此重建，访问丢失时重建复制对象并检查显示配置。
>
> **能独立答清**　能画清桌面帧和自有纹理各自的使用期限，说明超时、失效和队列满的处理，并保留共享范围。
>
> **答错回看**　[[采集与渲染#采集生命周期|采集生命周期]] · [[视频预处理与硬件渲染管线#GPU 同步和所有权|GPU 同步和所有权]]

## 复习位置

服务端 P2 · 音视频与 RTC P1 · Go 后台 P2 · 桌面与移动 P0

[[14 Android、Windows、Qt 与跨平台音视频开发 选题|第 14 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
