# -*- coding: utf-8 -*-
"""力扣 201 —— 动画 spec（第 22 组：整数表示与数值边界 / 数字范围按位与）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/201.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        return static_cast<int>(low << removed);",
    "        return left & right; // 错法：只对两个端点按位与，没看中间经过的数"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在比较的位（每行左起 bit15…bit0，「低」行最右格是 bit0）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：被右移去掉的低位（这些位在区间内都会变成 0）"},
    {"type": "fill", "color": "green", "text": "绿底格：最终保留的共同高位，左移补零后即为答案"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：只比较端点 left、right 的对应位"},
    {"type": "fill", "color": "rose", "text": "红底格：端点相同、但区间中间有数使它变 0 的位"},
]

PARSE_JS = r"""
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入区间两个端点，用 | 或空格隔开，例如 3 | 5');
const parts = raw.replace(/,/g, ' ').split(/[|\s]+/).filter(Boolean);
if (parts.length !== 2) throw new Error('请输入两个整数 left 和 right，例如 3 | 5 或 3 5');
if (parts.some(s => !/^\d+$/.test(s))) throw new Error('left 和 right 需为非负十进制整数');
const [left, right] = parts.map(Number);
if (left > 2147483647 || right > 2147483647) throw new Error('端点需在 0 ~ 2147483647（int32 非负范围）内');
if (left > right) throw new Error('需满足 left <= right');
return { left, right };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const { left, right } = input;
const frames = [];
const toU32 = v => v >>> 0;
const bin32 = v => toU32(v).toString(2).padStart(32, '0');
const binTrim = v => {
  const s = toU32(v).toString(2);
  return s;
};

function bitRows(lowVal, highVal, opt = {}) {
  // 用去掉前导零的二进制串，右对齐显示（最多 31 位，分两行，每行最多 16 格）
  const mkCells = (str, isLowRow, color) => {
    const cells = [];
    for (let idx = 0; idx < 16; idx++) {
      const bitPos = isLowRow ? 15 - idx : 31 - idx;
      const present = bitPos < str.length;
      let ch = present ? str[str.length - 1 - bitPos] : '';
      let cls = 'placeholder';
      if (present) {
        cls = '';
        if (opt.removed && bitPos < opt.removed) cls = 'dim';
        if (opt.compareBit === bitPos) cls = 'compare';
        if (opt.kept && opt.kept.has(bitPos)) cls = 'answer';
        if (color) cls = color;
      }
      cells.push({ v: present ? ch : '·', cls });
    }
    return cells;
  };
  const rows = [
    { label: 'low高', cells: mkCells(binTrim(lowVal), false), pointers: [], boxes: [] },
    { label: 'low低', cells: mkCells(binTrim(lowVal), true, opt.removed ? null : null), pointers: [], boxes: [] },
    { label: 'high高', cells: mkCells(binTrim(highVal), false), pointers: [], boxes: [] },
    { label: 'high低', cells: mkCells(binTrim(highVal), true), pointers: [], boxes: [] },
  ];
  // 标出 removed 位：低 removed 位全部为蓝/暗
  if (opt.removed) {
    for (const row of [rows[1], rows[3]]) {
      for (let idx = 0; idx < 16; idx++) {
        const bitPos = 15 - idx;
        if (bitPos < opt.removed && row.cells[idx].v !== '·') {
          row.cells[idx].cls = opt.removedBlue ? 'active' : 'dim';
        }
      }
    }
  }
  // 比较位指针
  if (opt.compareBit !== undefined && opt.compareBit >= 0) {
    const inLow = opt.compareBit < 16;
    const idx = inLow ? 15 - opt.compareBit : 31 - opt.compareBit;
    rows[inLow ? 1 : 0].pointers.push({ idx, label: `low第${opt.compareBit}位`, pos: 'top', color: 'orange' });
    rows[inLow ? 3 : 2].pointers.push({ idx, label: `high第${opt.compareBit}位`, pos: 'bottom', color: 'orange' });
  }
  return rows;
}

function pushF(opt) {
  frames.push({
    rows: opt.rows || bitRows(opt.low, opt.high, opt),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

// 独立参考：按位与整个区间（大区间用「共同前缀」数学等价，但这里独立写成区间按位与的另一种推导）
function rangeAndRef(l, r) {
  // 找 l 和 r 最高的不同位，保留其上的共同前缀
  const x = toU32(l), y = toU32(r);
  let shift = 0;
  let a = x, b = y;
  while (a !== b) { a >>>= 1; b >>>= 1; shift++; }
  return (a << shift) | 0;
}

const refAns = rangeAndRef(left, right);
const buggyAns = (left & right);

if (buggy) {
  pushF({
    low: left, high: right,
    lines: [6, 7, 8, 9],
    vars: { left, right, 'left(二进制)': binTrim(left), 'right(二进制)': binTrim(right) },
    caption: `错法虽然也做了右移循环，但第 14 行直接 return left & right：先把端点 ${left}（${binTrim(left)}）与 ${right}（${binTrim(right)}）按位与`,
    title: '错法核心：只把两个端点按位与，忽略区间中间的数',
    text: `区间按位与必须考虑 [left, right] 里的每一个整数。即使两个端点在某一低位上都是 1，只要区间跨过这一位的 0/1 分界点，中间就会有数在该位为 0，按位与的结果这一位就必须是 0。`,
  });
  // 计算 left & right 的位并高亮「端点相同但中间被清零」的位
  const andVal = left & right;
  const diffBits = [];
  for (let bit = 0; bit < 32; bit++) {
    const lb = (toU32(left) >> bit) & 1;
    const rb = (toU32(right) >> bit) & 1;
    const rb2 = (refAns >>> bit) & 1;
    if (lb === 1 && rb === 1 && rb2 === 0) diffBits.push(bit);
  }
  const sAnd = binTrim(andVal);
  const sRef = binTrim(refAns);
  const mkFinal = (val, bad) => {
    const str = binTrim(val);
    const cells = [];
    for (let idx = 0; idx < 16; idx++) {
      const bitPos = 15 - idx;
      const present = bitPos < str.length;
      let cls = 'placeholder';
      if (present) {
        cls = 'answer';
        if (bad && diffBits.includes(bitPos)) cls = 'warn';
      }
      cells.push({ v: present ? str[str.length - 1 - bitPos] : '·', cls });
    }
    return cells;
  };
  const wrong = andVal !== refAns;
  pushF({
    rows: [
      { label: 'left&r', cells: mkFinal(andVal, true), pointers: [], boxes: [] },
      { label: '正确解', cells: mkFinal(refAns, false), pointers: [], boxes: [] },
    ],
    lines: [14],
    vars: { 'left & right': andVal, 正确答案: refAns, 被误留的位: diffBits.length ? '[' + diffBits.join(',') + ']' : '无', 是否一致: wrong ? '否' : '是' },
    caption: (wrong
      ? `错法直接返回 left & right = ${andVal}（${sAnd}），但区间内跨过分界点，正确结果是 ${refAns}（${sRef}）`
      : `错法碰巧返回 left & right = ${andVal}（${sAnd}），与正确结果 ${refAns} 一致（区间未跨过任何 1→0 分界）`) + ` · 答案JSON：${buggyAns}`,
    title: wrong ? `错法返回 ${andVal} ≠ 正确 ${refAns}` : `错法碰巧返回 ${andVal}`,
    text: wrong
      ? `端点 ${left} 与 ${right} 在第 [${diffBits.join(', ')}] 位上都是 1，但区间 [${left}, ${right}] 中间包含了使这些位变成 0 的数（例如跨过 2 的幂分界点），所以按位与必须把那些位清 0。错法只与了两个端点，得到 ${andVal}。`
      : `本例区间较短或刚好没有跨过会把端点共同 1 位清零的数，left & right 与整个区间按位与结果碰巧相同，都是 ${refAns}。`,
    tone: wrong ? 'warn' : 'info',
  });
  return frames;
}

// 主模式
let low = toU32(left), high = toU32(right);
let removed = 0;
const keptSet = new Set();
let totalBits = Math.max(binTrim(left).length, binTrim(right).length);

function recomputeKept() {
  keptSet.clear();
  for (let bit = removed; bit < 32; bit++) {
    if (((low >>> (bit - removed)) & 1) === 1) keptSet.add(bit);
  }
}

pushF({
  low, high, removed: 0,
  lines: [6, 7, 8, 9],
  vars: { left, right, 'low(二进制)': binTrim(low), 'high(二进制)': binTrim(high), removed: 0 },
  caption: `把端点转成 uint32_t：low = ${low}（${binTrim(low)}），high = ${high}（${binTrim(high)}），removed = 0`,
  title: '初始化：两端点取无符号副本，记录一起右移了几位',
  text: `目标是找 [left, right] 所有整数的共同高位前缀。做法：只要 low != high 就同时右移一位并记录 removed；第一次相等时剩下的就是共同前缀，最后左移 removed 位补零。`,
});

if (left === right) {
  pushF({
    low, high, removed: 0, kept: (() => { const s = new Set(); for (let b = 0; b < 32; b++) if ((low >>> b) & 1) s.add(b); return s; })(),
    lines: [9, 14],
    vars: { low, high, removed: 0, 结果: left },
    caption: `left == right == ${left}，while (low != high) 一轮也不执行，直接 left shift 0 位返回 ${left}`,
    title: `只有一个数：直接返回 ${left}`,
    text: '区间只有一个整数时，按位与就是它本身。',
    tone: 'success',
  });
} else {
  let round = 0;
  while (low !== high && round < 40) {
    round++;
    // 找当前 low、high 最高不同位的位置（相对当前右移后的值）
    const diff = low ^ high;
    const highestDiff = Math.floor(Math.log2(diff >>> 0)); // 0-based from LSB of shifted values
    const compareBit = highestDiff + removed;
    // 先展示右移前比较
    pushF({
      low, high, removed, compareBit,
      lines: [9, 10, 11, 12],
      vars: { 轮次: round, 'low(二进制)': binTrim(low), 'high(二进制)': binTrim(high), 最高不同位: `原第 ${compareBit} 位`, removed },
      caption: `第 ${round} 轮：low = ${binTrim(low)} 与 high = ${binTrim(high)} 不相等，最高不同位在原第 ${compareBit} 位；两端同步右移一位，removed 变为 ${removed + 1}`,
      title: `第 ${round} 轮：low ≠ high，一起右移并记录 removed`,
      text: `从最高位往下看，第一次出现不同的那一位及它以下的所有低位，在连续区间 [${left}, ${right}] 里都至少遇到过一个 0，最终按位与必为 0。把两端一起右移就是逐步丢掉这些低位。`,
    });
    low >>>= 1;
    high >>>= 1;
    removed++;
  }
  // 找到共同前缀：low == high
  recomputeKept();
  pushF({
    low, high, removed, removedBlue: true,
    lines: [9, 13],
    vars: { 'low == high': `${low}（${binTrim(low)}）`, removed, 说明: `低 ${removed} 位在区间内都出现过 0` },
    caption: `右移 ${removed} 位后 low == high == ${low}（二进制 ${binTrim(low)}），循环结束；低 ${removed} 位将在区间内被清成 0`,
    title: `第 ${removed} 轮后两端相等：共同前缀是 ${binTrim(low)}，低 ${removed} 位全清 0`,
    text: `low 与 high 第一次相等时剩下的二进制就是整个区间的共同高位前缀。最低的 ${removed} 位里，最高的那位在左端是 0、其余位在跨分界点处全为 0，按位与一定把它们全部清 0。`,
    tone: 'info',
  });
}

const ans = (low << removed) | 0;
const wrong = ans !== refAns;
// 构造最终 32 位格子
const sAns = binTrim(ans);
const finalCells = [];
for (let idx = 0; idx < 16; idx++) {
  const bitPos = 15 - idx;
  const present = bitPos < sAns.length;
  let cls = 'placeholder';
  if (present) cls = bitPos < removed ? 'active' : 'answer';
  finalCells.push({ v: present ? sAns[sAns.length - 1 - bitPos] : '·', cls, hideIndex: true });
}
pushF({
  rows: [{ label: '结果', cells: finalCells, pointers: [], boxes: [] }],
  lines: [14],
  vars: { 共同前缀: binTrim(low), removed, 'low << removed': ans, 正确答案: refAns, 是否一致: wrong ? '否' : '是' },
  caption: `low 左移 ${removed} 位补零：${binTrim(low)} << ${removed} = ${binTrim(ans)}（十进制 ${ans}），第 14 行返回 ${ans}` + ` · 答案JSON：${ans}`,
  title: `返回 ${ans}：共同前缀 ${binTrim(low)} 后补 ${removed} 个 0`,
  text: `区间 [${left}, ${right}] 内所有整数共同拥有的高位前缀是 ${binTrim(low)}，低 ${removed} 位在区间内必然被清 0。左移还原位置得到二进制 ${binTrim(ans)}，即十进制 ${ans}。`,
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

SPEC = {
    "id": "201",
    "title": "力扣 201 数字范围按位与（找共同高位前缀再补零）",
    "input_label": "选区间：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 3 | 5 或 10 13（0 <= left <= right <= 2147483647）",
    "modes": [
        {"key": "main", "label": "与提交版一致：同步右移到相等，再左移补零", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：直接 return left & right", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 [3,5]（正 0 错 1）", "input": {"left": 3, "right": 5}, "customText": "3 | 5"},
        {"label": "跨分界 [10,13]（正 8 错 8，碰巧）", "input": {"left": 10, "right": 13}, "customText": "10 | 13"},
        {"label": "单点 [7,7]（碰巧同 7）", "input": {"left": 7, "right": 7}, "customText": "7 | 7"},
        {"label": "零点 [0,0]（碰巧同 0）", "input": {"left": 0, "right": 0}, "customText": "0 | 0"},
        {"label": "大区间 [5,7]（正 4 错 5）", "input": {"left": 5, "right": 7}, "customText": "5 | 7"},
        {"label": "全范围 [0,2147483647]（碰巧同 0）", "input": {"left": 0, "right": 2147483647}, "customText": "0 | 2147483647"},
        {"label": "最高合法端点 [2147483646,2147483647]（碰巧同 2147483646）", "input": {"left": 2147483646, "right": 2147483647}, "customText": "2147483646 | 2147483647"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
