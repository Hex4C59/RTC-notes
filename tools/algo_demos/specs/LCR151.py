from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR151.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "本层从左到右弹出（front 出 → back 入）"},
    {"type": "fill", "color": "orange", "text": "本层从右到左弹出（back 出 → front 入）"},
    {"type": "fill", "color": "green", "text": "已完成收集的节点"},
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
const draw = (curId, l2r, done) => {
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
    if (n.id === curId) cls = l2r ? 'active' : 'compare';
    nodes.push({ id: n.id, x: pos[n.id].x, y: pos[n.id].y, w: 44, h: 34, label: String(n.v), cls });
    if (n.l) edges.push({ from: n.id, to: n.l, color: 'slate', width: 1.8 });
    if (n.r) edges.push({ from: n.id, to: n.r, color: 'slate', width: 1.8 });
  });
  return { width: Math.max(460, maxX + 95), height: Math.max(190, maxY + 58), nodes, edges };
};

if (!tree) {
  frames.push({
    graph: draw(null, true, new Set()),
    rows: [{ label: 'rows', cells: [], pointers: [] }],
    line: 8,
    vars: { root: 'nullptr' },
    caption: '空树直接返回空二维数组 []',
    title: '边界：空树',
    text: '第 8 行守卫返回空数组。',
    tone: 'warn'
  });
  frames.push({
    graph: draw(null, true, new Set()),
    rows: [{ label: 'rows', cells: [], pointers: [] }],
    line: 8,
    vars: { result: '[]' },
    caption: '返回 []',
    title: '结束',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

const dq = [tree.root];
const done = new Set();
const rowsOut = [];
let l2r = true;
const makeRows = () => [
  {
    label: 'deque',
    cells: dq.map((id, i) => ({ v: tree.nodes[id].v, cls: (l2r && i === 0) ? 'active' : ((!l2r && i === dq.length - 1) ? 'compare' : '') })),
    pointers: dq.length ? (l2r ? [{ idx: 0, label: 'front出', pos: 'top', color: 'blue' }] : [{ idx: dq.length - 1, label: 'back出', pos: 'top', color: 'orange' }]) : []
  },
  {
    label: 'rows',
    cells: rowsOut.map(r => ({ v: `[${r.join(',')}]`, cls: 'answer' })),
    pointers: []
  }
];

frames.push({
  graph: draw(null, l2r, done),
  rows: makeRows(),
  lines: [9, 10],
  vars: { leftToRight: 'true', dequeSize: 1 },
  caption: '双端队列奇偶层交替：正向层 front 出 + back 先左后右入；反向层 back 出 + front 先右后左入',
  title: '初始化：root 入 deque，方向从左到右',
  text: '借助 `std::deque` 直接维持下一层的自然顺序，不需要额外 `std::reverse`。'
});

let layer = 0;
while (dq.length) {
  const count = dq.length;
  const curRow = [];
  rowsOut.push(curRow);
  for (let i = 0; i < count; i++) {
    if (l2r) {
      const id = dq.shift();
      const node = tree.nodes[id];
      done.add(id);
      curRow.push(node.v);
      if (node.l) dq.push(node.l);
      if (node.r) dq.push(node.r);
      frames.push({
        graph: draw(id, true, done),
        rows: makeRows(),
        lines: [16, 17, 18, 19, 20],
        vars: { layer, dir: '左→右', popFront: node.v, row: `[${curRow.join(',')}]` },
        caption: `第 ${layer} 层（左→右）：front 弹出 ${node.v}，左/右孩子依次 push_back`,
        title: `正向层访问 ${node.v}`,
        text: `这样下一层的子节点在 \`deque\` 尾部仍保持“从左到右”的排列。`
      });
    } else {
      const id = dq.pop();
      const node = tree.nodes[id];
      done.add(id);
      curRow.push(node.v);
      if (node.r) dq.unshift(node.r);
      if (node.l) dq.unshift(node.l);
      frames.push({
        graph: draw(id, false, done),
        rows: makeRows(),
        lines: [22, 23, 24, 25, 26],
        vars: { layer, dir: '右→左', popBack: node.v, row: `[${curRow.join(',')}]` },
        caption: `第 ${layer} 层（右→左）：back 弹出 ${node.v}，右/左孩子依次 push_front`,
        title: `反向层访问 ${node.v}`,
        text: `先压右再压左到队头，使得再下一层在 \`deque\` 头部依然保持“从左到右”。`
      });
    }
  }
  l2r = !l2r;
  layer++;
  if (dq.length) {
    frames.push({
      graph: draw(null, l2r, done),
      rows: makeRows(),
      line: 29,
      vars: { nextLayer: layer, leftToRight: l2r ? 'true' : 'false' },
      caption: `本层结束，翻转方向为 ${l2r ? '左 → 右' : '右 → 左'}`,
      title: '切换遍历方向',
      text: `准备处理第 \`${layer}\` 层，\`deque\` 中已有 \`${dq.length}\` 个节点。`
    });
  }
}

frames.push({
  graph: draw(null, true, done),
  rows: makeRows(),
  line: 31,
  vars: { result: JSON.stringify(rowsOut) },
  caption: `锯齿层序遍历完成：${JSON.stringify(rowsOut)}`,
  title: '结束：返回 rows',
  text: '每个节点进出双端队列各 1 次，时间 **O(n)**、空间 **O(w)**。',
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
    "id": "LCR151",
    "title": "LCR151 彩灯装饰记录 III（双端队列锯齿层序）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（可用 null，≤7 项），如：8 17 21 18 null null 6",
    "legend": LEGEND,
    "cases": [
        {"label": "三层满树 [1,2,3,4,5,6,7]", "input": {"tree": [1, 2, 3, 4, 5, 6, 7]}, "customText": "1 2 3 4 5 6 7"},
        {"label": "含空洞 [8,17,21,18,null,null,6]", "input": {"tree": [8, 17, 21, 18, None, None, 6]}, "customText": "8 17 21 18 null null 6"},
        {"label": "单节点 [9]", "input": {"tree": [9]}, "customText": "9"},
        {"label": "空树 []", "input": {"tree": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
