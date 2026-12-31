import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/94.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <stack>\n#include <vector>\n\nclass Solution {\npublic:\n    std::vector<int> inorderTraversal(TreeNode* root) {\n        std::vector<int> result;\n        std::stack<TreeNode*> waiting;\n        TreeNode* current = root;\n        while (current != nullptr) {\n            while (current != nullptr) {\n                waiting.push(current);\n                current = current->left;\n            }\n            current = waiting.top();\n            waiting.pop();\n            result.push_back(current->val);\n            current = current->right;\n        }\n        return result;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'badge', 'color': 'blue', 'text': '蓝底 / current 徽章：当前正在下探的指针 current'}, {'type': 'fill', 'color': 'orange', 'text': '橙底格子 / 节点：已压入 waiting 栈、还没轮到的祖先（栈顶在右）'}, {'type': 'fill', 'color': 'green', 'text': '绿底格子 / 节点：已经写入 result 的节点'}]

LEGEND_BUGGY = [{'type': 'fill', 'color': 'rose', 'text': '末帧红底节点：错法循环退出后仍压在栈里、永远没机会输出的祖先'}, {'type': 'badge', 'color': 'orange', 'text': '错法在第一次「弹出后右孩子为空」时 current=null 就直接退出外层 while'}]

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

const leftM = Object.assign({}, left0), rightM = Object.assign({}, right0);
const waiting = [];
const resultIds = [];
let current = root0, lastWritten = null, done = false;

const buildGraph = () => {
  const resSet = new Set(resultIds), waitSet = new Set(waiting);
  const nodes = poolIds.map(id => {
    let cls = '';
    if (done) cls = resSet.has(id) ? 'answer' : (buggy && waitSet.has(id) ? 'warn' : 'dim');
    else if (id === current) cls = 'active';
    else if (resSet.has(id)) cls = 'answer';
    else if (waitSet.has(id)) cls = 'compare';
    const badges = [];
    if (id === current) badges.push({ text: 'current', color: 'blue' });
    if (waiting[waiting.length - 1] === id) badges.push({ text: '栈顶', color: 'orange' });
    return { id, x: treePos.pos[id].x, y: treePos.pos[id].y, w: 54, h: 38, label: String(valOf[id]), sub: nameOf[id], cls, badges };
  });
  if (!poolIds.length) return emptyGraph();
  return { width: treePos.width, height: treePos.bottomY + 64, nodes, edges: treeEdges('slate', 1.6) };
};
const buildRows = () => [
  resultIds.length
    ? resultIds.map((id, i) => ({ v: valOf[id], cls: i === resultIds.length - 1 ? 'active' : 'answer', hideIndex: true }))
    : [placeholderCell()],
  waiting.length
    ? waiting.map((id, i) => ({ v: valOf[id], cls: i === waiting.length - 1 ? 'compare' : '', hideIndex: true, title: nameOf[id] }))
    : [placeholderCell()]
];
const frames = [];
const pushF = (lines, opts) => {
  const base = { rows: [
    { label: 'result', sub: `已写 ${resultIds.length} 个`, cells: buildRows()[0], pointers: [] },
    { label: '栈 waiting', sub: '左底右顶', cells: buildRows()[1],
      pointers: waiting.length ? [{ idx: waiting.length - 1, label: 'top', pos: 'top', color: 'orange' }] : [] }
  ], graph: buildGraph(), lines };
  frames.push(Object.assign(base, opts));
};

pushF([7, 8, 9], {
  vars: { current: fmtVal(current), 栈内节点数: waiting.length, 已输出数: resultIds.length },
  caption: '初始化：result 为空，栈 waiting 为空，current 指向根节点',
  title: '中序遍历：先一路向左压栈，再弹出写值、转向右子树',
  text: '迭代版不依赖函数调用栈，而是自己维护 waiting 栈。左孩子链上的祖先先入栈，等左边走到底后再依次弹栈输出，保证「左 → 根 → 右」顺序。',
  tone: 'info'
});

let guard = 0;
while (true) {
  // C++ outer while condition checked at top of each body iteration
  if (buggy ? (current === null) : (current === null && waiting.length === 0)) break;
  if (++guard > 80) break;
  while (current !== null) {
    waiting.push(current);
    const pushed = current;
    current = leftM[pushed];
    pushF([11, 12, 13], {
      vars: { 刚压栈: fmtVal(pushed), current: fmtVal(current), 栈内节点数: waiting.length },
      caption: `current=${fmtVal(pushed)} 非空：压入 waiting，current 左移到 ${current === null ? '空（左链到底）' : fmtVal(current)}`,
      title: `把 ${nameOf[pushed]}(${valOf[pushed]}) 压栈，继续往左走`,
      text: `祖先 ${nameOf[pushed]}(${valOf[pushed]}) 还不能马上写：必须先写完它的左子树，所以它暂存在栈里等回调。`,
      tone: 'info'
    });
  }
  const node = waiting.pop();
  resultIds.push(node);
  lastWritten = node;
  current = rightM[node];
  pushF([15, 16, 17, 18], {
    vars: { 弹出写入: fmtVal(node), 剩余栈大小: waiting.length, current: fmtVal(current), 累计输出: resultIds.length },
    caption: `左链为空：弹出栈顶 ${fmtVal(node)} 写入 result，current 转向其右孩子 ${current === null ? '空' : fmtVal(current)}`,
    title: `输出 ${nameOf[node]}(${valOf[node]})，然后处理它的右子树`,
    text: `它的左子树已经写完，所以现在写它自己。${buggy ? '注意本轮循环体马上结束，错法下一步回到外层只判断 current != nullptr。' : '接下来回到外层条件检查：只要栈非空或 current 非空就继续。'}`,
    tone: 'info'
  });
}

const ans = resultIds.map(id => valOf[id]);
const missed = poolIds.length - resultIds.length;
pushF([20], {
  tone: buggy && missed > 0 ? 'warn' : 'success',
  vars: { 返回个数: resultIds.length, 正确个数: poolIds.length, 栈里未清空的个数: waiting.length },
  caption: (buggy && missed > 0
    ? `错法外层 current 为 null 即退出，result 只写了 ${resultIds.length} 个（少 ${missed} 个）`
    : `return result：中序遍历结果共 ${resultIds.length} 个节点`) + ` · 答案JSON：${JSON.stringify(ans)}`,
  title: buggy && missed > 0
    ? `错法提前结束：漏掉了 ${missed} 个还没弹栈的祖先`
    : `中序遍历完成：[${ans.join(', ')}]`,
  text: buggy && missed > 0
    ? `错法把外层条件改成 while (current != nullptr)：一旦某次弹出后右孩子为空，current 变 null，即使 waiting 里还有祖先也直接退出循环。剩余未输出节点已标红。`
    : '每个节点恰好入栈一次、弹栈一次，出栈顺序严格满足「左子树全部写完 → 写根 → 写右子树」。',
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
    "id": "94",
    "title": '力扣 94 二叉树的中序遍历（显式栈迭代）',
    "modes": [
        {"key": "main", "label": '提交版：外层条件 current != nullptr || !waiting.empty()', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：外层只写 current != nullptr', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '选树：',
    "custom_placeholder": '层序节点值（空位写 null），如 1 2 3 null 4',
    "cases": [
        {'label': '笔记自测 2左1且1右3（正 [1,3,2] / 错 [1,3]）', 'input': {'vals': [2, 1, None, None, 3]}, 'customText': '2 1 null null 3'},
        {'label': '题面经典 1右2带左3（正 [1,3,2] / 错 [1,3]）', 'input': {'vals': [1, None, 2, 3]}, 'customText': '1 null 2 3'},
        {'label': '五个节点左深链（正 [4,2,5,1,3] / 错 [4]）', 'input': {'vals': [1, 2, 3, 4, 5]}, 'customText': '1 2 3 4 5'},
        {'label': '2仅左1（正 [1,2] / 错 [1]）', 'input': {'vals': [2, 1]}, 'customText': '2 1'},
        {'label': '空树（碰巧同 空）', 'input': {'vals': []}, 'customText': '[]'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
