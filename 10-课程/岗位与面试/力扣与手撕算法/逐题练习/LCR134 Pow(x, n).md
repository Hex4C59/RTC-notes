---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 134 · Pow(x, n)

中等 · [力扣原题](https://leetcode.cn/problems/shu-zhi-de-zheng-shu-ci-fang-lcof/) · Interview 75

旧题索引　剑指 Offer 16 数值的整数次方。下面按现行 C++ 接口练习。已做过第 50 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

实现 [pow(x, n)](https://www.cplusplus.com/reference/valarray/pow/) ，即计算 x 的 n 次幂函数（即，x^n）。

示例 1：

```text
输入：
x = 2.00000, n = 10
输出：
1024.00000
```

示例 2：

```text
输入：
x = 2.10000, n = 3
输出：
9.26100
```

示例 3：

```text
输入：
x = 2.00000, n = -2
输出：
0.25000
解释：
2
-2
= 1/2
2
= 1/4 = 0.25
```

提示：

- `-100.0 < x < 100.0`
- `-2^31 <= n <= 2^31-1`
- `-10^4 <= x^n <= 10^4`

注意：本题与主站 50 题相同：[https://leetcode.cn/problems/powx-n/](https://leetcode.cn/problems/powx-n/)

## 大白话解释

计算 x 的整数次幂，n 可为负。

**数据范围**　x 为浮点数，n 为 32 位整数。

**自己手算**　2^10 用二进制拆成 8+2。

## 独立思考

先把“平方”和“二进制最低位”解释清楚。`base` 表示当前要考虑的幂，`exponent & 1LL` 只看 `exponent` 的最低一位，结果为 1 说明这一位需要把 `base` 乘进答案。每处理一位，就把 `base` 平方，把 `exponent` 右移一位。

```algo-demo
LCR134
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR134.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 负指数取倒数

> [!hint]- 提示二　上一步能留下什么
> 转 long long 防 INT_MIN

> [!hint]- 提示三　下一步怎么改
> 按位平方累乘

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[一个数字怎样存成字节]]。
>
> **从头算一遍**
>
> 逐次相乘会把 2 乘 10 次。指数二进制 `10=1010=8+2`，所以答案可以写成 `2^8 × 2^2`。
>
> **找出可以省掉的工作**
>
> 先把 `ans=1`、`base=2`、`exponent=10`。每轮只看指数最低位。最低位是 0 时不乘答案，仍把底数平方。最低位是 1 时把当前底数乘进答案。右移指数相当于丢掉已经处理过的最低位。
>
> **一轮一轮地看**
>
> | 轮次 | ans | base | exponent（二进制） | 最低位与动作 |
> |---|---:|---:|---:|---|
> | 初始 | 1 | 2 | 1010 | 还没处理 |
> | 1 | 1 | 4 | 0101 | 0，不乘；2 平方成 4，10 右移成 5 |
> | 2 | 4 | 16 | 0010 | 1，乘 4；4 平方成 16，5 右移成 2 |
> | 3 | 4 | 256 | 0001 | 0，不乘；16 平方成 256，2 右移成 1 |
> | 4 | 1024 | 65536 | 0000 | 1，乘 256；指数结束 |
>
> 得到 `ans=1024`。表中“右移”不是除法取整的猜测，而是把已经处理的二进制位移出。
> **为什么能得到答案**
>
> 所有位处理完，ans 是选中幂的乘积。
>
> **耗时和占用**
>
> O(log|n|) 时间，O(1) 空间。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `x` 是原始底数，例如 2.0。
> - `ans` 是已经处理的低位对应的幂乘积，初值 1.0，因为还没有选中任何幂。
> - `base` 是当前二进制位代表的幂，初值为 x，每轮平方。
> - `exponent` 是还没有处理的非负指数。负指数先把 `x` 变成 `1/x`。
>
> **先写骨架**
>
> 先写四个动作的顺序：处理负指数，检查最低位，必要时乘入答案，平方底数并右移指数。循环条件是 `exponent != 0`。
> **逐行核对关键动作**
>
> 1. 处理负数
> 2. 低位为 1 就乘
> 3. 平方
> 4. 右移
> 5. 返回

> [!answer]- 力扣提交版　查看完整代码
> ```cpp
> #include <cmath>
> #include <limits>
>
> class Solution {
> public:
>     double myPow(double x, int n) {
>         long long exponent = n;
>         if (exponent < 0) {
>             x = 1.0 / x;
>             exponent = -exponent;
>         }
>         double result = 1.0;
>         while (exponent > 0) {
>             if (exponent & 1LL) result *= x;
>             x *= x;
>             exponent >>= 1;
>         }
>         return result;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR134.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR134.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <cmath>
> #include <limits>
>
> class Solution {
> public:
>     double myPow(double x, int n) {
>         long long exponent = n;
>         if (exponent < 0) {
>             x = 1.0 / x;
>             exponent = -exponent;
>         }
>         double result = 1.0;
>         while (exponent > 0) {
>             if (exponent & 1LL) result *= x;
>             x *= x;
>             exponent >>= 1;
>         }
>         return result;
>     }
> };
> #include <iostream>
>
> int main() {
>     std::cout << Solution().myPow(2.0, -3) << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 0.125
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR134` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR134.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　直接 -n 在 INT_MIN 溢出。
>
> 先扩展到 long long。
>
> **写完按顺序自测**
>
> 2^0、2^-2、-2^3、INT_MIN
>
> **面试开场，约 30 秒**
>
> 指数按二进制逐位处理，负指数先取倒数。
>
> **追问一　模幂怎么办？**
>
> 每次乘法后取模并用宽类型。
>
> **追问二　画二进制**
>
> 列三变量 测 INT_MIN 核对 0 次幂
>
> **合上重写**　写完后用边界用例复核
>
> 卡住先回看 [[一个数字怎样存成字节]]。

## 换个条件再试

现在计算 `(-2)^5`。请写出每轮的 `ans`、`base` 和 `exponent`，并说明为什么答案为 -32。

> [!hint]- 变式提示一
> 指数 5 的二进制是 101。负底数平方后变成正数，但第一轮最低位为 1。

> [!hint]- 变式提示二
> 先把 `ans` 乘入 -2，再把 `base` 平方成 4。后面只在最后一位为 1 时乘 4 的平方。

> [!answer]- 变式解答
> 初始 `(ans,base,exponent)=(1,-2,5)`。第一轮最低位 1，得到 `(-2,4,2)`。第二轮最低位 0，得到 `(-2,16,1)`。第三轮最低位 1，得到 `(-32,256,0)`，所以答案是 -32。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0050 Pow(x, n)|50 Pow(x, n)]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR190 加密运算|LCR190 加密运算]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR133 位 1 的个数|LCR133 位 1 的个数]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
