import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/103.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <queue>\n#include <vector>\n\nclass Solution {\npublic:\n    std::vector<std::vector<int>> zigzagLevelOrder(TreeNode* root) {\n        std::vector<std::vector<int>> answer;\n        if (root == nullptr) return answer;\n        std::queue<TreeNode*> nodes;\n        nodes.push(root);\n        bool forward = true;\n        while (!nodes.empty()) {\n            int width = static_cast<int>(nodes.size());\n            std::vector<int> row(width);\n            for (int index = 0; index < width; ++index) {\n                auto* current = nodes.front();\n                nodes.pop();\n                int position = forward ? index : width - index;\n                if (position < width) row[position] = current->val;\n                if (current->left != nullptr) nodes.push(current->left);\n                if (current->right != nullptr) nodes.push(current->right);\n            }\n            answer.push_back(row);\n            forward = !forward;\n        }\n        return answer;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'fill', 'color': 'blue', 'text': '上行当前层格子里蓝底/pos 指针：本次刚写入 row[position] 的槽位'}, {'type': 'fill', 'color': 'orange', 'text': '橙底格子：本层已写好、位置固定的槽位'}, {'type': 'badge', 'color': 'slate', 'text': '灰色虚线格：row 初值 0 且尚未被写入的槽位'}]

LEGEND_BUGGY = [{'type': 'badge', 'color': 'rose', 'text': '错法反向层从 position=width 开始（越界，动画跳过该笔），值右移且 row[0] 留 0'}, {'type': 'fill', 'color': 'green', 'text': '绿底行：已推入 answer 的层结果'}]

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

const q = root0 ? [root0] : [];
let qi = 0, forward = true, curLevelRem = 0, phaseDone = false;
const answerRows = [];
let curRow = null, writtenSet = new Set(), lastPos = -1, lastValid = false;

const frames = [];
const draw = () => {
  if (!poolIds.length) return emptyGraph();
  const lvlOf = {};
  if (root0) { lvlOf[root0] = 0; (function f(u) { [left0[u], right0[u]].forEach(c => { if (c && lvlOf[c] === undefined) { lvlOf[c] = lvlOf[u] + 1; f(c); } }); })(root0); }
  const curLvl = answerRows.length;
  const nodes = poolIds.map(u => {
    let cls = '';
    if (phaseDone) cls = 'answer';
    else if (lvlOf[u] < curLvl) cls = 'answer';
    else if (lvlOf[u] === curLvl) cls = writtenSet.size ? (q.slice(qi).includes(u) ? 'compare' : 'written') : (curRow ? 'compare' : '');
    return { id: u, x: treePos.pos[u].x, y: treePos.pos[u].y, w: 54, h: 40, label: String(valOf[u]), sub: nameOf[u], cls, badges: [] };
  });
  return { width: treePos.width, height: treePos.bottomY + 64, nodes, edges: treeEdges('slate', 1.6) };
};
const pushF = (lines, opts, pointerPos = -2) => {
  const rows = answerRows.map((r, idx) => ({
    label: `第${idx + 1}层`, sub: '已推入 answer',
    cells: r.map(v => ({ v, cls: 'answer', hideIndex: true })), pointers: []
  }));
  if (curRow) {
    const cells = curRow.map((v, j) => ({
      v, cls: phaseDone ? 'answer' : (j === lastPos && lastValid ? 'active' : (writtenSet.has(j) ? 'compare' : 'placeholder')),
      hideIndex: true
    }));
    const pp = (!phaseDone && pointerPos >= 0 && pointerPos < curRow.length) ? [{ idx: pointerPos, label: 'pos', pos: 'top', color: 'blue' }] : [];
    rows.push({ label: `第${answerRows.length + 1}层 row`, sub: forward ? '正向写' : '反向写', cells, pointers: pp });
  }
  const remQ = q.slice(qi);
  rows.push({ label: '队列 nodes', sub: '本层顺序', cells: remQ.length ? remQ.map(u => ({ v: valOf[u], cls: '', hideIndex: true })) : [placeholderCell()], pointers: [] });
  frames.push(Object.assign({ graph: draw(), rows, lines }, opts));
};

pushF([9, 11], {
  vars: { forward: 'true（正向）', 初始宽度: q.length },
  caption: '根入队，forward = true：第 1 层从左往右写，第 2 层反向写，依次交替',
  title: '锯齿层序：入队顺序不变，只改本层写入槽位 row[position]',
  text: '先按普通层序从左到右取出本层 width 个节点，第 index 个节点写到 row 的 position 位置。这样孩子入队顺序不会乱，下一层依然能正常按宽度切分。',
  tone: 'info'
});

while (qi < q.length) {
  const width = q.length - qi;
  curRow = new Array(width).fill(0);
  writtenSet = new Set(); lastPos = -1; lastValid = false;
  const dirAtLevelStart = forward;
  pushF([13, 14], {
    vars: { 本层width: width, 本层方向: dirAtLevelStart ? '正向（左→右）' : '反向（右→左写入）' },
    caption: `进入第 ${answerRows.length + 1} 层：width = ${width}，forward = ${dirAtLevelStart}，创建长度为 ${width} 的 row（初值全 0）`,
    title: `准备第 ${answerRows.length + 1} 层：width = ${width}，${dirAtLevelStart ? '正向写入' : '反向映射写入位置'}`,
    text: `预分配 width 个格子的 row，默认每个元素是 0。灰色虚线框表示还没被写入的槽位。`,
    tone: 'info'
  });
  for (let index = 0; index < width; index++) {
    const cur = q[qi++];
    curLevelRem = width - 1 - index;
    const position = forward ? index : (buggy ? width - index : width - 1 - index);
    lastPos = position;
    const oob = position < 0 || position >= width;
    lastValid = !oob;
    if (!oob) { curRow[position] = valOf[cur]; writtenSet.add(position); }
    if (left0[cur]) q.push(left0[cur]);
    if (right0[cur]) q.push(right0[cur]);
    pushF([15, 16, 17, 18, 19, 20], {
      tone: oob ? 'warn' : 'info',
      vars: { width: width, index: index, 计算得position: position, 当前值: valOf[cur], 动作: oob ? 'position 越界，护栏跳过写' : `写入 row[${position}]` },
      caption: oob
        ? `反向第 index=${index} 个节点值 ${valOf[cur]}：错法 position = width-index = ${position} 越界（合法范围 0..${width - 1}），此笔写入被跳过`
        : `取出 ${fmtVal(cur)}（index=${index}）：position = ${position} → row[${position}] = ${valOf[cur]}`,
      title: oob ? `position=${position} 超出 row 末尾，row[0] 还没被写到` : `把 ${valOf[cur]} 放进第 ${position + 1} 个槽位（下标 ${position}）`,
      text: oob
        ? `正确反向公式是 width - 1 - index，槽位依次是 ${width - 1}、${width - 2}…0。错法漏了 -1 写成 width - index，导致首个反向位置直接是 ${width}（越界），后面依次右移，下标 0 始终没人写而保留初值 0。真实提交此处是未定义行为，动画里用「跳过越界写」展示确定性的错位结果。`
        : (dirAtLevelStart ? '正向层 position 就是 index，按取出顺序原位写入。' : `反向层第 ${index} 个出队的值 ${valOf[cur]} 被放到靠后的下标 ${position}，最终这一行从左往右读出来就是反向顺序。`),
      lines: [18, 19]
    });
  }
  answerRows.push(curRow.slice());
  forward = !forward;
  const finishedRow = answerRows[answerRows.length - 1];
  pushF([23, 24], {
    tone: buggy && !dirAtLevelStart && finishedRow.includes(0) ? 'warn' : 'info',
    vars: { 完成行: '[' + finishedRow.join(',') + ']', 翻转后forward: forward ? 'true（正向）' : 'false（反向）' },
    caption: `第 ${answerRows.length} 层完成 row = [${finishedRow.join(', ')}] 推入 answer，forward 切换为 ${forward}`,
    title: `第 ${answerRows.length} 层结果：[${finishedRow.join(', ')}]，切换方向`,
    text: dirAtLevelStart
      ? '正向行从左到右就是原队列顺序，下一层改为反向写。'
      : (buggy ? '观察这一行：开头多出一个没被覆盖的 0，真正的值被挤到了右边并错位。' : '反向行通过 position = width - 1 - index 一次性写到位，值序列正好从左往右递减排列位置。'),
  });
  curRow = null; writtenSet = new Set(); lastPos = -1;
}

const refMainZig = (() => {
  const out = [], qq = root0 ? [root0] : []; let h = 0, f = true;
  while (h < qq.length) {
    const w = qq.length - h, row = new Array(w).fill(0);
    for (let i = 0; i < w; i++) { const c = qq[h++]; row[f ? i : w - 1 - i] = valOf[c]; if (left0[c]) qq.push(left0[c]); if (right0[c]) qq.push(right0[c]); }
    out.push(row); f = !f;
  }
  return out.map(r => r.join(',')).join(';');
})();
phaseDone = true;
const ansStr = answerRows.map(r => r.join(',')).join(';');
pushF([27], {
  tone: ansStr !== refMainZig ? 'warn' : 'success',
  vars: { 总行数: answerRows.length, 各层结果: answerRows.map(r => '[' + r.join(',') + ']').join(' ') },
  caption: (ansStr !== refMainZig ? `错法返回 ${ansStr || '空'}，正确应为 ${refMainZig || '空'}` : `return answer：共 ${answerRows.length} 层`) + ` · 答案JSON：${JSON.stringify(ansStr)}`,
  title: '锯齿层序遍历完成',
  text: '答案JSON 把每层用逗号连接、层与层用分号连接，便于逐层核对（例如 1;3,2 表示第 1 层 [1]、第 2 层 [3,2]）。切到错法模式对比第 2 层开头多出的 0 与错位。',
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
    "id": "103",
    "title": '力扣 103 二叉树的锯齿形层序遍历（按 position 写预分配行）',
    "modes": [
        {"key": "main", "label": '提交版：position = width - 1 - index', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：position = width - index（少减 1 越界错位）', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '选树：',
    "custom_placeholder": '层序节点值（空位写 null），如 1 2 3 null 4',
    "cases": [
        {'label': '题面 1-2-3-4-5（正 1;3,2;4,5 / 错 1;0,3;4,5）', 'input': {'vals': [1, 2, 3, 4, 5]}, 'customText': '1 2 3 4 5'},
        {'label': '三层左右不对称 8-2-5（正 8;5,2;6 / 错 8;0,5;6）', 'input': {'vals': [8, 2, 5, None, 6]}, 'customText': '8 2 5 null 6'},
        {'label': '两层 2-3-4（正 2;4,3 / 错 2;0,4）', 'input': {'vals': [2, 3, 4]}, 'customText': '2 3 4'},
        {'label': '单节点 6（碰巧同 6）', 'input': {'vals': [6]}, 'customText': '6'},
        {'label': '空树（碰巧同 空）', 'input': {'vals': []}, 'customText': '[]'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
