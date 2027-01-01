---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 141 · 训练计划 III

简单 · [力扣原题](https://leetcode.cn/problems/fan-zhuan-lian-biao-lcof/) · Interview 75

旧题索引　剑指 Offer 24 反转链表。下面按现行 C++ 接口练习。已做过第 206 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

给定一个头节点为 `head` 的单链表用于记录一系列核心肌群训练编号，请将该系列训练编号 倒序 记录于链表并返回。

示例 1：

```text
输入：
head = [1,2,3,4,5]
输出：
[5,4,3,2,1]
```

示例 2：

```text
输入：
head = [1,2]
输出：
[2,1]
```

示例 3：

```text
输入：
head = []
输出：
[]
```

提示：

- 链表中节点的数目范围是 `[0, 5000]`
- `-5000 <= Node.val <= 5000`

注意：本题与主站 206 题相同：[https://leetcode.cn/problems/reverse-linked-list/](https://leetcode.cn/problems/reverse-linked-list/)

## 大白话解释

把按先后顺序串起来的训练动作全部倒过来，交回新的头节点。这里要改链上的连接，原来的最后一项变成第一项。练习要求沿用原节点，节点里的编号不改，也不另造一批节点。

**数据范围**　链表有 0 到 5000 个节点，编号在 −5000 到 5000。空链交回空。两个节点的编号可能相同，反转时仍然要调换它们所在的位置。

**自己手算**　三项训练从 2 到 4 再到 7。试着把 4 从原处摘下放在 2 前面，再把 7 摘下放在最前。最后 2 应该指向谁？

## 独立思考

把第一项单独看作一段，它自己已经是倒序了。想把原来的第二项也算进来，第二项应该接在这段的开头还是末尾？谁一直待在已处理部分的末尾？

```algo-demo
LCR141
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR141.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 先试长度为二的链。原第一项会变成倒序后的末项。

> [!hint]- 提示二　上一步能留下什么
> 让一个指针一直停在原第一项，它的 next 给出下一项待搬节点。

> [!hint]- 提示三　下一步怎么改
> 先把这项从旧位置接出去，再让它指向旧头，最后把头指针改到它。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[栈、队列和链表怎样改顺序]]。
>
> **从头算一遍**
>
> 把经过的节点地址按顺序存入数组 A、B、C。数组能往回读，于是改成 C 指 B、B 指 A、A 指空，交回 C。每个节点都有归处，时间 O(n)，另需 n 个地址。难点在于单链不能往回走，我们能不能每拿到新节点就把它放在最前面？
>
> **找出可以省掉的工作**
>
> 读到 A，把它当成倒序好的第一小段。接下来 B 本来在 A 后面，倒过来应在 A 前面。再读 C，C 应在 B、A 前面。每一步只做“从 A 身后摘下一项，放到整条链的开头”。这个动作常叫头插。已处理这段的末项始终是 A。保留 A 的地址 tail，就能找到还有哪些没处理，连额外的数组也不用开。
>
> **一轮一轮地看**
>
> 用 A、B、C 标明地址，竖线分开已倒序的部分和剩余部分。竖线两侧仍有真实的 next 连接。
>
> ```text
> 初始   head → A(2) |→ B(4) → C(7) → 空     tail=A
> 摘 B   head → A → C → 空    手上拿 B
> 接 B   B → A → C → 空        head 改到 B
> 此时   head → B → A |→ C → 空              tail=A
> 摘 C   head → B → A → 空    手上拿 C
> 接 C   C → B → A → 空        head 改到 C
> 最后   head → C → B → A → 空               tail=A
> ```
>
> | 旧 head | moved | 先写 tail.next | 再写 moved.next | 新 head |
> |---|---|---|---|---|
> | A | B | A 指 C | B 指 A | B |
> | B | C | A 指空 | C 指 B | C |
>
> A 后面没有节点，循环结束。沿新头读到 7、4、2。空链在循环之前直接处理。一项时 tail.next 已经为空。
>
> **为什么能得到答案**
>
> 每轮开始时，从 head 到 tail 是原来前几项的完整倒序。tail 之后是未改过顺序的剩余部分。非空时先取一项作已处理段，成立。把下一项移到最前，前段刚好多包含一项并且仍倒序，后段只少了第一项。尾后没有节点时已经处理了全部原节点。每次摘下再接回一次，不增加也不丢失节点。
>
> **耗时和占用**
>
> n 个节点，非空时搬 n−1 次，每次读写固定几条指针，不寻找末尾，时间 O(n)。三支局部指针，额外空间 O(1)。没有递归调用。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `head` 既是传进来的头指针，也是不断更新的新开头。
> - `tail` 指向原第一项，始终是已处理段的尾节点。`moved` 是本次要从它后面搬到最前面的节点。
>
> **先写骨架**
>
> 空链先退，保留原头，用尾后节点做摘下、前接、更新头三个动作。
>
> **逐行核对关键动作**
>
> 1. 先判断 head 是否为空，避免访问空地址的 next。
> 2. `tail=head` 只做一次。循环每次检测 tail 后面还有没有未搬节点。
> 3. 先让 moved 暂存其地址，再用 `tail->next=moved->next` 让尾节点越过它。
> 4. `moved->next=head` 把它接在旧头前。最后 `head=moved` 才更新开头，不能提前覆盖旧头。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 ListNode，提交解题类即可。本地示例用 main 里的节点，测试由外层统一管理节点寿命。函数只借用这些地址，不在函数里 delete 输入节点。 原题拼写为 trainningPlan，保留这处双写的 n。
>
> ```cpp
> class Solution {
> public:
>     ListNode* trainningPlan(ListNode* head) {
>         if (head == nullptr) return nullptr;
>         ListNode* tail = head;
>         while (tail->next != nullptr) {
>             ListNode* moved = tail->next;
>             tail->next = moved->next;
>             moved->next = head;
>             head = moved;
>         }
>         return head;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR141.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR141.cpp)，它引用上面同一份实现。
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
>     ListNode* trainningPlan(ListNode* head) {
>         if (head == nullptr) return nullptr;
>         ListNode* tail = head;
>         while (tail->next != nullptr) {
>             ListNode* moved = tail->next;
>             tail->next = moved->next;
>             moved->next = head;
>             head = moved;
>         }
>         return head;
>     }
> };
> #include <iostream>
>
> int main() {
>     ListNode c(7, nullptr);
>     ListNode b(4, &c);
>     ListNode a(2, &b);
>     auto* head = Solution().trainningPlan(&a);
>     for (auto* node = head; node != nullptr; node = node->next)
>         std::cout << node->val << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 7
> 4
> 2
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR141` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR141.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　先写 `moved->next=head`，之后才执行 `tail->next=moved->next`。
>
> 链 A → B → 空。先把 B 的 next 写成 A，再读它得到的是 A，A.next 被改成 A，出现自环。原来 B 后面的空地址也丢了。
>
> **写完按顺序自测**
>
> | 输入 | 要求的节点顺序 | 检查 |
> |---|---|---|
> | 空 | 空 | 不读 tail |
> | 5 | 原节点 | 无搬动 |
> | 两个 8 | 原第二项再原第一项 | 地址也换序 |
> | 2 → 4 → 7 | 7 → 4 → 2 | 旧头接空 |
> | 5000 个 1 | 按原地址倒序 | 再反转一次恢复 |
>
> **面试开场，约 30 秒**
>
> 先把第一项当作已反转的小段，它也是这段的尾。每次把尾后面的节点摘出，接到当前头之前，再更新头。直到尾后为空。只需要几个指针，一次遍历。写完用两项链检查有没有自环，再反转一次看地址是否恢复。
>
> **追问一　和第 206 题保存后继再逐个翻转有什么不同？**
>
> 这里每轮让原头跳过一个节点，把该节点放到最前，未处理部分仍接在原头后面。第 206 题把倒序段和未读段分开保管，每次让未读段第一项改指倒序段。两者都要先保住通往后面的线。
>
> **追问二　若只反转头部的前 k 项，1≤k≤链长，怎样停？**
>
> 做 k−1 次搬动。原第一项的 next 此时正好指向第 k+1 项，剩余部分已经接好，不需要另找边界。
>
> **合上重写**　把 A、B、C 画在纸上，只圈住 A。先写出第一条必须改的连接，再试着让第二次操作仍从 A 取下一项。
>
> 卡住先回看 [[栈、队列和链表怎样改顺序]]。

## 换个条件再试

2 → 4 → 7 → 9，只倒过来前 3 项。画出每次改接后的整条链。

> [!hint]- 变式提示一
> 盯着编号 2 的节点。

> [!hint]- 变式提示二
> 每轮先改 2 的 next，接回的新头不能丢。

> [!answer]- 变式解答
> 第一轮先让 2 指 7，再让 4 指 2，得到 4 → 2 → 7 → 9。第二轮先让 2 指 9，再让 7 指 4，得到 7 → 4 → 2 → 9。已搬两次，停止。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0206 反转链表|206 反转链表]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0092 反转链表 II|92 反转链表 II]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR123 图书整理 I|LCR123 图书整理 I]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
