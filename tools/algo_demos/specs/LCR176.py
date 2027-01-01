from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR176.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "当前后序返回的节点"},
    {"type": "fill", "color": "green", "text": "平衡子树（返回非负高度）"},
    {"type": "fill", "color": "rose", "text": "高度差 > 1，返回 -1 并向上早停"},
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

const retVal = {};
const logList = [];
const frames = [];

const draw = (curId) => {
  const nodes = Object.values(nodesMap).map(nd => {
    let cls = '';
    const has = Object.prototype.hasOwnProperty.call(retVal, nd.id);
    if (has) cls = retVal[nd.id] < 0 ? 'warn' : 'answer';
    else if (nd.id === curId) cls = 'active';
    const badges = [];
    if (has) badges.push({ text: retVal[nd.id] < 0 ? '-1!' : `h=${retVal[nd.id]}`, color: retVal[nd.id] < 0 ? 'rose' : 'green' });
    else if (nd.id === curId) badges.push({ text: '检查', color: 'blue' });
    return { id: nd.id, x: nd.x, y: nd.y, w: 46, h: 36, label: String(nd.val), cls, badges };
  });
  if (!nodes.length) {
    nodes.push({ id: 'empty', x: 210, y: 90, shape: 'circle', r: 24, label: '∅', sub: '空树', cls: 'answer', badges: [{ text: 'h=0', color: 'green' }] });
  }
  const edges = [];
  Object.values(nodesMap).forEach(nd => {
    if (nd.left) edges.push({ from: nd.id, to: nd.left, color: 'slate', width: 1.7 });
    if (nd.right) edges.push({ from: nd.id, to: nd.right, color: 'slate', width: 1.7 });
  });
  return { width: graphW, height: graphH, nodes, edges };
};

const makeLogRow = () => ({
  label: '返回记录',
  cells: logList.map(it => ({ v: it.text, text: it.text, hideIndex: true, cls: it.val < 0 ? 'warn' : 'answer' })),
  pointers: [],
  boxes: [],
});

if (!rootId) {
  frames.push({
    graph: draw(null),
    rows: [makeLogRow()],
    line: 6,
    vars: { root: 'nullptr', balancedHeight: 0 },
    caption: '空树高度返回 0，0 >= 0 → 平衡',
    title: '初始化：空树 root == nullptr',
    text: '第 6 行遇到空指针返回 `0`。',
  });
  frames.push({
    graph: draw(null),
    rows: [makeLogRow()],
    line: 16,
    vars: { 返回: 'true' },
    caption: 'balancedHeight(root) = 0 >= 0 → 返回 true',
    title: '结束：空树是平衡二叉树（true）',
    text: '没有任何节点违反平衡条件。',
    tone: 'success',
  });
  return frames;
}

frames.push({
  graph: draw(rootId),
  rows: [makeLogRow()],
  line: 16,
  vars: { 哨兵值: '-1 表示不平衡' },
  caption: '后序递归 balancedHeight：用 -1 表示子树已失衡，非负值表示真实高度',
  title: '从根节点开始后序检查',
  text: '一个返回值同时传递两件事：「是否平衡」与「平衡时的子树高度」，避免对下层节点重复求高。',
});

function check(id) {
  if (!id) return 0;
  const nd = nodesMap[id];
  const left = check(nd.left);
  if (left < 0) {
    retVal[id] = -1;
    logList.push({ text: `${nd.val}:-1`, val: -1 });
    frames.push({
      graph: draw(id),
      rows: [makeLogRow()],
      lines: [7, 8],
      vars: { 节点: nd.val, left, 动作: '早停返回 -1' },
      caption: `节点 ${nd.val} 的左子树已返回 -1，不再检查右子树，直接向上传 -1！`,
      title: `早停：节点 ${nd.val} 透传 -1`,
      text: '第 8 行 `if (left < 0) return -1;` 实现剪枝。',
      tone: 'warn',
    });
    return -1;
  }
  const right = check(nd.right);
  if (right < 0) {
    retVal[id] = -1;
    logList.push({ text: `${nd.val}:-1`, val: -1 });
    frames.push({
      graph: draw(id),
      rows: [makeLogRow()],
      lines: [9, 10],
      vars: { 节点: nd.val, left, right, 动作: '早停返回 -1' },
      caption: `节点 ${nd.val} 的右子树已返回 -1，直接向上传 -1！`,
      title: `早停：节点 ${nd.val} 透传 -1`,
      text: '第 10 行 `if (right < 0) return -1;` 实现剪枝。',
      tone: 'warn',
    });
    return -1;
  }
  const diff = Math.abs(left - right);
  if (diff > 1) {
    retVal[id] = -1;
    logList.push({ text: `${nd.val}:-1`, val: -1 });
    frames.push({
      graph: draw(id),
      rows: [makeLogRow()],
      line: 11,
      vars: { 节点: nd.val, left, right, 高度差: diff, 返回: -1 },
      caption: `节点 ${nd.val}：|${left} - ${right}| = ${diff} > 1，失衡！返回 -1`,
      title: `发现失衡节点 ${nd.val}（差 = ${diff}）`,
      text: `左右子树高度分别是 \`${left}\` 和 \`${right}\`，相差超过 1，返回哨兵 \`-1\`。`,
      tone: 'warn',
    });
    return -1;
  }
  const h = 1 + Math.max(left, right);
  retVal[id] = h;
  logList.push({ text: `${nd.val}:${h}`, val: h });
  frames.push({
    graph: draw(id),
    rows: [makeLogRow()],
    line: 12,
    vars: { 节点: nd.val, left, right, 高度差: diff, 返回高度: h },
    caption: `节点 ${nd.val}：|${left} - ${right}| = ${diff} <= 1，返回高度 1 + max(${left},${right}) = ${h}`,
    title: `节点 ${nd.val} 平衡，返回 h = ${h}`,
    text: `当前子树平衡，把真实高度 \`${h}\` 汇报给父节点。`,
  });
  return h;
}

const finalH = check(rootId);
const ok = finalH >= 0;
frames.push({
  graph: draw(null),
  rows: [makeLogRow()],
  line: 16,
  vars: { 'balancedHeight(root)': finalH, 返回: ok ? 'true' : 'false' },
  caption: `balancedHeight(root) = ${finalH} → 返回 ${ok}`,
  title: ok ? '结束：平衡二叉树（true）' : '结束：不是平衡二叉树（false）',
  text: '时间复杂度 O(n)（每个节点最多访问一次），空间复杂度 O(h)（递归栈深度）。',
  tone: ok ? 'success' : 'warn',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!s || s === '[]') return { tree: [] };
const tokens = s.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean);
const tree = tokens.map(t => (t === 'null' || t === 'N' || t === '-') ? null : Number(t));
if (tree.length > 15 || tree.some(v => v !== null && !Number.isInteger(v))) {
  throw new Error('请输入最多 15 项层序节点（空节点用 null），如：3 9 20 null null 15 7');
}
return { tree };
"""

SPEC = {
    "id": "LCR176",
    "title": "LCR 176 判断是否为平衡二叉树（后序高度 + -1 剪枝）",
    "code": CODE,
    "input_label": "选二叉树：",
    "custom_placeholder": "层序数组（空节点用 null），如：3 9 20 null null 15 7",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 平衡 → true", "input": {"tree": [3, 9, 20, None, None, 15, 7]}, "customText": "3 9 20 null null 15 7"},
        {"label": "示例2 失衡 → false", "input": {"tree": [1, 2, 2, 3, 3, None, None, 4, 4]}, "customText": "1 2 2 3 3 null null 4 4"},
        {"label": "笔记手算 [7,2,null,4] → false", "input": {"tree": [7, 2, None, 4]}, "customText": "7 2 null 4"},
        {"label": "空树 [] → true", "input": {"tree": []}, "customText": "[]"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
