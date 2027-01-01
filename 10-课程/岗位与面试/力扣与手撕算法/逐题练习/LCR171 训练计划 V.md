---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 171 · 训练计划 V

简单 · [力扣原题](https://leetcode.cn/problems/liang-ge-lian-biao-de-di-yi-ge-gong-gong-jie-dian-lcof/) · Interview 75

旧题索引　剑指 Offer 52 两个链表的第一个公共节点。下面按现行 C++ 接口练习。已做过第 160 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

某教练同时带教两位学员，分别以链表 `l1`、`l2` 记录了两套核心肌群训练计划，节点值为训练项目编号。两套计划仅有前半部分热身项目不同，后续正式训练项目相同。请设计一个程序找出并返回第一个正式训练项目编号。如果两个链表不存在相交节点，返回 `null` 。

如下面的两个链表：

[](https://assets.leetcode.cn/aliyun-lc-upload/uploads/2018/12/14/160_statement.png)

在节点 `c1` 开始相交。

输入说明：

`intersectVal` - 相交的起始节点的值。如果不存在相交节点，这一值为 0

`l1` - 第一个训练计划链表

`l2` - 第二个训练计划链表

`skip1` - 在 `l1` 中（从头节点开始）跳到交叉节点的节点数

`skip2` - 在 `l2` 中（从头节点开始）跳到交叉节点的节点数

程序将根据这些输入创建链式数据结构，并将两个头节点 `head1` 和 `head2` 传递给你的程序。如果程序能够正确返回相交节点，那么你的解决方案将被视作正确答案 。

示例 1：

[](https://assets.leetcode.com/uploads/2018/12/13/160_example_1.png)

```text
输入：
intersectVal = 8, listA = [4,1,8,4,5], listB = [5,0,1,8,4,5], skipA = 2, skipB = 3
输出：
Reference of the node with value = 8
解释：
第一个正式训练项目编号为 8 （注意，如果两个列表相交则不能为 0）。从各自的表头开始算起，链表 A 为 [4,1,8,4,5]，链表 B 为 [5,0,1,8,4,5]。在 A 中，相交节点前有 2 个节点；在 B 中，相交节点前有 3 个节点。
```

示例 2：

[](https://assets.leetcode.com/uploads/2018/12/13/160_example_2.png)

```text
输入：
intersectVal = 2, listA = [0,9,1,2,4], listB = [3,2,4], skipA = 3, skipB = 1
输出：
Reference of the node with value = 2
解释：
第一个正式训练项目编号为 2 （注意，如果两个列表相交则不能为 0）。从各自的表头开始算起，链表 A 为 [0,9,1,2,4]，链表 B 为 [3,2,4]。在 A 中，相交节点前有 3 个节点；在 B 中，相交节点前有 1 个节点。
```

示例 3：

[](https://assets.leetcode.com/uploads/2018/12/13/160_example_3.png)

```text
输入：
intersectVal = 0, listA = [2,6,4], listB = [1,5], skipA = 3, skipB = 2
输出：
null
解释：
两套计划完全不同，返回 null。从各自的表头开始算起，链表 A 为 [2,6,4]，链表 B 为 [1,5]。由于这两个链表不相交，所以 intersectVal 必须为 0，而 skipA 和 skipB 可以是任意值。
```

注意：

- 如果两个链表没有交点，返回 `null`.
- 在返回结果后，两个链表仍须保持原有的结构。
- 可假定整个链表结构中没有循环。
- 程序尽量满足 O(n) 时间复杂度，且仅用 O(1) 内存。
- 本题与主站 160 题相同：[https://leetcode.cn/problems/intersection-of-two-linked-lists/](https://leetcode.cn/problems/intersection-of-two-linked-lists/)

## 大白话解释

两份训练计划用单链表记录，可能从中间某一项开始，共用后面的整串节点。交回第一个真正共用的节点地址。若只是两边写了同样的动作编号，却分别存在两个地方，就还没相交。完全独立时返回空指针。

**数据范围**　两条链都没有环，返回后要保留所有原连接。当前题页没有另列具体长度上限，希望总时间随两条链的总长度增长，只用常数个额外变量。造数据时用的跳过数量和交点值不会传给函数，只给两个头的地址。

**自己手算**　第一份 A(1) → B(2) → D(7) → E(9)，第二份 C(2) → D(7) → E(9)。相同字母代表同一个节点。2 号动作是不是第一个公共节点？如果 E 的值也改成 2 呢？

## 独立思考

把两张图的尾巴摆齐。若两个指针都指向某个共享节点，从它们到空位置还要走的步数可能不同吗？

```algo-demo
LCR171
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR171.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 单链的每个节点只有一个 next，从同一个地址出发，后面的路完全一致。

> [!hint]- 提示二　上一步能留下什么
> 数出两份计划的长度，先让更长的那条跳过多出的几项。

> [!hint]- 提示三　下一步怎么改
> 剩余长度相等以后，两边每次各走一步，第一次地址相等就停。若始终没有交点，最后会同时为空。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[栈、队列和链表怎样改顺序]]。
>
> **从头算一遍**
>
> 第一条每个节点都拿去与第二条从头到尾比地址。看 A 时依次比 C、D、E，都不是。看 B 时同样比这三个地址，值是 2 的 C 仍和 B 分开存。轮到 D，先比 C，再比 D，命中。按第一条从头查的顺序，第一个命中必然最早。没有交点时两条各一万项就要比较一亿次。
>
> **找出可以省掉的工作**
>
> 大部分比较其实不必要。A 到空有 4 步，第二条最长也才 3 步，A 不可能在第二条里。先让长的走掉差额，接下来每次只比距空位置相同步数的两个节点。若此处不同，不用再拿其中一个去试别的位置，因为别的位置离结尾的步数又不一样了。只用两次计数和两个移动的指针，就能省下交叉尝试。
>
> **一轮一轮地看**
>
> 输入和返回后的连接都如下。B、C 上的编号一样，但两条线从 D 才合在一起。
>
> ```text
> A(1) → B(2) ─┐
>               ├→ D(7) → E(9) → 空
>        C(2) ─┘
> 返回 D 的地址。所有 next 保持原样。
> ```
>
> 计算长度时，每访问一项才加一。
>
> | 本次计数 | 经过各节点时的 count | 结束 |
> |---|---|---|
> | 第一份 | A 后 1，B 后 2，D 后 3，E 后 4 | sizeA=4 |
> | 第二份 | C 后 1，D 后 2，E 后 3 | sizeB=3 |
>
> | 当前 headA、headB | 判断 | 动作后的两个位置 |
> |---|---|---|
> | A、C | 4>3，先跳过 A，sizeA 降到 3 | B、C |
> | B、C | 长度已齐，值都为 2 但地址不同 | D、D |
> | D、D | 地址相同 | 交回 D，停止 |
>
> 若两份各只有一个独立的 5，长度相等，同步一步后两边都为空，退出并返回空。
>
> **为什么能得到答案**
>
> 若存在第一个共享节点 P，从 P 到结尾的节点数在两条链中相同。两链长度差完全来自 P 之前的部分，故先走差额不会越过 P。对齐后两者剩余长度始终相同，第一次同址必然发生在 P，否则就有更早的公共节点。无交点时只有末尾的空地址会相等，返回空也正确。
>
> **耗时和占用**
>
> 设两链长 m、n，数长度走 m+n 步，对齐只多走长度差，同步最多再各走较短长度，合计不超过 2(m+n) 次 next 跳转。时间 O(m+n)，额外空间 O(1)。没有额外保存节点集合，也没有修改链。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `headA`、`headB` 是两条链的当前位置，一开始均为头节点。
> - 局部函数 `length` 用 `node` 的副本沿链计数，`count` 保存已见节点数。
> - `sizeA`、`sizeB` 用 std::size_t 存长度。只在对齐阶段同步减少，之后不再依赖计数。
>
> **先写骨架**
>
> 读长度，长的单独走差额，等长后同步比较指针，到相等交回地址。
>
> **逐行核对关键动作**
>
> 1. length 按值拿到节点指针，走到空也不会弄丢外部保存的头。
> 2. 两个 while 分别处理第一条长、第二条长。先比较再减一，避免无符号差值在减成负数时绕回大数。
> 3. 对齐后 `headA!=headB` 才同步前进。此阶段两者要么都有节点，要么同时为空，所以循环内两边都能读取 next。
> 4. 循环结束返回任意一边的指针即可，不需要读取交点的 val。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 ListNode，提交解题类即可。本地示例用 main 里的节点，测试由外层统一管理节点寿命。函数只借用这些地址，不在函数里 delete 输入节点。
>
> ```cpp
> #include <cstddef>
>
> class Solution {
> public:
>     ListNode* getIntersectionNode(ListNode* headA, ListNode* headB) {
>         auto length = [](ListNode* node) {
>             std::size_t count = 0;
>             while (node != nullptr) {
>                 ++count;
>                 node = node->next;
>             }
>             return count;
>         };
>         std::size_t sizeA = length(headA);
>         std::size_t sizeB = length(headB);
>         while (sizeA > sizeB) {
>             headA = headA->next;
>             --sizeA;
>         }
>         while (sizeB > sizeA) {
>             headB = headB->next;
>             --sizeB;
>         }
>         while (headA != headB) {
>             headA = headA->next;
>             headB = headB->next;
>         }
>         return headA;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR171.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR171.cpp)，它引用上面同一份实现。
>
> ```cpp
> struct ListNode {
>     int val;
>     ListNode* next;
>
>     ListNode() : val(0), next(nullptr) {}
>     ListNode(int value) : val(value), next(nullptr) {}
>     ListNode(int value, ListNode* following) : val(value), next(following) {}
> };
> #include <cstddef>
>
> class Solution {
> public:
>     ListNode* getIntersectionNode(ListNode* headA, ListNode* headB) {
>         auto length = [](ListNode* node) {
>             std::size_t count = 0;
>             while (node != nullptr) {
>                 ++count;
>                 node = node->next;
>             }
>             return count;
>         };
>         std::size_t sizeA = length(headA);
>         std::size_t sizeB = length(headB);
>         while (sizeA > sizeB) {
>             headA = headA->next;
>             --sizeA;
>         }
>         while (sizeB > sizeA) {
>             headB = headB->next;
>             --sizeB;
>         }
>         while (headA != headB) {
>             headA = headA->next;
>             headB = headB->next;
>         }
>         return headA;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     ListNode a(1), b(2), c(2), d(7), e(9);
>     a.next = &b;
>     b.next = &d;
>     c.next = &d;
>     d.next = &e;
>     auto* common = Solution().getIntersectionNode(&a, &c);
>     if (common) std::cout << common->val << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 7
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR171` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR171.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　用 `headA->val==headB->val` 判断相交。
>
> 两条各自独立的单节点链，虽然都写 5，却没有共享的节点。比较数值就会误报，而两个指针根本不相等。若再走到链尾，还需防止解引用空地址。
>
> **写完按顺序自测**
>
> | 两条独立前段及公共段 | 结果 | 检查 |
> |---|---|---|
> | 1、2 和 2，共用 7、9 | 7 所在的同一节点 | 相同编号不够 |
> | 各一项 5，无公共段 | 空 | 比较地址 |
> | 都直接从 4 开始且共用 | 4 的地址 | 头即交点 |
> | 第一份多 1，共用 5、8 | 5 的地址 | 对齐后立即命中 |
> | 两份都空 | 空 | 本地补测 |
>
> **面试开场，约 30 秒**
>
> 相交之后到末尾的路径一定完全相同。先数长度，让长链走掉多出来的几步，再一格一格同步比地址。最早相等的就是交点，同时到空就没有交点。额外常数空间。我会测同值不同址和一条链完全包含另一条。
>
> **追问一　不想先算长度怎么办？**
>
> 让两支指针走完本链到空后各自换到另一条的头，比较地址。两人都走过两段独立前缀，长度差就抵消了。具体停在空位置和换头的时机可用第 160 题核对。
>
> **追问二　输入若可能有环呢？**
>
> 数长度会走不完。先为两条链分别查环入口。一条有环另一条无环时不能共享节点。入口相同可以对齐两条入环前的部分。入口不同还要沿一个环检查能否到另一个入口，若能到，同环可能没有双方都认作“最先”的唯一交点，得先约定返回规则。
>
> **合上重写**　在两份计划里各画一个值 2 的独立节点，尾部接同一格。先解释差额一定发生在交点之前，再写循环。
>
> 卡住先回看 [[栈、队列和链表怎样改顺序]]。

## 换个条件再试

仍是无环链，除了交点还要交回共享段的长度。对例子中的 D 应该怎么数？

> [!hint]- 变式提示一
> 到 D 后不用再走两条路。

> [!hint]- 变式提示二
> 让计数从交点本身开始，包括它。

> [!answer]- 变式解答
> 沿 D → E → 空再数 2 项，交回 D 和 2。未相交则从空出发数出 0。复用 length 即可，仍为线性时间。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0160 相交链表|160 相交链表]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR140 训练计划 II|LCR140 训练计划 II]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR142 训练计划 IV|LCR142 训练计划 IV]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
