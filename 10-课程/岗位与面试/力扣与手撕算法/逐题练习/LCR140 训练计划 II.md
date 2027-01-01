---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 140 · 训练计划 II

简单 · [力扣原题](https://leetcode.cn/problems/lian-biao-zhong-dao-shu-di-kge-jie-dian-lcof/) · Interview 75

旧题索引　剑指 Offer 22 链表中倒数第 k 个节点。下面按现行 C++ 接口练习。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

给定一个头节点为 `head` 的链表用于记录一系列核心肌群训练项目编号，请查找并返回倒数第 `cnt` 个训练项目编号对应的节点。

示例 1：

```text
输入：
head = [2,4,7,8], cnt = 1
输出：
8
```

提示：

- `1 <= head.length <= 100`
- `0 <= head[i] <= 100`
- `1 <= cnt <= head.length`

## 大白话解释

教练用一条单链表列出训练动作。手里只有第一个节点的地址，要从结尾往前数到第 cnt 个动作，返回那个节点本身。倒数第一就是最后一个。即使几个动作的编号相同，也要找到对应位置的那一个。

**数据范围**　节点个数 n 在 1 到 100 之间，编号在 0 到 100。cnt 从 1 到 n，保证有这一项。节点的 next 只指向后一项，最后一个的 next 为空。题目不要求修改任何连接。

**自己手算**　训练顺序 3 → 5 → 7 → 2，找倒数第 2 项。先用手从右边数。再想象一支笔先沿箭头走两步，第二支笔才出发，两支笔最后会各停在哪里？

## 独立思考

如果知道总共有四项，倒数第二项从头要走几步？把这句话用总数 n 和倒数名次 cnt 写出来，再想怎样让别人替你数够这几步。

```algo-demo
LCR140
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR140.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 从头走 n−cnt 步正好，倒数第一要走 n−1 步。

> [!hint]- 提示二　上一步能留下什么
> 让前面的指针先走 cnt 步，后面的指针暂时留在原地。

> [!hint]- 提示三　下一步怎么改
> 之后两个指针一起走，直到前面的走到最后一个节点之后的空位置。交回后面的指针。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[栈、队列和链表怎样改顺序]]。
>
> **从头算一遍**
>
> 先数一遍，得到 4。重新从头走 4−2=2 步，3 到 5 是一步，5 到 7 是第二步。这种方法用链表长度直接换算位置，最多经过链表两遍，O(n)，本身就足够。若要求从头出发后不回去，怎样在读完时立刻知道结果？
>
> **找出可以省掉的工作**
>
> 从第一项走到空位置一共恰好 n 步。前面的指针先独自走 cnt 步，等它到空还需要的步数就是 n−cnt。让第二支笔只跟着走剩下的这些步，根本不用知道 n 的值。这里两个指针先后出发，以后速度相同，形成固定间距。
>
> **一轮一轮地看**
>
> A 到 D 是节点地址的简写，空也画成一个可以停下的位置。从头出发算已经走了 0 步。
>
> ```text
> 开始     A(3) → B(5) → C(7) → D(2) → 空
> 先行后   后指针         前指针
> 结束                   后指针         前指针
> 原链     A(3) → B(5) → C(7) → D(2) → 空
> ```
>
> | 动作 | 原 ahead、behind | 新 ahead、behind | 后指针累计步数 |
> |---|---|---|---|
> | 先走第 1 步 | A、A | B、A | 0 |
> | 先走第 2 步 | B、A | C、A | 0 |
> | 一起走 | C、A | D、B | 1 |
> | 一起走 | D、B | 空、C | 2 |
>
> 看到 ahead 为空就停，交回 C 的地址。示例程序只是为了让人看清结果才打印 C 里的值 7。cnt=4 时第一段就走到空，behind 一步也不用走。
>
> **为什么能得到答案**
>
> 先行阶段后，从 behind 出发再走 cnt 步能到 ahead。两者每次一起移动一步，这段距离不变。前者到空时，从 behind 到空正好有 cnt 条 next 边，也就有 cnt 个真实节点包含 behind 本身。因此它是倒数第 cnt 个。cnt 合法保证先走的每一步都有节点可读，后指针结束时仍在链内。
>
> **耗时和占用**
>
> ahead 总共走 n 步，behind 走 n−cnt 步，总步数 2n−cnt，所以时间 O(n)。两支指针和循环计数只占 O(1) 空间。说走一趟是指两者都不从头重走，并不意味着每个节点总共只读一次。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `head` 指首节点，`cnt` 是从尾数的名次。
> - `ahead` 先出发，`behind` 留在目标位置。`step` 从 0 数起，表示已经先走了多少步。
>
> **先写骨架**
>
> 两个指针都放在头上，一个先走 cnt 步，此后同步到前者为空，返回另一支。
>
> **逐行核对关键动作**
>
> 1. 先把两个局部指针都设为 head，给其中一个重新赋值不会改变另一个。
> 2. `step<cnt` 恰好做 cnt 次 next 跳转，第 cnt 次可以刚好走到空。
> 3. 第二段判断 `ahead!=nullptr`，每轮前后各走一步，不能在前指针变空时漏掉后指针的最后一步。
> 4. 返回 behind 本身。返回值类型为 ListNode*，调用者还可以检查它的后继。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 ListNode，提交解题类即可。本地示例用 main 里的节点，测试由外层统一管理节点寿命。函数只借用这些地址，不在函数里 delete 输入节点。 本题当前接口是 trainingPlan。
>
> ```cpp
> class Solution {
> public:
>     ListNode* trainingPlan(ListNode* head, int cnt) {
>         ListNode* ahead = head;
>         ListNode* behind = head;
>         for (int step = 0; step < cnt; ++step) {
>             ahead = ahead->next;
>         }
>         while (ahead != nullptr) {
>             ahead = ahead->next;
>             behind = behind->next;
>         }
>         return behind;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR140.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR140.cpp)，它引用上面同一份实现。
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
>     ListNode* trainingPlan(ListNode* head, int cnt) {
>         ListNode* ahead = head;
>         ListNode* behind = head;
>         for (int step = 0; step < cnt; ++step) {
>             ahead = ahead->next;
>         }
>         while (ahead != nullptr) {
>             ahead = ahead->next;
>             behind = behind->next;
>         }
>         return behind;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     ListNode d(2), c(7, &d), b(5, &c), a(3, &b);
>     auto* result = Solution().trainingPlan(&a, 2);
>     if (result) std::cout << result->val << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 7
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR140` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR140.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　前面已经先走 cnt 步，第二段却用 `while(ahead->next!=nullptr)`。
>
> 3 → 5 → 7 → 2 取倒数第二，前指针到 2 就停，后指针只走到 5。若只有一项且 cnt=1，先行后 ahead 已为空，再去读 next 会出错。
>
> **写完按顺序自测**
>
> | 链和 cnt | 返回的原节点 | 检查 |
> |---|---|---|
> | 0，取 1 | 唯一节点 | 先行后为空 |
> | 3 → 5 → 7 → 2，取 2 | 编号 7 的节点 | 普通情况 |
> | 4 → 4 → 4，取 1 | 第 3 个节点 | 同值不同位置 |
> | 4 → 4 → 4，取 3 | 第 1 个节点 | 后指针不动 |
> | 100 个节点，取 100 | 头节点 | 范围上端 |
>
> **面试开场，约 30 秒**
>
> 从头到空要走 n 步，所以我先让一支指针独走 cnt 步，两支再同步前进。前者到空时，后者恰好走完 n 减 cnt 步，就是要找的原节点。全程不改链，额外常数空间。先测 cnt 为一和等于链长。
>
> **追问一　前指针只先走 cnt−1 步能做吗？**
>
> 可以，改用前指针停在最后一个真实节点的约定。它先走 cnt−1 步，再走到末节点还剩 (n−1)−(cnt−1)=n−cnt 步。两套约定的起点和终点必须成对使用。
>
> **追问二　若 cnt 可能非正或大于链长呢？**
>
> 先约定非法返回空。cnt 小于等于 0 时直接返回。先行循环每步在读 next 前检查 ahead 是否为空。恰走完最后一步才变空是合法的，不能误判。
>
> **合上重写**　先用一项训练画出“尾节点”和“尾后空位”，从这两个位置的区别推回循环条件。
>
> 卡住先回看 [[栈、队列和链表怎样改顺序]]。

## 换个条件再试

要找目标的前一个节点以便删除。若目标正好是头，允许返回临时前邻用于函数内部改接。输入 3 → 5 → 7 → 2，cnt=2。

> [!hint]- 变式提示一
> 先在原头前放 D。

> [!hint]- 变式提示二
> ahead 从原头出发，behind 从 D 出发，步数和停止条件不变。

> [!answer]- 变式解答
> ahead 先走两步到 7，再一起走两步。behind 从 D 到 3 再到 5，恰是 7 的前邻。cnt=4 时它停在 D，直接改 D.next 即可。局部 D 的地址不能交给函数外使用。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0019 删除链表的倒数第 N 个结点|19 删除链表的倒数第 N 个结点]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR123 图书整理 I|LCR123 图书整理 I]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
