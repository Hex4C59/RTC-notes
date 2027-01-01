---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# ENG05 · 实时 Top K 小根堆

中等 · 自编题 · 难度为教学估计 · 自编练习

## 先读问题

持续接收整数，随时返回最大的 K 个值，数据流不需要全部保存。

**数据范围**　K 固定，重复值保留，返回按升序展示当前 Top K。

**自己手算**　K=3 输入 1、7、3、9，结果 3、7、9。

## 独立思考

先理解“大小为 K 的小根堆”。小根堆的堆顶是堆里最小的值。若堆中保存当前最大的 K 个值，那么堆顶就是这 K 个值里最容易被新数据淘汰的那个。

```algo-demo
ENG05
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/ENG05.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 堆未满就加入

> [!hint]- 提示二　上一步能留下什么
> 堆满且新值更大则弹出堆顶并加入

> [!hint]- 提示三　下一步怎么改
> 否则丢弃

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[用树和堆安排任务]]。
>
> **从头算一遍**
>
> K=3，输入依次为 1、7、3、9、2。
>
> **一轮一轮地看**
>
> | 新值 | 加入前的堆（按升序展示） | 动作 | 加入后的堆 |
> |---:|---|---|---|
> | 1 | `[]` | 未满，加入 | `[1]` |
> | 7 | `[1]` | 未满，加入 | `[1,7]` |
> | 3 | `[1,7]` | 未满，加入 | `[1,3,7]` |
> | 9 | `[1,3,7]` | 9>堆顶 1，弹出 1 | `[3,7,9]` |
> | 2 | `[3,7,9]` | 2<堆顶 3，丢弃 | `[3,7,9]` |
>
> **找出可以省掉的工作**
>
> 排序全部历史数据会保存所有输入。小根堆只保存 K 个候选值。堆满后，新值只需和堆顶比较。
> **为什么能得到答案**
>
> 维护不变量后，堆中恰好是已见数据的 Top K。
>
> **耗时和占用**
>
> 每次 O(log K)，空间 O(K)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `k` 是需要保留的数量，K=0 时任何值都不保存。
> - `smallestTopValues` 是大小最多为 K 的小根堆。`push` 加入元素并调整堆，`top` 查看堆顶但不删除，`pop` 删除堆顶并重新调整。
> - `value` 是刚到达的数据，`top()` 是当前候选中最小的值。
>
> **先写骨架**
>
> 先处理 K=0。堆未满就加入。堆已满时，只有 `value > top()` 才弹出堆顶并加入新值。
> **逐行核对关键动作**
>
> 1. 加入或替换
> 2. 读取堆内容
> 3. 返回

> [!answer]- 手写接口　查看完整代码
> ```cpp
> #include <functional>
> #include <queue>
> #include <vector>
>
> class TopK {
>     std::size_t k;
>     std::priority_queue<int, std::vector<int>, std::greater<int>> smallestTopValues;
>
> public:
>     explicit TopK(std::size_t count) : k(count) {}
>
>     void add(int value) {
>         if (k == 0) return;
>         if (smallestTopValues.size() < k) {
>             smallestTopValues.push(value);
>         } else if (value > smallestTopValues.top()) {
>             smallestTopValues.pop();
>             smallestTopValues.push(value);
>         }
>     }
>
>     std::vector<int> values() const {
>         auto copy = smallestTopValues;
>         std::vector<int> result;
>         while (!copy.empty()) {
>             result.push_back(copy.top());
>             copy.pop();
>         }
>         return result;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/ENG05.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/ENG05.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <functional>
> #include <queue>
> #include <vector>
>
> class TopK {
>     std::size_t k;
>     std::priority_queue<int, std::vector<int>, std::greater<int>> smallestTopValues;
>
> public:
>     explicit TopK(std::size_t count) : k(count) {}
>
>     void add(int value) {
>         if (k == 0) return;
>         if (smallestTopValues.size() < k) {
>             smallestTopValues.push(value);
>         } else if (value > smallestTopValues.top()) {
>             smallestTopValues.pop();
>             smallestTopValues.push(value);
>         }
>     }
>
>     std::vector<int> values() const {
>         auto copy = smallestTopValues;
>         std::vector<int> result;
>         while (!copy.empty()) {
>             result.push_back(copy.top());
>             copy.pop();
>         }
>         return result;
>     }
> };
> #include <iostream>
> int main(){TopK q(3);for(int x:{1,7,3,9})q.add(x);for(int x:q.values())std::cout<<x<<" ";std::cout<<"\n";}
> ```
>
> 程序应输出以下内容。
>
> ```text
> 3 7 9
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py ENG05` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/ENG05.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　使用大根堆保存最大的 K 个值。
>
> 大根堆顶是最大值，替换时会淘汰错误的一端。Top K 最大值要用小根堆，让堆顶成为候选中最小、最容易被淘汰的值。
>
> **写完按顺序自测**
>
> | K | 数据 | 预期 |
> |---:|---|---|
> | 3 | 1、7、3、9、2 | 3、7、9 |
> | 2 | 5、5、3、8 | 5、8 |
> | 0 | 任意 | 空 |
> | 5 | 1、2 | 1、2 |
>
> **面试开场，约 30 秒**
>
> 我只保存 K 个候选值。堆未满就加入，堆满后比较新值和堆顶，较大才替换。堆中始终是不超过 K 个的当前最大值，单次 O(log K)，空间 O(K)。
>
> **追问一　重复值是否去重？**
>
> 不去重。每个输入记录都占一个位置，两个 5 可以同时保留。
>
> **追问二　如果要最小的 K 个值？**
>
> 改用大根堆，让堆顶成为当前候选中最大的值。
>
> **合上重写**　先画 K=3 时堆顶的变化，再写未满、替换和丢弃三条分支。
>
> 卡住先回看 [[怎样想到堆与前几名]]。

## 换个条件再试

K=2，数据流为 5、5、3、8。重复值要保留。请写出每次加入后的堆。

> [!hint]- 变式提示一
> 第一个 5 和第二个 5 都先进入堆，堆为 `[5,5]`。

> [!hint]- 变式提示二
> 3 小于堆顶 5，被丢弃。8 大于堆顶 5，弹出一个 5，留下 `[5,8]`。

> [!answer]- 变式解答
> 四步后的堆依次为 `[5]`、`[5,5]`、`[5,5]`、`[5,8]`。两个相等的 5 代表两个不同输入记录，不能去重。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/ENG03 滑动窗口限流器|ENG03 滑动窗口限流器]]。

方法对照 [[怎样想到堆与前几名]] · [[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
