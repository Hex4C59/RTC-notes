---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# LCR 151 · 彩灯装饰记录 III

中等 · [力扣原题](https://leetcode.cn/problems/cong-shang-dao-xia-da-yin-er-cha-shu-iii-lcof/) · Interview 75

旧题索引　剑指 Offer 32-III 从上到下打印二叉树 III。下面按现行 C++ 接口练习。已做过第 103 题可用这一页练接口和边界。

## 题目描述（力扣原题）

以下内容按力扣官方题面整理，示例、限制条件和进阶要求以原题为准。

一棵圣诞树记作根节点为 `root` 的二叉树，节点值为该位置装饰彩灯的颜色编号。请按照如下规则记录彩灯装饰结果：

- 第一层按照从左到右的顺序记录
- 除第一层外每一层的记录顺序均与上一层相反。即第一层为从左到右，第二层为从右到左。

示例 1：

```text
输入：
root = [8,17,21,18,null,null,6]
输出：
[[8],[21,17],[18,6]]
```

提示：

- `节点总数 <= 1000`

## 大白话解释

每盏灯是二叉树的一个节点。每层单独写一行，第一层从左到右，第二层从右到左，第三层再从左到右，以后每换一层就换一次方向。灯的真实位置不变，只变读出的顺序。

**数据范围**　最多 1000 个节点。根在第一层，缺少的孩子不写占位数。空树没有行。即使某层只有一项，读完这一层仍要换方向。

**自己手算**　9 下方左 3 右 7，3 下面是 2、6，7 只有右孩子 4。第二层先读 7，那它的孩子 4 会不会因此跑到第三行的最前面？请先在纸上标出三行的箭头。

## 独立思考

先设想第二层已经按从左到右放好。若允许从两端取，怎样先取 7 再取 3？取 7 的时候还剩同层的 3，怎样把下一层的 4 加进去又不妨碍接着读 3？

```algo-demo
LCR151
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/LCR151.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 正向从前端取，就从后面加孩子。反向从后端取，就从前面加孩子。

> [!hint]- 提示二　上一步能留下什么
> 每轮开始记下这一层有几个节点，刚加入的孩子要留给下一轮。

> [!hint]- 提示三　下一步怎么改
> 反向时往前端先插右孩子，再插左孩子。连续两次插前端，后插的那一个会排到最前。

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[用树和堆安排任务]]。
>
> **从头算一遍**
>
> 先照普通层序写成三行 9、第二行 3 和 7、第三行 2 和 6 和 4。再把偶数层倒过来，就得到 9 / 7、3 / 2、6、4。每盏灯至多再交换一次，时间已经是 O(n)。面试中这种写法完全可以先交。本题再练习不回头翻行，直接按要求访问节点。
>
> **找出可以省掉的工作**
>
> 要能从两端取，也能向两端放，可以用 deque，叫双端队列。每层开始，队里实际还按从左到右排列。正向从队首取，孩子按左、右顺序排到尾端。反向从队尾取，孩子放进前端。反向先处理右边的父节点，左边父节点后处理，它的孩子要插到更前面。
>
> 同一个父节点也有先后。拿到 3，要让下一层最终仍是 2、6、4。在现有 4 前面先插 6，再插 2，才是需要的结果。
>
> **一轮一轮地看**
>
> 每一行的方向和实际树形如下。
>
> ```text
>          9           →
>        /   \
>       3     7        ←
>      / \     \
>     2   6     4      →
> ```
>
> 队列从左到右写。层开始时 count 依次为 1、2、3，层内不重新计算。
>
> | 原队列 | 本轮从哪头取 | 加入动作 | 新队列 | 本行已写 |
> |---|---|---|---|---|
> | 9 | 前端取 9 | 尾端先 3 再 7 | 3、7 | 9 |
> | 3、7 | 后端取 7 | 头部插 4 | 4、3 | 7 |
> | 4、3 | 后端取 3 | 头部先插 6 再插 2 | 2、6、4 | 7、3 |
> | 2、6、4 | 前端取 2 | 无 | 6、4 | 2 |
> | 6、4 | 前端取 6 | 无 | 4 | 2、6 |
> | 4 | 前端取 4 | 无 | 空 | 2、6、4 |
>
> 第二层取出两次后必须停。此时即使队里还有三项，也全是第三层的灯了。
>
> **为什么能得到答案**
>
> 开始每层时，队列只含这一层，从左到右。根单独成队。正向时，取前添后，孩子按正常顺序排列。反向时，取后添前，更靠左的家庭后处理，恰好整组排到更前，同一家里又通过先插右再插左保证左边在前。两种情况下新加入的节点都在取出端另一侧，不影响本层剩余节点。固定取 count 项后队里恰好是下一层的正常次序。层末只切换一次方向，直到队空。
>
> **耗时和占用**
>
> n 个节点每个进入和离开双端队列各一次，写入一行一次，时间 O(n)。若最宽 w 个，队里最多保留当前与下一层的一部分，额外 O(w)。返回的所有行一共 O(n)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - `root` 指向第一盏灯，`pending` 保存等待读的节点。`leftToRight` 为真时从左到右读。
> - `count` 是开头记下的层宽，`i` 表示本轮已取的项数。`lamp` 是本次取出的节点。
> - `rows` 存各行，本轮只给最后一行追加编号。
>
> **先写骨架**
>
> 按层保存宽度，从方向指定的一端取节点，从另一端插孩子，层末翻转方向。
>
> **逐行核对关键动作**
>
> 1. 空树返回空结果。双端队列中先放根，第一层方向设为 true。
> 2. 进入一层先用 size 保存 count，再用 emplace_back 增加空行。循环次数不受后面入队影响。
> 3. 正向分支用 front 和 pop_front，保存的地址仍指向树中节点。先将左孩子 push_back，再将右孩子 push_back。
> 4. 反向分支用 back 和 pop_back，把右孩子先 push_front，再推左孩子。只给存在的孩子排队。
> 5. 一层全部结束以后才执行 `leftToRight=!leftToRight`，即把真假反过来。

> [!answer]- 力扣提交版　查看完整代码
> 力扣提供 TreeNode。只提交解题类和所需标准头文件。示例用 main 里的局部节点建树。测试用独立容器保留节点，算法只借用地址。
>
> ```cpp
> #include <deque>
> #include <vector>
>
> class Solution {
> public:
>     std::vector<std::vector<int>> decorateRecord(TreeNode* root) {
>         std::vector<std::vector<int>> rows;
>         if (root == nullptr) return rows;
>         std::deque<TreeNode*> pending{root};
>         bool leftToRight = true;
>         while (!pending.empty()) {
>             int count = static_cast<int>(pending.size());
>             rows.emplace_back();
>             for (int i = 0; i < count; ++i) {
>                 if (leftToRight) {
>                     TreeNode* lamp = pending.front();
>                     pending.pop_front();
>                     rows.back().push_back(lamp->val);
>                     if (lamp->left) pending.push_back(lamp->left);
>                     if (lamp->right) pending.push_back(lamp->right);
>                 } else {
>                     TreeNode* lamp = pending.back();
>                     pending.pop_back();
>                     rows.back().push_back(lamp->val);
>                     if (lamp->right) pending.push_front(lamp->right);
>                     if (lamp->left) pending.push_front(lamp->left);
>                 }
>             }
>             leftToRight = !leftToRight;
>         }
>         return rows;
>     }
> };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/LCR151.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/LCR151.cpp)，它引用上面同一份实现。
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
> #include <deque>
> #include <vector>
>
> class Solution {
> public:
>     std::vector<std::vector<int>> decorateRecord(TreeNode* root) {
>         std::vector<std::vector<int>> rows;
>         if (root == nullptr) return rows;
>         std::deque<TreeNode*> pending{root};
>         bool leftToRight = true;
>         while (!pending.empty()) {
>             int count = static_cast<int>(pending.size());
>             rows.emplace_back();
>             for (int i = 0; i < count; ++i) {
>                 if (leftToRight) {
>                     TreeNode* lamp = pending.front();
>                     pending.pop_front();
>                     rows.back().push_back(lamp->val);
>                     if (lamp->left) pending.push_back(lamp->left);
>                     if (lamp->right) pending.push_back(lamp->right);
>                 } else {
>                     TreeNode* lamp = pending.back();
>                     pending.pop_back();
>                     rows.back().push_back(lamp->val);
>                     if (lamp->right) pending.push_front(lamp->right);
>                     if (lamp->left) pending.push_front(lamp->left);
>                 }
>             }
>             leftToRight = !leftToRight;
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
> [7][3]
> [2][6][4]
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py LCR151` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/LCR151.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　反向时也写 `push_front(lamp->left)` 在 `push_front(lamp->right)` 之前。
>
> 在示例里取 3 后，队列原有 4。先插 2 变成 2、4，再插 6 变成 6、2、4。第三层只能按错误次序读了。
>
> **写完按顺序自测**
>
> | 树 | 应写的行 | 检查 |
> |---|---|---|
> | 空 | 零行 | 无方向切换 |
> | 只有 0 | 0 | 根一行 |
> | 示例 | 9 / 7、3 / 2、6、4 | 从尾取、从头放 |
> | 第一层 1，第二层只有 2，第三层 3、4 | 1 / 2 / 3、4 | 单节点层也换向 |
> | 1000 个串成链 | 1000 行各一项 | 不混层 |
>
> **面试开场，约 30 秒**
>
> 我先给出普通层序再翻偶数行的线性解。若要直接按方向访问，用双端队列。正向取前添后，反向取后添前，反向添加时要先右后左。每层固定取开头那几项，处理完再转向。我会用同一父节点有两个孩子的例子验顺序。
>
> **追问一　能始终从前面取吗？**
>
> 可以。只改变这一行中的写入位置。若这一层宽 w，第 i 个取出的节点正向写 i，反向写 w−1−i。第 103 题使用了这种方法。
>
> **追问二　若方向改成每两层才换一次？**
>
> 用从 0 开始的层号 level。level/2 为偶数就正向，为奇数就反向。前两层都从左到右，第三和第四层从右到左。队列中的孩子仍要为下一层保存正常次序。
>
> **合上重写**　把第二层的两个节点写在纸条上，从右侧拿，向左侧塞。亲自插入 6 和 2，再写反向分支。
>
> 卡住先回看 [[用树和堆安排任务]]。

## 换个条件再试

在例子里给 7 再加一个左孩子 8。手算第二层结束的队列。

> [!hint]- 变式提示一
> 先从后面取 7，把它的两个孩子送到前面。

> [!hint]- 变式提示二
> 处理 3 时同样先把 6 放在前面，再放 2。

> [!answer]- 变式解答
> 从 3、7 取走 7 后先插 4 再插 8，得到 8、4、3。取走 3 后先插 6 再插 2，得到 2、6、8、4。这正是第三行。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR150 彩灯装饰记录 II|LCR150 彩灯装饰记录 II]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0103 二叉树的锯齿形层序遍历|103 二叉树的锯齿形层序遍历]] · [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/0102 二叉树的层序遍历|102 二叉树的层序遍历]]。

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
