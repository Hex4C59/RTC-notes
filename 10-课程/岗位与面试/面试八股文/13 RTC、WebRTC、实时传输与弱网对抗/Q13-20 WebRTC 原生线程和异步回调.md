---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q13-20 WebRTC 原生线程和异步回调

**面试官通常会怎么问**　第 41 次通话已结束，用户在同一个窗口开了第 42 次。原生 WebRTC 的旧回调这时才投递到界面。对象还活着就能更新吗？怎样安排任务和关停？

> [!answer]- 30 秒口述
> 不能。窗口在用不代表结果还有效。收到通知先保存自己拥有的数据和通话编号，投到界面负责的队列。执行前再查窗口是否存在、编号是否仍然匹配。关停时先阻止新回调进入，作废旧任务，再让各自的线程释放资源。

> [!example]- 从例子看原理
> 用户点“再拨一次”。网络还可能送来上次候选地址的通知。后台把更新文字的动作排进界面队列，界面稍后才执行。这个顺序叫异步。任务队列能让一批普通任务依次执行，同一批任务未必始终使用同一条系统线程。
>
> 在 WebRTC 源码 `3710345e` 的 `ConnectionContext` 中，signaling 管会话控制，worker 处理一部分媒体工作，network 管网络。线程可以由外部传入，角色数不能直接当作线程总数。每个回调在哪儿执行要单独查。
>
> 沿 `OnTransportControllerCandidatesGathered` 到 `OnIceCandidate`，该版本将候选对象的临时指针交给观察者。需要稍后用就先取出所需字段。再看 `PendingTaskSafetyFlag`，有效性检查和失效要遵守同一执行序列的要求。旧标志作废后若把同一份又设为有效，旧队列里的动作也可能重新通过。
>
> **容易答错的地方**　弱引用能检查对象是否还在。页面复用时仍能拿到它。“加一把锁”也不能证明这次结果属于当前通话。
>
> **考察点**　说清任务在哪个执行序列上运行、谁拥有传来的数据，以及怎样防止旧结果动到新通话。
>
> [WebRTC 3710345e · connection_context.cc](https://raw.githubusercontent.com/webrtc-mirror/webrtc/3710345e71ad3a7c1f4ed4efef152fd4fc24869a/pc/connection_context.cc) · [WebRTC 3710345e · task_queue_base.h](https://raw.githubusercontent.com/webrtc-mirror/webrtc/3710345e71ad3a7c1f4ed4efef152fd4fc24869a/api/task_queue/task_queue_base.h) · [WebRTC 3710345e · peer_connection.cc](https://raw.githubusercontent.com/webrtc-mirror/webrtc/3710345e71ad3a7c1f4ed4efef152fd4fc24869a/pc/peer_connection.cc) · [WebRTC 3710345e · pending_task_safety_flag.h](https://raw.githubusercontent.com/webrtc-mirror/webrtc/3710345e71ad3a7c1f4ed4efef152fd4fc24869a/api/task_queue/pending_task_safety_flag.h) · [WebRTC 3710345e · 标记生效序列检查](https://raw.githubusercontent.com/webrtc-mirror/webrtc/3710345e71ad3a7c1f4ed4efef152fd4fc24869a/api/task_queue/pending_task_safety_flag.cc)

> [!experiment]- 动手验证
> 让后台把“显示 41”排好。保持页面存活，作废旧标志，开第 42 次。先试复用标志，再试给新通话单独一份，逐次检查页面里的编号。
>
> 从仓库根目录打开 [C++20 教学模型](../../../../labs/interview/callback_queue.cpp)。需要 Python 3 和支持 C++20 线程库的 g++。这是两个线程和一条手动交付的队列，能复现指定先后顺序，没有链接 WebRTC。
>
> ```sh
> python3 -B labs/interview/check_cpp.py callback_queue --repeat 40
> ```
>
> Windows 用 `python` 代替 `python3` 亦可。在 Linux 加 `--sanitize` 可同时检查越界与部分未定义行为。先读 `publish`。后台只把函数放进队列，不等界面。主线程等这次短投递完成，稍后才调用 `deliver`。不要照搬这里为了演示顺序写的同步等待到界面线程。
>
> | 输出 | 谁看到了什么 |
> | --- | --- |
> | `reuse 41` | 同一个标志重新生效，旧结果进入了仍然存活的页面 |
> | `dropped 0` | 作废旧标志，换一份新标志，旧结果没改初值 |
> | `accepted 42` | 当前结果能正常到达 |
> | `expired 1` | 最后一个强引用先释放，回调拿不到页面 |
>
> 复制源码到自己的练习目录，只把 `separate->active = false` 改成 `true`。原命令追加 `--file` 和副本路径。这次第二行变成 `dropped 41`，检查应失败。恢复后再试。

> [!question]- 追问 1　换新标志就能随便跨线程读吗？
> 不行。若一边更换存放标志的指针，另一边正取它来投递，要同步。可以在负责发起请求的序列先给每次请求保存自己的那一份。生效检查留在约定的序列做。

> [!question]- 追问 2　后台正在等界面执行，界面能同步等后台退出吗？
> 相互等待会卡住。先断开新来源，让后台停止并异步通知，再在不会等自己的位置等待后台收尾。别持有队列锁执行外部回调。

> [!question]- 追问 3　线上快速挂断重拨偶尔显示旧状态，如何验证？
> 只记通话编号、回调类型、投递和执行时刻，避免记录候选地址。先屏蔽旧编号更新，核对旧资源仍能归还。反复延迟旧回调并销毁、复用窗口，要求旧结果被拒、新结果能到且退出有界。

## 换个条件独立答

旧结果在投递时编号正确。直到入队后才挂断重拨。只在投递前比较一次能拦住吗？

> [!answer]- 参考答案与掌握标准
> 不能。让最终修改状态的动作在负责界面的同一序列里再比较编号，再决定是否写入。还要把任务携带的旧资源释放掉。
>
> **能独立答清**　能画出投递、重拨、执行三个时刻，分开说明借用数据、对象寿命和业务有效期，并指出一种会造成相互等待的退出顺序。
>
> **答错回看**　[[Native WebRTC 线程模型#对象所有权与异步寿命|对象所有权与异步寿命]] · [[Native WebRTC 固定源码与线程测试入口#第五步：逐步解释这一个测试|第五步：逐步解释这一个测试]]

## 复习位置

服务端 P1 · 音视频与 RTC P0 · Go 后台 P2 · 桌面与移动 P0

[[13 RTC、WebRTC、实时传输与弱网对抗 选题|第 13 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
