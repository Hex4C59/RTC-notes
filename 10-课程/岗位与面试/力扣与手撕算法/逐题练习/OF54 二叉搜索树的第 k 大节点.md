---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# OF54 · 二叉搜索树的第 k 大节点

中等 · [力扣原题](https://leetcode.cn/problems/er-cha-sou-suo-shu-de-di-kda-jie-dian-lcof/) · 自编练习

## 题目描述（剑指 Offer 原题）

给定一棵二叉搜索树，请找出其中第 `k` 大的节点的值。

### 示例 1

输入：`root = [3,1,4,null,2]`，`k = 1`  
输出：`4`

### 示例 2

输入：`root = [5,3,6,2,4,null,null,1]`，`k = 3`  
输出：`4`

### 限制

- `1 <= k <= 二叉搜索树元素个数 <= 10^4`
## 大白话解释

在二叉搜索树中找到第 k 大的节点值。

**数据范围**　BST 左小右大，k 从 1 开始，保证 k 合法。

**自己手算**　节点 1、2、3，k=1 返回 3。

## 独立思考

先把树画出来。下面这棵 BST 的中序顺序是从左到右：

```text
        5
      /   \
     3     7
    / \   / \
   2   4 6   8
```

因为每个节点满足“左边都小、右边都大”，中序遍历会得到 `[2,3,4,5,6,7,8]`。第 1 大是 8，第 4 大是 5。

```algo-demo
OF54
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/OF54.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 中序遍历

> [!hint]- 提示二　上一步能留下什么
> 保存升序值

> [!hint]- 提示三　下一步怎么改
> 取 size-k

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[用树和堆安排任务]]。
>
> **从头算一遍**
>
> 直接排序所有节点会丢掉树结构且多做工作。
>
> **找出可以省掉的工作**
>
> BST 中序顺序严格递增，逆序取第 k 个就是第 k 大。
>
> **一轮一轮地看**
>
> | 访问节点 | 中序结果 | 排名判断 |
> |---|---|---|
> | 2、3、4、5、6、7、8 | `[2,3,4,5,6,7,8]` | k=1 取末尾 8，k=4 取下标 3 的 5 |
>
> **为什么能得到答案**
>
> 中序性质保证序列有序，索引转换保证排名正确。
>
> **耗时和占用**
>
> 时间 O(n)，空间 O(n)，可优化为反向中序 O(h)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - node 当前节点
> - values 升序数组
> - k 排名
>
> **先写骨架**
>
> 递归返回后，`values` 已经包含当前子树的升序结果。根节点加入数组的时刻正好位于左子树和右子树之间。
>
> **逐行核对关键动作**
>
> 1. 递归左子树
> 2. 记录根
> 3. 递归右子树
> 4. 取末尾第 k 个

> [!answer]- 力扣提交版　查看完整代码
> ```cpp
> #include <vector>
> struct TreeNode{int value;TreeNode* left;TreeNode* right;TreeNode(int v):value(v),left(nullptr),right(nullptr){}};
> class Solution { public: int kthLargest(TreeNode* root,int k){std::vector<int> values;inorder(root,values);return values[values.size()-k];} private: void inorder(TreeNode* node,std::vector<int>& values){if(!node)return;inorder(node->left,values);values.push_back(node->value);inorder(node->right,values);} };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/OF54.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/OF54.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <vector>
> struct TreeNode{int value;TreeNode* left;TreeNode* right;TreeNode(int v):value(v),left(nullptr),right(nullptr){}};
> class Solution { public: int kthLargest(TreeNode* root,int k){std::vector<int> values;inorder(root,values);return values[values.size()-k];} private: void inorder(TreeNode* node,std::vector<int>& values){if(!node)return;inorder(node->left,values);values.push_back(node->value);inorder(node->right,values);} };
> #include <iostream>
> int main(){TreeNode a(2),b(1),c(3);a.left=&b;a.right=&c;std::cout<<Solution().kthLargest(&a,1)<<"\n";}
> ```
>
> 程序应输出以下内容。
>
> ```text
> 3
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py OF54` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/OF54.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　把第 k 大写成 `values[k-1]`。
>
> 中序数组是升序，`values[k-1]` 实际是第 k 小。正确下标是 `values.size()-k`。
>
> **写完按顺序自测**
>
> | 树的中序 | k | 预期 |
> |---|---:|---:|
> | `[2,3,4,5,6,7,8]` | 1 | 8 |
> | `[2,3,4,5,6,7,8]` | 4 | 5 |
> | `[1]` | 1 | 1 |
>
> **面试开场，约 30 秒**
>
> BST 的中序遍历是升序。我先用递归把左子树、根、右子树依次写入数组，再从数组末尾数第 k 个。若只要一个排名，可以改成反向中序并在计数到 k 时停止。
>
> **追问一　为什么普通二叉树不能这样做？**
>
> 普通树没有左小右大的保证，中序结果不一定有序，必须使用排序或按题目给的其他关系。
>
> **追问二　如何减少空间？**
>
> 先访问右子树，再访问根，再访问左子树，维护已访问数量，找到第 k 个就返回，额外栈空间 O(h)。
>
> **合上重写**　先画七节点树，再写中序递归的调用和返回顺序。
>
> 卡住先回看 [[怎样想到二叉搜索树]]。

## 换个条件再试

如果只需要第 1 大节点，不保存完整数组，如何减少空间？请在上面的树上画访问顺序。

> [!hint]- 变式提示一
> 第 k 大在右侧更靠后，先访问右子树，再访问根，再访问左子树。

> [!hint]- 变式提示二
> 访问到第 k 个节点就停止，不需要继续遍历剩余节点。

> [!answer]- 变式解答
> 使用反向中序 `right → root → left`。k=1 时先到 8，计数变为 1，立即返回 8。这样平均只走到目标附近，额外栈空间为 O(h)。

## 继续练习

接着独立做 [[10-课程/岗位与面试/力扣与手撕算法/逐题练习/LCR174 寻找二叉搜索树中的目标节点|LCR174 寻找二叉搜索树中的目标节点]]。

方法对照 [[怎样想到二叉搜索树]] · [[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
