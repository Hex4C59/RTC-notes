from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR124.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "index / nextInorder（前序/中序游标）"},
    {"type": "fill", "color": "orange", "text": "open 栈顶（待连接或刚弹出）"},
    {"type": "fill", "color": "green", "text": "刚接入树的新节点"},
]

GENERATOR_JS = r"""
const pre = input.pre;
const ino = input.ino;
const n = pre.length;
const frames = [];

if (!n) {
  frames.push({
    array: [{ v: '∅', cls: 'placeholder' }],
    arrayLabel: 'preorder',
    line: 7,
    vars: { n: 0 },
    caption: 'preorder 为空，直接返回 nullptr',
    title: '边界：空树',
    text: '第 7 行拦截空序列。'
  });
  frames.push({
    array: [{ v: 'nullptr', cls: 'warn' }],
    arrayLabel: 'return',
    line: 7,
    vars: { ret: 'nullptr' },
    caption: '返回空指针',
    title: '结束：nullptr',
    text: '没有任何节点需要构造。',
    tone: 'warn'
  });
  return frames;
}

// 预计算每个值在中序里的下标，作为树节点 x 坐标，保证树形不重叠
const inPos = {};
ino.forEach((v, i) => { inPos[v] = i; });
const nodesMeta = {};
const edgesList = [];

const makeGraph = (activeVal, parentVal, openSet) => {
  const vals = Object.keys(nodesMeta).map(Number);
  const gapX = Math.min(92, Math.max(66, 480 / Math.max(n, 1)));
  const nodes = vals.map(v => {
    const m = nodesMeta[v];
    let cls = '';
    if (v === activeVal) cls = 'answer';
    else if (v === parentVal) cls = 'compare';
    else if (openSet.has(v)) cls = 'active';
    const badges = [];
    if (v === activeVal) badges.push({ text: 'new', color: 'green' });
    if (v === parentVal) badges.push({ text: 'parent', color: 'orange' });
    return {
      id: 'n' + v,
      x: 55 + m.xIdx * gapX,
      y: 52 + m.depth * 74,
      w: 44,
      h: 34,
      label: String(v),
      cls,
      badges
    };
  });
  const maxDepth = vals.reduce((d, v) => Math.max(d, nodesMeta[v].depth), 0);
  const edges = edgesList.map(e => ({
    from: 'n' + e.from,
    to: 'n' + e.to,
    color: e.to === activeVal ? 'green' : 'slate',
    label: e.side,
    width: 1.8
  }));
  return {
    width: Math.max(420, 110 + (n - 1) * gapX),
    height: Math.max(125, 110 + maxDepth * 74),
    nodes,
    edges
  };
};

const makeRows = (preIdx, inIdx, stack) => [
  {
    label: 'pre',
    cells: pre.map((v, i) => ({ v, cls: i === preIdx ? 'active' : (i < preIdx ? 'dim' : '') })),
    pointers: preIdx < n ? [{ idx: preIdx, label: `i=${preIdx}`, pos: 'top', color: 'blue' }] : [],
    boxes: []
  },
  {
    label: 'in',
    cells: ino.map((v, i) => ({ v, cls: i === inIdx ? 'compare' : (i < inIdx ? 'dim' : '') })),
    pointers: inIdx < n ? [{ idx: inIdx, label: `in=${inIdx}`, pos: 'top', color: 'orange' }] : [],
    boxes: []
  },
  {
    label: 'open栈',
    cells: stack.length
      ? stack.map((v, i) => ({ v, cls: i === stack.length - 1 ? 'compare' : 'active' }))
      : [{ v: '空', cls: 'placeholder' }],
    pointers: stack.length ? [{ idx: stack.length - 1, label: 'top', pos: 'bottom', color: 'orange' }] : [],
    boxes: []
  }
];

const rootVal = pre[0];
nodesMeta[rootVal] = { xIdx: inPos[rootVal], depth: 0 };
const open = [rootVal];
let nextInorder = 0;

frames.push({
  graph: makeGraph(rootVal, null, new Set(open)),
  rows: makeRows(0, nextInorder, open),
  lines: [8, 9, 10, 11],
  vars: { root: rootVal, nextInorder, stackTop: rootVal },
  caption: `前序第 0 项 ${rootVal} 是根节点，压入 open 栈`,
  title: `建根：${rootVal}`,
  text: '`open` 栈里保存“已经按前序建立、但还没轮到中序报号”的祖先节点。'
});

for (let index = 1; index < n; index++) {
  const val = pre[index];
  let parent = open[open.length - 1];
  if (parent !== ino[nextInorder]) {
    nodesMeta[val] = { xIdx: inPos[val], depth: nodesMeta[parent].depth + 1 };
    edgesList.push({ from: parent, to: val, side: 'L' });
    open.push(val);
    frames.push({
      graph: makeGraph(val, parent, new Set(open)),
      rows: makeRows(index, nextInorder, open),
      lines: [14, 15, 16, 25],
      vars: { index, val, parent, 'in[next]': ino[nextInorder], nextInorder },
      caption: `栈顶 ${parent} ≠ 中序 ${ino[nextInorder]}：左树未完，将 ${val} 接到 ${parent} 的左孩子`,
      title: `左连接：${parent} →L ${val}`,
      text: `只要栈顶还没轮到中序报号，说明它的左子树还没建完，新节点 \`${val}\` 必为左孩子。`
    });
  } else {
    const popped = [];
    while (open.length && open[open.length - 1] === ino[nextInorder]) {
      parent = open.pop();
      popped.push(parent);
      nextInorder++;
    }
    nodesMeta[val] = { xIdx: inPos[val], depth: nodesMeta[parent].depth + 1 };
    edgesList.push({ from: parent, to: val, side: 'R' });
    open.push(val);
    frames.push({
      graph: makeGraph(val, parent, new Set(open)),
      rows: makeRows(index, nextInorder, open),
      lines: [18, 19, 20, 21, 23, 25],
      vars: { index, val, popped: popped.join(','), parent, nextInorder },
      caption: `连续弹出 [${popped.join(', ')}]，将 ${val} 接到最后弹出者 ${parent} 的右孩子`,
      title: `退栈后右连接：${parent} →R ${val}`,
      text: `弹栈直到栈顶与 \`inorder[${nextInorder}]\` 不再相等，最后弹出的 \`${parent}\` 正是 \`${val}\` 的父节点。`
    });
  }
}

frames.push({
  graph: makeGraph(null, null, new Set()),
  rows: makeRows(n, nextInorder, open),
  line: 27,
  vars: { root: rootVal, built: n },
  caption: `全部 ${n} 个前序节点已连接完毕，返回根节点 ${rootVal}`,
  title: '结束：二叉树重建完成',
  text: '每个节点至多入栈一次、出栈一次，时间 O(n)，栈空间 O(h)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：前序 | 中序，如：3 9 20 15 7 | 9 3 15 20 7');
const pre = parts[0].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
const ino = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!pre.length || pre.length !== ino.length || pre.length > 8) {
  throw new Error('前序与中序需非空、等长且不超过 8 个节点');
}
if (pre.some(x => !Number.isInteger(x)) || ino.some(x => !Number.isInteger(x))) {
  throw new Error('节点值必须为整数');
}
if (new Set(pre).size !== pre.length || pre.slice().sort((a,b)=>a-b).join(',') !== ino.slice().sort((a,b)=>a-b).join(',')) {
  throw new Error('前序与中序须互不重复且包含相同集合');
}
return { pre, ino };
"""

SPEC = {
    "id": "LCR124",
    "title": "LCR 124 推理二叉树（前序+中序 单调栈重建）",
    "code": CODE,
    "input_label": "选案例：",
    "custom_placeholder": "前序 | 中序，如：3 9 20 15 7 | 9 3 15 20 7",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 [3,9,20,15,7]", "input": {"pre": [3, 9, 20, 15, 7], "ino": [9, 3, 15, 20, 7]}, "customText": "3 9 20 15 7 | 9 3 15 20 7"},
        {"label": "讲义 [4,2,7,6]", "input": {"pre": [4, 2, 7, 6], "ino": [2, 4, 6, 7]}, "customText": "4 2 7 6 | 2 4 6 7"},
        {"label": "左斜链 [3,2,1]", "input": {"pre": [3, 2, 1], "ino": [1, 2, 3]}, "customText": "3 2 1 | 1 2 3"},
        {"label": "单节点 [-1]", "input": {"pre": [-1], "ino": [-1]}, "customText": "-1 | -1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
