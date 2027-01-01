from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR156.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "序列化/反序列化当前处理的节点"},
    {"type": "fill", "color": "orange", "text": "队列中的待处理槽位（含 # 空标记）"},
    {"type": "fill", "color": "green", "text": "已编码或已重建完成的节点"},
]

GENERATOR_JS = r"""
const arr = input.tree.slice();
const frames = [];

function buildTree(levelArr) {
  if (!levelArr.length || levelArr[0] === null) return null;
  const nodes = {};
  const make = i => {
    if (i >= levelArr.length || levelArr[i] === null) return null;
    const id = 'n' + i;
    nodes[id] = { id, v: levelArr[i], l: null, r: null };
    nodes[id].l = make(2 * i + 1);
    nodes[id].r = make(2 * i + 2);
    return id;
  };
  return { root: make(0), nodes };
}

function layout(tree) {
  const pos = {};
  if (!tree) return pos;
  let order = 0;
  (function dfs(id, d) {
    if (!id) return;
    dfs(tree.nodes[id].l, d + 1);
    pos[id] = { x: 95 + order * 68, y: 66 + d * 80 };
    order++;
    dfs(tree.nodes[id].r, d + 1);
  })(tree.root, 0);
  return pos;
}

const tree = buildTree(arr);
const draw = (curId, doneSet) => {
  if (!tree) {
    return {
      width: 460, height: 140,
      nodes: [{ id: 'empty', x: 230, y: 70, w: 120, h: 38, label: '#', fontSize: 15, cls: 'placeholder' }],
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
    if (n.id === curId) cls = 'active';
    nodes.push({ id: n.id, x: pos[n.id].x, y: pos[n.id].y, w: 44, h: 34, label: String(n.v), cls });
    if (n.l) edges.push({ from: n.id, to: n.l, color: doneSet.has(n.l) ? 'green' : 'slate', width: 1.8 });
    if (n.r) edges.push({ from: n.id, to: n.r, color: doneSet.has(n.r) ? 'green' : 'slate', width: 1.8 });
  });
  return { width: Math.max(460, maxX + 95), height: Math.max(190, maxY + 58), nodes, edges };
};

// Serialize simulation
const q = [tree ? tree.root : null];
const tokens = [];
const serDone = new Set();
const makeRows = () => [
  {
    label: 'pending',
    cells: q.map((id, i) => ({ v: id ? tree.nodes[id].v : '#', cls: i === 0 ? 'compare' : '' })),
    pointers: q.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'orange' }] : []
  },
  {
    label: 'text',
    cells: tokens.map((t, i) => ({ v: t, cls: i === tokens.length - 1 ? 'active' : 'answer' })),
    pointers: []
  }
];

frames.push({
  graph: draw(null, serDone),
  rows: makeRows(),
  lines: [13, 14],
  vars: { phase: 'serialize', root: tree ? tree.nodes[tree.root].v : 'null' },
  caption: 'serialize：层序 BFS 编码，非空节点同时把左右孩子（含 nullptr）压入队列，空槽写 "#"',
  title: '阶段 1：开始序列化 serialize()',
  text: '把空指针显式写成 `#` 后，整棵树的结构就被唯一固定，反序列化时按同样层序读取即可。'
});

while (q.length) {
  const id = q.shift();
  if (id === null) {
    tokens.push('#');
    frames.push({
      graph: draw(null, serDone),
      rows: makeRows(),
      line: 21,
      vars: { phase: 'serialize', pop: 'nullptr', emit: '#' },
      caption: '出队空指针，输出占位符 "#"',
      title: '写入空标记 #',
      text: '空节点不再向下压入子节点。'
    });
  } else {
    const n = tree.nodes[id];
    tokens.push(String(n.v));
    serDone.add(id);
    q.push(n.l, n.r);
    frames.push({
      graph: draw(id, serDone),
      rows: makeRows(),
      lines: [23, 24, 25],
      vars: { phase: 'serialize', pop: n.v, emit: String(n.v), enqueue: `(${n.l ? tree.nodes[n.l].v : '#'}, ${n.r ? tree.nodes[n.r].v : '#'})` },
      caption: `出队 ${n.v}，写入 "${n.v}"，并把左右孩子（含空槽）入队`,
      title: `编码节点 ${n.v}`,
      text: `当前序列化字符串：\`"${tokens.join(' ')}"\`。`
    });
  }
}

frames.push({
  graph: draw(null, serDone),
  rows: makeRows(),
  lines: [28, 45, 48, 51, 52],
  vars: { text: `"${tokens.join(' ')}"`, tokens: tokens.length },
  caption: `序列化完成："${tokens.join(' ')}"；deserialize 按相同层序每次读一对左右孩子即可原样重建`,
  title: '结束：编码与解码互为逆操作',
  text: `编码结果共 \`${tokens.length}\` 个 token（含 \`${tokens.filter(t => t === '#').length}\` 个 \`#\`）。序列化与反序列化时间均为 **O(n)**。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw || raw === 'null' || raw === '#') return { tree: [] };
const arr = raw.split(/[\s,，]+/).filter(Boolean).map(tok => {
  if (tok === 'null' || tok === '#') return null;
  const n = Number(tok);
  if (!Number.isInteger(n)) throw new Error('无法识别节点：' + tok + '（用整数或 null）');
  return n;
});
if (arr.length > 7) throw new Error('为便于展示，请输入不超过 7 个层序槽位');
return { tree: arr };
"""

SPEC = {
    "id": "LCR156",
    "title": "LCR156 序列化与反序列化二叉树（层序 + # 占位）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（可用 null，≤7 项），如：1 2 3 null null 4 5",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 [1,2,3,null,null,4,5]", "input": {"tree": [1, 2, 3, None, None, 4, 5]}, "customText": "1 2 3 null null 4 5"},
        {"label": "三节点 [1,2,3]", "input": {"tree": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "单节点 [42]", "input": {"tree": [42]}, "customText": "42"},
        {"label": "空树 [] → \"#\"", "input": {"tree": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
