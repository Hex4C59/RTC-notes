# -*- coding: utf-8 -*-
"""力扣 191 —— 动画 spec（第 22 组：整数表示与数值边界 / 位1的个数）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/191.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            remaining = remaining & (remaining - 1);",
    "            remaining = remaining && (remaining - 1); // 错法：&& 是逻辑与，结果只剩 0 或 1"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": '橙底格：本轮要消去的最低的那个 1（左起为高位，「rem低」最右格是 bit0）'},
    {"type": "fill", "color": "blue", "text": "绿底格：已经消去并计入 count 的 1（消去后原位置仍用绿底标出，便于回看）"},
    {"type": "fill", "color": "green", "text": "绿底格：已经统计过的 1（更低位）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮 remaining 的最低 1"},
    {"type": "fill", "color": "rose", "text": "红底格：错法用 && 逻辑与后 remaining 只剩 1，高位全部丢失"},
]

PARSE_JS = r"""
const t = String(text || '').trim();
if (!t) throw new Error('请输入一个整数，例如 22');
if (!/^[+-]?\d+$/.test(t)) throw new Error('请输入十进制整数，例如 22 或 2147483647');
const n = Number(t);
if (!Number.isSafeInteger(n) || n < -2147483648 || n > 2147483647) throw new Error('输入需在 int32 范围（-2147483648 ~ 2147483647）内');
return { n };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const n = input.n;
const frames = [];
const toU32 = v => v >>> 0;
const bin32 = v => toU32(v).toString(2).padStart(32, '0');

function bitRow(remaining, prevRemaining, opt = {}) {
  const s = bin32(remaining);
  // 2 行 × 16 位：高16位、低16位
  const mk = (half, isLow) => {
    return half.split('').map((ch, idx) => {
      const bitPos = isLow ? 15 - idx : 31 - idx;
      let cls = '';
      if (opt.countedBits && opt.countedBits.has(bitPos)) cls = 'answer';
      if (opt.removedBit === bitPos) cls = 'compare';
      return { v: ch, cls, hideIndex: true };
    });
  };
  const rows = [
    { label: 'rem高', cells: mk(s.slice(0, 16), false), pointers: [], boxes: [] },
    {
      label: 'rem低',
      cells: mk(s.slice(16), true),
      pointers: opt.removedBit !== undefined && opt.removedBit < 16
        ? [{ idx: 15 - opt.removedBit, label: `第${opt.removedBit}位`, pos: 'top', color: 'orange' }]
        : [],
      boxes: [],
    },
  ];
  if (prevRemaining !== null && prevRemaining !== undefined) {
    const ps = bin32(prevRemaining);
    const pmk = (half, isLow) => half.split('').map((ch, idx) => {
      const bitPos = isLow ? 15 - idx : 31 - idx;
      let cls = 'dim';
      if (opt.removedBit !== undefined && bitPos < opt.removedBit) cls = 'active';
      if (bitPos === opt.removedBit) cls = 'warn';
      return { v: ch, cls, hideIndex: true };
    });
    rows.push(
      { label: '减1高', cells: pmk(ps.slice(0, 16), false), pointers: [], boxes: [] },
      {
        label: '减1低',
        cells: pmk(ps.slice(16), true),
        pointers: opt.removedBit !== undefined && opt.removedBit < 16
          ? [{ idx: 15 - opt.removedBit, label: '借位', pos: 'bottom', color: 'blue' }]
          : [],
        boxes: [],
      }
    );
  }
  return rows;
}

function pushF(opt) {
  frames.push({
    rows: opt.rows || bitRow(opt.remaining, opt.prevRemaining, opt),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

let remaining = toU32(n);
let count = 0;
const countedBits = new Set();

pushF({
  remaining, prevRemaining: null,
  lines: [6, 7, 8],
  vars: { 'n(输入)': n, 'remaining(无符号)': remaining, count },
  caption: `n = ${n} 转成 uint32_t 后 remaining = ${remaining}（二进制 ${bin32(remaining)}），count = 0`,
  title: '初始化：把输入转成 32 位无符号数',
  text: '本题输入按 32 位整数解释。即使 n 是负数，转成 uint32_t 后也能按同样的二进制位规则处理（最高位也会被计入）。',
});

let rounds = 0;
while (remaining !== 0 && rounds < 40) {
  rounds++;
  const lowest = remaining & -remaining;
  const removedBit = Math.log2(lowest >>> 0);
  const before = remaining;
  const minusOne = (remaining - 1) >>> 0;
  const after = buggy ? ((remaining !== 0 && minusOne !== 0) ? 1 : 0) : ((remaining & (remaining - 1)) >>> 0);
  pushF({
    remaining: before, prevRemaining: minusOne, removedBit,
    countedBits: new Set(countedBits),
    lines: [8, 9],
    vars: {
      轮次: rounds,
      remaining: `${before}`,
      'remaining-1': `${minusOne}`,
      消去的是: `第 ${removedBit} 位（值 ${lowest >>> 0}）`,
      '& 之后': after,
    },
    caption: buggy
      ? `第 ${rounds} 轮：remaining = ${before}，remaining - 1 = ${minusOne}；错法用 && 逻辑与得到 ${after}（只判断两者是否都非零）`
      : `第 ${rounds} 轮：remaining = ${before}，最低的 1 在第 ${removedBit} 位；remaining - 1 把这一位变 0、更低位全变 1，相与后只剩 ${after}`,
    title: buggy
      ? `第 ${rounds} 轮：&& 是逻辑与，${before} && ${minusOne} 只得到 ${after}`
      : `第 ${rounds} 轮：消去第 ${removedBit} 位上的 1，remaining 变为 ${after}`,
    text: buggy
      ? `单 & 是按位与，&& 是逻辑与：它只看两边是否为非零，返回 true/false（即 1 或 0）。错法第一轮就把 remaining 变成了 ${after}，所有高位信息全部丢失。`
      : `减一时，最低的 1 变成 0，它右边原本的 0 全部借位变成 1，更高位不变。再与原数按位与：那些借位变 1 的位置在原数里都是 0，结果仍为 0；最低的 1 被清掉，其余 1 保持不变——恰好消去一个 1。`,
    tone: buggy ? 'warn' : 'info',
  });
  countedBits.add(removedBit);
  remaining = after;
  count++;
  pushF({
    remaining: after, prevRemaining: null,
    countedBits: new Set(countedBits),
    lines: [9, 10],
    vars: { 轮次: rounds, remaining: after, count, '已数 1 的位': '[' + [...countedBits].sort((a, b) => a - b).join(', ') + ']' },
    caption: buggy
      ? `remaining 赋值为 ${after}，count 加一变成 ${count}`
      : `remaining = ${after}，count 加一变成 ${count}；已经消去第 ${removedBit} 位（绿格），进入下一轮`,
    title: `remaining = ${after}，count = ${count}`,
    text: buggy
      ? `逻辑与让 remaining 在 ${after} 之后很快变成 0 退出循环，count 停在 ${count}，而真正的 1 的个数是 ${toU32(n).toString(2).split('').filter(c => c === '1').length}。`
      : `每轮恰好消去一个 1，所以循环执行的次数就是 1 的个数（稀疏的输入会更快结束）。`,
    tone: buggy ? 'warn' : 'info',
  });
}

const refCount = bin32(n).split('').filter(c => c === '1').length;
const wrong = count !== refCount;
pushF({
  remaining, prevRemaining: null,
  countedBits: new Set(countedBits),
  lines: [12],
  vars: { 返回count: count, 正确个数: refCount, 是否一致: wrong ? '否' : '是' },
  caption: (buggy
    ? (wrong ? `错法返回 ${count}，正确应为 ${refCount}（&& 只保留真假，不能逐位消 1）` : `错法碰巧返回 ${count}（本例只有 1 个 1 或输入为 0）`)
    : `remaining 为 0，循环结束，返回 count = ${count}`) + ` · 答案JSON：${count}`,
  title: buggy
    ? (wrong ? `错法返回 ${count} ≠ 正确 ${refCount}` : `错法碰巧返回 ${count}`)
    : `返回 ${count}：32 位中共有 ${refCount} 个 1`,
  text: buggy
    ? (wrong
      ? `错法把第 9 行的 & 写成 && 后，remaining 第一轮变成 1，随后变成 0，最多数出 2 次。正确结果 ${refCount} 来自逐位消去 1 的个数。`
      : `本例 1 的个数与逻辑与轮数碰巧相同，返回 ${count} 正确。`)
    : `n = ${n} 的无符号 32 位表示为 ${bin32(n)}，其中 1 的个数是 ${refCount}。`,
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info'),
});
return frames;
"""

SPEC = {
    "id": "191",
    "title": "力扣 191 位1的个数（remaining & (remaining-1) 逐次消去最低 1）",
    "input_label": "选输入 n：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义 int32 整数，如 22 或 2147483647",
    "modes": [
        {"key": "main", "label": "与提交版一致：remaining & (remaining - 1)", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：把 & 写成 && 逻辑与", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 n=22（正 3 错 2）", "input": {"n": 22}, "customText": "22"},
        {"label": "n=1（碰巧一致）", "input": {"n": 1}, "customText": "1"},
        {"label": "n=2（正 1 错 2）", "input": {"n": 2}, "customText": "2"},
        {"label": "高位单个 1 n=1073741824（正 1 错 2）", "input": {"n": 1073741824}, "customText": "1073741824"},
        {"label": "有效位全 1 n=2147483647（正 31 错 2）", "input": {"n": 2147483647}, "customText": "2147483647"},
        {"label": "n=0（碰巧一致）", "input": {"n": 0}, "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
