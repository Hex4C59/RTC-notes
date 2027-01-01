from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR145.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前弹出比对的镜像节点对 (a, b)"},
    {"type": "fill", "color": "green", "text": "已确认相等的镜像节点对"},
    {"type": "fill", "color": "rose", "text": "结构不对称或值不相等"},
]

GENERATOR_JS = r"""
const arr = input.tree.slice();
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
    dfs(tree.nodes[id].l, depth + 1);
    pos[id] = { x: 95 + order * 68, y: 68 + depth * 82 };
    order++;
    dfs(tree.nodes[id].r, depth + 1);
  }
  dfs(tree.root, 0);
  return pos;
}

const tree = buildTree(arr);
const draw = (pairA, pairB, okSet, badSet) => {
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
    if (okSet.has(n.id)) cls = 'answer';
    if (badSet.has(n.id)) cls = 'warn';
    if (n.id === pairA || n.id === pairB) cls = badSet.has(n.id) ? 'warn' : 'active';
    const badges = [];
    if (n.id === pairA) badges.push({ text: 'a', color: 'blue' });
    if (n.id === pairB) badges.push({ text: 'b', color: 'orange' });
    nodes.push({ id: n.id, x: pos[n.id].x, y: pos[n.id].y, w: 44, h: 34, label: String(n.v), cls, badges });
    if (n.l) edges.push({ from: n.id, to: n.l, color: 'slate', width: 1.8 });
    if (n.r) edges.push({ from: n.id, to: n.r, color: 'slate', width: 1.8 });
  });
  return { width: Math.max(460, maxX + 95), height: Math.max(190, maxY + 60), nodes, edges };
};

if (!tree) {
  frames.push({
    graph: draw(null, null, new Set(), new Set()),
    line: 7,
    vars: { root: 'nullptr' },
    caption: '空树是对称二叉树，直接返回 true',
    title: '边界：空树对称',
    text: '第 7 行 `if (!root) return true;` 直接返回。',
    tone: 'success'
  });
  frames.push({
    graph: draw(null, null, new Set(), new Set()),
    line: 7,
    vars: { result: 'true' },
    caption: '返回 true',
    title: '结束：对称',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

const okSet = new Set([tree.root]);
const badSet = new Set();
const nameOf = id => id ? String(tree.nodes[id].v) : 'null';
const pending = [[tree.nodes[tree.root].l, tree.nodes[tree.root].r]];
const stackRow = () => ({
  label: 'pending',
  cells: pending.map(([a, b], i) => ({ v: `(${nameOf(a)},${nameOf(b)})`, cls: i === pending.length - 1 ? 'compare' : '' })),
  pointers: pending.length ? [{ idx: pending.length - 1, label: 'top', pos: 'top', color: 'orange' }] : []
});

frames.push({
  graph: draw(null, null, okSet, badSet),
  rows: [stackRow()],
  line: 9,
  vars: { push: `(${nameOf(pending[0][0])}, ${nameOf(pending[0][1])})` },
  caption: '将根节点的左右孩子成对压栈，开始镜像检查',
  title: '初始化：压入首对节点',
  text: '每次比对 `(a, b)` 后，交叉压入外侧对 `(a->left, b->right)` 与内侧对 `(a->right, b->left)`。'
});

let failed = false;
while (pending.length) {
  const [a, b] = pending.pop();
  if (!a && !b) {
    frames.push({
      graph: draw(null, null, okSet, badSet),
      rows: [stackRow()],
      line: 13,
      vars: { pair: '(null, null)', action: 'continue' },
      caption: '两个位置都是 null，对称，继续检查下一对',
      title: '双空节点：跳过',
      text: '`!a && !b` 成立，说明镜像两侧此处同时结束。'
    });
    continue;
  }
  if (!a || !b || tree.nodes[a].v !== tree.nodes[b].v) {
    if (a) badSet.add(a);
    if (b) badSet.add(b);
    frames.push({
      graph: draw(a, b, okSet, badSet),
      rows: [stackRow()],
      line: 14,
      vars: { pair: `(${nameOf(a)}, ${nameOf(b)})`, result: 'false' },
      caption: `镜像对 (${nameOf(a)}, ${nameOf(b)}) 不匹配，立即返回 false`,
      title: '结束：不对称',
      text: !a || !b ? '一侧为空另一侧非空，结构不对称。' : `节点值 \`${tree.nodes[a].v} ≠ ${tree.nodes[b].v}\`。`,
      tone: 'warn'
    });
    failed = true;
    break;
  }
  okSet.add(a);
  okSet.add(b);
  pending.push([tree.nodes[a].r, tree.nodes[b].l]);
  pending.push([tree.nodes[a].l, tree.nodes[b].r]);
  frames.push({
    graph: draw(a, b, okSet, badSet),
    rows: [stackRow()],
    lines: [15, 16],
    vars: { match: `${tree.nodes[a].v} == ${tree.nodes[b].v}`, pendingSize: pending.length },
    caption: `节点 ${tree.nodes[a].v} 与 ${tree.nodes[b].v} 相等，压入交叉子对`,
    title: `匹配成功 (${tree.nodes[a].v}, ${tree.nodes[b].v})`,
    text: `已把内侧 \`(${nameOf(tree.nodes[a].r)}, ${nameOf(tree.nodes[b].l)})\` 与外侧 \`(${nameOf(tree.nodes[a].l)}, ${nameOf(tree.nodes[b].r)})\` 压栈。`
  });
}

if (!failed) {
  frames.push({
    graph: draw(null, null, okSet, badSet),
    rows: [stackRow()],
    line: 18,
    vars: { result: 'true' },
    caption: 'pending 栈已清空，所有镜像对全部匹配，返回 true',
    title: '结束：是对称二叉树',
    text: '每个节点最多被成对检查一次，时间 **O(n)**、空间 **O(h)**。',
    tone: 'success'
  });
}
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
    "id": "LCR145",
    "title": "LCR145 判断对称二叉树（成对栈镜像比对）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（可用 null，≤7 项），如：1 2 2 3 4 4 3",
    "legend": LEGEND,
    "cases": [
        {"label": "对称 [1,2,2,3,4,4,3]", "input": {"tree": [1, 2, 2, 3, 4, 4, 3]}, "customText": "1 2 2 3 4 4 3"},
        {"label": "结构不对称 [1,2,2,null,3,null,3]", "input": {"tree": [1, 2, 2, None, 3, None, 3]}, "customText": "1 2 2 null 3 null 3"},
        {"label": "值不等 [1,2,3]", "input": {"tree": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "空树 []", "input": {"tree": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
