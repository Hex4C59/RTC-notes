---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 142 · 训练计划 IV

简单 · [力扣原题](https://leetcode.cn/problems/he-bing-liang-ge-pai-xu-de-lian-biao-lcof/) · Interview 75

旧题索引　剑指 Offer 25 合并两个排序的链表。下面按现行 C++ 接口练习。已做过第 21 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

给定两个以 有序链表 形式记录的训练计划 `l1`、`l2`，分别记录了两套核心肌群训练项目编号，请合并这两个训练计划，按训练项目编号 升序 记录于链表并返回。

注意：新链表是通过拼接给定的两个链表的所有节点组成的。

示例 1：

```text
输入：
l1 = [1,2,4], l2 = [1,3,4]
输出：
[1,1,2,3,4,4]
```

示例 2：

```text
输入：
l1 = [], l2 = []
输出：
[]
```

示例 3：

```text
输入：
l1 = [], l2 = [0]
输出：
[0]
```

提示：

`0 <= 链表长度 <= 1000`

注意：本题与主站 21 题相同：[https://leetcode.cn/problems/merge-two-sorted-lists/](https://leetcode.cn/problems/merge-two-sorted-lists/)

## 大白话解释

两份训练计划各自已经按编号从小到大排好。把它们接成一条同样有序的单链，每个旧节点都要用一次。相同编号可以出现多次。交回合并后的头节点。

**数据范围**　每条链长度 0 到 1000。按两条独立、无环、互不共享节点的链处理。升序在这里允许相等。只能重新安排原节点的连接，不能只把编号抄到一条新链上。

**自己手算**　第一份是 2 → 5，第二份是 2 → 4。把两个 2 分别叫 A、B。如果先选 A，剩下能选的头两项是哪两个？两份里是不是都有一个 2 要保留？

## 独立思考

若想知道剩余所有项目中最小的那个，只能看到两条链各自的第一个节点，够不够？先从一份里拿走第一项后，哪份计划的开头会变？

```algo-demo
LCR142
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR142.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 每一份按序排列，后面不可能藏有比本份第一项更小的编号。

> [!hint]- 提示二　上一步能留下什么
> 留两个待处理的开头和一个成品末尾。成品为空时，可先放一个只用来接线的临时节点。

> [!hint]- 提示三　下一步怎么改
> 先保存选中的节点并推进对应的开头，再把选中节点单独接到末尾。有一份用完时直接接上另一份余下整段。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[栈、队列和链表怎样改顺序]]。
>
> **从头算一遍**
>
> 先把两条链的节点地址放进数组，按节点值排序，再逐一接回并给最后一格补空指针。例子里从 A(2)、C(5)、B(2)、D(4) 排成 A、B、D、C。节点没有换成新分配的，顺序也对。若共有 N 个节点，用比较排序需要 O(N log N) 时间，另存 N 个地址。这里原先两条链各自已有的顺序没有被利用。
>
> **找出可以省掉的工作**
>
> 要填结果的下一格，每条链只需推最靠前的那一个出来比较。小的就是全体剩余节点里的最小值。相等时选谁都不会破坏顺序，这里先取第一份。取走以后只有被选的那份要露出新头。哨兵 dummy 给空结果临时提供一个能写 next 的末尾，从第一次起都能做同样的接线。
>
> **一轮一轮地看**
>
> D0 是哨兵，D 是原第二条链的末项。竖线隔开三个目前各自独立的部分。空表示已无节点。
>
> ```text
> 开始    D0 → 空          | A(2) → C(5) | B(2) → D(4)
> 选 A    D0 → A → 空      | C          | B → D
> 选 B    D0 → A → B → 空  | C          | D
> 选 D    D0 → A → B → D → 空 | C       | 空
> 收尾    D0 → A → B → D → C → 空
> 交回         A → B → D → C → 空
> ```
>
> | l1、l2 | 比较 | 先把哪条的开头挪开 | 选中节点先断开再接到谁后面 | 新 tail |
> |---|---|---|---|---|
> | A、B | 2=2 | l1 移到 C | A 接 D0 后 | A |
> | C、B | 5>2 | l2 移到 D | B 接 A 后 | B |
> | C、D | 5>4 | l2 移到空 | D 接 B 后 | D |
>
> 第二条空了，剩余的 C 已排好，直接写 D.next=C。结果 2、2、4、5。若开始时两份都空，D0.next 最后仍为空。
>
> **为什么能得到答案**
>
> 每轮开始，成品含已经取走的所有节点，顺序非递减，最后一个值不大于任一剩余值。空结果先成立。选两个头中较小者，它也不大于两条链各自的后续值。把它从原链移到成品尾，顺序和节点总量都保持。某条用尽后，另一条有序且全部不小于成品尾，一次接上也满足要求。
>
> **耗时和占用**
>
> 两条链长 m、n，每轮消耗一个节点，非空时至多比较 m+n−1 次，收尾只写一次指针。时间 O(m+n)，额外 O(1)。只建一个不进入答案的局部哨兵。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `l1`、`l2` 是两份剩余计划的开头。函数内改这两个指针不改外部指针变量，但改 next 会改变真实的连接。
> - `dummy` 是临时前邻，`tail` 是成品当前尾部，`chosen` 记住刚被选中、准备搬过去的节点。
>
> **先写骨架**
>
> 哨兵接成品，比较两头，取节点、推进源、断开、接尾，最后接余段。
>
> **逐行核对关键动作**
>
> 1. `ListNode dummy` 由题面默认构造函数把 next 设为空，tail 先取它的地址。
> 2. 两边都非空才比较 val。小于等于时先记下 l1 再让 l1 向后走，否则同样处理 l2。
> 3. `chosen->next=nullptr` 让本轮取出的节点单独结束。余下部分的地址已由移动后的 l1 或 l2 留住。
> 4. 先用 tail 的 next 把 chosen 接上，再让 tail 指向它。最后用条件表达式选出未空的一条接上，交回 dummy.next。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 ListNode，提交解题类即可。本地示例用 main 里的节点，测试由外层统一管理节点寿命。函数只借用这些地址，不在函数里 delete 输入节点。 当前方法名与 LCR 141 一样为 trainningPlan，参数变为两个。
>
> ```cpp
> class Solution {
> public:
>     ListNode* trainningPlan(ListNode* l1, ListNode* l2) {
>         ListNode dummy;
>         ListNode* tail = &dummy;
>         while (l1 != nullptr && l2 != nullptr) {
>             ListNode* chosen = nullptr;
>             if (l1->val <= l2->val) {
>                 chosen = l1;
>                 l1 = l1->next;
>             } else {
>                 chosen = l2;
>                 l2 = l2->next;
>             }
>             chosen->next = nullptr;
>             tail->next = chosen;
>             tail = chosen;
>         }
>         tail->next = (l1 != nullptr) ? l1 : l2;
>         return dummy.next;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR142.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR142.cpp)，它引用上面同一份实现。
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
> class Solution {
> public:
>     ListNode* trainningPlan(ListNode* l1, ListNode* l2) {
>         ListNode dummy;
>         ListNode* tail = &dummy;
>         while (l1 != nullptr && l2 != nullptr) {
>             ListNode* chosen = nullptr;
>             if (l1->val <= l2->val) {
>                 chosen = l1;
>                 l1 = l1->next;
>             } else {
>                 chosen = l2;
>                 l2 = l2->next;
>             }
>             chosen->next = nullptr;
>             tail->next = chosen;
>             tail = chosen;
>         }
>         tail->next = (l1 != nullptr) ? l1 : l2;
>         return dummy.next;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     ListNode lastA(5), firstA(2, &lastA);
>     ListNode lastB(4), firstB(2, &lastB);
>     auto* head = Solution().trainningPlan(&firstA, &firstB);
>     for (auto* node = head; node; node = node->next)
>         std::cout << node->val << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 2
> 2
> 4
> 5
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR142` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR142.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　取第一条时先做 `chosen->next=nullptr`，再读 `l1=l1->next`。
>
> 第一份 1 → 3，第二份只有 2。拿走 1 时断线太早，l1 与 chosen 还指着同一节点，读到的已是空。算法只会合成 1 → 2，原来的 3 丢失。
>
> **写完按顺序自测**
>
> | 两份计划 | 合并编号 | 检查 |
> |---|---|---|
> | 两份都空 | 空 | 没有数据节点 |
> | 空和 2 | 2 | 整条直接接入 |
> | 2 → 5 和 2 → 4 | 2、2、4、5 | 同值都保留 |
> | 两个 1 和一个 1 | 三个 1 | 原地址不能重复 |
> | 1000 个 1 和 1000 个 2 | 先 1000 个 1 再 1000 个 2 | 长剩余段 |
>
> **面试开场，约 30 秒**
>
> 两份都有序，下一项最小值只会在两个头部。我保存较小的节点并把对应输入往后移，再把这个节点接到成品尾部。一边用尽就整体接另一边。时间线性，额外常数空间。最后核对两条空链、同值和每个原节点是否只出现一次。
>
> **追问一　每轮必须先把 chosen 的 next 清空吗？**
>
> 本写法为了让三个部分在轮末彻底分开才清空。若允许成品尾部暂时指向未处理节点，下一次接线或最终收尾会覆盖它，第 21 题就这样做。两种都要先保存剩余部分。
>
> **追问二　如果两份计划本身共享尾部，公共节点只能出现一次呢？**
>
> 不能直接沿用这段代码。先在改线前按地址找第一处相交，只合并它之前两个独立前段，再接一次公共后缀。值相同也不能提前认作相交。
>
> **合上重写**　从第一条只有两项且会先被选中的例子开始。画出 chosen 和 l1 何时从同一地址分开，确认断线后还能找到第二项。
>
> 卡住先回看 [[栈、队列和链表怎样改顺序]]。

## 换个条件再试

有序计划 A 为 1 → 4 → 4，计划 B 为 2 → 4。要求相同编号时所有 A 项排在 B 项之前，且同一份内部顺序不变。

> [!hint]- 变式提示一
> 给三个 4 标记来源。

> [!hint]- 变式提示二
> 比较相等时要优先取哪一条？

> [!answer]- 变式解答
> 结果按来源是 A1、B2、A 的第一个 4、A 的第二个 4、B4。保留小于等于比较即可。若写成严格小于就会先拿 B4，数值一样但来源次序不合要求。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0021 合并两个有序链表|21 合并两个有序链表]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0023 合并 K 个升序链表|23 合并 K 个升序链表]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR136 删除链表的节点|LCR136 删除链表的节点]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
