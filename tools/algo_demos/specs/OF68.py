# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF68.hpp 等价（拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
struct TreeNode { int value; TreeNode *left, *right; };
class Solution {
public:
    TreeNode* lowestCommonAncestor(TreeNode* root, TreeNode* p, TreeNode* q) {
        if (!root || root == p || root == q) return root;
        TreeNode* left  = lowestCommonAncestor(root->left, p, q);
        TreeNode* right = lowestCommonAncestor(root->right, p, q);
        if (left && right) return root;
        return left ? left : right;
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "p（目标节点 1）"},
    {"type": "badge", "color": "orange", "text": "q（目标节点 2）"},
    {"type": "fill", "color": "green", "text": "找到目标/向上返回非空信号的节点（末帧为 LCA）"},
]

GENERATOR_JS = r"""
// 固定演示树：
//        3
//      /   \
//     5     1
//    / \   / \
//   6   2 0   8
const TREE = {
  3: { v: 3, l: 5, r: 1, x: 275, y: 65 },
  5: { v: 5, l: 6, r: 2, x: 165, y: 150 },
  1: { v: 1, l: 0, r: 8, x: 385, y: 150 },
  6: { v: 6, l: null, r: null, x: 105, y: 235 },
  2: { v: 2, l: null, r: null, x: 225, y: 235 },
  0: { v: 0, l: null, r: null, x: 325, y: 235 },
  8: { v: 8, l: null, r: null, x: 445, y: 235 },
};
const p = input.p, q = input.q;
const retMap = {};
const frames = [];

const draw = (cur, lca) => {
  const nodes = Object.values(TREE).map(n => {
    let cls = '';
    if (retMap[n.v] !== undefined && retMap[n.v] !== null) cls = 'answer';
    if (n.v === cur) cls = 'active';
    if (n.v === lca) cls = 'answer';
    const badges = [];
    if (n.v === p) badges.push({ text: 'p', color: 'blue' });
    if (n.v === q) badges.push({ text: 'q', color: 'orange' });
    if (n.v === lca) badges.push({ text: 'LCA', color: 'green' });
    return { id: 'n' + n.v, x: n.x, y: n.y, w: 48, h: 36, label: String(n.v), cls, badges };
  });
  const edges = [];
  Object.values(TREE).forEach(n => {
    if (n.l !== null) edges.push({ from: 'n' + n.v, to: 'n' + n.l, color: 'slate', width: 1.8 });
    if (n.r !== null) edges.push({ from: 'n' + n.v, to: 'n' + n.r, color: 'slate', width: 1.8 });
  });
  return { width: 550, height: 295, nodes, edges };
};

frames.push({
  graph: draw(3, null),
  line: 4,
  vars: { p, q, root: 3 },
  caption: `后序递归：每个节点汇总左右子树返回值，左右都非空就是 LCA`,
  title: `从根节点 3 递归查找 LCA(${p}, ${q})`,
  text: '核心不变量：函数返回“以 root 为根的子树里找到的 p/q 或已确认的 LCA”；如果 `root` 自己就是 `p` 或 `q`，直接返回 `root`。'
});

function dfs(u) {
  if (u === null) return null;
  if (u === p || u === q) {
    retMap[u] = u;
    frames.push({
      graph: draw(u, null),
      line: 5,
      vars: { node: u, hit: u === p ? 'p' : 'q', ret: u },
      caption: `命中目标 ${u}，直接向上返回 ${u}（不再继续往下钻）`,
      title: `节点 ${u} 命中目标 → 返回 ${u}`,
      text: `即使另一个目标藏在 \`${u}\` 的子树里，最近公共祖先也必然是 \`${u}\` 自己，所以可以直接返回。`
    });
    return u;
  }
  const l = dfs(TREE[u].l);
  const r = dfs(TREE[u].r);
  if (l !== null && r !== null) {
    retMap[u] = u;
    frames.push({
      graph: draw(u, u),
      line: 8,
      vars: { node: u, left: l, right: r, ret: u },
      caption: `节点 ${u} 的左返回 ${l}、右返回 ${r}，左右均非空 → ${u} 就是 LCA！`,
      title: `汇合点 ${u}：左右各找到一个目标`,
      text: `\`left = ${l}\` 且 \`right = ${r}\`，说明 \`p\` 和 \`q\` 分别在 \`${u}\` 的两侧子树，返回 \`${u}\`。`
    });
    return u;
  }
  const ans = l !== null ? l : r;
  retMap[u] = ans;
  if (ans !== null) {
    frames.push({
      graph: draw(u, null),
      line: 9,
      vars: { node: u, left: l === null ? 'null' : l, right: r === null ? 'null' : r, ret: ans },
      caption: `节点 ${u} 只有一侧非空（${ans}），原样向上透传 ${ans}`,
      title: `节点 ${u} 向上透传 ${ans}`,
      text: `另一侧为空，说明当前子树里找到的结果是 \`${ans}\`，继续交回父节点汇总。`
    });
  }
  return ans;
}

const lca = dfs(3);
frames.push({
  graph: draw(null, lca),
  line: 9,
  vars: { p, q, LCA: lca },
  caption: `递归返回根节点结果：LCA(${p}, ${q}) = ${lca}`,
  title: `结束：最近公共祖先是 ${lca}`,
  text: `每个节点至多访问一次，时间 O(n)、递归栈空间 O(h)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,|]+/).filter(Boolean).map(Number);
const allowed = new Set([3, 5, 1, 6, 2, 0, 8]);
if (parts.length !== 2 || !allowed.has(parts[0]) || !allowed.has(parts[1]) || parts[0] === parts[1]) {
  throw new Error('固定演示树节点为 {3,5,1,6,2,0,8}，请输入两个不同的节点值，如：6 2');
}
return { p: parts[0], q: parts[1] };
"""

SPEC = {
    "id": "OF68",
    "title": "OF68 普通二叉树的最近公共祖先（递归后序汇总）",
    "code": CODE,
    "input_label": "选 p,q：",
    "custom_placeholder": "演示树 {3,5,1,6,2,0,8} 中两节点，如：6 2",
    "legend": LEGEND,
    "cases": [
        {"label": "跨根两侧（5, 1 → 3）", "input": {"p": 5, "q": 1}, "customText": "5 1"},
        {"label": "同子树（6, 2 → 5）", "input": {"p": 6, "q": 2}, "customText": "6 2"},
        {"label": "祖孙关系（5, 2 → 5）", "input": {"p": 5, "q": 2}, "customText": "5 2"},
        {"label": "深跨两侧（6, 8 → 3）", "input": {"p": 6, "q": 8}, "customText": "6 8"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
