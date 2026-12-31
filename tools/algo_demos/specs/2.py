import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/2.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* addTwoNumbers(ListNode* l1, ListNode* l2) {\n        ListNode dummy(0);\n        ListNode* tail = &dummy;\n        int carry = 0;\n        while (l1 != nullptr || l2 != nullptr) {\n            int sum = carry;\n            if (l1 != nullptr) {\n                sum += l1->val;\n                l1 = l1->next;\n            }\n            if (l2 != nullptr) {\n                sum += l2->val;\n                l2 = l2->next;\n            }\n            tail->next = new ListNode(sum % 10);\n            tail = tail->next;\n            carry = sum / 10;\n        }\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "l1（A 行）：第一条链当前要处理的位"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "l2（B 行）：第二条链当前要处理的位"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "下方结果行 / 结果链绿框节点：已新建的低位到高位数字（tail 指向尾节点）"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "结果少了最高位时末格标红警示：本该由剩余 carry 新建一位"
    },
    {
        "type": "badge",
        "color": "purple",
        "text": "tail：当前结果链尾部节点（dummy 为起点）"
    }
]

GENERATOR_JS = r"""
const a = input.l1.slice(), b = input.l2.slice();
const buggy = modeKey === 'buggy';
const valById = {}, nextMap = {}, posMap = {}, subById = {};
a.forEach((v, i) => { const id = 'a' + i; valById[id] = v; nextMap[id] = i + 1 < a.length ? 'a' + (i + 1) : null; posMap[id] = { x: 150 + i * 88, y: 90 }; subById[id] = 'A' + i; });
b.forEach((v, i) => { const id = 'b' + i; valById[id] = v; nextMap[id] = i + 1 < b.length ? 'b' + (i + 1) : null; posMap[id] = { x: 150 + i * 88, y: 200 }; subById[id] = 'B' + i; });
nextMap.dm = null;
posMap.dm = { x: 56, y: 310, dummy: true };
valById.dm = 0; subById.dm = 'dummy';
const created = [];
let p1 = a.length ? 'a0' : null, p2 = b.length ? 'b0' : null, tail = 'dm', carry = 0;
const nodeName = id => id === null || id === undefined ? 'nullptr' : (id === 'dm' ? 'dummy' : subById[id] + '(' + valById[id] + ')');
const resIds = () => {
  const out = [], seen = new Set();
  let cur = nextMap.dm;
  while (cur !== null && !seen.has(cur)) { seen.add(cur); out.push(cur); cur = nextMap[cur]; }
  return out;
};
const buildGraph = (hlFrom) => {
  const nodes = Object.keys(posMap).map(id => {
    const p = posMap[id];
    const badges = [];
    if (p1 === id) badges.push({ text: 'l1', color: 'blue' });
    if (p2 === id) badges.push({ text: 'l2', color: 'orange' });
    if (tail === id) badges.push({ text: 'tail', color: 'purple' });
    let cls = '';
    if (id === 'dm') cls = 'dim';
    else if (id[0] === 'r') cls = hlFrom && id === tail ? 'active' : 'answer';
    else if (id === p1 || id === p2) cls = 'active';
    return { id, x: p.x, y: p.y, w: p.dummy ? 46 : 52, h: 38, label: String(valById[id]), sub: subById[id], cls, badges };
  });
  const edges = [];
  Object.keys(nextMap).forEach(u => {
    const v = nextMap[u];
    if (v !== null) {
      const changed = hlFrom && (u === hlFrom || (u === 'dm' && created.length === 1));
      edges.push({ from: u, to: v, color: changed ? 'green' : (u[0] === 'a' ? 'blue' : (u[0] === 'b' ? 'orange' : 'green')), width: changed ? 2.6 : 1.8 });
    } else {
      edges.push({ from: u, to: null, fromPort: 'right', label: '', color: 'slate', width: 1.2 });
    }
  });
  const maxX = Math.max(550, ...nodes.map(n => n.x + 85));
  return { width: maxX, height: 385, nodes, edges };
};
const makeRows = (warnLast) => {
  const ids = resIds();
  return [{
    label: '结果',
    cells: ids.length ? ids.map((id, i) => ({ v: valById[id], cls: warnLast && i === ids.length - 1 ? 'warn' : 'answer', title: id, hideIndex: true })) : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  }];
};
const frames = [];
frames.push({
  rows: makeRows(), graph: buildGraph(),
  lines: [4, 5, 6],
  vars: { l1: nodeName(p1), l2: nodeName(p2), carry: 0, tail: 'dummy' },
  caption: `l1=${nodeName(p1)}，l2=${nodeName(p2)}，carry=0，结果挂在 dummy 后面`,
  title: '逆序数字链表相加：个位在链头，边算边新建结果节点',
  text: 'A 行是第一条链（A0 是个位），B 行是第二条链。每次把两指针处的数与 carry 相加，新建一个节点接到结果链尾部，新节点用绿框绿箭头展示。',
  tone: 'info'
});

let iter = 0;
while (p1 !== null || p2 !== null || (buggy ? false : carry !== 0)) {
  iter++;
  let sum = carry;
  frames.push({
    rows: makeRows(), graph: buildGraph(),
    lines: [7, 8],
    vars: { l1: nodeName(p1), l2: nodeName(p2), carry进位: carry, sum初值: sum },
    caption: `第 ${iter} 轮：读取当前位，l1=${nodeName(p1)}，l2=${nodeName(p2)}，进位 carry=${carry}`,
    title: '进入循环，先取出当前进位',
    text: '循环条件会决定当两条输入链都走完后，剩下的进位还要不要继续生成新节点。',
    tone: 'info'
  });
  if (p1 !== null) { sum += valById[p1]; p1 = nextMap[p1]; }
  if (p2 !== null) { sum += valById[p2]; p2 = nextMap[p2]; }
  const digit = sum % 10, newCarry = Math.floor(sum / 10);
  const id = 'r' + created.length;
  created.push(id); valById[id] = digit; subById[id] = 'R' + (created.length - 1);
  nextMap[id] = null; nextMap[tail] = id; posMap[id] = { x: 150 + (created.length - 1) * 88, y: 310 };
  tail = id; carry = newCarry;
  frames.push({
    rows: makeRows(), graph: buildGraph(tail),
    lines: [10, 11, 14, 15, 17, 18, 19],
    vars: { sum: sum, 新节点值: digit, carry: carry, l1: nodeName(p1), l2: nodeName(p2) },
    caption: `新建节点 ${digit} 接到结果链尾，carry 更新为 ${carry}；l1→${nodeName(p1)}，l2→${nodeName(p2)}`,
    title: `新建结果节点 R${created.length - 1} = ${digit}`,
    text: '新节点已经接入 dummy 后面的链，tail 徽章和结果行都同步移动到最新生成的节点。',
    tone: 'info'
  });
}

const ids = resIds();
const ansVals = ids.map(id => valById[id]);
const missedCarry = buggy && carry !== 0;
frames.push({
  rows: makeRows(missedCarry), graph: buildGraph(),
  lines: [20, 21],
  vars: { 返回链表: '[' + ansVals.join(',') + ']', 退出时carry: carry, 是否漏掉最高位: missedCarry ? '是（循环因 l1、l2 均空而退出，carry 没处理）' : '否' },
  caption: `return dummy.next → [${ansVals.join(',')}]${missedCarry ? '（漏掉最后进位 ' + carry + '）' : ''} · 答案JSON：${JSON.stringify(ansVals)}`,
  title: missedCarry ? `错法漏掉最后的进位 ${carry}，少生成一位结果` : `返回结果链表 [${ansVals.join(',')}]`,
  text: missedCarry
    ? '例如 99+1：两个 9 处理完后 sum=10，链上生成 0 并留下 carry=1。错法把循环条件里的 || carry != 0 删掉了，下一轮 l1 和 l2 都是空就直接退出，最高位的 1 永远没被创建。'
    : (buggy ? '本例两条链都结束时 carry 恰好为 0，没有剩余进位要生成，错法结果与正确版相同（碰巧做对）。' : '两条输入链都为空且 carry=0 时循环结束，dummy.next 就是从最低位到最高位的结果链。'),
  tone: missedCarry ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请用 | 分隔两条数字链表，如 9 9 | 1');
const seg = s => {
  const t = s.trim();
  if (!t || t === '[]' || t === '-' || t === '空') return [];
  const arr = t.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean).map(Number);
  if (arr.length > 8) throw new Error('每条链最多 8 位');
  if (arr.some(v => !Number.isInteger(v) || v < 0 || v > 9)) throw new Error('每位数字需为 0~9 的整数');
  return arr;
};
return { l1: seg(parts[0]), l2: seg(parts[1]) };
"""

SPEC = {
    "id": "2",
    "title": "力扣 2 两数相加（进位模拟 + dummy 尾插新节点）",
    "modes": [
        {"key": "main", "label": "提交版：循环条件含 carry != 0", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：漏掉 while 里的 || carry != 0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "两条数字链：",
    "custom_placeholder": "个位在前的数字 | 个位在前的数字（空写 []），如 9 9 | 1",
    "cases": [
        {"label": "99 + 1 进位丢失（正 [0,0,1] / 错 [0,0]）", "input": {"l1": [9, 9], "l2": [1]}, "customText": "9 9 | 1"},
        {"label": "342 + 465（碰巧同 [7,0,8]）", "input": {"l1": [2, 4, 3], "l2": [5, 6, 4]}, "customText": "2 4 3 | 5 6 4"},
        {"label": "5 + 5 和为 10（正 [0,1] / 错 [0]）", "input": {"l1": [5], "l2": [5]}, "customText": "5 | 5"},
        {"label": "0 + 0（碰巧同 [0]）", "input": {"l1": [0], "l2": [0]}, "customText": "0 | 0"},
        {"label": "999 + 99（正 [8,9,0,1] / 错 [8,9,0]）", "input": {"l1": [9, 9, 9], "l2": [9, 9]}, "customText": "9 9 9 | 9 9"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
