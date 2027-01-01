from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR150.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "current（当前正在整层收集的节点）"},
    {"type": "fill", "color": "orange", "text": "following（收集到的下一层节点）"},
    {"type": "fill", "color": "green", "text": "已完成分层的节点"},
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
const draw = (curList, nextList, done) => {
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
    if (nextList.includes(n.id)) cls = 'compare';
    if (curList.includes(n.id)) cls = 'active';
    nodes.push({ id: n.id, x: pos[n.id].x, y: pos[n.id].y, w: 44, h: 34, label: String(n.v), cls });
    if (n.l) edges.push({ from: n.id, to: n.l, color: 'slate', width: 1.8 });
    if (n.r) edges.push({ from: n.id, to: n.r, color: 'slate', width: 1.8 });
  });
  return { width: Math.max(460, maxX + 95), height: Math.max(190, maxY + 58), nodes, edges };
};

if (!tree) {
  frames.push({
    graph: draw([], [], new Set()),
    rows: [{ label: 'rows', cells: [], pointers: [] }],
    line: 7,
    vars: { root: 'nullptr' },
    caption: '空树直接返回空二维数组 []',
    title: '边界：空树',
    text: '第 7 行守卫返回空 `rows`。',
    tone: 'warn'
  });
  frames.push({
    graph: draw([], [], new Set()),
    rows: [{ label: 'rows', cells: [], pointers: [] }],
    line: 7,
    vars: { result: '[]' },
    caption: '返回 []',
    title: '结束',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

let current = [tree.root];
const done = new Set();
const rowsOut = [];
const makeRows = (following) => [
  { label: 'current', cells: current.map(id => ({ v: tree.nodes[id].v, cls: 'active' })), pointers: [] },
  { label: 'following', cells: following.map(id => ({ v: tree.nodes[id].v, cls: 'compare' })), pointers: [] },
  { label: 'rows', cells: rowsOut.map(r => ({ v: `[${r.join(',')}]`, cls: 'answer' })), pointers: [] }
];

frames.push({
  graph: draw(current, [], done),
  rows: makeRows([]),
  line: 8,
  vars: { layer: 0, current: `[${current.map(id => tree.nodes[id].v).join(',')}]` },
  caption: '双向量分层 BFS：current 保存本层全部节点，following 收集下一层全部节点',
  title: '初始化：current = [root]',
  text: '无需队列记录每层长度，每轮循环处理完整个 `current` 后直接 `current.swap(following)` 进入下一层。'
});

let layer = 0;
while (current.length) {
  const following = [];
  const vals = [];
  for (const id of current) {
    const node = tree.nodes[id];
    vals.push(node.v);
    if (node.l) following.push(node.l);
    if (node.r) following.push(node.r);
  }
  rowsOut.push(vals);
  frames.push({
    graph: draw(current, following, done),
    rows: makeRows(following),
    lines: [11, 12, 13, 14, 15],
    vars: { layer, row: `[${vals.join(',')}]`, following: `[${following.map(id => tree.nodes[id].v).join(',')}]` },
    caption: `第 ${layer} 层收集 [${vals.join(', ')}]，下一层 following = [${following.map(id => tree.nodes[id].v).join(', ')}]`,
    title: `收集第 ${layer} 层`,
    text: `本层共 \`${vals.length}\` 个节点，全部追加到 \`rows[${layer}]\`。`
  });
  current.forEach(id => done.add(id));
  current = following;
  layer++;
  if (current.length) {
    frames.push({
      graph: draw(current, [], done),
      rows: makeRows([]),
      line: 17,
      vars: { swapToLayer: layer, nextSize: current.length },
      caption: `current.swap(following)：进入第 ${layer} 层`,
      title: `交换向量 → 第 ${layer} 层`,
      text: `\`current\` 现包含 \`${current.length}\` 个节点，复用缓冲区无需重新分配。`
    });
  }
}

frames.push({
  graph: draw([], [], done),
  rows: makeRows([]),
  line: 19,
  vars: { layers: rowsOut.length, result: JSON.stringify(rowsOut) },
  caption: `分层完成，共 ${rowsOut.length} 层`,
  title: '结束：返回 rows',
  text: '每个节点恰好访问 1 次，时间 **O(n)**、空间 **O(w)**。',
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
    "id": "LCR150",
    "title": "LCR150 彩灯装饰记录 II（双向量分层 BFS）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（可用 null，≤7 项），如：8 17 21 18 null null 6",
    "legend": LEGEND,
    "cases": [
        {"label": "三层含空 [8,17,21,18,null,null,6]", "input": {"tree": [8, 17, 21, 18, None, None, 6]}, "customText": "8 17 21 18 null null 6"},
        {"label": "满二叉树 [1,2,3,4,5,6,7]", "input": {"tree": [1, 2, 3, 4, 5, 6, 7]}, "customText": "1 2 3 4 5 6 7"},
        {"label": "左链 [1,2,null,3]", "input": {"tree": [1, 2, None, 3]}, "customText": "1 2 null 3"},
        {"label": "空树 []", "input": {"tree": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
