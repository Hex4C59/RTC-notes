---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 149 · 彩灯装饰记录 I

中等 · [力扣原题](https://leetcode.cn/problems/cong-shang-dao-xia-da-yin-er-cha-shu-lcof/) · Interview 75

旧题索引　剑指 Offer 32-I 从上到下打印二叉树。下面按现行 C++ 接口练习。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

一棵圣诞树记作根节点为 `root` 的二叉树，节点值为该位置装饰彩灯的颜色编号。请按照从 左 到 右 的顺序返回每一层彩灯编号。

示例 1：

```text
输入：
root = [8,17,21,18,null,null,6]
输出：
[8,17,21,18,6]
```

提示：

1. `节点总数 <= 1000`

## 大白话解释

一棵二叉树上的每个节点有一盏彩灯，节点值是颜色编号。先读最顶上的那盏，再从左往右读第二层，再读第三层。把读到的颜色接成长长的一行，返回一个整数数组，不保留换行。

**数据范围**　节点最多 1000 个。每个节点最多有左、右两个孩子，缺一边时只读真正有灯的位置。编号相同的灯都要留下。没有根节点时返回空数组。

**自己手算**　根灯是 9，它左边是 3，右边是 7。3 下面有 2、6 两盏，7 只有右边的 4。读完 9 和 3 后应该先写 7 还是 2？为什么 7 下面空着的位置不用写编号？

## 独立思考

如果走到 3 就接着往它下面走，会漏过还在第二层的 7。怎样让先前等着的灯先读，又不忘记 3 下面的两盏？

```algo-demo
LCR149
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR149.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 左到右发现的孩子比现在还排着的灯都晚读。

> [!hint]- 提示二　上一步能留下什么
> 把等待读的节点地址按先后存起来。最早排进来的从前面取，新发现的排到最后面。

> [!hint]- 提示三　下一步怎么改
> 每次只拿队首，写下它的编号，接着依次把它的左孩子、右孩子送到队尾，空位置跳过。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[用树和堆安排任务]]。
>
> **从头算一遍**
>
> 可以拿两张纸，一张写这层所有节点，一张写下一层。第一张只有 9，读完记下 3、7。读 3、7 时再写 2、6、4。每层按从左到右的顺序产生下一层，所有真实节点只访问一次，O(n)。这个办法已经够快。现在结果只要一行，两层之间并不需要真的换纸。
>
> **找出可以省掉的工作**
>
> 把两张纸首尾接成一队。最前面是这一层还没读的，后面是下一层已找到的。读取时只拿最前一个，补充时只往最后写，这正是队列的先进先出规则。存地址而不是只存编号，因为取到 3 时还得通过它的 left 和 right 找到 2、6。按离根从近到远访问节点的过程叫广度优先遍历，也叫层序遍历。
>
> **一轮一轮地看**
>
> 图上的空缺不是一盏灯。队列从左到右为首到尾。
>
> ```text
>         9
>       /   \
>      3     7
>     / \     \
>    2   6     4
> ```
>
> | 取出前的队伍 | 读到 | 依次补入 | 取出后的队伍 | 已写的颜色 |
> |---|---|---|---|---|
> | 9 | 9 | 3、7 | 3、7 | 9 |
> | 3、7 | 3 | 2、6 | 7、2、6 | 9、3 |
> | 7、2、6 | 7 | 4 | 2、6、4 | 9、3、7 |
> | 2、6、4 | 2 | 无 | 6、4 | 9、3、7、2 |
> | 6、4 | 6 | 无 | 4 | 9、3、7、2、6 |
> | 4 | 4 | 无 | 空 | 9、3、7、2、6、4 |
>
> 第二轮结束，2、6 在 7 后面，所以 7 不会被隔层的灯抢先。
>
> **为什么能得到答案**
>
> 队首总是下一盏该读的灯。开始只有根。读掉一个节点时，当前层其他节点仍排在新孩子前面。越靠左的父节点越早处理，它的孩子也越早入队，同一父节点内先左后右，所以次序不会乱。每个非根节点恰好由唯一父节点加入一次，队伍空了就说明所有灯都已读出。
>
> **耗时和占用**
>
> 有 n 盏灯，每盏入队和出队各一次，检查两个孩子，结果尾部追加均摊常数，总时间 O(n)。若最宽一层有 w 盏，队里最多同时出现相邻两层的一部分，不超过 2w，额外空间 O(w)。保存结果还要 O(n)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `root` 指向根灯。`pending` 是排好顺序还没读的节点地址队列，`lamp` 是手中刚取出的节点。
> - `colors` 只存整数编号，顺序就是最终返回顺序。
>
> **先写骨架**
>
> 空树退出，队列放根，每轮取首、记值、先左后右排孩子。
>
> **逐行核对关键动作**
>
> 1. 先看 root 是否为空。空树直接返回初始的空数组，否则才放入队列。
> 2. `pending.front()` 取队首地址，保存好以后用 pop 把这个地址从队首去掉，真实节点仍在。
> 3. 把 lamp 指向的节点的 val 加到 colors 末尾。随后单独检查 left 和 right，先左后右，存在才加入。
> 4. 循环直到 pending 为空，返回一维数组，无需记录当前层号。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 TreeNode。只提交解题类和所需标准头文件。示例用 main 里的局部节点建树。测试用独立容器保留节点，算法只借用地址。
>
> ```cpp
> #include <queue>
> #include <vector>
>
> class Solution {
> public:
>     std::vector<int> decorateRecord(TreeNode* root) {
>         std::vector<int> colors;
>         if (root == nullptr) return colors;
>         std::queue<TreeNode*> pending;
>         pending.push(root);
>         while (!pending.empty()) {
>             TreeNode* lamp = pending.front();
>             pending.pop();
>             colors.push_back(lamp->val);
>             if (lamp->left != nullptr) pending.push(lamp->left);
>             if (lamp->right != nullptr) pending.push(lamp->right);
>         }
>         return colors;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR149.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR149.cpp)，它引用上面同一份实现。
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
> #include <queue>
> #include <vector>
>
> class Solution {
> public:
>     std::vector<int> decorateRecord(TreeNode* root) {
>         std::vector<int> colors;
>         if (root == nullptr) return colors;
>         std::queue<TreeNode*> pending;
>         pending.push(root);
>         while (!pending.empty()) {
>             TreeNode* lamp = pending.front();
>             pending.pop();
>             colors.push_back(lamp->val);
>             if (lamp->left != nullptr) pending.push(lamp->left);
>             if (lamp->right != nullptr) pending.push(lamp->right);
>         }
>         return colors;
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
>     for (int color : Solution().decorateRecord(&root))
>         std::cout << color << '\n';
> }
> ```
>
> 程序应输出以下内容。
>
> ```text
> 9
> 3
> 7
> 2
> 6
> 4
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR149` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR149.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　把孩子加入队伍时写成 `if(lamp->left) ... else if(lamp->right) ...`。
>
> 只有根 9 和孩子 3、7 的树，左边存在，右分支就再也没有执行。输出只剩 9、3，漏掉 7。两个孩子应分别检查。
>
> **写完按顺序自测**
>
> | 树的形状 | 结果 | 检查 |
> |---|---|---|
> | 空树 | 空数组 | 不读空地址 |
> | 只有 0 | 0 | 颜色 0 也有效 |
> | 示例树 | 9、3、7、2、6、4 | 7 先于 2 |
> | 只有右孩子的根 | 根、右孩子 | 没有左灯也要看右边 |
> | 1000 项单侧长链 | 从根到底的 1000 项 | 只需很短的队伍 |
>
> **面试开场，约 30 秒**
>
> 我让根先进入队列，每次写下最早进来的灯，再把它的左、右孩子依次排到后面。这样先处理同层没读完的灯，接着读下一层，时间线性。写完用一边有孙子、另一边有同层节点的树检验顺序。
>
> **追问一　能只把颜色编号放进队列吗？**
>
> 只有编号无法定位某盏灯的孩子，尤其颜色可能重复。队里保存节点地址，最终结果才只写编号。
>
> **追问二　若每层都要独立成一行呢？**
>
> 可以重新用两份容器保存当前和下一层，或者在读一层前记下队伍长度，只取这么多个。看看 LCR 150 中改变的输出类型。
>
> **合上重写**　只画到队里为 7、2、6 的瞬间，说明这个队伍里现在分别是哪两层，然后把循环补全。
>
> 卡住先回看 [[用树和堆安排任务]]。

## 换个条件再试

同一棵树，每层都改成从右到左，仍然只交一行。

> [!hint]- 变式提示一
> 比较先出现的父节点和它的孩子谁更靠右。

> [!hint]- 变式提示二
> 每个父节点都先排右孩子再排左孩子，出队规则不变。

> [!answer]- 变式解答
> 9 先把 7 和 3 排入，7 加入 4，3 再加入 6、2。得到 9、7、3、4、6、2。把整行倒过来会先读到最底层，顺序不对。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0102 二叉树的层序遍历|102 二叉树的层序遍历]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
