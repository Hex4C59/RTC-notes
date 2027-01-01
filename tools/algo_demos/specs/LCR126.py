from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR126.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "orange", "text": "older（前两项 F[i-2]）"},
    {"type": "badge", "color": "blue", "text": "previous（前一项 F[i-1]）"},
    {"type": "fill", "color": "green", "text": "本轮算出的 current = (older + previous) % MOD"},
]

GENERATOR_JS = r"""
const n = input.n;
const MOD = 1000000007;
const frames = [];

if (n < 2) {
  frames.push({
    array: Array.from({ length: n + 1 }, (_, i) => ({ v: i, cls: i === n ? 'active' : 'dim' })),
    arrayLabel: 'F[i]',
    pointers: [{ idx: n, label: `n=${n}`, pos: 'top', color: 'blue' }],
    line: 5,
    vars: { n, ret: n },
    caption: `n=${n} < 2，直接命中边界返回 ${n}`,
    title: `边界：F(${n}) = ${n}`,
    text: '第 5 行处理基础情况：`F(0) = 0`、`F(1) = 1`，无需进入循环。'
  });
  frames.push({
    array: Array.from({ length: n + 1 }, (_, i) => ({ v: i, cls: i === n ? 'answer' : 'dim' })),
    arrayLabel: 'F[i]',
    pointers: [{ idx: n, label: `ret=${n}`, pos: 'bottom', color: 'green' }],
    line: 5,
    vars: { n, ret: n },
    caption: `返回 ${n}`,
    title: `结束：返回 ${n}`,
    text: '时间 O(1)，空间 O(1)。',
    tone: 'success'
  });
  return frames;
}

const fib = new Array(n + 1).fill('?');
fib[0] = 0;
fib[1] = 1;
let older = 0, previous = 1;

const makeRow = (cur, oIdx, pIdx, hiCur) => ({
  label: 'F[i]',
  cells: fib.map((v, i) => {
    if (i === cur && hiCur) return { v, cls: 'answer' };
    if (i === pIdx) return { v, cls: 'active' };
    if (i === oIdx) return { v, cls: 'compare' };
    if (v === '?') return { v: '?', cls: 'placeholder' };
    return { v, cls: 'dim' };
  }),
  pointers: [
    ...(oIdx >= 0 ? [{ idx: oIdx, label: 'older', pos: 'bottom', color: 'orange' }] : []),
    ...(pIdx >= 0 ? [{ idx: pIdx, label: 'prev', pos: 'top', color: 'blue' }] : []),
    ...(cur >= 0 && hiCur ? [{ idx: cur, label: `i=${cur}`, pos: 'top', color: 'green' }] : [])
  ],
  boxes: []
});

frames.push({
  rows: [makeRow(-1, 0, 1, false)],
  lines: [6, 7],
  vars: { n, older, previous, MOD },
  caption: '只维护两个滚动变量 older=F(0)=0 与 previous=F(1)=1',
  title: '初始化滚动变量',
  text: '算 `F(i)` 只依赖前两项，不需要开整个 DP 数组，空间降为 O(1)。'
});

for (let i = 2; i <= n; i++) {
  const current = (older + previous) % MOD;
  fib[i] = current;
  frames.push({
    rows: [makeRow(i, i - 2, i - 1, true)],
    line: 9,
    vars: { i, older, previous, current },
    caption: `current = (${older} + ${previous}) % MOD = ${current}`,
    title: `计算 F(${i}) = ${current}`,
    text: `第 9 行相加并取模 \`1000000007\`，防止大数 \`int\` 溢出。`
  });
  older = previous;
  previous = current;
  if (i < n) {
    frames.push({
      rows: [makeRow(-1, i - 1, i, false)],
      lines: [10, 11],
      vars: { i, older, previous },
      caption: `窗口右移：older = ${older}，previous = ${previous}`,
      title: `滚动更新（准备算 F(${i + 1})）`,
      text: '丢弃更早的一项，把 `older` 和 `previous` 同步向右推一格。'
    });
  }
}

frames.push({
  rows: [makeRow(n, -1, -1, true)],
  line: 13,
  vars: { n, ret: previous },
  caption: `循环结束，返回 previous = F(${n}) = ${previous}`,
  title: `结束：F(${n}) = ${previous}`,
  text: '时间 O(n)，额外空间 O(1)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const n = Number(String(text).trim());
if (!Number.isInteger(n) || n < 0 || n > 12) {
  throw new Error('请输入 0~12 的整数 n（为了动画格子清晰，上限 12）');
}
return { n };
"""

SPEC = {
    "id": "LCR126",
    "title": "LCR 126 斐波那契数（滚动双变量 + 取模）",
    "code": CODE,
    "input_label": "选 n：",
    "custom_placeholder": "输入整数 n（0~12），如：6",
    "legend": LEGEND,
    "cases": [
        {"label": "n = 6（→ 8）", "input": {"n": 6}, "customText": "6"},
        {"label": "n = 10（→ 55）", "input": {"n": 10}, "customText": "10"},
        {"label": "边界 n = 0（→ 0）", "input": {"n": 0}, "customText": "0"},
        {"label": "边界 n = 1（→ 1）", "input": {"n": 1}, "customText": "1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
