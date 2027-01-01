from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR149.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "lamp（当前出队记录的节点）"},
    {"type": "fill", "color": "orange", "text": "队列 pending 中等待出队的节点"},
    {"type": "fill", "color": "green", "text": "已写入 colors 的结果节点"},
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
const draw = (cur, queue, done) => {
  if (!tree) {
    return {
      width: 460, height: 140,
      nodes: [{ id: 'empty', x: 230, y: 70, w: 120, h: 38, label: 'nullptr', fontSize: 13, cls: 'placeholder' }],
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
    if (done.has(n.id)) cls = 'answer';
    if (queue.includes(n.id)) cls = 'compare';
    if (n.id === cur) cls = 'active';
    nodes.push({
      id: n.id, x: pos[n.id].x, y: pos[n.id].y, w: 44, h: 34, label: String(n.v), cls,
      badges: n.id === cur ? [{ text: 'lamp', color: 'blue' }] : []
    });
    if (n.l) edges.push({ from: n.id, to: n.l, color: 'slate', width: 1.8 });
    if (n.r) edges.push({ from: n.id, to: n.r, color: 'slate', width: 1.8 });
  });
  return { width: Math.max(460, maxX + 95), height: Math.max(190, maxY + 58), nodes, edges };
};

if (!tree) {
  frames.push({
    graph: draw(null, [], new Set()),
    rows: [{ label: 'colors', cells: [], pointers: [] }],
    line: 8,
    vars: { root: 'nullptr' },
    caption: '空树直接返回空数组 []',
    title: '边界：空树',
    text: '第 8 行 `if (root == nullptr) return colors;` 直接返回。',
    tone: 'warn'
  });
  frames.push({
    graph: draw(null, [], new Set()),
    rows: [{ label: 'colors', cells: [], pointers: [] }],
    line: 8,
    vars: { result: '[]' },
    caption: '返回 []',
    title: '结束：无节点可遍历',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

const pending = [tree.root];
const done = new Set();
const colors = [];
const makeRows = () => [
  {
    label: 'pending',
    cells: pending.map((id, i) => ({ v: tree.nodes[id].v, cls: i === 0 ? 'compare' : '' })),
    pointers: pending.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'orange' }] : []
  },
  {
    label: 'colors',
    cells: colors.map((v, i) => ({ v, cls: i === colors.length - 1 ? 'active' : 'answer' })),
    pointers: []
  }
];

frames.push({
  graph: draw(null, pending, done),
  rows: makeRows(),
  lines: [9, 10],
  vars: { push: tree.nodes[tree.root].v },
  caption: `根节点 ${tree.nodes[tree.root].v} 入队 pending`,
  title: '初始化：队列放入根节点',
  text: 'FIFO 队列保证先入队的上一层节点一定先出队，出队时再把其左、右非空孩子依次入队。'
});

while (pending.length) {
  const cur = pending.shift();
  const node = tree.nodes[cur];
  done.add(cur);
  colors.push(node.v);
  const pushed = [];
  if (node.l) { pending.push(node.l); pushed.push(tree.nodes[node.l].v); }
  if (node.r) { pending.push(node.r); pushed.push(tree.nodes[node.r].v); }
  frames.push({
    graph: draw(cur, pending, done),
    rows: makeRows(),
    lines: [12, 13, 14, 15, 16],
    vars: { lamp: node.v, pushed: pushed.length ? pushed.join(', ') : '无', queueSize: pending.length },
    caption: `出队 ${node.v} 写入 colors；${pushed.length ? '孩子 [' + pushed.join(', ') + '] 入队尾' : '无子节点入队'}`,
    title: `层序访问节点 ${node.v}`,
    text: `当前已收集序列：\`[${colors.join(', ')}]\`。`
  });
}

frames.push({
  graph: draw(null, [], done),
  rows: makeRows(),
  line: 18,
  vars: { count: colors.length, result: `[${colors.join(',')}]` },
  caption: `队列为空，层序遍历完成：[${colors.join(', ')}]`,
  title: '结束：返回 colors',
  text: '每个节点入队出队各 1 次，时间 **O(n)**、空间 **O(w)**（w 为最大层宽）。',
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
    "id": "LCR149",
    "title": "LCR149 彩灯装饰记录 I（队列层序遍历）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（可用 null，≤7 项），如：8 17 21 18 null null 6",
    "legend": LEGEND,
    "cases": [
        {"label": "含空洞 [8,17,21,18,null,null,6]", "input": {"tree": [8, 17, 21, 18, None, None, 6]}, "customText": "8 17 21 18 null null 6"},
        {"label": "满二叉树 [1,2,3,4,5,6,7]", "input": {"tree": [1, 2, 3, 4, 5, 6, 7]}, "customText": "1 2 3 4 5 6 7"},
        {"label": "单节点 [42]", "input": {"tree": [42]}, "customText": "42"},
        {"label": "空树 []", "input": {"tree": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
