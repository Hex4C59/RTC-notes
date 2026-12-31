import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/226.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <utility>\n\nclass Solution {\npublic:\n    TreeNode* invertTree(TreeNode* root) {\n        if (root == nullptr) return nullptr;\n        root->left = root->right; root->right = root->left;\n        invertTree(root->left);\n        invertTree(root->right);\n        return root;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'badge', 'color': 'blue', 'text': '蓝箭头：当前节点的 left 指针指向'}, {'type': 'badge', 'color': 'orange', 'text': '橙箭头：当前节点的 right 指针指向；字母 A/B/C 为原节点编号'}, {'type': 'fill', 'color': 'green', 'text': '绿底节点：子树已递归翻转并返回完毕'}]

LEGEND_BUGGY = [{'type': 'fill', 'color': 'rose', 'text': '红底节点：原左子树被覆盖后从根不可达（或子树内失联）的节点'}, {'type': 'badge', 'color': 'rose', 'text': '「左右同指」徽章：left 与 right 指向同一个节点地址'}]

GENERATOR_JS = r"""
const LETTERS_T = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const buggy = modeKey === 'buggy';
const rawVals = (input.vals || []).slice();
while (rawVals.length && rawVals[rawVals.length - 1] === null) rawVals.pop();
const vals = rawVals;
const valOf = {}, left0 = {}, right0 = {}, poolIds = [], poolIdx = {}, nameOf = {};
const makeNode = v => {
  const id = 't' + poolIds.length;
  poolIds.push(id); poolIdx[id] = poolIds.length - 1;
  nameOf[id] = LETTERS_T[poolIds.length - 1];
  valOf[id] = v; left0[id] = null; right0[id] = null;
  return id;
};
const root0 = (vals.length && vals[0] !== null && vals[0] !== undefined) ? makeNode(vals[0]) : null;
(function buildCompact() {
  if (!root0) return;
  const q = [root0];
  let qi = 0, i = 1;
  while (qi < q.length && i < vals.length) {
    const u = q[qi++];
    if (i < vals.length) { const v = vals[i++]; if (v !== null && v !== undefined) { left0[u] = makeNode(v); q.push(left0[u]); } }
    if (i < vals.length) { const v = vals[i++]; if (v !== null && v !== undefined) { right0[u] = makeNode(v); q.push(right0[u]); } }
  }
})();
const inRank = {}, depthOf = {};
(function fillD(u, d) { if (!u) return; depthOf[u] = d; fillD(left0[u], d + 1); fillD(right0[u], d + 1); })(root0, 0);
(function assignRanks() {
  const order = [];
  (function walk(u) { if (!u) return; walk(left0[u]); order.push(u); walk(right0[u]); })(root0);
  order.forEach((id, i) => { inRank[id] = i; });
})();
const emptyGraph = () => ({
  width: 560, height: 172,
  nodes: [{ id: 'emptyTree', x: 280, y: 84, w: 196, h: 42, label: '空树 root = nullptr', cls: 'placeholder', badges: [] }],
  edges: []
});
const fmtVal = id => id === null || id === undefined ? '空' : (nameOf[id] + '(' + valOf[id] + ')');
const truncDiv = (s, w) => { const q = Math.abs(s) / Math.abs(w); const iq = Math.floor(q); return (s < 0) !== (w < 0) ? -iq : iq; };
const fmtDoublesArr = arr => arr.map(v => {
  let s = v.toFixed(6).replace(/(\.\d*?[1-9])0+$/, '$1').replace(/\.0+$/, '');
  return s === '-0' ? '0' : s;
});
const treePos = (() => {
  const m = poolIds.length;
  const dx = m <= 1 ? 84 : Math.min(84, Math.max(48, Math.floor(460 / (m - 1))));
  const pos = {};
  poolIds.forEach(id => { pos[id] = { x: 275 + (inRank[id] - (m - 1) / 2) * dx, y: 78 + depthOf[id] * 90 }; });
  const maxD = poolIds.reduce((mx, id) => Math.max(mx, depthOf[id]), 0);
  return { pos, width: 560, bottomY: 78 + maxD * 90 };
})();
const treeEdges = (color = 'slate', width = 1.8) => {
  const edges = [];
  poolIds.forEach(u => {
    if (left0[u]) edges.push({ from: u, to: left0[u], color, width, label: '' });
    if (right0[u]) edges.push({ from: u, to: right0[u], color, width, label: '' });
  });
  return edges;
};
const placeholderCell = () => ({ v: '空', cls: 'placeholder', hideIndex: true });

const L = Object.assign({}, left0), R = Object.assign({}, right0);
const doneSet = new Set();
const callStack = [];
let curNode = null, lastSwap = null;

const reachableIds = () => {
  const seen = new Set(), q = root0 ? [root0] : [];
  while (q.length) {
    const u = q.shift();
    if (!u || seen.has(u)) continue;
    seen.add(u);
    if (L[u]) q.push(L[u]);
    if (R[u]) q.push(R[u]);
  }
  return seen;
};

const serTree = () => {
  if (root0 === null) return '';
  const q = [[0, root0]], valAt = {};
  let qi = 0, maxPos = 0;
  while (qi < q.length && q.length < 4096) {
    const [pos, u] = q[qi++];
    valAt[pos] = poolIdx[u];
    if (pos > maxPos) maxPos = pos;
    if (u) { q.push([2 * pos + 1, L[u]]); q.push([2 * pos + 2, R[u]]); }
  }
  while (maxPos >= 0 && (valAt[maxPos] === undefined || valAt[maxPos] === null)) maxPos--;
  const out = [];
  for (let p = 0; p <= maxPos; p++) out.push(valAt[p] !== undefined ? valAt[p] : -1);
  return out.join(',');
};

// Layout by current reachable spanning-tree in-order (each node placed once) so flip is visually immediate
const computeLayout = reach => {
  const order = [], seen = new Set();
  (function walk(u) {
    if (!u || seen.has(u)) return;
    seen.add(u);
    walk(L[u]); order.push(u); walk(R[u]);
  })(root0);
  const depth = {};
  (function fillD(u, d) {
    if (!u || depth[u] !== undefined) return;
    depth[u] = d;
    fillD(L[u], d + 1); fillD(R[u], d + 1);
  })(root0, 0);
  const pos = {}, dx = 74;
  order.forEach((u, i) => { pos[u] = { x: 275 + (i - (order.length - 1) / 2) * dx, y: 80 + depth[u] * 86 }; });
  let maxD = 0; order.forEach(u => { maxD = Math.max(maxD, depth[u]); });
  const lost = poolIds.filter(u => !reach.has(u));
  lost.forEach((u, i) => { pos[u] = { x: 275 + (i - (lost.length - 1) / 2) * 74, y: 80 + (maxD + 1) * 86 + 34 }; });
  return { pos, order, lost, height: 80 + (maxD + (lost.length ? 1.6 : 0)) * 86 + 62 };
};

const draw = () => {
  if (!poolIds.length) return emptyGraph();
  const reach = reachableIds();
  const { pos, lost, height } = computeLayout(reach);
  const nodes = poolIds.map(u => {
    let cls = '';
    if (!reach.has(u)) cls = 'warn';
    else if (doneSet.has(u)) cls = 'answer';
    if (u === lastSwap && !doneSet.has(u)) cls = 'active';
    if (u === curNode) cls = 'active';
    const badges = [];
    if (reach.has(u) && L[u] && R[u] && L[u] === R[u]) badges.push({ text: '左右同指', color: 'rose', pos: 'top' });
    if (!reach.has(u)) badges.push({ text: '已断链丢失', color: 'rose' });
    return { id: u, x: pos[u].x, y: pos[u].y, w: 52, h: 38, label: String(valOf[u]), sub: nameOf[u] + '·原槽' + poolIdx[u], cls, badges: badges.slice(0, 2), fontSize: 16 };
  });
  const edges = [];
  poolIds.forEach(u => {
    if (L[u] && (reach.has(u) || lost.includes(L[u]))) {
      const shared = R[u] === L[u];
      edges.push({ from: u, to: L[u], color: 'blue', width: 2, label: '', curve: shared ? -26 : 0 });
    }
    if (R[u]) {
      const shared = L[u] === R[u];
      edges.push({ from: u, to: R[u], color: 'orange', width: 2, label: '', curve: shared ? 26 : 0 });
    }
  });
  return { width: 560, height, nodes, edges };
};

const frames = [];
const pushF = (lines, opts) => {
  frames.push(Object.assign({
    graph: draw(), lines,
    rows: [{ label: '递归栈', sub: '待返回节点', cells: callStack.length ? callStack.map((u, i) => ({ v: valOf[u], cls: i === callStack.length - 1 ? 'active' : '', hideIndex: true, title: nameOf[u] })) : [placeholderCell()],
      pointers: callStack.length ? [{ idx: callStack.length - 1, label: '当前', pos: 'top', color: 'blue' }] : [] }]
  }, opts));
};

pushF([6], {
  vars: { 初始节点数: poolIds.length, 当前根: root0 === null ? 'nullptr' : fmtVal(root0) },
  caption: root0 === null ? 'root 为空，直接返回 nullptr' : `根节点为 ${fmtVal(root0)}，准备递归交换每个节点的左右指针`,
  title: '翻转二叉树：交换左右指针，再递归翻转两棵子树',
  text: '蓝箭头 = 当前 left 指针，橙箭头 = 当前 right 指针。节点下方的 A/B/C 是它在原输入树里的编号，方便追踪交换后去了哪边。',
  tone: 'info'
});

const invert = (u, callerLine) => {
  if (u === null) return null; // 空孩子由父调用帧说明，不单独占帧
  callStack.push(u); curNode = u; lastSwap = null;
  const oldL = L[u], oldR = R[u];
  if (!buggy) {
    L[u] = oldR; R[u] = oldL;
  } else {
    L[u] = R[u]; R[u] = L[u]; // L[u] = R[u]; R[u] = L[u];
  }
  const shareAfter = L[u] !== null && L[u] === R[u];
  pushF([callerLine, 7], {
    tone: shareAfter ? 'warn' : 'info',
    vars: {
      节点: `${nameOf[u]}(${valOf[u]})`,
      原左孩子: oldL ? fmtVal(oldL) : '空', 原右孩子: oldR ? fmtVal(oldR) : '空',
      交换后左: L[u] ? fmtVal(L[u]) : '空', 交换后右: R[u] ? fmtVal(R[u]) : '空'
    },
    caption: shareAfter
      ? `${nameOf[u]}(${valOf[u]})：两条赋值都让 left 指向旧右孩子，现在左右同指 ${fmtVal(L[u])}（原左子树指针被覆盖）`
      : `${nameOf[u]}(${valOf[u]})：交换 left 与 right（蓝=左指针、橙=右指针）`,
    title: shareAfter ? `错法没有交换，而是把原左指针 ${oldL ? nameOf[oldL] : '空'} 直接覆盖成了 ${L[u] ? nameOf[L[u]] : '空'}` : `交换 ${nameOf[u]} 的左右孩子指针`,
    text: shareAfter
      ? '两条顺序语句 root->left = root->right; root->right = root->left; 执行第二句时 root->left 已经不是原左孩子了，而是刚赋过来的右孩子地址。若原右孩子为空，原左子树从根上就够不到了。'
      : (buggy ? '本节点原左孩子为空，两条赋值后左右指针都指向原右孩子（即没有变化方向的共享指针）。' : 'std::swap 同时拿到旧左、旧右两份地址互换，不丢任何一侧指针。'),
  });
  invert(L[u], 8);
  invert(R[u], 9);
  doneSet.add(u);
  curNode = u;
  if (!callStack.length || callStack[callStack.length - 1] === u) {
    // post-children frame at this node
    pushF([8, 9, 10], {
      tone: 'info',
      vars: { 完成节点: `${nameOf[u]}(${valOf[u]})`, 当前左: L[u] ? nameOf[L[u]] : '空', 当前右: R[u] ? nameOf[R[u]] : '空' },
      caption: `${nameOf[u]}(${valOf[u]}) 的两棵子树都已递归翻转，返回 ${nameOf[u]}`,
      title: `返回节点 ${nameOf[u]}（左右子树处理完毕）`,
      text: '递归返回当前节点地址给上层，上层继续处理它自己的另一侧子树。',
    });
  }
  callStack.pop();
  return u;
};
invert(root0, 6);

const reachFinal = reachableIds();
const lostFinal = poolIds.filter(u => !reachFinal.has(u));
const ansSer = serTree();
curNode = null; doneSet.clear(); reachFinal.forEach(u => doneSet.add(u));
pushF([10], {
  tone: lostFinal.length > 0 ? 'warn' : 'success',
  vars: { 可达节点数: reachFinal.size, 丢失节点数: lostFinal.length, 丢失原编号: lostFinal.map(u => nameOf[u]).join(',') || '无' },
  caption: (lostFinal.length ? `错法导致 ${lostFinal.length} 个原节点从根不可达（底部红框），翻转结果如上方指针图` : `翻转完成：所有 ${reachFinal.size} 个节点仍在树中，左右位置已互换`) + ` · 答案JSON：${JSON.stringify(ansSer)}`,
  title: lostFinal.length ? `错法把 ${lostFinal.length} 个子树节点弄丢了` : '翻转完成：左右子树位置对调',
  text: lostFinal.length
    ? '答案JSON 是按返回根做层序 BFS 收集到的「原节点池下标」（按位置展开、尾部空槽省略）：重复出现的下标说明左右指针共享同一节点，缺失的下标说明节点已失联。'
    : '答案JSON 为返回树按原池下标展开的层序序列（尾部 null 已去掉）。',
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (t === '[]' || t === '空' || t === '-' || t.toLowerCase() === 'null') return { vals: [] };
if (!t) throw new Error('请输入层序节点值（力扣紧凑层序），空位写 null，如 1 null 2 3；空树写 []');
const raw = (t.startsWith('[') && t.endsWith(']')) ? t.slice(1, -1).trim() : t;
if (!raw) return { vals: [] };
if (/[\[\]]/.test(raw)) throw new Error('方括号只能包在最外层，内层请直接写数值或 null');
const toks = raw.split(/[\s,，]+/).filter(Boolean);
if (toks.length > 16) throw new Error('层序项最多 16 个（含 null）');
const arr = toks.map(tok => {
  if (['null', 'NULL', 'Null', '#', 'N', 'nil', '空'].includes(tok)) return null;
  if (!/^-?\d+$/.test(tok)) throw new Error('无法识别的 token：' + tok);
  const v = Number(tok);
  if (!Number.isInteger(v) || v < -50 || v > 50) throw new Error('节点值需为 -50~50 的整数或 null（当前 ' + tok + '）');
  return v;
});
while (arr.length && arr[arr.length - 1] === null) arr.pop();
if (arr.length && arr[0] === null) throw new Error('根节点不能为 null（空树请写 []）');
// Validate non-null count and max depth via LeetCode compact BFS consumption
let nonNull = 0;
if (arr.length && arr[0] !== null) {
  nonNull = 1;
  const q = [{ d: 0 }]; let qi = 0, i = 1, maxD = 0;
  while (qi < q.length && i < arr.length) {
    const u = q[qi++];
    for (let k = 0; k < 2 && i < arr.length; k++, i++) {
      if (arr[i] !== null) {
        nonNull++;
        const d = u.d + 1;
        if (d > maxD) maxD = d;
        if (d > 5) throw new Error('演示树深度最多 5（根为第 1 层），当前超出');
        q.push({ d });
      }
    }
  }
}
if (nonNull > 9) throw new Error('演示最多 9 个非空节点');
return { vals: arr };
"""

SPEC = {
    "id": "226",
    "title": '力扣 226 翻转二叉树（后序/先序递归交换左右指针）',
    "modes": [
        {"key": "main", "label": '提交版：std::swap 同时交换左右指针', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：两句顺序赋值（左右同指旧右孩子）', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '选树：',
    "custom_placeholder": '层序节点值（空位写 null），如 1 2 3 null 4',
    "cases": [
        {'label': '根7仅左3带左1（正 0,-1,1,-1,-1,-1,2 / 错 0）', 'input': {'vals': [7, 3, None, 1]}, 'customText': '7 3 null 1'},
        {'label': '题面满树 4-2-7（正 0,2,1,6,5,4,3 / 错 0,2,2,6,6,6,6）', 'input': {'vals': [4, 2, 7, 1, 3, 6, 9]}, 'customText': '4 2 7 1 3 6 9'},
        {'label': '仅右孩子 2右3（正 0,1 / 错 0,1,1）', 'input': {'vals': [2, None, 3]}, 'customText': '2 null 3'},
        {'label': '根2仅左1（正 0,-1,1 / 错 0）', 'input': {'vals': [2, 1]}, 'customText': '2 1'},
        {'label': '空树（碰巧同 空）', 'input': {'vals': []}, 'customText': '[]'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
