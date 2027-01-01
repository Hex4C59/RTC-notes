---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 125 · 图书整理 II

简单 · [力扣原题](https://leetcode.cn/problems/yong-liang-ge-zhan-shi-xian-dui-lie-lcof/) · Interview 75

旧题索引　剑指 Offer 09 用两个栈实现队列。下面按现行 C++ 接口练习。已做过第 232 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

读者来到图书馆排队借还书，图书管理员使用两个书车来完成整理借还书的任务。书车中的书从下往上叠加存放，图书管理员每次只能拿取书车顶部的书。排队的读者会有两种操作：

- `push(bookID)`：把借阅的书籍还到图书馆。
- `pop()`：从图书馆中借出书籍。

为了保持图书的顺序，图书管理员每次取出供读者借阅的书籍是 最早 归还到图书馆的书籍。你需要返回 每次读者借出书的值 。

如果没有归还的书可以取出，返回 `-1` 。

示例 1：

```text
输入：
["BookQueue", "push", "push", "pop"]
[[], [1], [2], []]
输出：
[null,null,null,1]
解释：
MyQueue myQueue = new MyQueue();
myQueue.push(1); // queue is: [1]
myQueue.push(2); // queue is: [1, 2] (leftmost is front of the queue)
myQueue.pop(); // return 1, queue is [2]
```

提示：

- `1 <= bookID <= 10000`
- 最多会对 `push`、`pop` 进行 `10000` 次调用

## 大白话解释

图书馆有两辆书车，每辆只能把书放在最上面，也只能拿走最上面那本。读者还书时放入一本，借书时应交出所有待借书里最早还来的那本。若已经没有书，借书操作返回 −1。

**数据范围**　书号在 1 到 10000，放和取合计最多 10000 次。每次还书只登记，不返回书号。题面用 push、pop 描述动作，核对到的 C++ 起始代码使用 CQueue，其中 appendTail 对应还书，deleteHead 对应借出。

**自己手算**　依次还 4、还 8、借一次、还 6、连续借三次。请写下四次借书各拿到什么。第三本书 6 还来时，8 和 6 谁应该先被借走？

## 独立思考

先只看前两本。第一辆车底下是 4，上面是 8。只能从顶端拿书，怎样把 4 变成另一辆车的顶端？做完这一步之后，有没有必要立即把书全部搬回去？

```algo-demo
LCR125
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR125.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 一摞书逐本搬到另一辆车，原来在最下面的恰好来到最上面。

> [!hint]- 提示二　上一步能留下什么
> 把一辆留给新还的，另一辆留给已经翻好顺序、等着借出的。

> [!hint]- 提示三　下一步怎么改
> 只有待借车空了才把归还车所有书倒过去。倒完仍空就返回 −1，否则取待借车最上面那本。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[栈、队列和链表怎样改顺序]]。
>
> **从头算一遍**
>
> 把所有书放在第一辆车。每借一本就把整摞搬到第二辆，取走最上面的旧书，再把余下的搬回去。4、8 搬过去先见 8 再见 4，于是 4 在最上面，借出顺序正确。下次若又搬一遍，旧书会被反复搬动。先还 5000 本再借完，来回搬动累计约 2500 万次。
>
> **找出可以省掉的工作**
>
> 搬回去没有帮助。第二辆车上剩下的书已经按借出所需的次序排列，后来归还的都比它们新。让新书在第一辆车排队，旧书借完再搬。这两辆车各自后进先出，叫栈。合起来实现谁先还就先借谁的队列。两车之间只沿一个方向搬，每本最多搬一次。
>
> **一轮一轮地看**
>
> 每一列都从车底写到车顶，最右边可以直接拿。用空表示车上没有书。
>
> | 动作 | returned 归还车 | ready 待借车 | 返回或原因 |
> |---|---|---|---|
> | 还 4 | 4 | 空 | 只进归还车 |
> | 还 8 | 4、8 | 空 | 8 在 4 上面 |
> | 借，先搬 8 | 4 | 8 | 待借车原来为空 |
> | 继续搬 4 | 空 | 8、4 | 这一批搬完 |
> | 取顶 | 空 | 8 | 4 |
> | 还 6 | 6 | 8 | 两摞不混 |
> | 借 | 6 | 空 | 8 |
> | 借，先搬 6 | 空 | 6 | 此时才搬 |
> | 取顶 | 空 | 空 | 6 |
> | 再借 | 空 | 空 | −1 |
>
> ```text
> 归还车底 [4 8] 顶   →  先搬 8 再搬 4  →  待借车底 [8 4] 顶
>                                                         ↑ 先借
> ```
>
> **为什么能得到答案**
>
> 任何一次操作结束后，按待借车从顶到底，再接归还车从底到顶，就能读出完整队列。两辆空车时成立。归还只在最后增加一项。待借车非空时，取顶正好去掉最早的一项。为空时整摞搬过去，把原来从底到顶的次序改成从顶到底读，借书顺序未变。两车都空才能报告无书。
>
> **耗时和占用**
>
> 一次借书可能触发 n 本书的搬动，最坏 O(n)。若一共做 m 次操作，每本书最多进归还车一次、从那里出一次、进待借车一次、最终借走一次，所有动作总数 O(m)。平均分到每次是均摊 O(1)，不保证每次都很快。还留着 n 本时两栈合计存 n 项，空间 O(n)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `CQueue` 是保存两车状态的对象。`returned` 存新还的，`ready` 存已经搬好的一批。
> - `value` 是刚还的书号。`book` 在删除栈顶前保留将要交回的书号。
>
> **先写骨架**
>
> 还书进第一栈，第二栈空了才倒，判空后取顶并弹出。
>
> **逐行核对关键动作**
>
> 1. 两个 stack 是类成员，不会在一次函数返回后消失。构造后都为空。
> 2. `appendTail` 只调用 returned.push。借出时先问 ready.empty，车上还有旧书就不搬。
> 3. 搬动时先用 top 读取，再把值放进 ready，之后才用 pop 删除原处。pop 本身不交回书号。
> 4. 搬完再检查一次空车。非空时同样先记住 ready.top，再弹出并返回这个值。

> [!answer]- 力扣提交版　查看完整代码
> 以[原题 C++ 模板](https://leetcode.cn/problems/yong-liang-ge-zhan-shi-xian-dui-lie-lcof/)的 CQueue 为准。若练习环境显示的是 BookQueue 和 push、pop，按环境改类名、构造名和两个公开方法名，操作次序不变。
>
> ```cpp
> #include <stack>
>
> class CQueue {
>     std::stack<int> returned;
>     std::stack<int> ready;
>
> public:
>     CQueue() = default;
>     void appendTail(int value) { returned.push(value); }
>     int deleteHead() {
>         if (ready.empty()) {
>             while (!returned.empty()) {
>                 ready.push(returned.top());
>                 returned.pop();
>             }
>         }
>         if (ready.empty()) return -1;
>         int book = ready.top();
>         ready.pop();
>         return book;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR125.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR125.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <stack>
>
> class CQueue {
>     std::stack<int> returned;
>     std::stack<int> ready;
>
> public:
>     CQueue() = default;
>     void appendTail(int value) { returned.push(value); }
>     int deleteHead() {
>         if (ready.empty()) {
>             while (!returned.empty()) {
>                 ready.push(returned.top());
>                 returned.pop();
>             }
>         }
>         if (ready.empty()) return -1;
>         int book = ready.top();
>         ready.pop();
>         return book;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     CQueue library;
>     library.appendTail(4);
>     library.appendTail(8);
>     std::cout << library.deleteHead() << '\n';
>     library.appendTail(6);
>     std::cout << library.deleteHead() << '\n';
>     std::cout << library.deleteHead() << '\n';
>     std::cout << library.deleteHead() << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 4
> 8
> 6
> -1
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR125` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR125.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　每次借书都执行 `while(!returned.empty())`，不看 ready 里是否还有旧书。
>
> 还 4 和 8，借出 4 后 ready 还有 8。这时还 6，若下次把 6 叠到 8 上面，就会把后来的 6 提前借出去。
>
> **写完按顺序自测**
>
> | 操作 | 借出的序列 | 检查 |
> |---|---|---|
> | 直接借 | −1 | 两车空 |
> | 还 4，再借 | 4 | 只搬一本 |
> | 还 4、8，借，还 6，再借三次 | 4、8、6、−1 | 分两批 |
> | 按 1 到 5000 归还后借完 | 仍按 1 到 5000 | 调用次数上限 |
>
> **面试开场，约 30 秒**
>
> 单个栈只能先拿最近的一本。我让新还的先进一栈，等另一栈空了再整批倒过去，最早来的就到了栈顶。每本最多搬一次，借书均摊常数时间。先测空借，再测旧书未借完时又有人还新书。
>
> **追问一　为什么不能只从第一辆搬一本？**
>
> 归还 4 再归还 8，只搬顶上的 8 就先拿到了最新的。必须把它下面更旧的书也翻上来。
>
> **追问二　若还要看队首但不借出呢？**
>
> 复用“待借车空时才搬”的步骤。检查非空后只读取 ready.top，不执行 pop，空时按约定返回 −1。第 232 题有对应操作。
>
> **合上重写**　画两摞书，专门停在旧车剩 8、新车刚来 6 的那一刻。先决定谁能被借，再写倒书条件。
>
> 卡住先回看 [[栈、队列和链表怎样改顺序]]。

## 换个条件再试

增加“是否还有书”的查询，不能搬书。还 4、8，借一次，还 6，再借一次后回答。

> [!hint]- 变式提示一
> 哪辆可能空而另一辆不空？

> [!hint]- 变式提示二
> 同时检查两栈。

> [!answer]- 变式解答
> 此时 8 已借出，ready 空，returned 仍有 6。只要至少一边非空就还有书，可写 `!ready.empty() || !returned.empty()`，耗时常数。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0232 用栈实现队列|232 用栈实现队列]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
