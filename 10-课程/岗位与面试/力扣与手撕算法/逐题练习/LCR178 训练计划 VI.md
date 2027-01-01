---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 178 · 训练计划 VI

中等 · [力扣原题](https://leetcode.cn/problems/shu-zu-zhong-shu-zi-chu-xian-de-ci-shu-ii-lcof/) · Interview 75

旧题索引　剑指 Offer 56-II 数组中数字出现的次数 II。下面按现行 C++ 接口练习。已做过第 137 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

教学过程中，教练示范一次，学员跟做三次。该过程被混乱剪辑后，记录于数组 `actions`，其中 `actions[i]` 表示做出该动作的人员编号。请返回教练的编号。

示例 1：

```text
输入：
actions = [5, 7, 5, 5]
输出：
7
```

示例 2：

```text
输入：
actions = [12, 1, 6, 12, 6, 12, 6]
输出：
1
```

提示：

- `1 <= actions.length <= 10000`
- `1 <= actions[i] < 2^31`

## 大白话解释

找出数组中只出现一次、其余出现三次的编号。

**数据范围**　除答案外每个编号恰好三次，输出唯一编号。

**自己手算**　[5,7,5,5] 得 7。

## 独立思考

观察每个二进制位的总次数对 3 取余。

> [!note] 实现对照
> 当前仓库参考提交版 `labs/algorithms/leetcode-cpp/submit/LCR178.hpp` 采用 `std::unordered_map<int, int>` 计数实现（时间 $O(n)$、空间 $O(n)$），下方逐步动画严格对齐该提交版代码；逐位对 3 取余是进阶的 $O(1)$ 空间优化思路。

```algo-demo
LCR178
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR178.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 逐位计数

> [!hint]- 提示二　上一步能留下什么
> 对 3 取余

> [!hint]- 提示三　下一步怎么改
> 拼出答案

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[一个数字怎样存成字节]]。
>
> **从头算一遍**
>
> 哈希表占 O(n) 空间，没利用规律。
>
> **找出可以省掉的工作**
>
> 普通数每个位贡献 3 的倍数，模 3 后消失。
>
> **一轮一轮地看**
>
> | bit0 计数 4 余 1 | bit1 计数 1 余 1 | 答案 7 |
> |---|---|---|
>
> **为什么能得到答案**
>
> 每个位独立恢复，余数位属于唯一数。
>
> **耗时和占用**
>
> 时间 O(n)，空间 32 个计数器。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - bit 当前位
> - ones 该位计数
> - answer 恢复结果
>
> **先写骨架**
>
> 先写最小输入、最大输入和一个重复值，再按变量含义逐轮核对边界。
>
> **逐行核对关键动作**
>
> 1. 枚举 32 位
> 2. 统计 ones
> 3. 余数非零置位
> 4. 返回

> [!answer]- 力扣提交版　查看完整代码
> ```cpp
> #include <unordered_map>
> #include <vector>
>
> class Solution {
> public:
>     int trainingPlan(std::vector<int>& actions) {
>         std::unordered_map<int, int> counts;
>         for (int value : actions)
>             ++counts[value];
>         for (int value : actions)
>             if (counts[value] == 1) return value;
>         return 0;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR178.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR178.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <unordered_map>
> #include <vector>
>
> class Solution {
> public:
>     int trainingPlan(std::vector<int>& actions) {
>         std::unordered_map<int, int> counts;
>         for (int value : actions)
>             ++counts[value];
>         for (int value : actions)
>             if (counts[value] == 1) return value;
>         return 0;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     std::vector<int> actions{12, 1, 6, 12, 6, 12, 6};
>     std::cout << Solution().trainingPlan(actions) << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 1
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR178` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR178.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　只用哈希表失去常数空间。
>
> 按位模 3 更符合结构。
>
> **写完按顺序自测**
>
> [1]、[5,7,5,5]、大编号
>
> **面试开场，约 30 秒**
>
> 普通值三次贡献被模 3 消掉，剩余位就是答案。
>
> **追问一　普通值出现 k 次怎么办？**
>
> 把模数改为 k。
>
> **追问二　先频次表**
>
> 手算一个 bit 扩展 32 位 测边界
>
> **合上重写**　写完后用边界用例复核
>
> 卡住先回看 [[一个数字怎样存成字节]]。

## 换个条件再试

int answer=0;

> [!hint]- 变式提示一
> 每个 bit 统计 ones

> [!hint]- 变式提示二
> ones%3 非零置位

> [!answer]- 变式解答
> 返回

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0137 只出现一次的数字 II|137 只出现一次的数字 II]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR177 撞色搭配|LCR177 撞色搭配]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR133 位 1 的个数|LCR133 位 1 的个数]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
