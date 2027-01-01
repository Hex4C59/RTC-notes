---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 167 · 招式拆解 I

中等 · [力扣原题](https://leetcode.cn/problems/zui-chang-bu-han-zhong-fu-zi-fu-de-zi-zi-fu-chuan-lcof/) · Interview 75

旧题索引　剑指 Offer 48 最长不含重复字符的子字符串。下面按现行 C++ 接口练习。已做过第 3 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

某套连招动作记作序列 `arr`，其中 `arr[i]` 为第 `i` 个招式的名字。请返回 `arr` 中最多可以出连续不重复的多少个招式。

示例 1：

```text
输入：
arr = "dbascDdad"
输出：
6
解释：
因为连续且最长的招式序列是 "dbascD" 或 "bascDd"，所以其长度为 6。
```

示例 2：

```text
输入：
arr = "KKK"
输出：
1
解释：
因为无重复字符的最长子串是
"K"
，所以其长度为 1。
```

示例 3：

```text
输入：
arr = "pwwkew"
输出：
3
解释：
因为连续且最长的招式序列是 "wke"，所以其长度为 3。
请注意区分
子串
与
子序列
的概念：你的答案必须是
连续招式
的长度，也就是
子串
。而 "pwke" 是一个非连续的
子序列
，不是
子串
。
```

提示：

- `0 <= arr.length <= 40000`
- `arr` 由英文字母、数字、符号和空格组成。

注意：本题与主站 3 题相同：[https://leetcode.cn/problems/longest-substring-without-repeating-characters/](https://leetcode.cn/problems/longest-substring-without-repeating-characters/)

## 大白话解释

一串招式按出手顺序排好，每个字符代表一次出手。选一段连续的动作，要求其中每种招式最多出现一次。交回能选出的最大长度。只许从两头裁掉一些动作，中间不能跳过。

**数据范围**　动作串 arr 长 0 到 40000，含英文字母、数字、符号和空格。K 与 k 是两种招式，空格也会占一个位置。按题目的单字节字符处理。空串的答案为 0。

**自己手算**　给 `kmmKk`。试着从第 0 格一路往右。第二个 m 出现时，只拿掉从左数第一个字符够不够？最后的 k 能否与 K 同时保留？

## 独立思考

先圈出目前没有重复的一段。下一格新加入一个 m，原来这段里谁可能突然出现两次？如果能知道它现在有几份，是否需要重新检查其他字符？

```algo-demo
LCR167
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR167.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 加入新字符之前，所有已保留的字符最多各有一份。

> [!hint]- 提示二　上一步能留下什么
> 记录当前这段里每个字符的次数。只检查刚加入的字符有没有超过一次。

> [!hint]- 提示三　下一步怎么改
> 只要仍有两份，就从最左移走一格，并把被移走的字符次数减一。没有重复以后再量长度。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[从数组到滑动窗口]]。
>
> **从头算一遍**
>
> 把每个位置都当成开头，往后一个个试，碰到重复就停。从第 0 格最多拿 km，从第 1 格只能拿 m，从第 2 格得到 mKk，再往后是 Kk、k。最长 3。每个开头都查到了它能到达的最远处，答案不会漏。若不提早停而把所有区间都列出来，四万格就有 800020000 个区间。即便遇重即停，也会从很多相邻的开头重复读同一段字符。
>
> **找出可以省掉的工作**
>
> 加入第二个 m，原有的 km 加上新 m 变成 kmm。挪走 k 时两个 m 仍在，再挪走旧 m 才行。刚才的工作不用全重来。记一张次数表，哪个字符进来就加一，哪个出去就减一。左右边界之间的部分一直连续，这叫滑动窗口。这里刻意一步步移动左端，便于看清旧记录何时离开。第 3 题再尝试记下标，一次跳过旧字符。
>
> **一轮一轮地看**
>
> 下标 0 到 4 依次是 k、m、m、K、k。表里只写三个字符的次数，顺序是 k、m、K。
>
> | 读到或移走 | 左端和右端 | 窗口内容 | 三项计数 | 能否结算、best |
> |---|---|---|---|---|
> | 开始 | 0，尚无右端 | 空 | 0、0、0 | 0 |
> | 读 0 号 k | 0 到 0 | k | 1、0、0 | 长度 1，best=1 |
> | 读 1 号 m | 0 到 1 | km | 1、1、0 | 长度 2，best=2 |
> | 读 2 号 m | 0 到 2 | kmm | 1、2、0 | 有重复，暂不结算 |
> | 移走 0 号 k | 1 到 2 | mm | 0、2、0 | 仍有重复 |
> | 移走 1 号 m | 2 到 2 | m | 0、1、0 | 长度 1，best 仍为 2 |
> | 读 3 号 K | 2 到 3 | mK | 0、1、1 | 长度 2，best 仍为 2 |
> | 读 4 号 k | 2 到 4 | mKk | 1、1、1 | 长度 3，best=3 |
>
> ```text
> k m m K k
> × × └───┘   最后一次结算的范围
> ```
>
> 被划掉的 k 已经不在计数里。末尾再读 k 时不会把窗口错误缩短。
>
> **为什么能得到答案**
>
> 每轮结算时，窗口是以当前格结尾的最长无重复连续段。开始为空。新字符进来只可能与它自己的旧副本冲突。要保留新字符，就必须丢掉旧副本和它左边所有格。循环刚好删到旧副本离开就停。更早舍弃的起点原本就含重复，右边继续添加不会让重复消失。因此现在左端已经尽量靠左。对所有右端的长度取最大，就覆盖全串最优选择。
>
> **耗时和占用**
>
> n 个字符各进入一次，又至多离开一次，内层 while 累计最多 n 次。计数表的 256 个位置初始化一次，时间 O(n+256)，在本题里记作 O(n)。表长固定，工作空间 O(1)。按值传入字符串时，实参若被复制还会占 O(n) 空间。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `arr` 是动作串，`left` 和 `right` 表示当前段含两端的下标。`best` 保留所有合法段中的最长长度。
> - `count` 按字节值计数，`incoming` 是新加入的一种，`outgoing` 是当前移走的一种。它们可能不同。
>
> **先写骨架**
>
> 清零次数表，每进一个字符先计数，逐个移出直到恢复合法，最后量长度并留最大。
>
> **逐行核对关键动作**
>
> 1. 花括号 `count{}` 把整张计数表从 0 开始。每次调用都重建，空串不用进循环。
> 2. 将字符转成 unsigned char 再当下标，按题目字符范围和常用 8 位字节环境索引 0 到 255。
> 3. 先加进入者次数，再反复检查这一项。每次从 arr[left] 读出真正离开的字符，先减次数再增加 left。
> 4. 窗口合法后才用 `right-left+1` 算长度。两端都算在内，用 max 留下以前可能更好的结果。

> [!answer]- 力扣提交版　查看完整代码
> ```cpp
> #include <algorithm>
> #include <array>
> #include <string>
>
> class Solution {
> public:
>     int dismantlingAction(std::string arr) {
>         std::array<int, 256> count{};
>         int left = 0;
>         int best = 0;
>         for (int right = 0; right < static_cast<int>(arr.size()); ++right) {
>             unsigned char incoming = static_cast<unsigned char>(arr[right]);
>             ++count[incoming];
>             while (count[incoming] > 1) {
>                 unsigned char outgoing = static_cast<unsigned char>(arr[left]);
>                 --count[outgoing];
>                 ++left;
>             }
>             best = std::max(best, right - left + 1);
>         }
>         return best;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR167.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR167.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <algorithm>
> #include <array>
> #include <string>
>
> class Solution {
> public:
>     int dismantlingAction(std::string arr) {
>         std::array<int, 256> count{};
>         int left = 0;
>         int best = 0;
>         for (int right = 0; right < static_cast<int>(arr.size()); ++right) {
>             unsigned char incoming = static_cast<unsigned char>(arr[right]);
>             ++count[incoming];
>             while (count[incoming] > 1) {
>                 unsigned char outgoing = static_cast<unsigned char>(arr[left]);
>                 --count[outgoing];
>                 ++left;
>             }
>             best = std::max(best, right - left + 1);
>         }
>         return best;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     std::cout << Solution().dismantlingAction("kmmKk") << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 3
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR167` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR167.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　删左端时误写成 `--count[incoming]`。
>
> 读到 kmm 时离开的是 k，错把 m 的次数从 2 降为 1，窗口里还留着 mm。再加 K 会把 mmK 当成合法长度 3。对 `kmmK` 正确答案只有 2。
>
> **写完按顺序自测**
>
> | 动作 | 答案 | 检查 |
> |---|---|---|
> | 空串 | 0 | 没有结算机会 |
> | 一个空格 | 1 | 空格参与 |
> | AAa | 2 | 大小写不同 |
> | abba | 2 | 重复时可能删多次 |
> | kmmKk | 3 | 先出后进 |
> | 四万个 x | 1 | 重复到末尾 |
>
> **面试开场，约 30 秒**
>
> 我让右端每次加入一个字符，维护窗口内真实次数。只要新字符有两份，就逐个从左移走，直到刚好没有重复，此时更新最长长度。左右端都不会退，时间线性。我会用重复发生在中间、含空格和大小写的例子自测。
>
> **追问一　用 if 每次只删一次，为什么有时也能得到对的长度？**
>
> 另有一种只维护可能增大的最大长度的写法，允许暂时存在不合法的窗口。它不能用本页“结算时窗口一定合法”的证明。若要逐轮输出合法窗口或统计合法段总数，应把重复完全移走。
>
> **追问二　每种招式最多能出现两次呢？**
>
> 计数方式不变，循环条件换成新进入者次数大于 2。先前合法时仍只有新进入者可能超限，删到只剩两份再结算。
>
> **合上重写**　给 incoming 和 outgoing 分别画箭头。用 kmmK 重演错法，说出究竟哪一个字符应该减一。
>
> 卡住先回看 [[从数组到滑动窗口]]。

## 换个条件再试

输入 `aba`，求不重复的非空连续段一共有多少个，按位置区分。

> [!hint]- 变式提示一
> 分最后一格统计。

> [!hint]- 变式提示二
> 窗口合法时从 left 到 right 的任一位置都可以做起点。

> [!answer]- 变式解答
> 三个右端依次贡献 1、2、2，合计 5。最后一轮窗口为 ba，只贡献 ba 和 a。把求最大值改成把各轮长度加起来，较大范围时用 64 位总数。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0003 无重复字符的最长子串|3 无重复字符的最长子串]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0076 最小覆盖子串|76 最小覆盖子串]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0438 找到字符串中所有字母异位词|438 找到字符串中所有字母异位词]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
