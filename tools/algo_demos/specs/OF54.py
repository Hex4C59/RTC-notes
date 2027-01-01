# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF54.hpp 等价（拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
#include <vector>
struct TreeNode { int value; TreeNode *left, *right; };
class Solution {
public:
    int kthLargest(TreeNode* root, int k) {
        std::vector<int> values;
        inorder(root, values);
        return values[values.size() - k];
    }
private:
    void inorder(TreeNode* node, std::vector<int>& values) {
        if (!node) return;
        inorder(node->left, values);
        values.push_back(node->value);
        inorder(node->right, values);
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "当前中序访问节点"},
    {"type": "fill", "color": "green", "text": "已加入 values（BST 升序序列）"},
    {"type": "fill", "color": "orange", "text": "答案位置 size - k（第 k 大）"},
]

GENERATOR_JS = r"""
// 演示 BST：
//      5
//     / \
//    3   6
//   / \
//  2   4
// /
// 1
const TREE = {
  5: { v: 5, l: 3, r: 6, x: 300, y: 65 },
  3: { v: 3, l: 2, r: 4, x: 195, y: 145 },
  6: { v: 6, l: null, r: null, x: 405, y: 145 },
  2: { v: 2, l: 1, r: null, x: 125, y: 225 },
  4: { v: 4, l: null, r: null, x: 265, y: 225 },
  1: { v: 1, l: null, r: null, x: 80, y: 300 },
};
const k = input.k;
const values = [];
const frames = [];

const draw = (cur, ansVal) => {
  const nodes = Object.values(TREE).map(n => {
    let cls = '';
    if (values.includes(n.v)) cls = 'answer';
    if (n.v === cur) cls = 'active';
    if (n.v === ansVal) cls = 'compare';
    const badges = [];
    if (n.v === cur && ansVal === null) badges.push({ text: '访问', color: 'blue' });
    if (n.v === ansVal) badges.push({ text: `第${k}大`, color: 'orange' });
    return { id: 'n' + n.v, x: n.x, y: n.y, w: 48, h: 36, label: String(n.v), cls, badges };
  });
  const edges = [];
  Object.values(TREE).forEach(n => {
    if (n.l) edges.push({ from: 'n' + n.v, to: 'n' + n.l, color: 'slate', width: 1.8 });
    if (n.r) edges.push({ from: 'n' + n.v, to: 'n' + n.r, color: 'slate', width: 1.8 });
  });
  return { width: 520, height: 340, nodes, edges };
};

const makeRow = (ansIdx) => ({
  label: 'values',
  cells: values.map((v, i) => ({
    v,
    cls: i === ansIdx ? 'compare' : 'answer'
  })),
  pointers: ansIdx >= 0 ? [{ idx: ansIdx, label: `size-k=${ansIdx}`, pos: 'bottom', color: 'orange' }] : []
});

frames.push({
  graph: draw(null, null),
  rows: [makeRow(-1)],
  line: 6,
  vars: { k, size: 0 },
  caption: `BST 中序遍历（左 → 根 → 右）天然得到升序数组；第 ${k} 大即倒数第 ${k} 格`,
  title: `开始中序遍历 BST（求第 k=${k} 大）`,
  text: '先把整棵二叉搜索树中序展开到 `values`（从小到大），最后直接取下标 `values.size() - k`。'
});

const order = [];
(function walk(id) {
  if (!id) return;
  walk(TREE[id].l);
  order.push(id);
  walk(TREE[id].r);
})(5);

for (const id of order) {
  values.push(id);
  frames.push({
    graph: draw(id, null),
    rows: [makeRow(-1)],
    line: 14,
    vars: { visit: id, size: values.length, k },
    caption: `中序访问节点 ${id}，压入 values（当前 [${values.join(', ')}]）`,
    title: `中序收集节点 ${id}`,
    text: `左子树已全部访问完毕，把当前节点值 \`${id}\` 写入升序数组末尾。`
  });
}

const ansIdx = values.length - k;
const ansVal = values[ansIdx];
frames.push({
  graph: draw(null, ansVal),
  rows: [makeRow(ansIdx)],
  line: 8,
  vars: { size: values.length, k, idx: ansIdx, answer: ansVal },
  caption: `values[${values.length} - ${k}] = values[${ansIdx}] = ${ansVal}`,
  title: `结束：第 ${k} 大节点为 ${ansVal}`,
  text: `升序数组共 \`${values.length}\` 个元素，第 \`${k}\` 大的位置在下标 \`${values.length} - ${k} = ${ansIdx}\`，值为 \`${ansVal}\`。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const k = Number(String(text).trim());
if (!Number.isInteger(k) || k < 1 || k > 6) throw new Error('固定演示 BST 共 6 个节点，请输入 k ∈ [1, 6]');
return { k };
"""

SPEC = {
    "id": "OF54",
    "title": "OF54 二叉搜索树的第 k 大节点（中序升序法）",
    "code": CODE,
    "input_label": "选 k：",
    "custom_placeholder": "输入 k（1~6），如：3",
    "legend": LEGEND,
    "cases": [
        {"label": "第 1 大（k=1 → 6）", "input": {"k": 1}, "customText": "1"},
        {"label": "第 3 大（k=3 → 4）", "input": {"k": 3}, "customText": "3"},
        {"label": "第 4 大（k=4 → 3）", "input": {"k": 4}, "customText": "4"},
        {"label": "第 6 大（k=6 → 1）", "input": {"k": 6}, "customText": "6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
