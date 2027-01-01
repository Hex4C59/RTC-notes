from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR155.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "current（当前中序访问节点）"},
    {"type": "badge", "color": "orange", "text": "previous（刚接好的前驱节点）"},
    {"type": "fill", "color": "green", "text": "已串入循环双向链表顺序的节点"},
]

GENERATOR_JS = r"""
// 固定演示 BST：
//      4
//     / \
//    2   5
//   / \
//  1   3
const TREE_DATA = {
  full5: {
    root: 'n4',
    nodes: {
      n4: { v: 4, l: 'n2', r: 'n5', x: 290, y: 65 },
      n2: { v: 2, l: 'n1', r: 'n3', x: 185, y: 145 },
      n5: { v: 5, l: null, r: null, x: 395, y: 145 },
      n1: { v: 1, l: null, r: null, x: 115, y: 225 },
      n3: { v: 3, l: null, r: null, x: 255, y: 225 },
    }
  },
  three: {
    root: 'n2',
    nodes: {
      n2: { v: 2, l: 'n1', r: 'n3', x: 275, y: 80 },
      n1: { v: 1, l: null, r: null, x: 165, y: 175 },
      n3: { v: 3, l: null, r: null, x: 385, y: 175 },
    }
  },
  single: {
    root: 'n7',
    nodes: { n7: { v: 7, l: null, r: null, x: 275, y: 120 } }
  },
  empty: { root: null, nodes: {} }
};

const td = TREE_DATA[input.preset] || TREE_DATA.full5;
const frames = [];

const makeGraph = (curId, prevId, linkedList, closed) => {
  if (!td.root) {
    return {
      width: 460, height: 140,
      nodes: [{ id: 'empty', x: 230, y: 70, w: 120, h: 38, label: 'nullptr', fontSize: 13, cls: 'placeholder' }],
      edges: []
    };
  }
  const nodes = Object.entries(td.nodes).map(([id, n]) => {
    let cls = '';
    if (linkedList.includes(id)) cls = 'answer';
    if (id === curId) cls = 'active';
    const badges = [];
    if (id === curId) badges.push({ text: 'current', color: 'blue', pos: 'top' });
    if (id === prevId) badges.push({ text: 'previous', color: 'orange', pos: 'bottom' });
    if (linkedList.length && id === linkedList[0]) badges.push({ text: 'first', color: 'green', pos: 'top' });
    return { id, x: n.x, y: n.y, w: 46, h: 34, label: String(n.v), cls, badges };
  });
  const edges = [];
  Object.entries(td.nodes).forEach(([id, n]) => {
    if (n.l && !linkedList.includes(id)) edges.push({ from: id, to: n.l, color: 'slate', width: 1.5 });
    if (n.r && !linkedList.includes(id)) edges.push({ from: id, to: n.r, color: 'slate', width: 1.5 });
  });
  for (let i = 0; i + 1 < linkedList.length; i++) {
    edges.push({ from: linkedList[i], to: linkedList[i + 1], color: 'green', both: true, curve: 18, width: 2.0 });
  }
  if (closed && linkedList.length) {
    edges.push({ from: linkedList[linkedList.length - 1], to: linkedList[0], color: 'purple', both: true, curve: -42, width: 2.2, label: '成环' });
  }
  return { width: 550, height: 280, nodes, edges };
};

if (!td.root) {
  frames.push({
    graph: makeGraph(null, null, [], false),
    line: 6,
    vars: { root: 'nullptr' },
    caption: '空树直接返回 nullptr',
    title: '边界：空树',
    text: '第 6 行守卫直接返回。',
    tone: 'warn'
  });
  frames.push({
    graph: makeGraph(null, null, [], false),
    line: 6,
    vars: { result: 'nullptr' },
    caption: '返回 nullptr',
    title: '结束',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

const path = [];
const linked = [];
let current = td.root;
let first = null;
let previous = null;

const makeRow = () => ({
  label: '双向链表',
  cells: linked.map(id => ({ v: td.nodes[id].v, cls: 'answer' })),
  pointers: linked.length ? [{ idx: 0, label: 'first', pos: 'top', color: 'green' }, { idx: linked.length - 1, label: 'prev', pos: 'bottom', color: 'orange' }] : []
});

frames.push({
  graph: makeGraph(current, null, linked, false),
  rows: [makeRow()],
  lines: [7, 8, 9, 10],
  vars: { current: td.nodes[current].v, first: 'null', previous: 'null' },
  caption: '显式栈中序遍历 BST（天然递增）；边访问边把 left 指向前驱、right 指向后继',
  title: '初始化：current = root',
  text: '在修改 `current->left` 和 `previous->right` 前，先暂存 `originalRight = current->right`，防止丢失右子树。'
});

while (current || path.length) {
  while (current) {
    path.push(current);
    current = td.nodes[current].l;
  }
  current = path.pop();
  const origRight = td.nodes[current].r;
  if (previous) {
    // link previous <-> current
  } else {
    first = current;
  }
  linked.push(current);
  frames.push({
    graph: makeGraph(current, previous, linked, false),
    rows: [makeRow()],
    lines: [18, 19, 20, 21, 22, 23],
    vars: {
      current: td.nodes[current].v,
      previous: previous ? td.nodes[previous].v : 'null',
      first: td.nodes[first].v,
      originalRight: origRight ? td.nodes[origRight].v : 'null'
    },
    caption: previous
      ? `将 ${td.nodes[previous].v} ⇄ ${td.nodes[current].v} 双向互连，并继续转向右子树 ${origRight ? td.nodes[origRight].v : 'null'}`
      : `中序首个节点 ${td.nodes[current].v} 记为链表头 first`,
    title: previous ? `互连 ${td.nodes[previous].v} ⇄ ${td.nodes[current].v}` : `确定最小头节点 first = ${td.nodes[current].v}`,
    text: `当前递增链表：\`[${linked.map(id => td.nodes[id].v).join(' ⇄ ')}]\`。`
  });
  previous = current;
  current = origRight;
}

frames.push({
  graph: makeGraph(null, previous, linked, true),
  rows: [makeRow()],
  lines: [27, 28, 29],
  vars: { first: td.nodes[first].v, previous: td.nodes[previous].v, result: td.nodes[first].v },
  caption: `收尾成环：first(${td.nodes[first].v})->left = ${td.nodes[previous].v}，previous(${td.nodes[previous].v})->right = ${td.nodes[first].v}`,
  title: '结束：首尾闭合为排序循环双向链表',
  text: '原地改写节点指针，时间 **O(n)**、栈空间 **O(h)**。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!['full5', 'three', 'single', 'empty'].includes(s)) {
  throw new Error('固定演示可选：full5、three、single、empty');
}
return { preset: s };
"""

SPEC = {
    "id": "LCR155",
    "title": "LCR155 将二叉搜索树转化为排序双向链表",
    "code": CODE,
    "input_label": "选 BST：",
    "custom_placeholder": "输入 full5 / three / single / empty",
    "legend": LEGEND,
    "cases": [
        {"label": "5 节点 [4,2,5,1,3]", "input": {"preset": "full5"}, "customText": "full5"},
        {"label": "3 节点 [2,1,3]", "input": {"preset": "three"}, "customText": "three"},
        {"label": "单节点 [7]（自成环）", "input": {"preset": "single"}, "customText": "single"},
        {"label": "空树 []", "input": {"preset": "empty"}, "customText": "empty"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
