from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR143.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "start（A 树当前尝试匹配的起点）"},
    {"type": "fill", "color": "orange", "text": "正在比对的节点"},
    {"type": "fill", "color": "green", "text": "matches 确认匹配的节点"},
    {"type": "fill", "color": "rose", "text": "值不相等或缺失，匹配失败"},
]

GENERATOR_JS = r"""
// 固定演示树 A：
//       3
//      / \
//     4   5
//    / \
//   1   2
const TREE_A = {
  a0: { v: 3, l: 'a1', r: 'a2', x: 210, y: 72 },
  a1: { v: 4, l: 'a3', r: 'a4', x: 130, y: 152 },
  a2: { v: 5, l: null, r: null, x: 290, y: 152 },
  a3: { v: 1, l: null, r: null, x: 78, y: 232 },
  a4: { v: 2, l: null, r: null, x: 182, y: 232 },
};

const PATTERNS = {
  match41: {
    name: 'B = [4, 1]',
    root: 'b0',
    nodes: {
      b0: { v: 4, l: 'b1', r: null, x: 470, y: 112 },
      b1: { v: 1, l: null, r: null, x: 418, y: 192 },
    }
  },
  fail32: {
    name: 'B = [3, 2]',
    root: 'b0',
    nodes: {
      b0: { v: 3, l: 'b1', r: null, x: 470, y: 112 },
      b1: { v: 2, l: null, r: null, x: 418, y: 192 },
    }
  },
  match5: {
    name: 'B = [5]',
    root: 'b0',
    nodes: {
      b0: { v: 5, l: null, r: null, x: 470, y: 132 },
    }
  },
  empty: {
    name: 'B = 空树',
    root: null,
    nodes: {}
  }
};

const pat = PATTERNS[input.pattern] || PATTERNS.match41;
const frames = [];

const makeGraph = (startId, nodeClsA, nodeClsB) => {
  const nodes = [];
  const edges = [];
  Object.entries(TREE_A).forEach(([id, n]) => {
    nodes.push({
      id, x: n.x, y: n.y, w: 46, h: 36, label: String(n.v),
      cls: nodeClsA[id] || '',
      badges: id === startId ? [{ text: 'start', color: 'blue' }] : []
    });
    if (n.l) edges.push({ from: id, to: n.l, color: 'slate', width: 1.8 });
    if (n.r) edges.push({ from: id, to: n.r, color: 'slate', width: 1.8 });
  });
  if (pat.root) {
    Object.entries(pat.nodes).forEach(([id, n]) => {
      nodes.push({
        id, x: n.x, y: n.y, w: 46, h: 36, label: String(n.v),
        cls: nodeClsB[id] || '',
        badges: id === pat.root ? [{ text: 'B 根', color: 'orange' }] : []
      });
      if (n.l) edges.push({ from: id, to: n.l, color: 'slate', width: 1.8 });
      if (n.r) edges.push({ from: id, to: n.r, color: 'slate', width: 1.8 });
    });
  } else {
    nodes.push({ id: 'bempty', x: 470, y: 145, w: 92, h: 38, label: 'B = null', fontSize: 13, cls: 'placeholder' });
  }
  return { width: 575, height: 280, nodes, edges };
};

frames.push({
  graph: makeGraph(null, {}, {}),
  line: 15,
  vars: { A: '根=3', B: pat.name },
  caption: `左图是树 A，右图是待判断子结构 ${pat.name}`,
  title: `开始判断 ${pat.name} 是否为 A 的子结构`,
  text: '约定空树不是任何树的子结构；否则用栈遍历 A 的每个节点作为起点 `start`，调用 `matches(start, B)` 同步向下比对。'
});

if (!pat.root) {
  frames.push({
    graph: makeGraph(null, {}, {}),
    line: 15,
    vars: { '!B': 'true', result: 'false' },
    caption: '第 15 行守卫：B 为空直接返回 false',
    title: '结束：空树不是子结构',
    text: '题目明确规定空树不作为任意树的子结构，直接返回 `false`。',
    tone: 'warn'
  });
  return frames;
}

const stack = ['a0'];
let found = false;
while (stack.length && !found) {
  const startId = stack.pop();
  const clsA = {};
  const clsB = {};
  const log = [];

  function matches(sId, pId) {
    if (!pId) return true;
    if (!sId || TREE_A[sId].v !== pat.nodes[pId].v) {
      if (sId) clsA[sId] = 'warn';
      clsB[pId] = 'warn';
      log.push(!sId ? `A 缺节点，无法匹配 B(${pat.nodes[pId].v})` : `A(${TREE_A[sId].v}) ≠ B(${pat.nodes[pId].v})`);
      return false;
    }
    clsA[sId] = 'answer';
    clsB[pId] = 'answer';
    log.push(`A(${TREE_A[sId].v}) == B(${pat.nodes[pId].v})`);
    if (!matches(TREE_A[sId].l, pat.nodes[pId].l)) return false;
    return matches(TREE_A[sId].r, pat.nodes[pId].r);
  }

  const ok = matches(startId, pat.root);
  frames.push({
    graph: makeGraph(startId, clsA, clsB),
    line: 21,
    vars: { start: TREE_A[startId].v, matches: ok ? 'true' : 'false', stack: `[${stack.map(id => TREE_A[id].v).join(',')}]` },
    caption: `以节点 ${TREE_A[startId].v} 为起点：${log.join(' → ')}`,
    title: ok ? `起点 ${TREE_A[startId].v} 完全匹配 B` : `起点 ${TREE_A[startId].v} 匹配失败`,
    text: ok
      ? `\`matches(${TREE_A[startId].v}, B)\` 返回 \`true\`，立刻结束搜索。`
      : `\`matches(${TREE_A[startId].v}, B)\` 返回 \`false\`，继续把右、左子节点压栈作为下一个起点。`,
    tone: ok ? 'success' : 'info'
  });

  if (ok) {
    found = true;
    break;
  }
  if (TREE_A[startId].r) stack.push(TREE_A[startId].r);
  if (TREE_A[startId].l) stack.push(TREE_A[startId].l);
}

if (!found) {
  frames.push({
    graph: makeGraph(null, {}, {}),
    line: 25,
    vars: { result: 'false' },
    caption: '所有起点都已尝试完毕，没有找到匹配子结构，返回 false',
    title: '结束：返回 false',
    text: `树 A 中不存在以 \`${pat.name}\` 为子结构的位置。`,
    tone: 'warn'
  });
}
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
const allowed = new Set(['match41', 'fail32', 'match5', 'empty']);
if (!allowed.has(s)) throw new Error('固定演示可选：match41、fail32、match5、empty');
return { pattern: s };
"""

SPEC = {
    "id": "LCR143",
    "title": "LCR143 子结构判断（显式栈遍历 + 递归匹配）",
    "code": CODE,
    "input_label": "选模式 B：",
    "custom_placeholder": "输入 match41 / fail32 / match5 / empty",
    "legend": LEGEND,
    "cases": [
        {"label": "命中子结构 B=[4,1]", "input": {"pattern": "match41"}, "customText": "match41"},
        {"label": "值不匹配 B=[3,2]", "input": {"pattern": "fail32"}, "customText": "fail32"},
        {"label": "单节点命中 B=[5]", "input": {"pattern": "match5"}, "customText": "match5"},
        {"label": "边界：B 为空树", "input": {"pattern": "empty"}, "customText": "empty"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
