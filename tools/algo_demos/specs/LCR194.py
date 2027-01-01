from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR194.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "p（目标节点 1）"},
    {"type": "badge", "color": "orange", "text": "q（目标节点 2）"},
    {"type": "fill", "color": "green", "text": "向上返回非空信号的节点（末帧为 LCA）"},
]

GENERATOR_JS = r"""
// 固定演示二叉树（与题面示例一致）：[3,5,1,6,2,0,8,null,null,7,4]
const TREE = {
  3: { v: 3, l: 5, r: 1, x: 280, y: 55 },
  5: { v: 5, l: 6, r: 2, x: 155, y: 125 },
  1: { v: 1, l: 0, r: 8, x: 405, y: 125 },
  6: { v: 6, l: null, r: null, x: 90, y: 195 },
  2: { v: 2, l: 7, r: 4, x: 220, y: 195 },
  0: { v: 0, l: null, r: null, x: 350, y: 195 },
  8: { v: 8, l: null, r: null, x: 460, y: 195 },
  7: { v: 7, l: null, r: null, x: 175, y: 265 },
  4: { v: 4, l: null, r: null, x: 265, y: 265 },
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
    return { id: 'n' + n.v, x: n.x, y: n.y, shape: 'circle', r: 19, label: String(n.v), cls, badges };
  });
  const edges = [];
  Object.values(TREE).forEach(n => {
    if (n.l !== null) edges.push({ from: 'n' + n.v, to: 'n' + n.l, color: 'slate', width: 1.6 });
    if (n.r !== null) edges.push({ from: 'n' + n.v, to: 'n' + n.r, color: 'slate', width: 1.6 });
  });
  return { width: 550, height: 305, nodes, edges };
};

frames.push({
  graph: draw(3, null),
  line: 3,
  vars: { p, q, root: 3 },
  caption: '普通二叉树没有大小顺序，必须后序遍历左右子树并汇总返回值',
  title: `从根节点 3 递归查找 LCA(${p}, ${q})`,
  text: '约定每棵子树返回一个指针：什么都没找到返回 `nullptr`；只找到一个就返回它自己；两个都找到了就返回它们的 `LCA`。'
});

function dfs(u) {
  if (u === null) return null;
  if (u === p || u === q) {
    retMap[u] = u;
    frames.push({
      graph: draw(u, null),
      line: 4,
      vars: { root: u, '命中': u === p ? 'p' : 'q', '返回': u },
      caption: `命中目标节点 ${u}，直接返回 ${u}（不再向下搜索）`,
      title: `节点 ${u} 命中目标 → 返回 ${u}`,
      text: `即使另一个目标藏在 \`${u}\` 的子树里，最近公共祖先也必然是 \`${u}\` 本身，所以可以直接返回。`
    });
    return u;
  }
  const l = dfs(TREE[u].l);
  const r = dfs(TREE[u].r);
  if (l !== null && r !== null) {
    retMap[u] = u;
    frames.push({
      graph: draw(u, u),
      line: 7,
      vars: { root: u, left: l, right: r, '返回': u },
      caption: `节点 ${u} 左右都返回非空（left=${l}, right=${r}）→ ${u} 就是 LCA`,
      title: `汇合点 ${u}：左右各找到一个目标`,
      text: `\`left = ${l}\` 且 \`right = ${r}\`，说明 \`p\` 和 \`q\` 分别在 \`${u}\` 的两侧子树，返回 \`${u}\`。`
    });
    return u;
  }
  if (l !== null) {
    retMap[u] = l;
    frames.push({
      graph: draw(u, null),
      line: 8,
      vars: { root: u, left: l, right: 'nullptr', '返回': l },
      caption: `节点 ${u} 仅左子树非空（${l}），向上透传 ${l}`,
      title: `节点 ${u} 透传左结果 ${l}`,
      text: `右子树为空，原样返回左子树的结果 \`${l}\`。`
    });
    return l;
  }
  retMap[u] = r;
  if (r !== null) {
    frames.push({
      graph: draw(u, null),
      line: 9,
      vars: { root: u, left: 'nullptr', right: r, '返回': r },
      caption: `节点 ${u} 仅右子树非空（${r}），向上透传 ${r}`,
      title: `节点 ${u} 透传右结果 ${r}`,
      text: `左子树为空，原样返回右子树的结果 \`${r}\`。`
    });
  }
  return r;
}

const lca = dfs(3);
frames.push({
  graph: draw(null, lca),
  line: 9,
  vars: { p, q, LCA: lca },
  caption: `递归汇总结束：LCA(${p}, ${q}) = ${lca}`,
  title: `结束：最近公共祖先是 ${lca}`,
  text: '每个节点最多访问一次，时间 O(n)，递归栈空间 O(h)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,|]+/).filter(Boolean).map(Number);
const allowed = new Set([3, 5, 1, 6, 2, 0, 8, 7, 4]);
if (parts.length !== 2 || !allowed.has(parts[0]) || !allowed.has(parts[1]) || parts[0] === parts[1]) {
  throw new Error('固定二叉树节点为 {3,5,1,6,2,0,8,7,4}，请输入两个不同的节点值，如：5 1');
}
return { p: parts[0], q: parts[1] };
"""

SPEC = {
    "id": "LCR194",
    "title": "LCR 194 二叉树的最近公共祖先（递归后序汇总）",
    "code": CODE,
    "input_label": "选 p,q：",
    "custom_placeholder": "二叉树节点 {0,1,2,3,4,5,6,7,8} 中两节点，如：5 1",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 (5, 1 → 3)", "input": {"p": 5, "q": 1}, "customText": "5 1"},
        {"label": "示例 2 祖孙 (5, 4 → 5)", "input": {"p": 5, "q": 4}, "customText": "5 4"},
        {"label": "深层同父 (7, 4 → 2)", "input": {"p": 7, "q": 4}, "customText": "7 4"},
        {"label": "深跨两侧 (6, 8 → 3)", "input": {"p": 6, "q": 8}, "customText": "6 8"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
