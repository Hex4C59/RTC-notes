import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/160.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* getIntersectionNode(ListNode* headA, ListNode* headB) {\n        ListNode* a = headA;\n        ListNode* b = headB;\n        while (a != b) {\n            if (a != nullptr && b != nullptr && a->val == b->val) return a; if (a == nullptr || b == nullptr) break;\n            a = (a == nullptr) ? headB : a->next; b = (b == nullptr) ? headA : b->next;\n        }\n        return a;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "a：指向 A 链当前节点（走到空切到 headB）"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "b：指向 B 链当前节点（走到空切到 headA）"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "共享段节点（S 开头）：两条链实际指向的同一批节点"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "错法因「数值相同但地址不同」误返回的节点"
    },
    {
        "type": "badge",
        "color": "blue",
        "text": "a（蓝）与 b（橙）：错法会比较它们的 val"
    }
]

GENERATOR_JS = r"""
const na = input.a.length, nb = input.b.length, m = input.shared.length;
const bug = modeKey === 'buggy';
const valById = {}, poolIdxById = {}, tagById = {}, nextMap = {}, posMap = {};
input.a.forEach((v, i) => {
  const id = 'a' + i;
  valById[id] = v; poolIdxById[id] = i; tagById[id] = 'A' + i;
  nextMap[id] = i + 1 < na ? 'a' + (i + 1) : (m > 0 ? 's0' : null);
  posMap[id] = { x: 115 + i * 88, y: 105 };
});
input.shared.forEach((v, j) => {
  const id = 's' + j;
  valById[id] = v; poolIdxById[id] = na + j; tagById[id] = 'S' + j;
  nextMap[id] = j + 1 < m ? 's' + (j + 1) : null;
  posMap[id] = { x: 115 + Math.max(na, nb) * 88 + 24 + j * 88, y: 190 };
});
input.b.forEach((v, i) => {
  const id = 'b' + i;
  valById[id] = v; poolIdxById[id] = na + m + i; tagById[id] = 'B' + i;
  nextMap[id] = i + 1 < nb ? 'b' + (i + 1) : (m > 0 ? 's0' : null);
  posMap[id] = { x: 115 + i * 88, y: 275 };
});
const headA = na > 0 ? 'a0' : (m > 0 ? 's0' : null);
const headB = nb > 0 ? 'b0' : (m > 0 ? 's0' : null);
const aChain = [], bChain = [];
for (let cur = headA; cur !== null; cur = nextMap[cur]) aChain.push(cur);
for (let cur = headB; cur !== null; cur = nextMap[cur]) bChain.push(cur);

let pa = headA, pb = headB;
const nodeName = id => id === null ? 'nullptr' : (tagById[id] + '(' + valById[id] + ')');
const buildGraph = (hlA, hlB, retId, warnIds) => {
  const nodes = Object.keys(posMap).map(id => {
    const badges = [];
    if (pa === id) badges.push({ text: 'a', color: 'blue' });
    if (pb === id) badges.push({ text: 'b', color: 'orange' });
    let cls = '';
    if (id === retId) cls = 'answer';
    else if (warnIds && warnIds.includes(id)) cls = 'warn';
    else if (id === hlA) cls = 'active';
    if (id === hlB && !cls) cls = 'compare';
    return { id, x: posMap[id].x, y: posMap[id].y, w: 52, h: 40, label: String(valById[id]), sub: tagById[id], cls, badges };
  });
  const edges = [];
  Object.keys(nextMap).forEach(u => {
    const v = nextMap[u];
    if (v !== null) edges.push({ from: u, to: v, color: (u[0] === 's' ? 'green' : (u[0] === 'a' ? 'blue' : 'orange')), width: u[0] === 's' ? 2.2 : 1.8 });
    else edges.push({ from: u, to: null, fromPort: 'right', label: '', color: 'slate', width: 1.3 });
  });
  if (!nodes.length) nodes.push({ id: 'onlyNil', x: 120, y: 190, shape: 'circle', r: 22, label: '∅', sub: '双空链', cls: 'placeholder', badges: [] });
  const maxX = Math.max(550, ...nodes.map(n => n.x + 90));
  return { width: maxX, height: 340, nodes, edges };
};
const chainRow = (label, chain, focus) => ({
  label,
  cells: chain.length
    ? chain.map(id => ({ v: valById[id], cls: id === focus ? 'active' : '', title: tagById[id], hideIndex: true }))
    : [{ v: '空', cls: 'placeholder', hideIndex: true }],
  pointers: [], boxes: []
});
const makeRows = () => [chainRow('A链', aChain, pa), chainRow('B链', bChain, pb)];

const frames = [];
const pushF = (opts) => frames.push(Object.assign({ rows: makeRows(), graph: buildGraph() }, opts));
pushF({
  lines: [4, 5],
  vars: { a: nodeName(pa), b: nodeName(pb), headA: nodeName(headA), headB: nodeName(headB) },
  caption: `a = headA（${nodeName(pa)}），b = headB（${nodeName(pb)}）`,
  title: '初始化：两个指针分别指向 A、B 两条链的头节点',
  text: '字母下标 A0/A1 表示 A 链前缀节点，B0/B1 表示 B 链前缀节点，S0… 表示两条链真正共用的节点（地址相同）。比较的是地址是不是同一个节点，而不是数值相不相等。',
  tone: 'info'
});

let earlyNote = '', earlyTitle = '';
let guard = 0;
while (pa !== pb && guard++ < 80) {
  if (bug && pa !== null && pb !== null && valById[pa] === valById[pb]) {
    earlyNote = `错法第 7 行发现 a 指向 ${nodeName(pa)}、b 指向 ${nodeName(pb)}，数值都是 ${valById[pa]} 就提前 return a！但它们 tag 不同（${tagById[pa]} vs ${tagById[pb]}），只是数值碰巧相等的两个不同节点。`;
    earlyTitle = '错法把「数值相等」当成「地址相同」，误报交点';
    break;
  }
  if (bug && (pa === null || pb === null)) {
    earlyNote = `错法遇到 ${pa === null ? 'a' : 'b'} = nullptr 就 break，随后第 10 行 return a（${nodeName(pa)}）。正确写法不会在这里停，而是把空指针换到另一条链头继续走，直到两边真正指向同一地址。`;
    earlyTitle = '错法在一侧先走到空时提前退出循环';
    break;
  }
  const oldA = pa, oldB = pb;
  pa = pa === null ? headB : nextMap[pa];
  pb = pb === null ? headA : nextMap[pb];
  const switchA = oldA === null ? `a 原来为 nullptr，切到 headB → ${nodeName(pa)}` : `a: ${nodeName(oldA)} → ${nodeName(pa)}`;
  const switchB = oldB === null ? `b 原来为 nullptr，切到 headA → ${nodeName(pb)}` : `b: ${nodeName(oldB)} → ${nodeName(pb)}`;
  pushF({
    lines: [7, 8],
    vars: { a: nodeName(pa), b: nodeName(pb), a走了: aChain.length, b走了: bChain.length },
    caption: `${switchA}；${switchB}${pa === pb ? '，两边此刻指向同一节点！' : ''}`,
    title: pa === null && pb === null ? '两指针同时为空：循环条件 a != b 不再成立' : `移动后 a=${nodeName(pa)}，b=${nodeName(pb)}`,
    text: oldA === null || oldB === null
      ? '走到末尾的指针会被换到另一条链表的头继续走。正因为两条路补上了对方的前缀，两条链长度不同也能在共享后缀的第一个节点同时到达。'
      : '沿各自 next 前进一步。若两条链相交，两条指针会同时走到共享段的同一个节点地址。',
    tone: pa === pb ? 'success' : 'info'
  });
}

const retId = pa;
const retPool = retId === null ? -1 : poolIdxById[retId];
const retDesc = retId === null ? 'nullptr（无交点）' : `${tagById[retId]}（池下标 ${retPool}，数值 ${valById[retId]}）`;
pushF({
  rows: makeRows(),
  graph: buildGraph(null, null, retId, earlyNote ? [retId] : []),
  lines: [10],
  vars: { 返回指针a: nodeName(retId), 交点池下标: retPool, 是否有交点: retId === null ? '无（nullptr）' : '有' },
  caption: `循环结束，return a → ${retDesc} · 答案JSON：${JSON.stringify(retPool)}`,
  title: retId !== null
    ? (earlyNote ? `错法返回 ${retDesc}，但这并不是真正的共享节点` : `两指针汇合于同一地址 ${retDesc}，返回它`)
    : (earlyNote ? `错法返回 nullptr，结果表示无交点` : '两指针最终同时为 nullptr，确认两条链不相交，返回空'),
  text: earlyNote || (retId !== null
    ? '这里 return a 返回的是节点地址本身，不是数值。只要共享后缀非空，两个指针的步数差恰好互补，就会同时到达共享段第一个节点的地址。'
    : '若两条链没有公共节点，指针换链后会在 nullptr 处相遇（a == b == nullptr），循环退出并返回空指针。'),
  tone: earlyNote ? 'warn' : (retId !== null ? 'success' : 'info')
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 3) throw new Error('请用两个 | 分隔三段：A前缀 | B前缀 | 公共后缀，如 2 3 | 9 1 5 | 7 9');
const seg = s => {
  const t = s.trim();
  if (!t || t === '[]' || t === '-' || t === '空') return [];
  const arr = t.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean).map(Number);
  if (arr.length > 4) throw new Error('每一段最多 4 个节点');
  if (arr.some(v => !Number.isInteger(v) || v < -100 || v > 100)) throw new Error('节点数值需为 -100~100 的整数');
  return arr;
};
return { a: seg(parts[0]), b: seg(parts[1]), shared: seg(parts[2]) };
"""

SPEC = {
    "id": "160",
    "title": "力扣 160 相交链表（双指针换链找同地址节点）",
    "modes": [
        {"key": "main", "label": "提交版：比较地址，走到头换另一条链", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：比较数值相等就返回 / 遇空提前退出", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "三段结构：",
    "custom_placeholder": "A前缀 | B前缀 | 公共后缀（空段写 []），如 2 3 | 9 | 7 9",
    "cases": [
        {"label": "笔记手算 A1A2C…（正 2 / 错 3）", "input": {"a": [1, 2], "b": [9], "shared": [7, 9]}, "customText": "1 2 | 9 | 7 9"},
        {"label": "各自独立值 5（正 -1 / 错 0）", "input": {"a": [5], "b": [5], "shared": []}, "customText": "5 | 5 | []"},
        {"label": "头即交点（碰巧同 0）", "input": {"a": [], "b": [], "shared": [4, 6]}, "customText": "[] | [] | 4 6"},
        {"label": "一条是另一条后缀（正 0 / 错 -1）", "input": {"a": [], "b": [9, 8], "shared": [4, 5]}, "customText": "[] | 9 8 | 4 5"},
        {"label": "前缀同值非交点（正 -1 / 错 1）", "input": {"a": [1, 5], "b": [3, 5], "shared": []}, "customText": "1 5 | 3 5 | []"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
