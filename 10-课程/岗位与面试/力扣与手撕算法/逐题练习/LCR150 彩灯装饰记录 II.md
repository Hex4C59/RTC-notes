---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 150 · 彩灯装饰记录 II

简单 · [力扣原题](https://leetcode.cn/problems/cong-shang-dao-xia-da-yin-er-cha-shu-ii-lcof/) · Interview 75

旧题索引　剑指 Offer 32-II 从上到下打印二叉树 II。下面按现行 C++ 接口练习。已做过第 102 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

一棵圣诞树记作根节点为 `root` 的二叉树，节点值为该位置装饰彩灯的颜色编号。请按照从左到右的顺序返回每一层彩灯编号，每一层的结果记录于一行。

示例 1：

```text
输入：
root = [8,17,21,18,null,null,6]
输出：
[[8],[17,21],[18,6]]
```

提示：

1. `节点总数 <= 1000`

注意：本题与主站 102 题相同：[https://leetcode.cn/problems/binary-tree-level-order-traversal/](https://leetcode.cn/problems/binary-tree-level-order-traversal/)

## 大白话解释

给一棵二叉树，每个节点上都有一个彩灯编号。从最上层开始，每层从左往右记录。现在要把每一层单独装进一行，所以返回一个由多行整数数组组成的结果，每行可以有不同长度。

**数据范围**　节点数最多 1000。没有灯的位置直接略过，不给空位置写 0。整棵树为空时应当返回零行。只有一盏灯时返回一行，里面一个编号。

**自己手算**　9 的孩子是 3、7。3 的孩子是 2、6，7 只有右孩子 4。按层在纸上分行。若头两行已写成 9 和 3、7，下一行是否需要给 7 缺少的左孩子空出一格？

## 独立思考

假如手里只有上一题交回的一长串编号，有没有办法唯一判断每一行该在何处结束？倒过来想，程序还握着节点地址时，在哪一刻最清楚谁属于下一层？

```algo-demo
LCR150
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR150.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 根自己占一层。当前层所有灯的直接孩子恰好组成下一层。

> [!hint]- 提示二　上一步能留下什么
> 手里分开放两张名单，当前层名单只读，新发现的灯全写到另一张。

> [!hint]- 提示三　下一步怎么改
> 每轮先给结果加一条空行，只把当前名单里的编号写进去。等整层结束，再交换两张名单。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[用树和堆安排任务]]。
>
> **从头算一遍**
>
> 可以先扫树给每个节点算好层号。接着为第 1 层、第 2 层分别遍历全部记录，只抄层号相符的编号，并保持同层从左到右。例子有三层，反复筛选能得到三行。若有 n 盏灯和 h 层，反复扫需 O(nh)，一千盏排成一根长链就要约一百万次判断。
>
> **找出可以省掉的工作**
>
> 层与层的关系已经在树的连接里。最开始 current 只有根 9，把 9 抄入第一行，同时记下 3、7 是下一层。等这层抄完，再让写好的下一层名单接替 current。这种按层处理的办法不必先知道总层数，也不必给每个节点存层号。两份 vector 就能把分行的时机表示清楚。
>
> **一轮一轮地看**
>
> 编号只是为了看图。两张名单实际存的是节点地址。
>
> ```text
>            9            第 1 行
>          /   \
>         3     7         第 2 行
>        / \     \
>       2   6     4       第 3 行
> ```
>
> 开始时 rows 没有行。每轮进入循环先另开一行，前几轮写好的行不再动。
>
> | 当前名单 | 正在抄 | 本轮已写的行 | following 收到的下一层 | 随后做什么 |
> |---|---|---|---|---|
> | 9 | 9 | 9 | 3、7 | 本层结束，交换 |
> | 3、7 | 3 | 3 | 2、6 | 继续读当前的 7 |
> | 3、7 | 7 | 3、7 | 2、6、4 | 交换 |
> | 2、6、4 | 2 | 2 | 空 | 继续 |
> | 2、6、4 | 6 | 2、6 | 空 | 继续 |
> | 2、6、4 | 4 | 2、6、4 | 空 | 交换后 current 为空，结束 |
>
> 最后得到三行。示例程序用方括号把一个个编号分开，换行表示换层。
>
> ```text
> [9]
> [3][7]
> [2][6][4]
> ```
>
> **为什么能得到答案**
>
> 每轮开始时 current 恰好存着本层全部真实节点，且从左到右排列。根层只有一项，成立。按名单次序处理父节点，各自先写左再写右，较左父节点的所有孩子都在较右父节点的孩子之前。所有下一层节点只加入一次。因此 following 完成后恰好代表整层。交换时已有结果行完整，重复到没有下一层就结束。
>
> **耗时和占用**
>
> n 个节点分别加入名单一次，读值一次，检查左右孩子各一次。每层交换两个默认分配器的 vector 只交换内部存储信息，不逐项复制，总时间 O(n)。相邻两层同时在手，最宽有 w 项时额外 O(w)。答案的整数和行本身共 O(n)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `root` 是第一层唯一的节点地址。`current` 保存本层地址，`following` 临时积累下一层。
> - `lamp` 是当前访问的灯。`rows` 保存已建立的所有行，`rows.back()` 指最后建立的那一行。
>
> **先写骨架**
>
> 先建根名单，逐层开一行，抄本层、收下一层，层末交换。
>
> **逐行核对关键动作**
>
> 1. 先判空，再建立只有 root 的 current。不能把空地址也当成一盏灯。
> 2. 每轮在循环内重新建空 following，再用 `rows.emplace_back()` 增加一行空的整数数组。
> 3. 范围循环只读 current 的地址，往 rows 最后一行写值。把左右孩子加到 following，别一边遍历 current 一边往里面追加。
> 4. `current.swap(following)` 在这一层全部处理完才执行。旧 current 换到 following，离开本轮时自动销毁的只是地址容器，树上节点由调用方管理。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 TreeNode。只提交解题类和所需标准头文件。示例用 main 里的局部节点建树。测试用独立容器保留节点，算法只借用地址。
>
> ```cpp
> #include <vector>
>
> class Solution {
> public:
>     std::vector<std::vector<int>> decorateRecord(TreeNode* root) {
>         std::vector<std::vector<int>> rows;
>         if (root == nullptr) return rows;
>         std::vector<TreeNode*> current{root};
>         while (!current.empty()) {
>             std::vector<TreeNode*> following;
>             rows.emplace_back();
>             for (TreeNode* lamp : current) {
>                 rows.back().push_back(lamp->val);
>                 if (lamp->left) following.push_back(lamp->left);
>                 if (lamp->right) following.push_back(lamp->right);
>             }
>             current.swap(following);
>         }
>         return rows;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR150.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR150.cpp)，它引用上面同一份实现。
>
> ```cpp
> struct TreeNode {
>     int val;
>     TreeNode* left;
>     TreeNode* right;
>
>     TreeNode() : val(0), left(nullptr), right(nullptr) {}
>     TreeNode(int value) : val(value), left(nullptr), right(nullptr) {}
>     TreeNode(int value, TreeNode* a, TreeNode* b) : val(value), left(a), right(b) {}
> };
> #include <vector>
>
> class Solution {
> public:
>     std::vector<std::vector<int>> decorateRecord(TreeNode* root) {
>         std::vector<std::vector<int>> rows;
>         if (root == nullptr) return rows;
>         std::vector<TreeNode*> current{root};
>         while (!current.empty()) {
>             std::vector<TreeNode*> following;
>             rows.emplace_back();
>             for (TreeNode* lamp : current) {
>                 rows.back().push_back(lamp->val);
>                 if (lamp->left) following.push_back(lamp->left);
>                 if (lamp->right) following.push_back(lamp->right);
>             }
>             current.swap(following);
>         }
>         return rows;
>     }
> };
> #include <iostream>
>
> int main() {
>
>     TreeNode lamp2(2), lamp6(6), lamp4(4);
>     TreeNode left(3, &lamp2, &lamp6);
>     TreeNode right(7, nullptr, &lamp4);
>     TreeNode root(9, &left, &right);
>
>     for (const auto& row : Solution().decorateRecord(&root)) {
>         for (int color : row)
>             std::cout << '[' << color << ']';
>         std::cout << '\n';
>     }
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> [9]
> [3][7]
> [2][6][4]
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR150` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR150.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　把 `rows.emplace_back()` 挪到每次处理 lamp 时才调用。
>
> 根 9 有两个孩子 3、7。本来只该得到两行，错误写法会得到 9 一行，3 一行，7 又一行。一次处理节点和一次处理整层是两个不同的时刻。
>
> **写完按顺序自测**
>
> | 树 | 输出各行，以斜线分行 | 检查 |
> |---|---|---|
> | 空 | 零行 | 没有多一行空行 |
> | 只有 0 | 0 | 值为 0 的节点 |
> | 根 9 和孩子 3、7 | 9 / 3、7 | 同层放在一起 |
> | 例子 | 9 / 3、7 / 2、6、4 | 缺左孩子不占位置 |
> | 1000 项单向长链 | 1000 行，每行一项 | 每次交换都换层 |
>
> **面试开场，约 30 秒**
>
> 我把本层的地址放在一份名单里。读每个节点时把值写到本行，把孩子按顺序放进下一份名单。整层处理完才交换，这样不会提前读到下一层。每个节点处理一次。我会先测空树和同层有两个孩子的树。
>
> **追问一　能像第 102 题一样只用一个队列吗？**
>
> 可以。每层开始先取一次队列长度，严格取出这么多个节点。排在它们后面的孩子留到下一轮，效果与交换两份名单相同。
>
> **追问二　如果只要每一层最右侧那个编号呢？**
>
> 保持当前名单从左到右，结果只加入 current.back() 指向的编号。其他节点仍要访问并收集它们的孩子，最右父节点可能没有孩子。
>
> **合上重写**　用相同扁平结果 1、2、3 画一棵三层链和一棵两层树。指出哪一个循环能区分这两种分行。
>
> 卡住先回看 [[用树和堆安排任务]]。

## 换个条件再试

只返回每一层实际装了几盏灯，并判断哪层最多。若相同取较浅层。

> [!hint]- 变式提示一
> 在每轮处理前整层已经到齐。

> [!hint]- 变式提示二
> 用 current.size()，只在严格超过原最大值时更新。

> [!answer]- 变式解答
> 例子各层是 1、2、3 盏，第 3 层最多。缺失的孩子从未进入名单，不计数。空树得到空数组，最宽层号可以另约定为 0。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR149 彩灯装饰记录 I|LCR149 彩灯装饰记录 I]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0102 二叉树的层序遍历|102 二叉树的层序遍历]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
