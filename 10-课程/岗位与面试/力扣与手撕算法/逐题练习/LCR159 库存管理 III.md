---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 159 · 库存管理 III

简单 · [力扣原题](https://leetcode.cn/problems/zui-xiao-de-kge-shu-lcof/) · Interview 75

旧题索引　剑指 Offer 40 最小的 k 个数。下面按现行 C++ 接口练习。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

仓库管理员以数组 `stock` 形式记录商品库存表，其中 `stock[i]` 表示对应商品库存余量。请返回库存余量最少的 `cnt` 个商品余量，返回 顺序不限。

示例 1：

```text
输入：
stock = [2,5,7,4], cnt = 1
输出：
[2]
```

示例 2：

```text
输入：
stock = [0,2,3,6], cnt = 2
输出：
[0,2] 或 [2,0]
```

提示：

- `0 <= cnt <= stock.length <= 10000`
- `0 <= stock[i] <= 10000`

## 大白话解释

仓库每格记录一件商品的库存余量。交回余量最少的 cnt 件商品各自的余量，顺序不限。同值来自不同格，要按件数算。比如库存是 1、2、2、8，取三件就得留下两个 2。

**数据范围**　数组长度 n 为 0 到 10000，余量在 0 到 10000 之间，cnt 为 0 到 n。返回值是一个数组。当前实现会调换输入各项的位置，若调用方要保留原顺序，先确认能否操作副本。本练习手写选择过程，不调用 sort 或 nth_element。

**自己手算**　库存 7、3、5、2、5、1，取 3 件。先从小到大写出答案。若我交给你 3、1、2，后面没选中的三件也没排好，是否仍然完成了要求？

## 独立思考

把纸上前 cnt 格和剩下的格用竖线隔开。只要左边任意一个数都不比右边任何一个大，就完成了任务。能不能先挑一个数当参照，看看竖线可能落在哪一边？

```algo-demo
LCR159
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR159.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 拿 2 当参照。把小于 2、等于 2、大于 2 的数分成三段，先不管段内顺序。

> [!hint]- 提示二　上一步能留下什么
> 如果较小和相等两段加起来还不够，前两段可以全部留下，继续在更大的一段里挑。

> [!hint]- 提示三　下一步怎么改
> 把 cnt 当全数组里的切分位置。若这条线落在相等段内部或任一端，直接交回前 cnt 格。否则只继续处理线所在的那一侧。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[排序以后怎样找到第一项]]。
>
> **从头算一遍**
>
> 反复把剩下最小的数换到最前面的空位，先挑 1，再挑 2，再挑 3。每次都从未选部分选最小，得到的就是所求。但每挑一项都得再找一遍最小，挑满一万项，比较次数接近五千万。若允许完整排序，也可先排好取前 cnt 项，时间 O(n log n)，实现简单。现在练习怎样只把边界找对。
>
> **找出可以省掉的工作**
>
> 假设我们暂时把所有数抄进小、相等、大三堆。以 2 为准，左边只有 1，等于的只有 2，所以还要从右边补一项。只对右边再分一次，没必要把所有比 2 大的排好。每次只去找切分线所在的一边，这叫快速选择。
>
> 怎样省掉三份临时数组？在原数组中保留三条移动的分界，让还未分类的格子夹在中间。中点格的值先复制出来叫 pivot，之后交换不影响它。中间位置只为方便选取，那个值未必是中位数。
>
> **一轮一轮地看**
>
> 每轮处理 [first,last)，只包含左端。把这段再分四块，三条移动边界都表示各区间的起点。
>
> ```text
> first           smaller       scan         greater       last
>   [ 小于 pivot    | 等于 pivot   | 未知          | 大于 pivot    )
> ```
>
> 读到小数，把它和相等段第一格交换，小段增长一格。若相等段空就是自己换自己。读到大数，把它放到未知区最后一格，换来的数尚未看过，原地再看。读到相等只需扩大相等段。表中三个下标依次是 smaller、scan、greater。
>
> 第一轮 [0,6)，复制下标 3 的 2 作为参照。
>
> | 原下标 | 读数和动作 | 动作后数组 | 新下标 |
> |---|---|---|---|
> | 0、0、6 | 7 大，与下标 5 换 | 1 3 5 2 5 7 | 0、0、5 |
> | 0、0、5 | 1 小，与自身换 | 1 3 5 2 5 7 | 1、1、5 |
> | 1、1、5 | 3 大，与下标 4 换 | 1 5 5 2 3 7 | 1、1、4 |
> | 1、1、4 | 5 大，与下标 3 换 | 1 2 5 5 3 7 | 1、1、3 |
> | 1、1、3 | 2 等，向前看 | 1 2 5 5 3 7 | 1、2、3 |
> | 1、2、3 | 5 大，右侧收一格 | 1 2 5 5 3 7 | 1、2、2 |
>
> 等于 2 的一段是 [1,2)。要切在全局位置 3，已经有两件可留，下一轮只处理 [2,6)。新参照是下标 4 的 3。
>
> | 原下标 | 读数和动作 | 动作后数组 | 新下标 |
> |---|---|---|---|
> | 2、2、6 | 5 大，与下标 5 换 | 1 2 7 5 3 5 | 2、2、5 |
> | 2、2、5 | 7 大，与下标 4 换 | 1 2 3 5 7 5 | 2、2、4 |
> | 2、2、4 | 3 等，向前看 | 1 2 3 5 7 5 | 2、3、4 |
> | 2、3、4 | 5 大，右侧收一格 | 1 2 3 5 7 5 | 2、3、3 |
>
> 相等段 [2,3) 的右边界是 3，恰好能切。交回前 3 格 1、2、3。余下的 5、7、5 没排好也无妨。
>
> **为什么能得到答案**
>
> 分区开始时全是未知。每轮把一项归到正确区域，未知区短一格，直到它消失。参照值取自本段，所以相等段至少有一项。若 cnt 小于 smaller，要的数连较小段都取不完，右侧整段都能放弃。若 cnt 大于 greater，靠左直到相等段末尾都要，余下只需到右段找。这样每次缩小都严格减少未决定的项，已确定左右两端不再动。若 smaller≤cnt≤greater，竖线穿过若干相同值，线左不大于线右，前 cnt 件就是一种合法答案。
>
> **耗时和占用**
>
> 处理长度 m 的一段要做 m 次归类。若保留段每次约为一半，工作量 n+n/2+n/4+… 小于 2n，接近线性。但固定取中间格的值不能保证均分。若每次只缩一项，代价 n+(n−1)+…+1，最坏 O(n²)。另需 O(cnt) 复制结果。循环没有递归栈，工作空间 O(1)，返回数组 O(cnt)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `stock` 是可交换的库存表，`cnt` 是需要的件数，同时是全局切分位置。
> - `first`、`last` 包住仍需处理的部分。`pivot` 是暂存的参照值。
> - `smaller` 标出小段的尾后位置，`scan` 是第一格未知项，`greater` 是大段的首项。
>
> **先写骨架**
>
> 先判零件，复制参照，扫描未知段并三分，比较全局切分位置，只保留仍需处理的一段。
>
> **逐行核对关键动作**
>
> 1. cnt=0 直接返回，不会读空表。last 初始等于 n，位于最后一项之后。
> 2. 以值复制中间格。每轮令 smaller 和 scan 从 first 出发，greater 从 last 出发。
> 3. 小于时把当前数放到 smaller，交换回来的只可能是已知相等项或它自己，两个下标都加一。
> 4. 大于时先 --greater，再交换到那里。换来的未知项等下一轮检查，scan 不动。相等时只加 scan。
> 5. 比较 cnt 与两个全局分界，缩小的是 first 或 last，不再额外扣掉左段长度。
> 6. 用从 begin 到 begin+cnt 的半开范围构造返回数组，恰好复制 cnt 项。

> [!answer]- 力扣提交版　查看完整代码
> ```cpp
> #include <utility>
> #include <vector>
>
> class Solution {
> public:
>     std::vector<int> inventoryManagement(std::vector<int>& stock, int cnt) {
>         if (cnt == 0) return {};
>         int first = 0;
>         int last = static_cast<int>(stock.size());
>         while (first < last) {
>             int pivot = stock[first + (last - first) / 2];
>             int smaller = first;
>             int scan = first;
>             int greater = last;
>             while (scan < greater) {
>                 if (stock[scan] < pivot) {
>                     std::swap(stock[scan], stock[smaller]);
>                     ++scan;
>                     ++smaller;
>                 } else if (stock[scan] > pivot) {
>                     --greater;
>                     std::swap(stock[scan], stock[greater]);
>                 } else {
>                     ++scan;
>                 }
>             }
>             if (cnt < smaller)
>                 last = smaller;
>             else if (cnt > greater)
>                 first = greater;
>             else
>                 break;
>         }
>         return std::vector<int>(stock.begin(), stock.begin() + cnt);
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR159.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR159.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <utility>
> #include <vector>
>
> class Solution {
> public:
>     std::vector<int> inventoryManagement(std::vector<int>& stock, int cnt) {
>         if (cnt == 0) return {};
>         int first = 0;
>         int last = static_cast<int>(stock.size());
>         while (first < last) {
>             int pivot = stock[first + (last - first) / 2];
>             int smaller = first;
>             int scan = first;
>             int greater = last;
>             while (scan < greater) {
>                 if (stock[scan] < pivot) {
>                     std::swap(stock[scan], stock[smaller]);
>                     ++scan;
>                     ++smaller;
>                 } else if (stock[scan] > pivot) {
>                     --greater;
>                     std::swap(stock[scan], stock[greater]);
>                 } else {
>                     ++scan;
>                 }
>             }
>             if (cnt < smaller)
>                 last = smaller;
>             else if (cnt > greater)
>                 first = greater;
>             else
>                 break;
>         }
>         return std::vector<int>(stock.begin(), stock.begin() + cnt);
>     }
> };
> #include <iostream>
>
> int main() {
>
>     std::vector<int> stock{7, 3, 5, 2, 5, 1};
>     for (int amount : Solution().inventoryManagement(stock, 3))
>         std::cout << amount << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 1
> 2
> 3
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR159` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR159.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　大于分支从右端交换回来后也执行 `++scan`。
>
> 1、0、2 取一件，参照 0。先把 1 和 2 交换成 2、0、1。错把 scan 移到 1 会忽略新换来的 2，接着只处理 0，以为前两格已经相等。切在位置 1 就交回 2，正确答案是 0。
>
> **写完按顺序自测**
>
> | 库存与件数 | 合法结果 | 检查 |
> |---|---|---|
> | 空，取 0 | 空 | 不选参照 |
> | 5，取 1 | 5 | 边界等于末尾 |
> | 0、10000、0，取 1 | 一个 0 | 最小值重复 |
> | 1、2、2、2、7，取 3 | 1 和两个 2 | 切在等值段内 |
> | 7、3、5、2、5、1，取 3 | 1、2、3 的任意次序 | 只去右段 |
> | 一万个 10000，取一半 | 五千个 10000 | 一轮即停 |
>
> **面试开场，约 30 秒**
>
> 只需把前 cnt 格与余下的分开。我按一个参照值手写三段划分，切分位置落在相等段就停，否则只处理它所在的一侧。交换只用常数空间，均匀划分时线性，固定选中间格最坏平方。我会特别测全相等和从右边换回未知值。
>
> **追问一　为什么不能把中间格的值称为中位数？**
>
> 数组没排序。7、3、5、2、5、1 的中间偏右一格是 2，两端各有几个元素跟它的大小排名没有对应关系。若每轮在当前区间独立均匀随机选位置，快速选择的期望时间可达 O(n)，仍有不走运的输入与选择组合。
>
> **追问二　如果库存一条条流入，且不准保存全表？**
>
> 保留至多 cnt 个值的大顶堆。满后看到比堆顶更小的就替换堆顶，较大的不用留。cnt 为 0 直接跳过。处理 n 项时间 O(n log(cnt+1))，额外空间 O(cnt)。
>
> **合上重写**　画四块，手动走 1、0、2。把每次交换回来的那格圈住，标注它是已知相等还是仍然未知，再写下标更新。
>
> 卡住先回看 [[排序以后怎样找到第一项]]。
>
> 参照[普林斯顿大学 Algorithms 第 2.3 节](https://algs4.cs.princeton.edu/23quicksort/)的三向划分，以及[快速选择讲义](https://algs4.cs.princeton.edu/lectures/keynote/23Quicksort-2x2.pdf#page=8)。本题只继续处理与所求件数有关的一段。

## 换个条件再试

库存 6、2、4、4、4、9，取四件。选择 4 当参照，竖线切在哪？

> [!hint]- 变式提示一
> 只数三段各有几件。

> [!hint]- 变式提示二
> 较小的一件必须拿，相等段可以拿需要的份数。

> [!answer]- 变式解答
> 小段只有 2，相等段三个 4，大段是 6、9。smaller=1，greater=4，切分线 4 在相等段右边界，直接返回 2、4、4、4 的任意排列。改取两件就切在相等段内部。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0215 数组中的第K个最大元素|215 数组中的第K个最大元素]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0075 颜色分类|75 颜色分类]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0912 排序数组|912 排序数组]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
