---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# ENG03 · 滑动窗口限流器

中等 · 自编题 · 难度为教学估计 · 自编练习

## 先读问题

在最近一段时间窗口内最多允许 limit 次请求，窗口外的请求不占额度。

**数据范围**　每次调用给出当前时间，窗口长度固定，返回是否允许。

**自己手算**　限额 2、窗口 100ms，前两次允许，第三次拒绝，100ms 后重新允许。

## 独立思考

把每次“通过”的时间放进递增队列。窗口定义为 `(now-window, now]`，右端点包含，恰好等于 `now-window` 的记录已经离开窗口（`now - front >= window`），所以代码使用 `>=` 清理。

```algo-demo
ENG03
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/ENG03.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 清理 now-window 之前记录

> [!hint]- 提示二　上一步能留下什么
> 检查大小

> [!hint]- 提示三　下一步怎么改
> 允许则记录 now

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[关闭队列时怎样唤醒等待者]]。
>
> **从头算一遍**
>
> 限制 2 次，窗口 100ms。令时间单位为毫秒。
>
> **一轮一轮地看**
>
> | 当前时间 | 队列清理前 | 清理后 | 判断 | 结果 |
> |---:|---|---|---|---|
> | 0 | `[]` | `[]` | 0<2 | 通过，队列 `[0]` |
> | 0 | `[0]` | `[0]` | 1<2 | 通过，队列 `[0,0]` |
> | 50 | `[0,0]` | `[0,0]` | 2<2 不成立 | 拒绝 |
> | 100 | `[0,0]` | `[]`，因为 `100-0>=100` | 0<2 | 通过，队列 `[100]` |
>
> “摊销 O(1)”的意思是，单次调用虽然可能弹出多个旧时间，但每个时间只入队一次、出队一次，所以把很多调用放在一起看，总弹出次数不超过总入队次数。
>
> **找出可以省掉的工作**
>
> 固定计数器按自然秒清零会在边界形成突发流量。保存通过时间后，只删除队头过期记录，剩余记录正好是当前窗口内的请求。
> **为什么能得到答案**
>
> 每个请求最多入队出队一次，摊销 O(1)，空间 O(limit)。
>
> **耗时和占用**
>
> hits 通过时间队列~limit 最大数量~window 窗口长度

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `acceptedTimes` 按时间递增保存已经通过的请求。`steady_clock::time_point` 是同一只单调时钟上的时间点，`milliseconds` 是时间长度，两个 time_point 相减会得到 duration，正好可以和 window 比较。
> - `limit` 是窗口内允许的最大数量。
> - `window` 是窗口长度，`now` 是调用方注入的当前时间。
>
> **先写骨架**
>
> 先循环清理 `now - acceptedTimes.front() >= window` 的记录，再比较队列长度。只有允许时才把 `now` 放入队列。
> **逐行核对关键动作**
>
> 1. 忘记清理过期记录会一直拒绝。
> 2. 清理必须发生在判断之前。

> [!answer]- 手写接口　查看完整代码
> ```cpp
> #include <chrono>
> #include <cstddef>
> #include <deque>
>
> class SlidingWindowLimiter {
>     std::size_t limit;
>     std::chrono::milliseconds window;
>     std::deque<std::chrono::steady_clock::time_point> acceptedTimes;
>
> public:
>     SlidingWindowLimiter(std::size_t maxRequests,
>                          std::chrono::milliseconds windowLength)
>         : limit(maxRequests), window(windowLength) {}
>
>     bool allow(std::chrono::steady_clock::time_point now) {
>         while (!acceptedTimes.empty() &&
>                now - acceptedTimes.front() >= window) {
>             acceptedTimes.pop_front();
>         }
>         if (acceptedTimes.size() >= limit) return false;
>         acceptedTimes.push_back(now);
>         return true;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/ENG03.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/ENG03.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <chrono>
> #include <cstddef>
> #include <deque>
>
> class SlidingWindowLimiter {
>     std::size_t limit;
>     std::chrono::milliseconds window;
>     std::deque<std::chrono::steady_clock::time_point> acceptedTimes;
>
> public:
>     SlidingWindowLimiter(std::size_t maxRequests,
>                          std::chrono::milliseconds windowLength)
>         : limit(maxRequests), window(windowLength) {}
>
>     bool allow(std::chrono::steady_clock::time_point now) {
>         while (!acceptedTimes.empty() &&
>                now - acceptedTimes.front() >= window) {
>             acceptedTimes.pop_front();
>         }
>         if (acceptedTimes.size() >= limit) return false;
>         acceptedTimes.push_back(now);
>         return true;
>     }
> };
> #include <iostream>
> int main(){using C=std::chrono::steady_clock;SlidingWindowLimiter l(2,std::chrono::milliseconds(100));auto t=C::time_point{};std::cout<<l.allow(t)<<l.allow(t)<<l.allow(t)<<"\n";}
> ```
>
> 程序应输出以下内容。
>
> ```text
> 110
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py ENG03` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/ENG03.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　先判断队列长度，再清理过期记录。
>
> 时间已经过去时，旧请求仍占额度，会把本来应该通过的请求拒绝。另一个错误是使用 `>`，使恰好在窗口左端的记录多留一次。
>
> **写完按顺序自测**
>
> | 时间序列 | 预期 |
> |---|---|
> | 0、0，limit=2 | 两次通过 |
> | 再来 50 | 拒绝 |
> | t=100 再来 | 清掉 t=0 后通过 |
> | limit=0 | 永远拒绝 |
>
> **面试开场，约 30 秒**
>
> 我保存通过请求的时间。每次判断前清理 `now-window` 之前的记录，剩下的就是半开窗口内的请求。每个时间只入队和出队一次，所以总成本摊销 O(1)。
>
> **追问一　为什么是 `>=`？**
>
> 窗口是 `[now-window, now)`。等于左端的记录已经离开当前窗口，所以要清理。
>
> **追问二　如何改成令牌桶？**
>
> 保存上次补充时间和当前令牌数，按时间补充令牌，再决定是否消耗一个令牌。
>
> **合上重写**　先画时间轴 0、50、100，再写清理循环和允许判断。
>
> 卡住先回看 [[怎样想到滑动窗口]]。

## 换个条件再试

限制 3 次、窗口 10ms。请求时间为 0、5、10、10。逐次判断第 4 次是否通过，并说明两个时间 10 的请求是否互相影响。

> [!hint]- 变式提示一
> 时间 0 在 t=10 时过期，时间 5 仍在窗口。

> [!hint]- 变式提示二
> t=10 的第一个请求通过后，第二个 t=10 看到窗口内已有 3 次时被拒绝。

> [!answer]- 变式解答
> t=0 通过，t=5 通过，t=10 清掉 0 后通过，队列为 `[5,10]`。同一时刻的第 4 次调用看到 2 次记录，因此在 limit=3 下也通过，队列为 `[5,10,10]`。若题目把同一时间批次视为一次，需要另加批次规则。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/ENG02 可关闭有界阻塞队列|ENG02 可关闭有界阻塞队列]]。

方法对照 [[怎样想到并发与定时任务]] · [[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
