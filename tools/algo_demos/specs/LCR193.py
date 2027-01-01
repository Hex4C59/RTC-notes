from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR193.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "p（目标节点 1）"},
    {"type": "badge", "color": "orange", "text": "q（目标节点 2）"},
    {"type": "fill", "color": "blue", "text": "current 经过的路径"},
    {"type": "fill", "color": "green", "text": "分叉点或命中目标（LCA）"},
]

GENERATOR_JS = r"""
// 固定演示 BST（与题面示例一致）：[6,2,8,0,4,7,9,null,null,3,5]
const TREE = {
  6: { v: 6, l: 2, r: 8, x: 280, y: 55 },
  2: { v: 2, l: 0, r: 4, x: 155, y: 125 },
  8: { v: 8, l: 7, r: 9, x: 405, y: 125 },
  0: { v: 0, l: null, r: null, x: 90, y: 195 },
  4: { v: 4, l: 3, r: 5, x: 220, y: 195 },
  7: { v: 7, l: null, r: null, x: 350, y: 195 },
  9: { v: 9, l: null, r: null, x: 460, y: 195 },
  3: { v: 3, l: null, r: null, x: 175, y: 265 },
  5: { v: 5, l: null, r: null, x: 265, y: 265 },
};
const p = input.p, q = input.q;
const visited = new Set();
const frames = [];

const draw = (cur, lca) => {
  const nodes = Object.values(TREE).map(n => {
    let cls = '';
    if (visited.has(n.v)) cls = 'dim';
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

let cur = 6;
frames.push({
  graph: draw(cur, null),
  line: 4,
  vars: { p, q, current: cur },
  caption: `利用 BST 有序性从根 6 出发：都在左就向左，都在右就向右，否则当前节点就是 LCA`,
  title: `从根节点 6 查找 BST 的 LCA(${p}, ${q})`,
  text: '无需像普通二叉树那样递归扫描整棵树：只要 `p` 和 `q` 落在 `current` 两侧（或其中之一就是 `current`），就找到了最近公共祖先。'
});

while (cur !== null) {
  if (p < cur && q < cur) {
    visited.add(cur);
    const next = TREE[cur].l;
    frames.push({
      graph: draw(cur, null),
      lines: [6, 7],
      vars: { current: cur, p, q, '判断': '都 < current → 向左', next },
      caption: `${p} < ${cur} 且 ${q} < ${cur}，两个目标都在左子树 → current 移到 ${next}`,
      title: `节点 ${cur}：共同向左走到 ${next}`,
      text: `根据 BST 性质，\`p=${p}\` 与 \`q=${q}\` 都小于 \`${cur}\`，所以最近公共祖先一定在左子树 \`${next}\` 中。`
    });
    cur = next;
  } else if (p > cur && q > cur) {
    visited.add(cur);
    const next = TREE[cur].r;
    frames.push({
      graph: draw(cur, null),
      lines: [8, 9],
      vars: { current: cur, p, q, '判断': '都 > current → 向右', next },
      caption: `${p} > ${cur} 且 ${q} > ${cur}，两个目标都在右子树 → current 移到 ${next}`,
      title: `节点 ${cur}：共同向右走到 ${next}`,
      text: `\`p=${p}\` 与 \`q=${q}\` 都大于 \`${cur}\`，所以最近公共祖先一定在右子树 \`${next}\` 中。`
    });
    cur = next;
  } else {
    const isSelf = p === cur || q === cur;
    frames.push({
      graph: draw(cur, cur),
      lines: [10, 11],
      vars: { current: cur, p, q, 'LCA': cur },
      caption: isSelf ? `current = ${cur} 恰好就是目标节点之一 → 直接返回 ${cur}` : `${p} 与 ${q} 在 ${cur} 两侧分叉 → 返回 ${cur}`,
      title: `结束：最近公共祖先是 ${cur}`,
      text: isSelf
        ? `一个节点也算自己的祖先，\`${cur}\` 已经命中目标，立即返回。时间 O(h)，空间 O(1)。`
        : `\`${p}\` 和 \`${q}\` 分别位于 \`${cur}\` 的左右子树，两条路径从此分叉，返回 \`${cur}\`。时间 O(h)，空间 O(1)。`,
      tone: 'success'
    });
    return frames;
  }
}

frames.push({
  graph: draw(null, null),
  line: 14,
  vars: { '返回': 'nullptr' },
  caption: '未找到，返回 nullptr',
  title: '结束：返回 nullptr',
  text: '循环结束仍未命中节点。',
  tone: 'warn'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,|]+/).filter(Boolean).map(Number);
const allowed = new Set([6, 2, 8, 0, 4, 7, 9, 3, 5]);
if (parts.length !== 2 || !allowed.has(parts[0]) || !allowed.has(parts[1]) || parts[0] === parts[1]) {
  throw new Error('固定 BST 节点为 {6,2,8,0,4,7,9,3,5}，请输入两个不同的节点值，如：2 8');
}
return { p: parts[0], q: parts[1] };
"""

SPEC = {
    "id": "LCR193",
    "title": "LCR 193 二叉搜索树的最近公共祖先（迭代分叉）",
    "code": CODE,
    "input_label": "选 p,q：",
    "custom_placeholder": "BST 节点 {0,2,3,4,5,6,7,8,9} 中两节点，如：2 8",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 (2, 8 → 6)", "input": {"p": 2, "q": 8}, "customText": "2 8"},
        {"label": "示例 2 祖孙 (2, 4 → 2)", "input": {"p": 2, "q": 4}, "customText": "2 4"},
        {"label": "左子树深处 (3, 5 → 4)", "input": {"p": 3, "q": 5}, "customText": "3 5"},
        {"label": "右子树分叉 (7, 9 → 8)", "input": {"p": 7, "q": 9}, "customText": "7 9"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
