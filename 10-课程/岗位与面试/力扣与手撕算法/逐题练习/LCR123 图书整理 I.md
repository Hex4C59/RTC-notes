---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 123 · 图书整理 I

简单 · [力扣原题](https://leetcode.cn/problems/cong-wei-dao-tou-da-yin-lian-biao-lcof/) · Interview 75

旧题索引　剑指 Offer 06 从尾到头打印链表。下面按现行 C++ 接口练习。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

书店店员有一张链表形式的书单，每个节点代表一本书，节点中的值表示书的编号。为更方便整理书架，店员需要将书单倒过来排列，就可以从最后一本书开始整理，逐一将书放回到书架上。请倒序返回这个书单链表。

示例 1：

```text
输入：
head = [3,6,4,1]
输出：
[1,4,6,3]
```

提示：

`0 <= 链表长度 <= 10000`

## 大白话解释

店员从一本书的记录出发，每条记录都写着书号和下一条记录的地址。请把最后一本的书号排在结果的第一格，倒着列出全部书号。返回一排整数。原来的记录还要能从头按原顺序读。

**数据范围**　有 0 到 10000 个节点。节点就是一条记录，val 是书号，next 指向下一条。尾节点的 next 是 nullptr，表示后面没有书。题目只要求返回数组，这里额外练习不改动输入。

**自己手算**　书号按 4 → 3 → 8 排列，结果有几格，各写什么？如果拿到 8 的地址，能借它的 next 直接找到前面的 3 吗？

## 独立思考

你手里只有一张朝后指的书单，同时需要一份新的答案数组。先考虑怎么把书号抄全，再考虑在哪里最容易调换次序。

```algo-demo
LCR123
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR123.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 链表只能顺着下一条走，数组却可以直接读任意一个下标。

> [!hint]- 提示二　上一步能留下什么
> 边走边把书号追加到结果里，抄完后在结果上操作。

> [!hint]- 提示三　下一步怎么改
> 只交换首尾的两个书号，再向中间靠近。两端碰到一起时中间那一本无需再动。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[栈、队列和链表怎样改顺序]]。
>
> **从头算一遍**
>
> 先数出三本。要找最后一本，从 4 出发走两步到 8。再从头走一步找 3，最后取 4。依次取出第 n 本到第 1 本，肯定符合倒序。可是每次都从第一本走，n 本要重复走 (n−1)+(n−2)+…+1 步，一万本约五千万步。还能看出为什么没法从尾部直接倒走，记录里只有下一条的地址。
>
> **找出可以省掉的工作**
>
> 改成一次抄完。读到 4 先写 4，再写 3，再写 8。数组支持直接找下标，正好把第一格和最后一格交换，让两本书都到自己的最终位置。每轮再固定两格，就完成倒序。既然返回值本来就要求装下所有编号，可以直接借用这份数组，不用再准备一份栈，也不必让链表的箭头掉头。
>
> **一轮一轮地看**
>
> 字母 A、B、C 代表三张不同的记录。改的只是读记录时手上的位置，书单本身前后完全一样。
>
> ```text
> 读取前  head → A(4) → B(3) → C(8) → 空
> 读取后  head → A(4) → B(3) → C(8) → 空
> 结果数组          4   3   8
>                   └─交换─┘
> 最终              8   3   4
> ```
>
> | 当前 node | 追加的号 | books | 下一条 |
> |---|---|---|---|
> | A | 4 | 4 | B |
> | B | 3 | 4、3 | C |
> | C | 8 | 4、3、8 | 空，读取结束 |
>
> | left、right | saved | 先写左格 | 再写右格 | 移动后 |
> |---|---|---|---|---|
> | 0、2 | 4 | 8、3、8 | 8、3、4 | 1、1，停止 |
>
> saved 在中间那一刻很有用，数组里已经找不到旧的 4。
>
> **为什么能得到答案**
>
> 第一次循环过了几条记录，数组就按原顺序装有几本书号。每次只追加当前一条，因此不会遗漏。第二次每轮开始，区间以外都已到达倒序位置。首尾互换恰好把这两个位置补好，再缩小区间，之前确认的格都不动。区间为空或只剩中间一格时，全部完成。
>
> **耗时和占用**
>
> n 个节点访问 n 次，数组尾部追加均摊常数时间，交换 n/2 向下取整次，合计 O(n)。答案数组 O(n)，算法还用固定个下标、指针和一个临时整数。除结果容器及其扩容开销外，工作空间 O(1)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `head` 是第一条的地址，`node` 是当前要抄的记录。`books` 是要返回的书号数组。
> - `left` 和 `right` 是还没放好的首尾位置。`saved` 暂存被覆盖的左格值。
>
> **先写骨架**
>
> 顺着 next 抄值，令右界为长度减一，首尾互换直到相遇。
>
> **逐行核对关键动作**
>
> 1. `node!=nullptr` 时才允许读 `node->val`，意思是去 node 指向的记录取书号。
> 2. push_back 只追加编号。`node=node->next` 改变局部指针，不给任何节点的 next 赋值。
> 3. size 先转成 int 再减一，这样空表得到 −1。left 为 0，交换循环自然跳过。
> 4. 先存左格再用右格填左边，最后用 saved 填右边。左右各靠近一步后再检查条件。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 ListNode，提交解题类即可。本地示例用 main 里的节点，测试由外层统一管理节点寿命。函数只借用这些地址，不在函数里 delete 输入节点。
>
> ```cpp
> #include <vector>
>
> class Solution {
> public:
>     std::vector<int> reverseBookList(ListNode* head) {
>         std::vector<int> books;
>         for (ListNode* node = head; node != nullptr; node = node->next) {
>             books.push_back(node->val);
>         }
>         int left = 0;
>         int right = static_cast<int>(books.size()) - 1;
>         while (left < right) {
>             int saved = books[left];
>             books[left] = books[right];
>             books[right] = saved;
>             ++left;
>             --right;
>         }
>         return books;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR123.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR123.cpp)，它引用上面同一份实现。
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
> #include <vector>
>
> class Solution {
> public:
>     std::vector<int> reverseBookList(ListNode* head) {
>         std::vector<int> books;
>         for (ListNode* node = head; node != nullptr; node = node->next) {
>             books.push_back(node->val);
>         }
>         int left = 0;
>         int right = static_cast<int>(books.size()) - 1;
>         while (left < right) {
>             int saved = books[left];
>             books[left] = books[right];
>             books[right] = saved;
>             ++left;
>             --right;
>         }
>         return books;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     ListNode third(8);
>     ListNode second(3, &third);
>     ListNode first(4, &second);
>     for (int value : Solution().reverseBookList(&first))
>         std::cout << value << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 8
> 3
> 4
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR123` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR123.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　先写 `books[left]=books[right]`，紧接着 `books[right]=books[left]`。
>
> 书号 3、4。第一句已经把两个格子都改成 4，第二句只能再读到 4。拿 saved 留住原来的 3 才能换回去。
>
> **写完按顺序自测**
>
> | 书单 | 返回 | 检查 |
> |---|---|---|
> | 空 | 空数组 | 没有头节点可读 |
> | 6 | 6 | 中间那格不动 |
> | 3 → 4 | 4、3 | 交换要先暂存 |
> | 4 → 3 → 8 | 8、3、4 | 奇数长度 |
> | 2 → 1 → 1 → 2 | 2、1、1、2 | 重复书号都保留 |
> | 1 到 10000 | 10000 到 1 | 不逐本从头找 |
>
> **面试开场，约 30 秒**
>
> 题目只要倒序的书号数组。我会顺着 next 把书号抄进结果，再用两个下标在结果里首尾互换。每个节点只读一次，除返回数组外用常数个变量。写完检查空书单、两本书，以及原表是否仍能按原次序读。
>
> **追问一　能免去交换吗？**
>
> 可以先走一遍数出 n，建立 n 个位置的数组。第二遍顺着链表走，把每个书号从下标 n−1 开始向前填。时间同为线性，多走一遍链表。
>
> **追问二　若改为交回倒序的链表头，必须复用原节点呢？**
>
> 交换结果数组没用了。要让每个节点的 next 改指前一条。动 next 前必须记住还没读的下一条，否则会失去余下节点。再独立做 LCR 141。
>
> **合上重写**　先说清楚返回的是一排编号还是一条链。用两个数模拟不借临时格的错误，再自己写三句交换。
>
> 卡住先回看 [[栈、队列和链表怎样改顺序]]。

## 换个条件再试

只交回原书单最后两本的书号，顺序仍倒过来。输入 5 → 8 → 2 → 7。

> [!hint]- 变式提示一
> 读到当前一本时，未来可能用到之前的哪几本？

> [!hint]- 变式提示二
> 保留最近两个编号，另记已读数量是否达到两本。

> [!answer]- 变式解答
> 依次保存 5，5、8，8、2，2、7。最后交回 7、2。只有一本就交回这一本，空表交回空数组。所用空间不随书单变长。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0206 反转链表|206 反转链表]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0234 回文链表|234 回文链表]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
