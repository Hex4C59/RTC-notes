from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "10-课程" / "岗位与面试" / "力扣与手撕算法" / "逐题练习"

DESCRIPTIONS = {
    "OF05 替换空格.md": """## 题目描述（剑指 Offer 原题）

请实现一个函数，把字符串 `s` 中的每个空格替换成 `"%20"`。

### 示例

输入：`s = "We are happy."`  
输出：`"We%20are%20happy."`

### 限制

`0 <= s.length <= 10000`
""",
    "OF50 第一个只出现一次的字符.md": """## 题目描述（剑指 Offer 原题）

在字符串 `s` 中找出第一个只出现一次的字符。如果没有，返回一个单空格。`s` 只包含小写字母。

### 示例

输入：`s = "abaccdeff"`  
输出：`"b"`

输入：`s = ""`  
输出：`" "`

### 限制

`0 <= s.length <= 50000`
""",
    "OF53 数组中重复的数字.md": """## 题目描述（剑指 Offer 原题）

找出数组中重复的数字。

在一个长度为 `n` 的数组 `nums` 里的所有数字都在 `0～n-1` 的范围内。数组中某些数字是重复的，但不知道有几个数字重复了，也不知道每个数字重复了几次。请找出数组中任意一个重复的数字。

### 示例

输入：`[2, 3, 1, 0, 2, 5, 3]`  
输出：`2` 或 `3`

### 限制

`2 <= n <= 100000`
""",
    "OF54 二叉搜索树的第 k 大节点.md": """## 题目描述（剑指 Offer 原题）

给定一棵二叉搜索树，请找出其中第 `k` 大的节点的值。

### 示例 1

输入：`root = [3,1,4,null,2]`，`k = 1`  
输出：`4`

### 示例 2

输入：`root = [5,3,6,2,4,null,null,1]`，`k = 3`  
输出：`4`

### 限制

- `1 <= k <= 二叉搜索树元素个数 <= 10^4`
""",
}


def replace_description(path: Path, description: str) -> None:
    text = path.read_text(encoding="utf-8")
    start = text.find("## 题目描述")
    end = text.find("\n## 大白话解释", start)
    if start < 0 or end < 0:
        raise RuntimeError(f"找不到题面边界: {path.name}")
    path.write_text(text[:start] + description.rstrip() + text[end:], encoding="utf-8")


for name, description in DESCRIPTIONS.items():
    replace_description(ROOT / name, description)

# Offer 08 在力扣主站没有对应题目页。它保留剑指 Offer / 面经题面，
# 明确标注来源，避免读者误以为存在力扣官方链接。
path = ROOT / "OF08 二叉树的下一个节点.md"
text = path.read_text(encoding="utf-8")
text = text.replace("中等 · [力扣原题](https://leetcode.cn/problems/er-cha-shu-de-xia-yi-ge-jie-dian-lcof/) · 自编练习", "中等 · 剑指 Offer / 面经常见题 · 非力扣主站题")
if "## 题目描述（剑指 Offer 原题）" not in text:
    marker = "## 独立思考"
    description = """## 题目描述（剑指 Offer 原题）

给定二叉树中的一个节点，请找出按中序遍历顺序排列时它的下一个节点并返回。树中的节点除了包含左右子节点指针，还包含指向父节点的指针。如果该节点已经是中序遍历的最后一个节点，返回空。

"""
    text = text.replace(marker, description + marker, 1)
path.write_text(text, encoding="utf-8")

print("已修正 5 个旧 Offer 题面，并标注 Offer 08 没有力扣主站题页")
