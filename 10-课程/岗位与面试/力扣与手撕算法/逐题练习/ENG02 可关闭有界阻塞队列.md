---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# ENG02 · 可关闭有界阻塞队列

中等 · 自编题 · 难度为教学估计 · 自编练习

## 先读问题

实现有界阻塞队列，队列满时 push 等待，空时 pop 等待，close 后唤醒所有等待者并拒绝新数据。

**数据范围**　多个线程共享，close 之后 push 失败，已存数据可先被取完。

**自己手算**　容量 1 放入 4，取出 4，关闭后再取为空。

## 独立思考

先把四个词翻成动作。`mutex` 是一把互斥锁，同一时刻只让一个线程读写队列。`condition_variable` 是等待通知的门铃。`wait_for` 会暂时释放锁并等待，醒来后重新拿锁。谓词是“现在能不能继续”的检查，必须在醒来后再次判断。

```algo-demo
ENG02
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/ENG02.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 锁住状态

> [!hint]- 提示二　上一步能留下什么
> 等待 closed 或有空间

> [!hint]- 提示三　下一步怎么改
> 入队并通知 pop 等待 closed 或非空

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[关闭队列时怎样唤醒等待者]]。
>
> **从头算一遍**
>
> 容量为 1，初始队列为空。生产者放入 4 后，队列满。消费者取出 4，队列又空。若消费者正在空队列上等待，此时 `close()` 设置关闭标志并通知它，消费者醒来后看到“已关闭且队列为空”，返回空值而不是继续等待。
>
> **找出可以省掉的工作**
>
> 不能用忙等反复检查，也不能只 `sleep` 一段时间。锁保护队列和 `closed`，条件变量负责在状态变化时唤醒。`wait_for(lock, time, predicate)` 内部会处理虚假唤醒，醒来后仍必须重新检查谓词。
>
> **一轮一轮地看**
>
> | 时刻 | 队列 | 线程动作 | 条件 |
> |---|---|---|---|
> | t0 | `[]` | 消费者调用 pop | `closed=false && empty`，等待 |
> | t1 | `[4]` | 生产者 push 并通知 | 消费者醒来，队列非空 |
> | t2 | `[]` | 消费者取出 4 并通知 | 生产者可以继续写 |
> | t3 | `[]` | close 设置 `closed=true` 并广播 | 等待者醒来，若队列空则返回空 |
> **为什么能得到答案**
>
> 所有共享状态都在同一把锁保护，close 使等待者有确定出口。
>
> **耗时和占用**
>
> 单次操作 O(1)，空间 O(capacity)，等待时间由调度决定。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `queue` 保存尚未消费的元素，`capacity` 限制它的长度。
> - `mutex` 保护 `queue` 和 `closed`，每次检查与修改必须在锁内。
> - `condition` 在队列有空间、有元素或关闭时唤醒等待者。
> - `closed` 只表示不再接受新元素，已在队列中的元素仍可被取走。
>
> **先写骨架**
>
> 先写 `push` 的谓词 `closed || queue.size() < capacity`，再写 `pop` 的谓词 `closed || !queue.empty()`。关闭时设置标志并 `notify_all`，让生产者和消费者都有出口。
> **逐行核对关键动作**
>
> 1. 锁定
> 2. wait_for 谓词
> 3. 入队或出队
> 4. notify
> 5. close

> [!answer]- 手写接口　查看完整代码
> ```cpp
> #include <chrono>
> #include <condition_variable>
> #include <deque>
> #include <mutex>
> #include <optional>
>
> template <class T>
> class CloseableBlockingQueue {
>     std::deque<T> queue;
>     std::size_t capacity;
>     bool closed = false;
>     mutable std::mutex mutex;
>     std::condition_variable condition;
>
> public:
>     explicit CloseableBlockingQueue(std::size_t maxSize) : capacity(maxSize) {}
>
>     bool push(T value, std::chrono::milliseconds waitTime) {
>         std::unique_lock<std::mutex> lock(mutex);
>         bool ready = condition.wait_for(lock, waitTime, [&] {
>             return closed || queue.size() < capacity;
>         });
>         if (!ready || closed) return false;
>         queue.push_back(std::move(value));
>         condition.notify_all();
>         return true;
>     }
>
>     std::optional<T> pop(std::chrono::milliseconds waitTime) {
>         std::unique_lock<std::mutex> lock(mutex);
>         bool ready = condition.wait_for(lock, waitTime, [&] {
>             return closed || !queue.empty();
>         });
>         if (!ready || queue.empty()) return std::nullopt;
>         T value = std::move(queue.front());
>         queue.pop_front();
>         condition.notify_all();
>         return value;
>     }
>
>     void close() {
>         std::lock_guard<std::mutex> lock(mutex);
>         closed = true;
>         condition.notify_all();
>     }
>
>     bool isClosed() const {
>         std::lock_guard<std::mutex> lock(mutex);
>         return closed;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/ENG02.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/ENG02.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <chrono>
> #include <condition_variable>
> #include <deque>
> #include <mutex>
> #include <optional>
>
> template <class T>
> class CloseableBlockingQueue {
>     std::deque<T> queue;
>     std::size_t capacity;
>     bool closed = false;
>     mutable std::mutex mutex;
>     std::condition_variable condition;
>
> public:
>     explicit CloseableBlockingQueue(std::size_t maxSize) : capacity(maxSize) {}
>
>     bool push(T value, std::chrono::milliseconds waitTime) {
>         std::unique_lock<std::mutex> lock(mutex);
>         bool ready = condition.wait_for(lock, waitTime, [&] {
>             return closed || queue.size() < capacity;
>         });
>         if (!ready || closed) return false;
>         queue.push_back(std::move(value));
>         condition.notify_all();
>         return true;
>     }
>
>     std::optional<T> pop(std::chrono::milliseconds waitTime) {
>         std::unique_lock<std::mutex> lock(mutex);
>         bool ready = condition.wait_for(lock, waitTime, [&] {
>             return closed || !queue.empty();
>         });
>         if (!ready || queue.empty()) return std::nullopt;
>         T value = std::move(queue.front());
>         queue.pop_front();
>         condition.notify_all();
>         return value;
>     }
>
>     void close() {
>         std::lock_guard<std::mutex> lock(mutex);
>         closed = true;
>         condition.notify_all();
>     }
>
>     bool isClosed() const {
>         std::lock_guard<std::mutex> lock(mutex);
>         return closed;
>     }
> };
> #include <iostream>
> int main(){CloseableBlockingQueue<int> q(2);q.push(7,std::chrono::milliseconds(1));std::cout<<*q.pop(std::chrono::milliseconds(1))<<"\n";}
> ```
>
> 程序应输出以下内容。
>
> ```text
> 7
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py ENG02` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/ENG02.cpp)。当前独立测试用顺序调用验证 FIFO、超时和 `close` 行为，不能单独证明不同调度顺序下没有竞态。补并发测试时要使用固定 barrier 和有限超时，避免用无限等待把测试卡死。

> [!answer]- 复盘　先找出错的那一行
> **错法**　只在 `close()` 里改标志，不通知条件变量。
>
> 如果消费者已经在空队列上等待，它永远收不到状态变化。另一个错误是 close 后直接丢弃队列，导致已入队数据丢失。
>
> **写完按顺序自测**
>
> | 情况 | 预期 |
> |---|---|
> | 容量 1，push 4，再 pop | 取到 4 |
> | 空队列 pop 超时 | 返回空 |
> | 等待期间 close | 被唤醒并返回空 |
> | close 后 push | 失败 |
>
> **面试开场，约 30 秒**
>
> 我用一把 mutex 保护队列和关闭标志，用条件变量等待“有空间、非空或已关闭”。close 设置标志并广播，生产者和消费者都能退出。已在队列中的元素仍先取完。
>
> **追问一　为什么 wait_for 要传谓词？**
>
> 线程可能被无理由唤醒，所以醒来后必须重新检查条件。谓词还把 close 作为退出条件。
>
> **追问二　如何取消单个等待者？**
>
> 增加取消标志或 token，把它加入谓词，并在取消时通知等待者。
>
> **合上重写**　先画 `[] → [4] → [] → close` 的时序，再写两个 wait 谓词。
>
> 卡住先回看 [[关闭队列时怎样唤醒等待者]]。

## 换个条件再试

容量为 2，生产者连续写入 1、2、3，消费者只取一次，然后调用 close。请说明第三次 push、消费者和 close 的先后结果。

> [!hint]- 变式提示一
> 第三次 push 看到队列已满，会等待空间或超时。

> [!hint]- 变式提示二
> 消费者取出 1 后通知，第三次 push 才能写入 3。close 不会删除 2 或 3。

> [!answer]- 变式解答
> 队列先为 `[1,2]`。消费者取 1 后变为 `[2]` 并通知，push 3 成功，队列 `[2,3]`。close 后不能再 push，但两个元素仍可依次 pop，取空后再 pop 返回空。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/ENG01 固定容量字节环形缓冲区|ENG01 固定容量字节环形缓冲区]]。

方法对照 [[怎样想到并发与定时任务]] · [[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
