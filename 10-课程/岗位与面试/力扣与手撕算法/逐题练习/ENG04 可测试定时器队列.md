---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# ENG04 · 可测试定时器队列

中等 · 自编题 · 难度为教学估计 · 自编练习

## 先读问题

实现一个可测试定时器队列，安排到期时间，调用 runDue(now) 执行所有到期回调。

**数据范围**　时间由调用方注入，不能在算法内部读取系统时钟，便于确定性测试。

**自己手算**　安排 10ms 回调，在 now=9 不执行，在 now=10 执行一次。

## 独立思考

回调就是“到时间后要执行的一小段函数”。`std::function<void()>` 是一个可以保存这种无参数、无返回值函数的容器。把任务按 `due` 放进最小堆，堆顶就是最早到期的任务。`now` 由测试传入，不读取系统时钟。

```algo-demo
ENG04
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/ENG04.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 插入 due 和回调

> [!hint]- 提示二　上一步能留下什么
> runDue 检查堆顶

> [!hint]- 提示三　下一步怎么改
> 到期则弹出执行 未到期停止

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[关闭队列时怎样唤醒等待者]]。
>
> **从头算一遍**
>
> 安排任务 A 在 10 到期，任务 B 在 20 到期。
>
> **一轮一轮地看**
>
> | 操作 | 堆顶 | now | 执行结果 | 剩余堆 |
> |---|---|---:|---|---|
> | schedule A、B | A(10) | - | 尚未执行 | A(10), B(20) |
> | runDue(9) | A(10) | 9 | 10>9，停止 | A(10), B(20) |
> | runDue(10) | A(10) | 10 | 弹出并调用 A | B(20) |
> | runDue(15) | B(20) | 15 | 20>15，停止 | B(20) |
> | runDue(20) | B(20) | 20 | 弹出并调用 B | 空 |
>
> **找出可以省掉的工作**
>
> 每次扫描全部任务要 O(n)。最小堆只看最早任务，插入和弹出都是 O(log n)。回调执行本身的耗时不算入堆维护复杂度。
> **为什么能得到答案**
>
> 堆序保证时间顺序，注入 now 让测试不依赖真实睡眠。
>
> **耗时和占用**
>
> 插入 O(log n)，每个任务弹出 O(log n)，空间 O(n)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `due` 是任务的逻辑到期时间，不一定是毫秒，也可以是测试中的整数刻度。
> - `callback` 是到期后执行的函数对象。
> - `timers` 是按 `due` 从小到大取出的最小堆。`priority_queue` 默认把最大值放在 top，传入 `std::greater<Item>` 后比较方向反过来，因此最小 due 在 top。
> - `now` 是外部注入的当前时间，因此测试可以完全复现。
>
> **先写骨架**
>
> `schedule` 创建 id 并入堆。`runDue` 只要堆顶 `due <= now` 就弹出、执行、计数，遇到未到期任务立即停止。
> **逐行核对关键动作**
>
> 1. 安排
> 2. 查看堆顶
> 3. 执行到期任务
> 4. 继续或停止

> [!answer]- 手写接口　查看完整代码
> ```cpp
> #include <functional>
> #include <queue>
> #include <vector>
>
> class ManualTimerQueue {
>     struct Item {
>         long long due;
>         int id;
>         std::function<void()> callback;
>         bool operator>(const Item& other) const { return due > other.due; }
>     };
>
>     std::priority_queue<Item, std::vector<Item>, std::greater<Item>> timers;
>     int nextId = 1;
>
> public:
>     int schedule(long long due, std::function<void()> callback) {
>         int id = nextId++;
>         timers.push({due, id, std::move(callback)});
>         return id;
>     }
>
>     int runDue(long long now) {
>         int executed = 0;
>         while (!timers.empty() && timers.top().due <= now) {
>             Item item = timers.top();
>             timers.pop();
>             item.callback();
>             ++executed;
>         }
>         return executed;
>     }
>
>     std::size_t pending() const { return timers.size(); }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/ENG04.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/ENG04.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <functional>
> #include <queue>
> #include <vector>
>
> class ManualTimerQueue {
>     struct Item {
>         long long due;
>         int id;
>         std::function<void()> callback;
>         bool operator>(const Item& other) const { return due > other.due; }
>     };
>
>     std::priority_queue<Item, std::vector<Item>, std::greater<Item>> timers;
>     int nextId = 1;
>
> public:
>     int schedule(long long due, std::function<void()> callback) {
>         int id = nextId++;
>         timers.push({due, id, std::move(callback)});
>         return id;
>     }
>
>     int runDue(long long now) {
>         int executed = 0;
>         while (!timers.empty() && timers.top().due <= now) {
>             Item item = timers.top();
>             timers.pop();
>             item.callback();
>             ++executed;
>         }
>         return executed;
>     }
>
>     std::size_t pending() const { return timers.size(); }
> };
> #include <iostream>
> int main(){ManualTimerQueue q;int x=0;q.schedule(10,[&]{x=7;});q.runDue(10);std::cout<<x<<"\n";}
> ```
>
> 程序应输出以下内容。
>
> ```text
> 7
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py ENG04` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/ENG04.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　调用 `runDue(9)` 时执行 due=10 的任务。
>
> 到期条件是 `due <= now`，未到期任务必须留在堆里。另一个错误是直接读取系统时钟，测试会因为真实时间变化而不稳定。
>
> **写完按顺序自测**
>
> | 任务 | now | 预期 |
> |---|---:|---|
> | due=10 | 9 | 执行 0 个 |
> | due=10 | 10 | 执行 1 个 |
> | 两个 due=10 | 10 | 执行 2 个 |
> | 空队列 | 任意 | 执行 0 个 |
>
> **面试开场，约 30 秒**
>
> 我用最小堆保存到期时间，堆顶是下一件任务。runDue 接收外部 now，持续弹出 `due<=now` 的任务并执行回调。这样顺序可证明，测试也不依赖睡眠。
>
> **追问一　回调执行很慢怎么办？**
>
> 定时器线程只负责取出任务，把回调交给工作线程，或者规定回调不能阻塞调度线程。
>
> **追问二　如何取消？**
>
> 返回 id，取消时写入取消集合，弹出时跳过已取消任务，避免在堆中寻找任意位置。
>
> **合上重写**　手算 10、20 两个任务在 now=9、10、20 的堆变化。
>
> 卡住先回看 [[怎样想到并发与定时任务]]。

## 换个条件再试

安排两个同一时刻 `due=10` 的任务，再调用 `runDue(10)`。要求两个回调都执行，且返回执行数量 2。

> [!hint]- 变式提示一
> 判断条件是 `<=`，不是 `<`。

> [!hint]- 变式提示二
> 第一个任务弹出执行后，新的堆顶仍然是 10，所以循环不能停止。

> [!answer]- 变式解答
> 第一个 10 满足 `10<=10`，执行一次。第二个 10 仍满足条件，再执行一次。堆变空，返回 2。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/ENG03 滑动窗口限流器|ENG03 滑动窗口限流器]]。

方法对照 [[怎样想到并发与定时任务]] · [[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
