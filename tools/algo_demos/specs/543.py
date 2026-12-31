import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/543.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <algorithm>\n\nclass Solution {\n    int height(TreeNode* node, int& longest) {\n        if (node == nullptr) return 0;\n        int left = height(node->left, longest);\n        int right = height(node->right, longest);\n        longest = std::max(longest, left + right);\n        return 1 + std::max(left, right);\n    }\n\npublic:\n    int diameterOfBinaryTree(TreeNode* root) {\n        int longest = 0;\n        height(root, longest);\n        return height(root, longest);\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'fill', 'color': 'orange', 'text': '橙粗边 / 橙底节点：当前最长路径（直径候选）经过的连线与节点'}, {'type': 'badge', 'color': 'blue', 'text': '节点下方 h=数字：该节点 height 返回的高度（子树层数）；未算出的显示字母编号'}, {'type': 'fill', 'color': 'green', 'text': '末帧绿底节点：构成最终答案路径上的节点'}]

LEGEND_BUGGY = [{'type': 'badge', 'color': 'rose', 'text': '错法返回的是 height 的返回值 1+max(left,right)（根到最深叶的高度/层数），不是直径'}]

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

let longest = 0;
const hOf = {}, callStack = [];
let bestPath = [], lastU = null, phaseLine = 9, done = false;

const deepestChain = (u, acc) => {
  const out = acc ? acc.slice() : [];
  if (!u) return out;
  out.push(u);
  const hl = heightOfStatic(left0[u]), hr = heightOfStatic(right0[u]);
  return deepestChain(hl >= hr ? left0[u] : right0[u], out);
};
const heightOfStatic = u => u ? 1 + Math.max(heightOfStatic(left0[u]), heightOfStatic(right0[u])) : 0;
const rootHeight = heightOfStatic(root0);

const frames = [];
const draw = () => {
  if (!poolIds.length) return emptyGraph();
  const pathSet = new Set(bestPath);
  const nodes = poolIds.map(u => {
    let cls = '';
    if (done) cls = pathSet.has(u) ? 'answer' : '';
    else if (u === lastU) cls = 'active';
    else if (pathSet.has(u)) cls = 'compare';
    const badges = [];
    if (u === lastU && !done) badges.push({ text: 'node', color: 'blue' });
    return { id: u, x: treePos.pos[u].x, y: treePos.pos[u].y, w: 58, h: 40, label: String(valOf[u]), sub: hOf[u] !== undefined ? ('h=' + hOf[u]) : nameOf[u], cls, badges };
  });
  const edges = [];
  poolIds.forEach(u => {
    [[left0[u], 'left'], [right0[u], 'right']].forEach(([v]) => {
      if (!v) return;
      const onPath = pathSet.has(u) && pathSet.has(v) && bestPath.indexOf(v) === bestPath.indexOf(u) + 1;
      edges.push({ from: u, to: v, color: onPath ? 'orange' : 'slate', width: onPath ? 3.2 : 1.6, label: '' });
    });
  });
  return { width: treePos.width, height: treePos.bottomY + 64, nodes, edges };
};
const pushF = (lines, opts) => {
  const cells = callStack.length
    ? callStack.map((u, i) => ({ v: valOf[u], cls: i === callStack.length - 1 ? 'active' : '', hideIndex: true, title: nameOf[u] }))
    : [placeholderCell()];
  frames.push(Object.assign({
    graph: draw(), lines,
    rows: [{ label: 'height 调用栈', sub: '下底上顶', cells, pointers: callStack.length ? [{ idx: callStack.length - 1, label: '当前', pos: 'top', color: 'blue' }] : [] }]
  }, opts));
};

pushF([14], {
  vars: { 初始longest: longest, 节点数: poolIds.length },
  caption: '初始化 longest = 0，调用 height(root, longest) 自底向上计算高度',
  title: '直径 = 某节点左右子树高度之和的最大值（单位：边数）',
  text: 'height 返回的是「经过该节点的最长路径边数 + 1」，也就是子树的节点层数高度；空节点高度为 0。left + right 恰好是经过当前节点转弯的一条路径的边数。',
  tone: 'info'
});

const height = u => {
  if (!u) return 0;
  callStack.push(u);
  const lh = height(left0[u]);
  const rh = height(right0[u]);
  lastU = u;
  const cand = lh + rh;
  const updated = cand > longest;
  if (updated) {
    longest = cand;
    const lp = deepestChain(left0[u], []).slice().reverse();
    const rp = deepestChain(right0[u], []);
    bestPath = lp.concat([u], rp);
  }
  const ret = 1 + Math.max(lh, rh);
  hOf[u] = ret;
  pushF(updated ? [8, 9] : [6, 7, 9], {
    tone: updated ? 'info' : 'info',
    vars: { 节点: `${nameOf[u]}(${valOf[u]})`, 左高left: lh, 右高right: rh, 候选left加right: cand, 当前longest: longest, 本层返回h: ret },
    caption: `${nameOf[u]}(${valOf[u]})：left=${lh}，right=${rh} → 候选直径 ${lh}+${rh}=${cand}${updated ? '（刷新最长！）' : '（未超当前 longest）'}，返回高度 ${ret}`,
    title: updated ? `发现更长直径路径：${cand} 条边` : `${nameOf[u]}(${valOf[u]}) 返回子树高度 ${ret}`,
    text: updated
      ? '橙色加粗边（及橙底节点）标出当前最长路径经过的节点。注意 left + right 不经过当前节点的父节点，而返回给上层的 h 只能选择更长的一侧继续向上延伸。'
      : '当前节点往两侧分叉的长度没有打破全局最长记录，但它的高度取 max(left, right) + 1 供父节点继续比较。',
  });
  callStack.pop();
  return ret;
};
height(root0);

const ans = buggy ? rootHeight : longest;
pushF([buggy ? 16 : 16], {
  tone: buggy && ans !== longest ? 'warn' : 'success',
  vars: { 返回值: ans, 正确直径longest: longest, 树高height返回值: rootHeight, 模式: buggy ? '错法 buggy' : '提交版 main' },
  caption: (buggy
    ? (ans !== longest ? `错法把 height 的返回值（树高 ${ans}）当结果返回，正确直径是 ${longest}` : `错法返回 height(root) = ${ans}，本例碰巧等于正确直径 ${longest}`)
    : `return longest：二叉树直径为 ${longest} 条边`) + ` · 答案JSON：${ans}`,
  title: buggy && ans !== longest ? `错法把「树高（节点层数）」当成了「直径（边数）」` : `最长路径包含 ${ans} 条边`,
  text: buggy
    ? 'height 返回 1 + max(left, right)，是以根为顶点的子树高度（单边最长下降链），而不是左右两支拼起来的直径。单节点树返回 1 而不是 0 正是这个偏差。注意第二次调用 height 也会更新 longest，但错法直接 return 了它的返回值。'
    : '直径不一定经过根节点（可能完全在某棵子树内部转弯），因此在每个节点递归时都用 left + right 更新一次全局最大值。答案JSON 单位是边数。',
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
    "id": "543",
    "title": '力扣 543 二叉树的直径（后序求高度顺带更新最大值）',
    "modes": [
        {"key": "main", "label": '提交版：return longest（边数直径）', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：return height(root, longest)（树高）', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '选树：',
    "custom_placeholder": '层序节点值（空位写 null），如 1 2 3 null 4',
    "cases": [
        {'label': '单节点5（正 0 / 错 1）', 'input': {'vals': [5]}, 'customText': '5'},
        {'label': '根单左带双叶 1-2-(4,5)（正 2 / 错 3）', 'input': {'vals': [1, 2, None, 4, 5]}, 'customText': '1 2 null 4 5'},
        {'label': '6节点直径4高3（正 4 / 错 3）', 'input': {'vals': [1, 2, 3, 4, 5, 6]}, 'customText': '1 2 3 4 5 6'},
        {'label': '只有两个节点 1-2（正 1 / 错 2）', 'input': {'vals': [1, 2]}, 'customText': '1 2'},
        {'label': '空树（碰巧同 0）', 'input': {'vals': []}, 'customText': '[]'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
