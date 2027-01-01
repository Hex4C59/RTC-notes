---
tags: [rtc/learning, rtc/tutorial, rtc/project, rtc/cpp, rtc/android]
type: learning-guide
status: growing
---

# StreamPlaySDK 源码第一课，播放状态、JNI 与缓冲恢复

StreamPlaySDK 同时包含 Android Java 层和 C++ 播放核心。用户看到的是 `LivePlayer` 的状态，真正的网络读取、缓冲、解码和恢复分散在多个线程与模块中。

## 源码入口

1. `sdk/src/main/java/io/github/hex4c59/streamplay/LivePlayer.java`
2. `sdk/src/main/java/io/github/hex4c59/streamplay/LiveJob.java`
3. `sdk/src/main/cpp/core/playback_session.hpp`
4. `sdk/src/main/cpp/core/live_buffer.hpp` 与 `live_buffer.cpp`
5. `sdk/src/main/cpp/jni/live_jni.cpp`
6. `tests/playback_session_test.cpp`、`tests/live_buffer_test.cpp` 和 Android 生命周期测试

## 一、公共状态和后台任务

`LivePlayer` 的公共状态包括 `IDLE`、`CONNECTING`、`BUFFERING`、`PLAYING`、`RETRYING`、`STOPPING`、`ERROR` 和 `CLOSED`。

公共操作要求在主线程执行。`play` 检查 Surface 和地址，创建 `LiveJob`，再启动后台线程。`stop` 只发出取消请求并进入停止状态，真正清理由后台任务完成后通知 owner。

这说明“调用 stop 返回”与“解码器、音频和网络线程都退出”是两个时间点。

## 二、`LiveJob` 的一次播放尝试

`LiveJob.run` 保存当前 worker 线程，循环执行播放尝试，并根据失败原因决定是否重试。

一次尝试内部大致是：

```text
创建 LiveCore
  ↓
启动 HTTP reader
  ↓
创建视频解码器、音频解码器和音频输出
  ↓
读取当前 epoch
  ↓
向音频和视频管线补数据
  ↓
检查取消、Surface、静默超时和 epoch 变化
  ↓
reader 结束或发生失败
  ↓
断开输入、等待 reader 退出、写入最终统计
```

音频补充次数有上限，防止一次视频循环长期占用线程。取消时还要唤醒可能在等待的 worker，不能只修改一个布尔值。

## 三、epoch 怎样阻止旧播放继续交付

`PlaybackSession` 只允许 owner 线程修改状态。每次 `start` 产生新的 generation。事件带着 generation 到达时，旧 generation 会被拒绝。

```text
idle --start--> starting --first_frame--> playing
starting/playing --stop--> cleanup
playing --ended/error--> cleanup
cleanup --cleaned--> idle
```

旧回调即使在后台线程中晚到，也不能把已经停止的播放重新变成 `PLAYING`。这类检查解决的是生命周期竞态，不是网络丢包。

## 四、`LiveBuffer` 的容量和恢复

`LiveBuffer` 使用视频和音频两个队列，并记录字节数、队列跨度、最后时间戳和丢弃数量。限制同时包括包数量、字节数和时间跨度。

视频队列有一个重要条件。已播放过的流如果遇到新的关键帧候选，`rescue` 可以丢掉旧的非必要数据，保留从关键帧开始的依赖链和对应音频，再通过 reset 重新追赶。

`ResetReason` 区分配置变化、跳转、超限、加入、过期和关键帧追赶。不同原因会决定是否保留已有媒体，不能把所有 reset 都当成同一种清空。

## 五、Java、JNI 和 C++ 的边界

Java 层负责 Android 主线程状态、Surface、监听器和公开错误。JNI 层把 Java 调用转换成 C++ 核心对象的操作。C++ 层负责缓冲、时间、码流和解码相关状态。

读 JNI 时逐个记录：

- Java 对象何时创建和销毁。
- native 指针由谁保存。
- Java 回调从哪个线程发出。
- Surface 失效后谁先停止提交。
- close 之后是否还允许监听器收到事件。

## 对应测试

- `tests/playback_session_test.cpp` 验证 generation 和状态迁移。
- `tests/live_buffer_test.cpp` 验证队列上限、丢弃、关键帧恢复和时间跨度。
- `demo/src/androidTest/.../LiveLifecycleTest.java` 验证开始、停止、重建和关闭。
- `LiveRecoveryTest.java` 验证中断后的恢复行为。

## 独立练习

1. 画出 `play`、首次出帧、`stop`、清理完成四个事件的线程位置。
2. 找到一个旧 generation 被拒绝的测试，解释它防止的错误。
3. 将视频队列字节上限临时减小，在副本中观察哪种 `ResetReason` 出现。
4. 写出 Surface 在播放中失效时的最早可观测错误和最终状态。

下一步回到 [[10-课程/岗位与面试/岗位实战/下一阶段技术优化路线|下一阶段技术优化路线]]，阅读 LumenPlay 的 Qt 播放器与 FFmpeg 管线。
