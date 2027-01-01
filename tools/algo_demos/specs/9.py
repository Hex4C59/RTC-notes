# -*- coding: utf-8 -*-
"""力扣 9 —— 动画 spec（第 22 组：整数表示与数值边界 / 回文数）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/9.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        if (x < 0 || (x != 0 && x % 10 == 0)) return false;",
    "        if (x < 0) return false; // 错法：漏掉「非零且末位为 0」的预检"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮从 x 末尾取出的最低位 digit"},
    {"type": "fill", "color": "blue", "text": "蓝底格：本轮由 reversed * 10 + digit 新拼出的位"},
    {"type": "fill", "color": "green", "text": "绿底格：循环结束后两边相等 / 去掉中间位后相等的部分"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮从 x 末尾取出的最低位 digit"},
    {"type": "fill", "color": "blue", "text": "蓝底格：本轮新拼出的 reversed 位"},
    {"type": "fill", "color": "rose", "text": "红底格：漏掉末位 0 预检后，x 先被搬空、reversed 剩 1，却因 reversed/10 的整数商误判为回文"},
]

PARSE_JS = r"""
const t = String(text || '').trim();
if (!t) throw new Error('请输入一个整数，例如 121 或 10');
if (!/^[+-]?\d+$/.test(t)) throw new Error('请输入十进制整数，例如 121');
const x = Number(t);
if (!Number.isSafeInteger(x) || x < -2147483648 || x > 2147483647) throw new Error('输入需在 int32 范围（-2147483648 ~ 2147483647）内');
return { x };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const origX = input.x;
const frames = [];
const digitsOf = v => String(v).split('');

function makeRows(xVal, revVal, opt = {}) {
  const xDigits = String(xVal).split('');
  const revDigits = String(revVal).split('');
  const xCells = xDigits.map((ch, idx) => {
    let cls = '';
    if (opt.takenCount && idx === xDigits.length - 1) cls = 'compare';
    if (opt.xDone) cls = 'dim';
    return { v: ch, cls };
  });
  const revCells = revDigits.map((ch, idx) => {
    let cls = 'written';
    if (opt.lastRev && idx === revDigits.length - 1) cls = 'active';
    if (opt.final) cls = 'answer';
    return { v: ch, cls };
  });
  const rows = [
    { label: 'x剩余', cells: xCells, pointers: [], boxes: [] },
    { label: 'rev右半', cells: revCells, pointers: [], boxes: [] },
  ];
  if (opt.takenDigits) {
    const takenCells = opt.takenDigits.map((ch, idx) => ({
      v: ch,
      cls: idx === opt.takenDigits.length - 1 ? 'compare' : 'dim',
    }));
    rows.push({ label: '已取位', cells: takenCells, pointers: [], boxes: [] });
  }
  return rows;
}

function pushF(opt) {
  frames.push({
    rows: opt.rows || makeRows(opt.xVal, opt.revVal, opt),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

// 独立参考：十进制字符串首尾比较（负数一律 false）
const refBool = origX >= 0 && String(origX) === String(origX).split('').reverse().join('');

// 第 4 行预检
if (origX < 0) {
  pushF({
    xVal: origX, revVal: 0,
    rows: [{ label: '原数', cells: String(origX).split('').map(ch => ({ v: ch, cls: 'warn' })), pointers: [], boxes: [] }],
    lines: [4],
    vars: { x: origX, 预检: 'x < 0 成立' },
    caption: `第 4 行：x = ${origX} < 0，负数直接 return false`,
    title: `负数直接返回 false`,
    text: '负数末尾带负号，正读反读不可能相同（例如 -121 反过来是 121-）。',
    tone: 'warn',
  });
  frames.push({
    rows: [{ label: '原数', cells: String(origX).split('').map(ch => ({ v: ch, cls: 'warn' })), pointers: [], boxes: [] }],
    lines: [4],
    vars: { 返回: 'false', 正确答案: refBool ? 'true' : 'false' },
    caption: `返回 false` + ` · 答案JSON：false`,
    title: '返回 false：负数不是回文数',
    text: `x = ${origX} 为负数，第 4 行直接返回 false。`,
    tone: 'success',
  });
  return frames;
}

if (!buggy && origX !== 0 && origX % 10 === 0) {
  pushF({
    xVal: origX, revVal: 0,
    rows: [{ label: '原数', cells: digitsOf(origX).map((ch, idx) => ({ v: ch, cls: idx === digitsOf(origX).length - 1 ? 'compare' : '' })), pointers: [], boxes: [] }],
    lines: [4],
    vars: { x: origX, 'x % 10': origX % 10, 预检: 'x != 0 且末位为 0' },
    caption: `第 4 行预检：x = ${origX} != 0 且 x % 10 == 0（末位是 0），正解直接 return false`,
    title: `末位为 0 的非零数：直接返回 false`,
    text: '一个正整数的最高位不可能是 0，所以末位为 0 的非零数（10、100、120 等）反转后位数会变少，不可能是回文。这个预检也避免了后面半段反转时误判（如 10 会变成 x=0、reversed=1，却被 reversed/10 的整数商 0 蒙混过去）。',
  });
  frames.push({
    rows: [{ label: '原数', cells: digitsOf(origX).map((ch, idx) => ({ v: ch, cls: idx === digitsOf(origX).length - 1 ? 'compare' : '' })), pointers: [], boxes: [] }],
    lines: [4],
    vars: { 返回: 'false', 正确答案: refBool ? 'true' : 'false' },
    caption: `第 4 行 return false` + ` · 答案JSON：false`,
    title: '返回 false：末位 0 预检拦下',
    text: `x = ${origX} 末尾是 0 且不为 0，直接返回 false，不进反转循环。`,
    tone: 'success',
  });
  return frames;
}

let x = origX;
let reversed = 0;
const takenDigits = [];
let lastDigit = null;
let iter = 0;

pushF({
  xVal: x, revVal: reversed, takenDigits: [],
  lines: [4, 5, 6],
  vars: { x, reversed, 条件: `${x} > ${reversed} 为 true` },
  caption: buggy && origX !== 0 && origX % 10 === 0
    ? `x = ${origX}：错法跳过第 4 行的末位 0 预检，直接进入 while (x > reversed)`
    : `预检通过：x = ${origX}，reversed 初始 0，准备在 x > reversed 时逐位把 x 的末尾搬到 reversed 右边`,
  title: '初始化：从两端向中间逐位比较，只反转右半边',
  text: '每次取 x 的末位 digit，拼到 reversed 的末尾（reversed * 10 + digit），再把 x 除以 10 去掉末位。当 x <= reversed 时，右边已经攒够一半（偶数位相等，或奇数位多出中间一位），停止循环比较即可，这样不会整体反转导致溢出。',
});

while (x > reversed && iter < 20) {
  iter++;
  const digit = x % 10;
  const beforeX = x;
  const beforeRev = reversed;
  x = Math.floor(x / 10);
  reversed = reversed * 10 + digit;
  takenDigits.push(String(digit));
  pushF({
    xVal: x, revVal: reversed, takenDigits, takenCount: 1, lastRev: true,
    lines: [6, 7, 8, 9],
    vars: {
      轮次: iter,
      digit: `${beforeX} % 10 = ${digit}`,
      'reversed 新值': `${beforeRev} * 10 + ${digit} = ${reversed}`,
      x: `${beforeX} / 10 = ${x}`,
      继续条件: `${x} > ${reversed} → ${x > reversed}`,
    },
    caption: `第 ${iter} 轮：从 x=${beforeX} 取出末位 ${digit}，reversed = ${beforeRev}*10+${digit} = ${reversed}，x 变为 ${x}`,
    title: `取末位 ${digit}：reversed = ${reversed}，x = ${x}`,
    text: x > reversed
      ? `x = ${x} 仍大于 reversed = ${reversed}，右半边还没超过左半边，继续取位。`
      : `x = ${x} 已不大于 reversed = ${reversed}，循环停止，进入第 11 行比较。`,
  });
}

// 第 11 行比较
const cond1 = x === reversed;
const cond2 = x === Math.floor(reversed / 10);
const ans = cond1 || cond2;
const wrong = ans !== refBool;

let cmpRows;
if (ans && !cond1 && cond2) {
  // 奇数位：x 与 reversed/10 相等，标绿 x 和去掉末位的 reversed
  const revDigits = String(reversed).split('');
  const revCells = revDigits.map((ch, idx) => ({
    v: ch,
    cls: idx === revDigits.length - 1 ? 'warn' : 'answer',
  }));
  cmpRows = [
    { label: 'x剩余', cells: String(x).split('').map(ch => ({ v: ch, cls: 'answer' })), pointers: [], boxes: [] },
    { label: 'rev右半', cells: revCells, pointers: [], boxes: [] },
  ];
} else {
  const revDigits = String(reversed).split('');
  const xDigits = String(x).split('');
  const same = cond1 || cond2;
  cmpRows = [
    { label: 'x剩余', cells: xDigits.map((ch, idx) => ({ v: ch, cls: same ? 'answer' : (wrong ? 'warn' : '') })), pointers: [], boxes: [] },
    { label: 'rev右半', cells: revDigits.map((ch, idx) => ({ v: ch, cls: same ? 'answer' : (wrong ? 'warn' : '') })), pointers: [], boxes: [] },
  ];
}

pushF({
  rows: cmpRows,
  lines: [11],
  vars: {
    x,
    reversed,
    'x == reversed': cond1 ? 'true' : 'false',
    'x == reversed / 10': `${x} == ${Math.floor(reversed / 10)} → ${cond2 ? 'true' : 'false'}`,
    返回: ans ? 'true' : 'false',
  },
  caption: (wrong
    ? `错法返回 ${ans}，正确应为 ${refBool}（x=${x}、reversed=${reversed}，reversed/10 整数商为 ${Math.floor(reversed / 10)}，把 x 搬空后误判相等）`
    : `第 11 行：x = ${x}，reversed = ${reversed}；x == reversed 为 ${cond1}，x == reversed/10 为 ${cond2}，返回 ${ans}`) + ` · 答案JSON：${ans}`,
  title: wrong
    ? `错法返回 ${ans} ≠ 正确 ${refBool}：末位 0 预检被跳过`
    : (ans ? `返回 true：${cond1 ? '左右两半完全相等' : '去掉 reversed 最后一位（中间位）后与 x 相等'}` : `返回 false：两半不相等`),
  text: wrong
    ? `x = ${origX} 末位是 0，错法没有在第 4 行提前排除它。反转过程把 x 的末位 0 先搬到 reversed 的最低位 0，随后 1 也被搬走，x 变成 0、reversed 变成 1；第 11 行第二个条件 x == reversed / 10 是 0 == 0，于是误报 true。正解应先用 x != 0 && x % 10 == 0 返回 false。`
    : (ans
      ? (cond1
        ? `x 与 reversed 完全相等（偶数位回文），或单数字时两边正好相等，返回 true。`
        : `奇数位回文：x = ${x} 是左半边，reversed = ${reversed} 的最低位是中间位（多取了一位），去掉它（reversed / 10 = ${Math.floor(reversed / 10)}）后与 x 相等，返回 true。`)
      : `x = ${x} 与 reversed = ${reversed}（及其整数商 ${Math.floor(reversed / 10)}）都不相等，不是回文数，返回 false。`),
  tone: wrong ? 'warn' : (ans ? 'success' : 'info'),
});
return frames;
"""

SPEC = {
    "id": "9",
    "title": "力扣 9 回文数（半段反转与末位 0 预检）",
    "input_label": "选输入 x：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义 int32 整数，如 1221 或 10",
    "modes": [
        {"key": "main", "label": "与提交版一致：先预检负数与末位 0", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：跳过末位为 0 的预检", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 10（正 false 错 true）", "input": {"x": 10}, "customText": "10"},
        {"label": "偶数位回文 1221（正错同 true）", "input": {"x": 1221}, "customText": "1221"},
        {"label": "奇数位回文 12321（正错同 true）", "input": {"x": 12321}, "customText": "12321"},
        {"label": "非回文 4321（碰巧同 false）", "input": {"x": 4321}, "customText": "4321"},
        {"label": "单数字 7（正错同 true）", "input": {"x": 7}, "customText": "7"},
        {"label": "零 0（正错同 true）", "input": {"x": 0}, "customText": "0"},
        {"label": "负数 -121（正错同 false）", "input": {"x": -121}, "customText": "-121"},
        {"label": "接近上限 2000000002（正错同 true）", "input": {"x": 2000000002}, "customText": "2000000002"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
