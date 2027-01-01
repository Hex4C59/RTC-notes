from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR174.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "current（当前指针）"},
    {"type": "fill", "color": "orange", "text": "仍在栈 path 中等待访问"},
    {"type": "fill", "color": "green", "text": "已出栈并计数的节点 / 第 cnt 大答案"},
]

GENERATOR_JS = r"""
// 根据层序数组构建二叉树并按中序排名分配无重叠坐标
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
  nd.x = 75 + inIdx * 62;
  nd.y = 55 + nd.depth * 74;
  if (nd.depth > maxDepth) maxDepth = nd.depth;
  inIdx++;
  layout(nd.right);
})(rootId);

const graphW = Math.max(420, inIdx * 62 + 95);
const graphH = Math.max(200, maxDepth * 74 + 105);

let cnt = input.cnt;
const stack = [];
const visited = [];
let current = rootId;
const frames = [];

const draw = (curId, ansId) => {
  const nodes = Object.values(nodesMap).map(nd => {
    let cls = '';
    if (visited.includes(nd.id)) cls = 'answer';
    if (stack.includes(nd.id)) cls = 'compare';
    if (nd.id === curId && nd.id !== ansId) cls = 'active';
    if (nd.id === ansId) cls = 'answer';
    const badges = [];
    if (nd.id === curId && !ansId) badges.push({ text: 'cur', color: 'blue' });
    if (nd.id === ansId) badges.push({ text: `第${input.cnt}大`, color: 'green' });
    return { id: nd.id, x: nd.x, y: nd.y, w: 46, h: 36, label: String(nd.val), cls, badges };
  });
  const edges = [];
  Object.values(nodesMap).forEach(nd => {
    if (nd.left) edges.push({ from: nd.id, to: nd.left, color: 'slate', width: 1.7 });
    if (nd.right) edges.push({ from: nd.id, to: nd.right, color: 'slate', width: 1.7 });
  });
  return { width: graphW, height: graphH, nodes, edges };
};

const makeRows = () => [
  {
    label: '栈path',
    cells: stack.map(id => ({ v: nodesMap[id].val, hideIndex: true, cls: 'compare' })),
    pointers: stack.length ? [{ idx: stack.length - 1, label: 'top', pos: 'bottom', color: 'orange' }] : [],
    boxes: [],
  },
  {
    label: '已报号',
    cells: visited.map((id, k) => ({ v: nodesMap[id].val, text: `#${k + 1}:${nodesMap[id].val}`, hideIndex: true, cls: 'answer' })),
    pointers: [],
    boxes: [],
  },
];

frames.push({
  graph: draw(current, null),
  rows: makeRows(),
  lines: [6, 7],
  vars: { cnt, current: current ? nodesMap[current].val : 'null' },
  caption: `反向中序（右 → 根 → 左）从大到小访问 BST，找第 ${cnt} 大即可提前返回`,
  title: `初始化：求第 cnt = ${cnt} 大节点`,
  text: '一路向右把沿途节点压入显式栈 `path`；每次出栈代表按降序访问一个节点，倒数 `cnt` 减到 0 即返回。',
});

let guard = 0;
while ((current || stack.length) && guard++ < 60) {
  while (current) {
    stack.push(current);
    frames.push({
      graph: draw(current, null),
      rows: makeRows(),
      lines: [9, 10, 11],
      vars: { 压栈: nodesMap[current].val, cnt, '栈深': stack.length },
      caption: `压入 ${nodesMap[current].val}，继续向右孩子走`,
      title: `一路向右：压栈 ${nodesMap[current].val}`,
      text: `右边的值比 \`${nodesMap[current].val}\` 更大，先把 \`${nodesMap[current].val}\` 留在栈中稍后报号。`,
    });
    current = nodesMap[current].right;
  }
  current = stack.pop();
  visited.push(current);
  cnt--;
  if (cnt === 0) {
    frames.push({
      graph: draw(null, current),
      rows: makeRows(),
      lines: [13, 14, 15, 16],
      vars: { 弹出: nodesMap[current].val, cnt: 0, 返回: nodesMap[current].val },
      caption: `弹出 ${nodesMap[current].val}，cnt 减为 0 → 立即返回 ${nodesMap[current].val}！`,
      title: `结束：第 ${input.cnt} 大节点是 ${nodesMap[current].val}`,
      text: '不必遍历整棵树，只需访问到第 `cnt` 个最大节点就提前终止。',
      tone: 'success',
    });
    return frames;
  }
  frames.push({
    graph: draw(current, null),
    rows: makeRows(),
    lines: [13, 14, 15, 17],
    vars: { 弹出: nodesMap[current].val, 剩余cnt: cnt, 转向: nodesMap[current].left ? nodesMap[nodesMap[current].left].val : 'null' },
    caption: `弹出第 ${visited.length} 大节点 ${nodesMap[current].val}，cnt 减为 ${cnt}，转向左孩子`,
    title: `出栈报号：${nodesMap[current].val}（还差 ${cnt} 个）`,
    text: `当前节点的右子树已全部访问完毕，接下来去它的左子树继续反向中序。`,
  });
  current = nodesMap[current].left;
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：cnt | 层序BST，如：2 | 7 3 9 1 5');
const cnt = Number(parts[0].trim());
const tokens = parts[1].trim().split(/[\s,，]+/).filter(Boolean);
const tree = tokens.map(t => (t === 'null' || t === 'N' || t === '-') ? null : Number(t));
const validCount = tree.filter(v => v !== null).length;
if (!validCount || tree.length > 15 || tree.some(v => v !== null && !Number.isInteger(v))) {
  throw new Error('请输入有效整数层序数组（最多 15 项，空节点用 null）');
}
if (!Number.isInteger(cnt) || cnt < 1 || cnt > validCount) {
  throw new Error(`cnt 需满足 1 <= cnt <= ${validCount}`);
}
return { tree, cnt };
"""

SPEC = {
    "id": "LCR174",
    "title": "LCR 174 寻找二叉搜索树中的目标节点（栈迭代反向中序）",
    "code": CODE,
    "input_label": "选BST与cnt：",
    "custom_placeholder": "cnt | 层序数组（空用 null），如：2 | 7 3 9 1 5",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 cnt=2 → 7", "input": {"tree": [7, 3, 9, 1, 5], "cnt": 2}, "customText": "2 | 7 3 9 1 5"},
        {"label": "示例2 cnt=4 → 8", "input": {"tree": [10, 5, 15, 2, 7, None, 20, 1, None, 6, 8], "cnt": 4}, "customText": "4 | 10 5 15 2 7 null 20 1 null 6 8"},
        {"label": "笔记手算 cnt=3 → 5", "input": {"tree": [5, 3, 10, None, None, 6], "cnt": 3}, "customText": "3 | 5 3 10 null null 6"},
        {"label": "单节点 cnt=1 → 42", "input": {"tree": [42], "cnt": 1}, "customText": "1 | 42"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
