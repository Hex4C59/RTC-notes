from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR144.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "current（刚弹栈待翻转节点）"},
    {"type": "fill", "color": "orange", "text": "栈 todo 中待处理的节点"},
    {"type": "fill", "color": "green", "text": "左右孩子已交换完毕"},
]

GENERATOR_JS = r"""
const PRESETS = {
  full7: [4, 2, 7, 1, 3, 6, 9],
  skew: [1, 2, null, 3, null, null, null],
  three: [1, 2, 3],
  empty: []
};
const arr = Array.isArray(input.tree) ? input.tree.slice() : PRESETS.full7.slice();
const frames = [];

function buildTree(levelArr) {
  if (!levelArr.length || levelArr[0] === null) return null;
  const nodes = {};
  const make = (i) => {
    if (i >= levelArr.length || levelArr[i] === null) return null;
    const id = 'n' + i;
    nodes[id] = { id, v: levelArr[i], l: null, r: null };
    nodes[id].l = make(2 * i + 1);
    nodes[id].r = make(2 * i + 2);
    return id;
  };
  const root = make(0);
  return { root, nodes };
}

function layout(tree) {
  const pos = {};
  if (!tree) return pos;
  let order = 0;
  function dfs(id, depth) {
    if (!id) return;
    const n = tree.nodes[id];
    dfs(n.l, depth + 1);
    pos[id] = { x: 95 + order * 68, y: 68 + depth * 82 };
    order++;
    dfs(n.r, depth + 1);
  }
  dfs(tree.root, 0);
  return pos;
}

const tree = buildTree(arr);
const draw = (cur, stack, doneSet) => {
  if (!tree) {
    return {
      width: 460, height: 150,
      nodes: [{ id: 'empty', x: 230, y: 75, w: 120, h: 38, label: 'nullptr', fontSize: 13, cls: 'placeholder' }],
      edges: []
    };
  }
  const pos = layout(tree);
  const maxX = Math.max(...Object.values(pos).map(p => p.x));
  const maxY = Math.max(...Object.values(pos).map(p => p.y));
  const nodes = [];
  const edges = [];
  Object.values(tree.nodes).forEach(n => {
    let cls = '';
    if (doneSet.has(n.id)) cls = 'answer';
    if (stack.includes(n.id)) cls = 'compare';
    if (n.id === cur) cls = 'active';
    nodes.push({
      id: n.id, x: pos[n.id].x, y: pos[n.id].y, w: 44, h: 34, label: String(n.v), cls,
      badges: n.id === cur ? [{ text: 'current', color: 'blue' }] : []
    });
    if (n.l) edges.push({ from: n.id, to: n.l, color: doneSet.has(n.id) ? 'green' : 'slate', width: 1.8 });
    if (n.r) edges.push({ from: n.id, to: n.r, color: doneSet.has(n.id) ? 'green' : 'slate', width: 1.8 });
  });
  return { width: Math.max(460, maxX + 95), height: Math.max(190, maxY + 60), nodes, edges };
};

if (!tree) {
  frames.push({
    graph: draw(null, [], new Set()),
    line: 7,
    vars: { root: 'nullptr' },
    caption: '空树无需翻转，第 7 行直接返回 nullptr',
    title: '边界：空树',
    text: '空指针直接返回，不压入栈 `todo`。',
    tone: 'warn'
  });
  frames.push({
    graph: draw(null, [], new Set()),
    line: 7,
    vars: { result: 'nullptr' },
    caption: '返回 nullptr',
    title: '结束：空树翻转结果仍为空',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

const todo = [tree.root];
const doneSet = new Set();
const stackRow = () => ({
  label: '栈 todo',
  cells: todo.map((id, i) => ({ v: tree.nodes[id].v, cls: i === todo.length - 1 ? 'compare' : '' })),
  pointers: todo.length ? [{ idx: todo.length - 1, label: 'top', pos: 'top', color: 'orange' }] : []
});

frames.push({
  graph: draw(null, todo, doneSet),
  rows: [stackRow()],
  lines: [8, 9],
  vars: { push: tree.nodes[tree.root].v },
  caption: `根节点 ${tree.nodes[tree.root].v} 压入栈 todo`,
  title: '初始化：根节点入栈',
  text: '每次弹栈一个节点并立即 `std::swap(current->left, current->right)`，再把非空孩子压栈。'
});

while (todo.length) {
  const cur = todo.pop();
  const node = tree.nodes[cur];
  const oldL = node.l ? tree.nodes[node.l].v : 'null';
  const oldR = node.r ? tree.nodes[node.r].v : 'null';
  const tmp = node.l; node.l = node.r; node.r = tmp;
  doneSet.add(cur);
  if (node.r) todo.push(node.r);
  if (node.l) todo.push(node.l);
  frames.push({
    graph: draw(cur, todo, doneSet),
    rows: [stackRow()],
    lines: [13, 14, 15],
    vars: { current: node.v, swap: `${oldL} ↔ ${oldR}`, todoSize: todo.length },
    caption: `交换节点 ${node.v} 的左右子树（${oldL} ↔ ${oldR}），随后把新的非空右、左孩子压栈`,
    title: `翻转节点 ${node.v}`,
    text: `原左 \`${oldL}\` 与原右 \`${oldR}\` 互换位置。`
  });
}

frames.push({
  graph: draw(null, [], doneSet),
  rows: [stackRow()],
  line: 17,
  vars: { swappedCount: doneSet.size },
  caption: '栈已空，整棵树已完成镜像翻转',
  title: '结束：返回 root',
  text: `每个节点入栈出栈各 1 次并交换 1 次指针，时间 **O(n)**、栈空间 **O(h)**。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw || raw === 'null') return { tree: [] };
const arr = raw.split(/[\s,，]+/).filter(Boolean).map(tok => {
  if (tok === 'null' || tok === '#') return null;
  const n = Number(tok);
  if (!Number.isInteger(n)) throw new Error('无法识别节点：' + tok + '（用整数或 null）');
  return n;
});
if (arr.length > 7) throw new Error('为便于树形排版，请输入不超过 7 个层序槽位');
return { tree: arr };
"""

SPEC = {
    "id": "LCR144",
    "title": "LCR144 翻转二叉树（显式栈交换左右）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（可用 null，≤7 项），如：4 2 7 1 3 6 9",
    "legend": LEGEND,
    "cases": [
        {"label": "满二叉树 [4,2,7,1,3,6,9]", "input": {"tree": [4, 2, 7, 1, 3, 6, 9]}, "customText": "4 2 7 1 3 6 9"},
        {"label": "三节点 [1,2,3]", "input": {"tree": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "左偏树 [1,2,null,3]", "input": {"tree": [1, 2, None, 3]}, "customText": "1 2 null 3"},
        {"label": "空树 []", "input": {"tree": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
