---
tags: [rtc/learning, rtc/tutorial, rtc/project, rtc/cpp]
type: learning-guide
status: growing
---

# StreamRelay 源码第一课，从启动到媒体缓存

主播用 RTMP 把一条直播送进 StreamRelay，观众再通过 HTTP-FLV 或 HLS 取得媒体。项目还提供一个带票据校验的 UDP RTP 转发入口。今天不试图读完整项目，只追四个问题。

1. 程序从哪里开始。
2. 网络线程怎样等待和被唤醒。
3. 为什么媒体缓存必须等到配置帧和关键帧。
4. RTC 发布者和订阅者怎样登记到同一条流。

本课依据本机 StreamRelay 工作树当前源码。项目源码变化后，先重新核对文件、函数和测试名称，再把新的阅读结论写入验证记录。

## 前置条件

- [[10-课程/工程基础/开发基础/C++ 语法起步：从变量到线程安全队列]]
- [[10-课程/工程基础/开发基础/源码怎样变成正在运行的程序]]
- [[05-网络与传输协议/RTP]]、[[02-编解码与画质/GOP 与参考帧]]
- StreamRelay 项目自己的 `README.md`、`ARCHITECTURE.md` 和构建工具

先能解释 `struct`、成员函数、`std::optional`、互斥、线程和测试断言，再读本课的 C++ 文件。

## 一、先画真实数据方向

```text
OBS 或其他推流端
        │ RTMP
        ▼
StreamRelay Origin
        ├── 解析 RTMP、H.264 和 AAC
        ├── 保存配置帧和关键帧附近的 GOP
        ├── HTTP-FLV / HLS 发送给观众
        └── 可选 UDP RTP 发布与订阅
```

这里有三种不同对象。

- RTMP 是推流端进入服务器时使用的协议。
- H.264 和 AAC 是媒体编码格式。
- GOP 是一组依赖关系相连的视频图像，通常从关键帧开始。

不要把“收到 RTMP 连接”当成“观众已经拿到可播放画面”。中间还要经过解析、缓存、封装和发送。

## 二、从 `main.cpp` 找启动入口

文件位置是 `StreamRelay/src/main.cpp`。

### 先找 `main`

`main` 做的事情可以按顺序记录为：

1. 调用 `parse_cli` 读取命令行。
2. 把字符串参数转换成端口、地址、线程数和超时配置。
3. 根据配置创建媒体中心、HTTP-FLV、HLS、RTMP 和可选 RTC 对象。
4. 检查监听是否成功。
5. 输出 `READY`，进入服务循环。

### 为什么 `parse_cli` 重要

`parse_cli` 没有直接把字符串交给网络库。它会检查重复参数、缺失参数、范围和地址格式。`--listen` 还要求使用规范 IPv4 地址。

这带来一个工程结论。启动参数错误应该在程序真正监听端口前失败。否则服务可能只启动了一半，排查时会把配置错误误认为网络故障。

### 练习

不运行程序，先写出下列输入的预期结果。

| 输入 | 应关注的结果 |
| --- | --- |
| `--listen 127.0.0.1` | 合法的规范 IPv4 地址 |
| `--listen 127.1` | 被拒绝，原因是地址格式不规范 |
| 两次写 `--http-port` | 被拒绝，原因是重复选项 |
| `--workers 0` | 被拒绝，原因是超出允许范围 |

再打开 `main.cpp` 的 `parse_cli`，为每一行答案找到对应判断。能找到判断位置，才算完成这一题。

## 三、`worker.cpp` 怎样等待网络事件

文件位置是 `StreamRelay/src/net/worker.cpp`。

### `epoll` 做什么

网络线程不能每次循环都挨个询问所有连接“你能读了吗”。`epoll` 让线程等待一组文件描述符中真正发生变化的对象。

### `eventfd` 为什么也放进等待集合

网络线程可能正在 `epoll_wait`。另一个线程如果要请求它关闭连接或处理发送任务，只修改一个普通变量还不够，网络线程可能继续睡眠。

`WorkerDispatch::notify` 通过 `eventfd_write` 写入唤醒计数，网络线程被唤醒后再读取待处理任务。`wake_pending` 用原子变量合并重复唤醒，避免许多线程同时写入无意义的唤醒通知。

### 读代码时画三条箭头

```text
业务线程 ──提交任务──► WorkerDispatch
WorkerDispatch ──eventfd──► epoll_wait
网络线程 ──读取任务──► 连接发送队列
```

这里的关键不是记住函数名，而是确认网络线程没有被业务线程同步等待。发送任务进入队列后，网络线程在合适的可写事件中推进偏移。一次 `send` 写不完时，剩余位置必须保留，不能从 0 重新发送。

### 练习

找到 `Worker::service` 和连接发送队列，回答下面问题。

1. 系统只写出一部分字节时，下一次从哪里继续。
2. 关闭请求到达时，谁负责真正关闭 socket。
3. 为什么不能让推流解析线程直接调用阻塞发送。

参考判断是保留每条连接自己的发送偏移，把关闭动作交给拥有 socket 的网络线程，避免一个慢观众阻塞其他观众。

## 四、`gop_cache.cpp` 为什么要等两类数据

文件位置是 `StreamRelay/src/media/gop_cache.cpp`。

### `is_ready` 的实际条件

当前实现要求视频配置已经存在，当前 GOP 有关键帧，并且 GOP 至少有一个包。只拿到普通视频包时，缓存仍然不能直接交给新观众。

原因分成两层。

- 配置帧告诉解码器怎样解释后续码流。
- 关键帧提供不依赖前面图像的解码起点。

缺少其中一项，新观众可能只收到无法解码的差分图像，表现为黑屏、花屏或一直等待。

### `push` 的状态变化

阅读 `GopCache::push` 时，在纸上记录四列。

| 输入包 | 修改的状态 | 是否可能变为 ready | 需要继续检查 |
| --- | --- | --- | --- |
| metadata | 元数据 | 通常不能单独完成 | 配置与关键帧 |
| video sequence header | 视频配置 | 可能补齐第一项 | 关键帧和数据包 |
| audio sequence header | 音频配置 | 不单独决定视频 ready | 音频播放条件 |
| IDR 关键帧 | 当前 GOP | 可能变为 ready | 是否已有配置 |
| 普通视频包 | 当前 GOP 内容 | 不能替代关键帧 | 参考关系和时序 |

`reset` 会清理元数据、配置和两个 GOP。配置发生变化时清理旧 GOP，是为了防止旧配置和新码流混用。

### 容量限制

`enforce_limits` 同时检查字节上限和时间跨度。只检查包数量会出错，因为关键帧和普通帧的字节大小可能差很多。

### 对应测试

打开 `StreamRelay/tests/media_test.cpp`，优先看这些测试。

- `AC05AC06ZeroCopySharedPayloadAndGopBoundaries`
- `AC09CacheByteAndDurationLimits`
- `AC10ConfigSwitchDiscontinuityRepublishAndOldGenIsolation`

每个测试先写出它保护的规则，再读断言。不要只记测试名字。

## 五、`rtc_server.cpp` 的发布和订阅登记

文件位置是 `StreamRelay/src/rtc/rtc_server.cpp`。

### `HELLO` 消息

RTC UDP 入口先接收文本形式的 `HELLO`，格式包含流键、票据和角色。角色只有 `publish` 和 `listen` 两类。

服务器先检查长度和格式，再根据角色要求的票据用途授权。成功返回 `HELLO_OK`，失败返回 `HELLO_DENIED` 或丢弃数据报。

### 发布者和订阅者的区别

- 发布者绑定某条流的当前发布端点。
- 订阅者加入这条流的监听集合。
- 发布者发送 RTP 后，服务器把包扇出给监听集合。
- RTCP 反馈必须命中同一条流和正确的发布者或订阅者关系。

### 重复和接管

相同地址、相同流键、相同票据和相同角色的重复 `HELLO` 应保持幂等。另一地址使用有效发布票据接管同一流时，旧发布端点被移除，流代次变化，旧端点不能继续发送。

### 对应测试

打开 `StreamRelay/tests/rtc_test.cpp`，按下面顺序阅读。

1. `HelloAuthFanoutAndRevoke`
2. `DuplicateHelloIsIdempotent`
3. `PublishConflictTakesOverGeneration`
4. `KeepalivePingIdleTimeoutSeparateFromTicketExpiry`
5. `RevokeDuringAuthorizeLeavesNoEndpoint`

这些测试分别覆盖授权、重复登记、接管、保活与撤权竞态。它们说明“收到 HELLO”只是入口动作，最终还要检查端点状态和转发结果。

## 六、一次源码阅读任务

在不修改主项目的副本中完成。

1. 画出 `main.cpp` 创建对象的顺序。
2. 给 `GopCache::is_ready` 写一句自己的定义。
3. 在 `rtc_test.cpp` 找一个重复 `HELLO` 断言，写出它防止的线上错误。
4. 选择一个测试，故意把自己的副本中的一个边界判断改宽，再运行该测试。
5. 保存编译命令、测试名称、失败输出、恢复修改后的通过输出。

不要把“测试通过”写成“整个服务正确”。本课只覆盖被选中的规则和测试条件。

## 学完后的验收

合上源码后，能够回答下面五个问题才进入下一课。

1. 为什么启动参数错误要在监听前失败。
2. `eventfd` 怎样让睡眠中的网络线程处理新任务。
3. 为什么新观众至少需要配置帧和关键帧起点。
4. 为什么发送队列要记录每个连接自己的偏移。
5. 为什么重复 `HELLO` 不能创建第二个相同端点。

下一步回到 [[10-课程/岗位与面试/岗位实战/下一阶段技术优化路线|下一阶段技术优化路线]]，继续 LiveMesh 的信令和房间状态源码阅读。
