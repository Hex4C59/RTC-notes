---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 163 · 找到第 k 位数字

## 先读这一页

> [!tip] 这一页只做一个目标
> **场景**　在 `123456789101112...` 中找第 12 个字符。
>
> **只记住三件事**
> 1. 先跳过全部 1 位数，再看 2 位数。
> 2. 每一组数字有固定的字符数量。
> 3. 找到具体数字后，再找它内部的字符位置。
>
> **三个新词**　数字块、位置、余数。数字块是位数相同的一组数字。
>
> **先做一个动作**　从 12 中先减去 1 到 9 的 9 个字符，说明剩下的 3 个字符落在哪里。
>
> **完成标准**　能得到数字 11 的第一个字符是答案，再打开空白代码练习。

中等 · [力扣原题](https://leetcode.cn/problems/shu-zi-xu-lie-zhong-mou-yi-wei-de-shu-zi-lcof/) · Interview 75

旧题索引　剑指 Offer 44 数字序列中某一位的数字。下面按现行 C++ 接口练习。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

某班级学号记录系统发生错乱，原整数学号序列 `[1,2,3,4,...]` 分隔符丢失后变为 `1234...` 的字符序列。请实现一个函数返回该字符序列中的第 `k` 位数字。

示例 1：

```text
输入：
k = 5
输出：
5
```

示例 2：

```text
输入：
k = 12
输出：
1
解释：
第 12 位数字在序列 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, ... 里是 1 ，它是 11 的一部分。
```

提示：

- `0 <= k < 2^31`

注意：本题与主站 400 题相同：[https://leetcode.cn/problems/nth-digit/](https://leetcode.cn/problems/nth-digit/)

## 大白话解释

在 123456789101112... 中找到第 k 位数字。

**数据范围**　k 从 1 开始计数，输出该位置上的单个数字。

**自己手算**　k=12 落在 11 的第一个字符，答案 1。

## 独立思考

先跳过 1 位数块，再跳过 2 位数块，定位到具体数字和数字内部偏移。

```algo-demo
LCR163
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR163.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 维护位数 digits

> [!hint]- 提示二　上一步能留下什么
> 减去整块数量

> [!hint]- 提示三　下一步怎么改
> 用 (k-1)/digits 找到数字 用余数取字符

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[一个数字怎样存成字节]]。
>
> **从头算一遍**
>
> 逐个拼接字符串只适合很小的 k。
>
> **找出可以省掉的工作**
>
> 1 位数有 9 个，2 位数有 90 个，d 位数有 9*10^(d-1) 个。跳块后即可直接定位。
>
> **一轮一轮地看**
>
> | k=12 | 跳过 9 位剩 3 | 在两位数块中定位 11 | 偏移 0 得 1 |
> |---|---|---|---|
>
> **为什么能得到答案**
>
> 每个块覆盖连续的数字区间，商确定目标数字，余数确定该数字中的字符。
>
> **耗时和占用**
>
> 时间 O(log k)，空间 O(log k) 用于转成目标数字的字符串。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - index 剩余位置
> - digits 当前位数
> - count 当前块数字数
> - start 块起点
>
> **先写骨架**
>
> 先写最小输入、最大输入和一个重复值，再按变量含义逐轮核对边界。
>
> **逐行核对关键动作**
>
> 1. 跳过完整块
> 2. 定位 number
> 3. 计算 offset
> 4. 转字符串取字符

> [!answer]- 力扣提交版　查看完整代码
> ```cpp
> #include <string>
> class Solution { public:
>  int findKthNumber(int k) {
>   long long index=k, digits=1, count=9, start=1;
>   while(index>digits*count){ index-=digits*count; ++digits; count*=10; start*=10; }
>   long long number=start+(index-1)/digits;
>   int offset=static_cast<int>((index-1)%digits);
>   return std::to_string(number)[offset]-'0';
>  }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR163.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR163.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <string>
> class Solution { public:
>  int findKthNumber(int k) {
>   long long index=k, digits=1, count=9, start=1;
>   while(index>digits*count){ index-=digits*count; ++digits; count*=10; start*=10; }
>   long long number=start+(index-1)/digits;
>   int offset=static_cast<int>((index-1)%digits);
>   return std::to_string(number)[offset]-'0';
>  }
> };
> #include <iostream>
> int main(){std::cout<<Solution().findKthNumber(13)<<"\n";}
> ```
>
> 程序应输出以下内容。
>
> ```text
> 1
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR163` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR163.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　把 k 当 0-based 会整体偏移一位。
>
> 本题示例按 1-based 处理。
>
> **写完按顺序自测**
>
> 1、9、10、11、12、20
>
> **面试开场，约 30 秒**
>
> 我先按位数分块，再用商和余数定位数字与字符，避免构造长字符串。
>
> **追问一　如果序列从 0 开始怎么办？**
>
> 先明确 0 的占位规则，再把起点和 k 的基准调整。
>
> **追问二　列出 1 位和 2 位块**
>
> 手算 k=12 记录剩余位置 写商余数
>
> **合上重写**　先用题面示例手算一轮，再补空输入和极值测试。
>
> 卡住先回看 [[一个数字怎样存成字节]]。

## 换个条件再试

先写最小输入、最大输入和一个重复值，再按变量含义逐轮核对边界。

> [!hint]- 变式提示一
> 先用题面示例手算一轮，再补空输入和极值测试。

> [!hint]- 变式提示二
> 先用题面示例手算一轮，再补空输入和极值测试。

> [!answer]- 变式解答
> 先用题面示例手算一轮，再补空输入和极值测试。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR162 数字 1 的个数|LCR162 数字 1 的个数]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR134 Pow(x, n)|LCR134 Pow(x, n)]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]


