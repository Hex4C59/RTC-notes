---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q14-05 Surface 重建

**面试官通常会怎么问**　手机旋转，旧的 SurfaceView 将被销毁。解码线程刚检查过 Surface 仍可用。主线程发一条“停止绘制”消息就从销毁回调返回，安全吗？新窗口会复用同一个视频。

> [!answer]- 30 秒口述
> 发出停止消息还不够。旧窗口销毁的回调返回前，要确保绘制线程已经不再碰它。先禁止提交旧任务，再让持有它的线程停用并确认。新窗口分配新编号，延迟到达的旧消息不能借用新目标。

> [!example]- 从例子看原理
> 播放页里，SurfaceView 提供一个单独的画面区域。系统在可绘制时交给你 Surface，准备收回时通过 `surfaceDestroyed` 通知。假设第 10 毫秒解码线程看见目标可用，第 11 毫秒主线程返回销毁回调，第 12 毫秒解码线程才提交。这条时间线里，第一次检查是真的，最后一次提交还是太晚。
>
> `SurfaceHolder.Callback` 规定，直接访问表面的绘制线程在此回调返回前必须停止接触它。让一个线程顺序管理配置、提交和停用。关闭先阻止新任务进入，唤醒等待者，排除执行中的旧提交并解除旧目标绑定，再确认。不要让工作线程反过来同步等待正在等它的界面线程。系统借给应用的表面和应用自行创建的对象按各自所有权释放。
>
> **容易答错的地方**　“拿锁读一下 `isValid()` 就安全”只保护了那次检查。若销毁流程和提交使用不同的同步关系，解锁到真正使用之间仍能失效。
>
> **考察点**　能处理检查与使用之间的竞态，把关闭请求、停止访问、完成回收分开。
>
> [Android · SurfaceHolder.Callback · surfaceDestroyed](https://developer.android.google.cn/reference/android/view/SurfaceHolder.Callback?hl=zh-cn#surfaceDestroyed(android.view.SurfaceHolder)) · [Android · Surface](https://developer.android.google.cn/reference/android/view/Surface?hl=zh-cn) · [Android · SurfaceView](https://developer.android.google.cn/reference/android/view/SurfaceView?hl=zh-cn) · [Android · MediaCodec · flush](https://developer.android.google.cn/reference/android/media/MediaCodec?hl=zh-cn#flush()) · [AOSP Android 15 · SurfaceHolder.java](https://raw.githubusercontent.com/aosp-mirror/platform_frameworks_base/android-15.0.0_r1/core/java/android/view/SurfaceHolder.java)

> [!experiment]- 动手验证
> 画出播放 7、窗口 20 的最后一次提交，把销毁确认插在它之后。新窗口 21 已经出现时，手动放行一条标有 20 的延迟任务。观察旧任务被拒绝，新目标提交计数不变。用 [[手机切房与旧回调实验#让回调稳定地晚到|晚到回调实验]] 控制顺序，再单独核对实际窗口销毁时是否有停用确认。

> [!question]- 追问 1　设了 200 毫秒等待上限就能返回吗？
> 超时只能证明没有按期收到确认。让提交不依赖无限网络读取或主线程回调，提前发取消并保留可唤醒的等待。超时应触发诊断和安全停用，不能把仍有人使用的目标当作已收回。

> [!question]- 追问 2　能直接把解码器输出改到新表面吗？
> Android API 23 起有 `setOutputSurface`。要满足原来已配置表面输出、新旧用途兼容等要求，还要处理组件失败。确认切换完成后才结束旧目标使用。无法切换时按原轨道参数重建并从可解位置恢复。

> [!question]- 追问 3　旋转后偶尔黑屏，怎样区分没拿到图和送错窗口？
> 同时记录窗口创建与销毁编号、解码输出时间、提交目标与接收记录。旧编号仍有新提交时先停旧链路。再反复旋转并切后台，验证没有旧提交，首张新图能进入新目标，关闭没有互等。

## 换个条件独立答

新窗口已绑定，旧窗口的销毁通知此时才由应用队列送达。能按“当前窗口”停止吗？

> [!answer]- 参考答案与掌握标准
> 按通知携带的旧目标和实例编号收尾，不能停止当前新目标。若真正的系统销毁回调早已返回却还留有旧访问，说明原先的停用时序也必须修复。
>
> **能独立答清**　能给出检查有效却仍出错的三步时序，明确回调返回前必须完成的动作，并避免两个线程互等。
>
> **答错回看**　[[Android 的一次播放怎样安全结束#窗口关闭为什么不等于停机完成|窗口关闭为什么不等于停机完成]] · [[跟一次手机播放器的输出回调#怎样稳定地制造一个晚到的回调|怎样稳定地制造一个晚到的回调]]

## 复习位置

服务端 P2 · 音视频与 RTC P0 · Go 后台 P2 · 桌面与移动 P0

[[14 Android、Windows、Qt 与跨平台音视频开发 选题|第 14 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
