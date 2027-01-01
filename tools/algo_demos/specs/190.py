# -*- coding: utf-8 -*-
"""力扣 190 —— 动画 spec（第 22 组：整数表示与数值边界 / 颠倒二进制位）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/190.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        for (int step = 0; step < 32; ++step) {",
    "        for (int step = 0; bits != 0; ++step) { // 错法：bits 清零就提前停止，漏写高位补零"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：bits 最低位（bit0，在「bits低」最右格，左起依次为 bit15…bit0）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：本轮写入 reversed 的新位"},
    {"type": "fill", "color": "green", "text": "绿底格：已经写入 reversed 的位"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮从 bits 最低位取出的 last"},
    {"type": "fill", "color": "rose", "text": "红底格：错法提前停止后，本应继续左移补上的 0 位没有写满 32 位"},
    {"type": "fill", "color": "green", "text": "绿底格：已经写入 reversed 的位"},
]

PARSE_JS = r"""
const t = String(text || '').trim();
if (!t) throw new Error('请输入一个非负偶数，例如 6');
if (!/^\d+$/.test(t)) throw new Error('请输入非负十进制整数，例如 6 或 2147483646');
const n = Number(t);
if (!Number.isSafeInteger(n) || n > 2147483646) throw new Error('输入需在 0 ~ 2147483646 范围内（32 位有符号正数且为偶数）');
if (n % 2 !== 0) throw new Error('本题保证输入为偶数（最低位为 0，翻转后最高位为 0，结果仍在 int 正数范围内）');
return { n };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const n = input.n;
const frames = [];
const toU32 = v => v >>> 0;
const bits32 = v => {
  const s = toU32(v).toString(2).padStart(32, '0');
  return [s.slice(0, 16), s.slice(16)];
};

function makeRows(bits, reversed, opt = {}) {
  const [bHi, bLo] = bits32(bits);
  const [rHi, rLo] = bits32(reversed);
  const cellCls = (ch, idx, which, isLowHalf) => {
    let cls = '';
    if (opt.reversedBits) {
      // reversed 中已写入的位：从最低位（索引 31）向前数 opt.writtenCount 位
      const bitPos = isLowHalf ? 15 - idx : 31 - idx;
      const written = bitPos >= 32 - opt.writtenCount;
      if (written) cls = 'answer';
      if (opt.newBitPos === bitPos) cls = 'active';
    }
    return cls;
  };
  const rows = [
    { label: 'bits高', cells: bHi.split('').map(ch => ({ v: ch, cls: '', hideIndex: true })), pointers: [], boxes: [] },
    {
      label: 'bits低',
      cells: bLo.split('').map((ch, idx) => ({ v: ch, cls: idx === 15 ? 'compare' : '', hideIndex: true })),
      pointers: opt.showLast ? [{ idx: 15, label: `last=${opt.last}`, pos: 'top', color: 'orange' }] : [],
      boxes: [],
    },
    { label: '结果高', cells: rHi.split('').map((ch, idx) => ({ v: ch, cls: cellCls(ch, idx, 'r', false), hideIndex: true })), pointers: [], boxes: [] },
    { label: '结果低', cells: rLo.split('').map((ch, idx) => ({ v: ch, cls: cellCls(ch, idx, 'r', true), hideIndex: true })), pointers: [], boxes: [] },
  ];
  return rows;
}

function pushF(opt) {
  frames.push({
    rows: opt.rows || makeRows(opt.bits, opt.reversed, opt),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

let bits = toU32(n);
let reversed = 0;
let step = 0;
let stoppedEarly = false;

pushF({
  bits, reversed, showLast: false,
  lines: [6, 7, 8],
  vars: { 'n(输入)': n, 'bits(无符号)': bits, 'reversed': 0, step: 0 },
  caption: `n = ${n} 转成 32 位无符号 bits = ${bits}（二进制 ${bits32(bits).join(' ')}），reversed = 0`,
  title: '初始化：把 n 转成 32 位无符号，准备逐位搬运',
  text: '使用 uint32_t 保证右移时高位补 0（有符号右移补什么由实现决定）。循环固定做满 32 轮，即使中间 bits 已经变成 0，也要继续把剩下的 0 写进 reversed 的低位，让它们逐步升到高位。',
});

const limit = buggy ? 1000 : 32;
while (step < limit) {
  if (buggy && bits === 0) {
    stoppedEarly = true;
    break;
  }
  const last = bits & 1;
  // 第 8-9 行：取最低位
  const newRev = ((reversed << 1) | last) >>> 0;
  const newBitPos = 31 - step;
  const stepNo = step + 1;
  const nextBits = bits >>> 1;
  pushF({
    bits, reversed: newRev, showLast: true, last,
    writtenCount: stepNo, newBitPos,
    lines: [8, 9, 10, 11],
    vars: {
      step: step + 1,
      last: `${bits & 1}（bits & 1）`,
      bits: `${bits}`,
      reversed: `${newRev}（0x${newRev.toString(16).toUpperCase()}）`,
      已写位数: `${stepNo} / 32`,
    },
    caption: `第 ${stepNo} 轮：last = bits & 1 = ${last}；reversed = (reversed << 1) | ${last} = ${newRev}；bits 右移一位变为 ${nextBits}`,
    title: `第 ${stepNo} 轮：取出最低位 ${last}，接到 reversed 的最低位`,
    text: `(reversed << 1) 先把已写好的部分整体左移一格、腾出最低位，再 | 上 last。随后 bits >>= 1 把刚取走的最低位丢掉，下一轮继续看新的最低位。`,
  });
  reversed = newRev;
  bits = nextBits;
  step++;
}

if (buggy && stoppedEarly) {
  const remaining = 32 - step;
  const rHiStr = toU32(reversed).toString(2).padStart(32, '0');
  // 把未写满的高位标红：这些位置本应通过后续左移补 0 得到
  const cellsHi = rHiStr.slice(0, 16).split('').map(ch => ({ v: ch, cls: 'warn', hideIndex: true }));
  const cellsLo = rHiStr.slice(16).split('').map((ch, idx) => ({ v: ch, cls: idx >= 16 - step ? 'answer' : 'warn', hideIndex: true }));
  pushF({
    rows: [
      { label: 'bits高', cells: bits32(bits)[0].split('').map(ch => ({ v: ch, cls: 'dim', hideIndex: true })), pointers: [], boxes: [] },
      { label: 'bits低', cells: bits32(bits)[1].split('').map(ch => ({ v: ch, cls: 'dim', hideIndex: true })), pointers: [], boxes: [] },
      { label: '结果高', cells: cellsHi, pointers: [], boxes: [] },
      { label: '结果低', cells: cellsLo, pointers: [], boxes: [] },
    ],
    lines: [8, 12],
    vars: { step, bits: 0, 剩余未写位数: remaining, reversed: `${reversed}` },
    caption: `第 ${step} 轮后 bits 已经变成 0，错法循环条件 bits != 0 不成立，直接退出：只写了 ${step} 位，剩下 ${remaining} 位本应左移补 0 却没写`,
    title: `错法提前退出：只搬了 ${step} 位，还差 ${remaining} 位零没有左移补上`,
    text: `原第 8 行固定写 step < 32，保证每轮都执行 reversed << 1。错法写成 bits != 0 后，一旦剩余位全为 0 就停手，结果少了 ${remaining} 次左移，数值小了 2^${remaining} 倍。`,
    tone: 'warn',
  });
}

const ansSigned = reversed | 0;
// 独立参考：把输入 32 位二进制串反转后按有符号 int32 解释
const refBin = toU32(n).toString(2).padStart(32, '0').split('').reverse().join('');
const refU = parseInt(refBin, 2) >>> 0;
const refSigned = refU | 0;
const wrong = ansSigned !== refSigned;

pushF({
  bits, reversed, showLast: false, writtenCount: Math.min(step, 32),
  lines: [13, 14],
  vars: { 'reversed(无符号)': reversed, 'static_cast<int>': ansSigned, 正确答案: refSigned, 是否一致: wrong ? '否' : '是' },
  caption: (buggy
    ? (wrong ? `错法返回 ${ansSigned}，正确应为 ${refSigned}（少写了 ${32 - step} 个 0 的左移）` : `错法碰巧返回正确结果 ${ansSigned}（输入为 0 时第 1 轮前就已退出，两者都是 0）`)
    : `32 轮做满，reversed = ${reversed}，转回 int 返回 ${ansSigned}`) + ` · 答案JSON：${ansSigned}`,
  title: buggy
    ? (wrong ? `错法返回 ${ansSigned} ≠ 正确 ${refSigned}` : `错法碰巧得到 ${ansSigned}`)
    : `返回 ${ansSigned}（十六进制 0x${toU32(reversed).toString(16).toUpperCase()}）`,
  text: buggy
    ? (wrong
      ? `正确做法固定循环 32 次：bits 变成 0 以后每轮仍执行 reversed << 1（相当于不断乘以 2），把已写好的位逐步推到高位。错法少了 ${32 - step} 次左移，得到 ${ansSigned}，正确结果是 ${refSigned}。`
      : `输入 n = 0 时 bits 一开始就是 0，错法一轮也不执行直接返回 0；正确版做满 32 次 0 左移也还是 0，两者碰巧一致。`)
    : `输入 ${n} 的 32 位二进制翻转后，第 0 位搬到第 31 位、第 1 位搬到第 30 位……固定 32 轮，时间 O(1)。`,
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info'),
});
return frames;
"""

SPEC = {
    "id": "190",
    "title": "力扣 190 颠倒二进制位（固定 32 轮逐位搬运）",
    "input_label": "选输入 n：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义非负偶数，如 6 或 2147483646",
    "modes": [
        {"key": "main", "label": "与提交版一致：固定循环 32 轮", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：循环条件改成 bits != 0 提前停", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 n=6（正 1610612736 错 3）", "input": {"n": 6}, "customText": "6"},
        {"label": "官方示例 n=2（正 1073741824 错 1）", "input": {"n": 2}, "customText": "2"},
        {"label": "n=0（碰巧一致）", "input": {"n": 0}, "customText": "0"},
        {"label": "高位单个 1 n=1073741824（正 2 错 1）", "input": {"n": 1073741824}, "customText": "1073741824"},
        {"label": "两端 0 中间全 1 n=2147483646（正 2147483646）", "input": {"n": 2147483646}, "customText": "2147483646"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
