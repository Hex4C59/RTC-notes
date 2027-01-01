from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR171.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "headA 当前位置"},
    {"type": "badge", "color": "orange", "text": "headB 当前位置"},
    {"type": "fill", "color": "green", "text": "共享后缀节点（S 开头，同一地址）"},
]

GENERATOR_JS = r"""
const na = input.a.length, nb = input.b.length, m = input.shared.length;
const valById = {}, tagById = {}, nextMap = {}, posMap = {};

input.a.forEach((v, i) => {
  const id = 'a' + i;
  valById[id] = v; tagById[id] = 'A' + i;
  nextMap[id] = i + 1 < na ? 'a' + (i + 1) : (m > 0 ? 's0' : null);
  posMap[id] = { x: 95 + i * 84, y: 95 };
});
input.shared.forEach((v, j) => {
  const id = 's' + j;
  valById[id] = v; tagById[id] = 'S' + j;
  nextMap[id] = j + 1 < m ? 's' + (j + 1) : null;
  posMap[id] = { x: 95 + Math.max(na, nb) * 84 + 26 + j * 84, y: 175 };
});
input.b.forEach((v, i) => {
  const id = 'b' + i;
  valById[id] = v; tagById[id] = 'B' + i;
  nextMap[id] = i + 1 < nb ? 'b' + (i + 1) : (m > 0 ? 's0' : null);
  posMap[id] = { x: 95 + i * 84, y: 255 };
});

let headA = na > 0 ? 'a0' : (m > 0 ? 's0' : null);
let headB = nb > 0 ? 'b0' : (m > 0 ? 's0' : null);
const aChain = [], bChain = [];
for (let c = headA; c !== null; c = nextMap[c]) aChain.push(c);
for (let c = headB; c !== null; c = nextMap[c]) bChain.push(c);
let sizeA = aChain.length, sizeB = bChain.length;

const nameOf = id => id === null ? 'nullptr' : `${tagById[id]}(${valById[id]})`;

const buildGraph = (pa, pb, retId) => {
  const nodes = Object.keys(posMap).map(id => {
    const badges = [];
    if (pa === id) badges.push({ text: 'A', color: 'blue' });
    if (pb === id) badges.push({ text: 'B', color: 'orange' });
    let cls = '';
    if (id === retId) cls = 'answer';
    else if (id[0] === 's') cls = 'answer';
    else if (id === pa) cls = 'active';
    else if (id === pb) cls = 'compare';
    return { id, x: posMap[id].x, y: posMap[id].y, w: 50, h: 38, label: String(valById[id]), sub: tagById[id], cls, badges };
  });
  const edges = [];
  Object.keys(nextMap).forEach(u => {
    const v = nextMap[u];
    if (v !== null) edges.push({ from: u, to: v, color: u[0] === 's' ? 'green' : (u[0] === 'a' ? 'blue' : 'orange'), width: u[0] === 's' ? 2.2 : 1.7 });
  });
  if (!nodes.length) nodes.push({ id: 'nil', x: 140, y: 175, shape: 'circle', r: 22, label: '∅', sub: '双空链', cls: 'placeholder', badges: [] });
  const maxX = Math.max(540, ...nodes.map(nd => nd.x + 80));
  return { width: maxX, height: 320, nodes, edges };
};

const chainRow = (label, chain, focus) => ({
  label,
  cells: chain.map(id => ({ v: `${tagById[id]}:${valById[id]}`, text: `${tagById[id]}:${valById[id]}`, hideIndex: true, cls: id === focus ? 'active' : (id[0] === 's' ? 'answer' : '') })),
  pointers: [],
  boxes: [],
});

const frames = [];
frames.push({
  graph: buildGraph(headA, headB, null),
  rows: [chainRow('l1', aChain, headA), chainRow('l2', bChain, headB)],
  lines: [14, 15],
  vars: { sizeA, sizeB, headA: nameOf(headA), headB: nameOf(headB) },
  caption: `测得长度 sizeA = ${sizeA}，sizeB = ${sizeB}；准备让较长链先走 |sizeA - sizeB| 步`,
  title: `先测量两条链长度：sizeA=${sizeA}，sizeB=${sizeB}`,
  text: '共享后缀节点用绿色 `S0, S1…` 标出（地址相同）。`A`/`B` 前缀即使数值相同，地址也不同。',
});

while (sizeA > sizeB) {
  headA = nextMap[headA];
  sizeA--;
  frames.push({
    graph: buildGraph(headA, headB, null),
    rows: [chainRow('l1', aChain, headA), chainRow('l2', bChain, headB)],
    lines: [16, 17, 18],
    vars: { sizeA, sizeB, headA: nameOf(headA), headB: nameOf(headB) },
    caption: `sizeA > sizeB：headA 前移到 ${nameOf(headA)}，剩余长度 ${sizeA}`,
    title: '长度对齐：headA 先走一步',
    text: '把较长的链表前沿切掉，直到两指针到各自末尾的步数完全相等。',
  });
}

while (sizeB > sizeA) {
  headB = nextMap[headB];
  sizeB--;
  frames.push({
    graph: buildGraph(headA, headB, null),
    rows: [chainRow('l1', aChain, headA), chainRow('l2', bChain, headB)],
    lines: [20, 21, 22],
    vars: { sizeA, sizeB, headA: nameOf(headA), headB: nameOf(headB) },
    caption: `sizeB > sizeA：headB 前移到 ${nameOf(headB)}，剩余长度 ${sizeB}`,
    title: '长度对齐：headB 先走一步',
    text: '把较长的链表前沿切掉，直到两指针到各自末尾的步数完全相等。',
  });
}

let guard = 0;
while (headA !== headB && guard++ < 40) {
  headA = nextMap[headA];
  headB = nextMap[headB];
  frames.push({
    graph: buildGraph(headA, headB, headA === headB ? headA : null),
    rows: [chainRow('l1', aChain, headA), chainRow('l2', bChain, headB)],
    lines: [24, 25, 26],
    vars: { headA: nameOf(headA), headB: nameOf(headB), 地址相同: headA === headB ? '是！' : '否' },
    caption: `同步前移：headA=${nameOf(headA)}，headB=${nameOf(headB)}`,
    title: headA === headB ? `汇合于同一地址 ${nameOf(headA)}！` : '同步前移一步',
    text: headA === headB
      ? (headA === null ? '两条链同时走到 `nullptr`，确认不相交。' : '指针地址相等，找到了第一个公共节点。')
      : '比较的是节点**地址** `headA != headB`，不是数值相等。',
  });
}

frames.push({
  graph: buildGraph(headA, headB, headA),
  rows: [chainRow('l1', aChain, headA), chainRow('l2', bChain, headB)],
  line: 28,
  vars: { 返回: nameOf(headA) },
  caption: headA === null ? '返回 nullptr（两条链不相交）' : `返回节点 ${nameOf(headA)} 的地址`,
  title: headA === null ? '结束：无公共节点（nullptr）' : `结束：返回 ${nameOf(headA)}`,
  text: '时间复杂度 O(m + n)，空间复杂度 O(1)，不修改原链表结构。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 3) throw new Error('格式：A前缀 | B前缀 | 共享后缀（空段写 []），如：4 1 | 5 0 1 | 8 4 5');
const seg = s => {
  if (!s || s === '[]' || s === '-' || s === '空') return [];
  const arr = s.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean).map(Number);
  if (arr.length > 4 || arr.some(v => !Number.isInteger(v))) throw new Error('每段最多 4 个整数');
  return arr;
};
return { a: seg(parts[0]), b: seg(parts[1]), shared: seg(parts[2]) };
"""

SPEC = {
    "id": "LCR171",
    "title": "LCR 171 训练计划 V（长度对齐找公共节点）",
    "code": CODE,
    "input_label": "选链表结构：",
    "custom_placeholder": "A前缀 | B前缀 | 共享后缀（空写 []），如：4 1 | 5 0 1 | 8 4 5",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 交点 8", "input": {"a": [4, 1], "b": [5, 0, 1], "shared": [8, 4, 5]}, "customText": "4 1 | 5 0 1 | 8 4 5"},
        {"label": "同值不同地址 → 7", "input": {"a": [1, 2], "b": [2], "shared": [7, 9]}, "customText": "1 2 | 2 | 7 9"},
        {"label": "不相交 → nullptr", "input": {"a": [2, 6, 4], "b": [1, 5], "shared": []}, "customText": "2 6 4 | 1 5 | []"},
        {"label": "一方为空 → nullptr", "input": {"a": [], "b": [3, 4], "shared": []}, "customText": "[] | 3 4 | []"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
