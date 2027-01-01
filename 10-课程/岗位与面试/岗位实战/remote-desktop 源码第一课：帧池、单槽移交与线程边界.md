---
tags: [rtc/learning, rtc/tutorial, rtc/project, rtc/cpp, rtc/desktop]
type: learning-guide
status: growing
---

# remote-desktop 源码第一课，帧池、单槽移交与线程边界

远程桌面要把屏幕帧从采集端交给编码端，再经网络传给控制端。延迟预算要求采集线程不能为了等待编码而停住，因此项目采用预分配帧池和有限容量的移交结构。

## 源码入口

1. `docs/architecture/threading.md`
2. `src/capture/frame_publisher.h`、`frame_publisher.cpp`
3. `src/frame_handoff.cpp` 和对应头文件
4. `tests/unit/capture/frame_handoff_test.cpp`
5. `tests/unit/capture/frame_ownership_test.cpp`
6. `tests/unit/capture/frame_publisher_test.cpp`

## 一、线程清单先于代码

项目把 Capture、Encode、Network、Session、Input、Decode、UI 和 Writer 的职责写在架构文档中。先看线程边界，再看函数，避免把“能调用”误认为“允许调用”。

Capture 负责拿到屏幕帧并发布。它不做编码、网络 I/O、写盘或阻塞等待。Encode 从帧槽取走帧并编码。Network 负责收发和加密。UI 不读 socket，也不直接解码。

## 二、FramePool 的所有权

`FramePool` 在启动前预分配帧对象和像素缓冲。采集线程调用 `try_acquire_free`，没有空闲帧时立即返回。它不能等待，因为等待会把采集阻塞时间直接加到端到端延迟。

每个帧带引用计数。发布后，取用方可以增加引用。最后一个引用调用 `release` 时，帧回到池中。

```text
空闲池
  ↓ try_acquire_free
采集线程写入描述和像素
  ↓ publish
单槽等待编码线程取用
  ↓ add_ref / release
最后一个引用归还池
```

## 三、为什么使用版本号避免 ABA

空闲帧结构使用带版本号的原子头。线程取出一个索引后，另一个线程可能已经把同一个索引放回去。只有索引而没有版本号时，旧的比较交换可能误以为结构没有变化。

版本号随 CAS 成功递增，让“同一个索引再次出现”也能被识别成新的状态。

## 四、FrameSlot 的覆盖策略

`FrameSlot::publish` 只允许 Capture 调用，`try_acquire` 只允许 Encode 调用。新帧发布时，如果槽里还有未取走的旧帧，旧帧被释放。这个结构保存最新帧，不保存无限长的历史。

发布前会检查时间戳是否倒退、显示尺寸是否一致和像素缓冲是否足够。错误帧被释放并记录断言或错误结果，不能把坏帧交给编码器。

## 五、对应测试

- `frame_handoff_test.cpp` 检查槽的发布、取用、覆盖和关闭。
- `frame_ownership_test.cpp` 检查多方引用和最后一次释放。
- `frame_publisher_test.cpp` 检查采集失败、显示器变化、尺寸和格式错误。

阅读每个测试时写出“谁拥有帧”。如果只看到了裸指针，却没有写清引用和释放责任，说明还没有读懂。

## 独立练习

1. 说明池满时为什么返回跳过，而不是等待。
2. 删除副本中的时间戳倒退检查，写出可能发生的错误。
3. 让一个测试保留一份额外引用，观察池析构时为什么不能通过。
4. 画出 Capture、Encode 和 FramePool 的关闭顺序。

下一步回到 [[10-课程/岗位与面试/岗位实战/下一阶段技术优化路线|下一阶段技术优化路线]]，把这些线程和所有权规则用于综合项目验收。
