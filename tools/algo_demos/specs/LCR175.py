from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR175.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "本轮正在出队处理的层"},
    {"type": "fill", "color": "blue", "text": "已入队等待下一层处理"},
    {"type": "fill", "color": "green", "text": "已完成点名的上层节点"},
]

GENERATOR_JS = r"""
const raw = input.tree;
const nodesMap = {};
let rootId = null;
if (raw.length && raw[0] !== null) {
  const queue = [];
  rootId = 'n0';
  nodesMap[rootId] = { id: rootId, val: raw[0], left: null, right: null, depth: 0 };
  queue.push(rootId);
  let i = 1;
  while (queue.length && i < raw.length) {
    const pid = queue.shift();
    if (i < raw.length && raw[i] !== null) {
      const lid = 'n' + i;
      nodesMap[lid] = { id: lid, val: raw[i], left: null, right: null, depth: nodesMap[pid].depth + 1 };
      nodesMap[pid].left = lid;
      queue.push(lid);
    }
    i++;
    if (i < raw.length && raw[i] !== null) {
      const rid = 'n' + i;
      nodesMap[rid] = { id: rid, val: raw[i], left: null, right: null, depth: nodesMap[pid].depth + 1 };
      nodesMap[pid].right = rid;
      queue.push(rid);
    }
    i++;
  }
}

let inIdx = 0;
let maxDepth = 0;
(function layout(id) {
  if (!id) return;
  const nd = nodesMap[id];
  layout(nd.left);
  nd.x = 80 + inIdx * 66;
  nd.y = 55 + nd.depth * 74;
  if (nd.depth > maxDepth) maxDepth = nd.depth;
  inIdx++;
  layout(nd.right);
})(rootId);

const graphW = Math.max(420, inIdx * 66 + 95);
const graphH = Math.max(180, maxDepth * 74 + 105);

const doneIds = new Set();
const curLayerIds = new Set();
const waiting = [];
const frames = [];

const draw = () => {
  const nodes = Object.values(nodesMap).map(nd => {
    let cls = '';
    if (doneIds.has(nd.id)) cls = 'answer';
    else if (curLayerIds.has(nd.id)) cls = 'compare';
    else if (waiting.includes(nd.id)) cls = 'active';
    const badges = [];
    if (curLayerIds.has(nd.id)) badges.push({ text: '本层', color: 'orange' });
    return { id: nd.id, x: nd.x, y: nd.y, w: 46, h: 36, label: String(nd.val), cls, badges };
  });
  if (!nodes.length) {
    nodes.push({ id: 'empty', x: 210, y: 90, shape: 'circle', r: 24, label: '∅', sub: '空树', cls: 'placeholder', badges: [] });
  }
  const edges = [];
  Object.values(nodesMap).forEach(nd => {
    if (nd.left) edges.push({ from: nd.id, to: nd.left, color: 'slate', width: 1.7 });
    if (nd.right) edges.push({ from: nd.id, to: nd.right, color: 'slate', width: 1.7 });
  });
  return { width: graphW, height: graphH, nodes, edges };
};

const qRow = () => ({
  label: 'waiting',
  cells: waiting.map(id => ({ v: nodesMap[id].val, hideIndex: true, cls: curLayerIds.has(id) ? 'compare' : 'active' })),
  pointers: waiting.length ? [{ idx: 0, label: 'front', pos: 'bottom', color: 'orange' }] : [],
  boxes: [],
});

if (!rootId) {
  frames.push({
    graph: draw(),
    rows: [qRow()],
    line: 6,
    vars: { root: 'nullptr', depth: 0 },
    caption: '根节点为空，直接返回 0',
    title: '初始化：空树 root == nullptr',
    text: '第 6 行直接拦截空树情况，无需创建队列。',
  });
  frames.push({
    graph: draw(),
    rows: [qRow()],
    line: 6,
    vars: { 返回: 0 },
    caption: '空树深度为 0',
    title: '结束：返回 depth = 0',
    text: '没有节点，层数为 `0`。',
    tone: 'success',
  });
  return frames;
}

waiting.push(rootId);
let depth = 0;
frames.push({
  graph: draw(),
  rows: [qRow()],
  lines: [7, 8, 9],
  vars: { depth: 0, 队长度: waiting.length },
  caption: '将根节点入队，depth = 0，准备按层点名',
  title: '初始化：根节点入队',
  text: '每轮开始时先锁住本层人数 `count = waiting.size()`，只出队这 `count` 个节点，把新发现的孩子留给下一轮。',
});

while (waiting.length) {
  const count = waiting.length;
  curLayerIds.clear();
  for (const id of waiting) curLayerIds.add(id);
  const layerVals = waiting.map(id => nodesMap[id].val);
  frames.push({
    graph: draw(),
    rows: [qRow()],
    line: 11,
    vars: { '本轮层号': depth + 1, count, 本层节点: `[${layerVals.join(',')}]`, depth },
    caption: `锁定第 ${depth + 1} 层共 ${count} 人：[${layerVals.join(', ')}]`,
    title: `开始第 ${depth + 1} 层（count = ${count}）`,
    text: `内层 \`for\` 循环严格只执行 \`${count}\` 次，新入队的下一层节点不会在本轮被弹出。`,
  });

  for (let i = 0; i < count; i++) {
    const pid = waiting.shift();
    curLayerIds.delete(pid);
    doneIds.add(pid);
    const nd = nodesMap[pid];
    if (nd.left) waiting.push(nd.left);
    if (nd.right) waiting.push(nd.right);
  }
  depth++;
  frames.push({
    graph: draw(),
    rows: [qRow()],
    line: 18,
    vars: { depth, 下一层待处理: waiting.length },
    caption: `第 ${depth} 层全部出队完毕，++depth → ${depth}`,
    title: `完成第 ${depth} 层（depth = ${depth}）`,
    text: waiting.length
      ? `此时队列中恰好装着下一层的 \`${waiting.length}\` 个节点。`
      : '队列已空，没有下一层了！',
  });
}

frames.push({
  graph: draw(),
  rows: [qRow()],
  line: 20,
  vars: { depth, 返回: depth },
  caption: `队列为空，整棵树共 ${depth} 层`,
  title: `结束：返回 depth = ${depth}`,
  text: '时间复杂度 O(n)，空间复杂度 O(w)（w 为最宽一层节点数）。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!s || s === '[]') return { tree: [] };
const tokens = s.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean);
const tree = tokens.map(t => (t === 'null' || t === 'N' || t === '-') ? null : Number(t));
if (tree.length > 15 || tree.some(v => v !== null && !Number.isInteger(v))) {
  throw new Error('请输入最多 15 项层序节点（空节点用 null），如：1 4 7 null 8');
}
return { tree };
"""

SPEC = {
    "id": "LCR175",
    "title": "LCR 175 计算二叉树的深度（BFS 按层计数）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（空节点用 null），如：1 4 7 null 8",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 深度 4", "input": {"tree": [1, 2, 2, 3, None, None, 5, 4, None, None, 4]}, "customText": "1 2 2 3 null null 5 4 null null 4"},
        {"label": "笔记手算 [1,4,7,null,8] → 3", "input": {"tree": [1, 4, 7, None, 8]}, "customText": "1 4 7 null 8"},
        {"label": "单节点 [1] → 1", "input": {"tree": [1]}, "customText": "1"},
        {"label": "空树 [] → 0", "input": {"tree": []}, "customText": "[]"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
