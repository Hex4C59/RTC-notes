from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR127.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "orange", "text": "twoBack（跳 2 格前的方案数）"},
    {"type": "badge", "color": "blue", "text": "oneBack（跳 1 格前的方案数）"},
    {"type": "fill", "color": "green", "text": "当前格 current = (twoBack + oneBack) % MOD"},
]

GENERATOR_JS = r"""
const num = input.num;
const MOD = 1000000007;
const frames = [];

if (num === 0) {
  frames.push({
    array: [{ v: 1, cls: 'active' }],
    arrayLabel: 'ways',
    pointers: [{ idx: 0, label: 'num=0', pos: 'top', color: 'blue' }],
    line: 5,
    vars: { num: 0, ret: 1 },
    caption: 'num=0 时原地不动算 1 种方式，直接返回 1',
    title: '边界：num = 0',
    text: '第 5 行返回 `1`（与 `LCR 126` 斐波那契 `F(0)=0` 的区别就在于初值）。'
  });
  frames.push({
    array: [{ v: 1, cls: 'answer' }],
    arrayLabel: 'return',
    line: 5,
    vars: { num: 0, ret: 1 },
    caption: '返回 1',
    title: '结束：1 种方式',
    text: '时间 O(1)，空间 O(1)。',
    tone: 'success'
  });
  return frames;
}

const ways = new Array(num + 1).fill('?');
ways[0] = 1;
ways[1] = 1;
let twoBack = 1, oneBack = 1;

const makeRow = (cur, tIdx, oIdx, hiCur) => ({
  label: 'ways',
  cells: ways.map((v, i) => {
    if (i === cur && hiCur) return { v, cls: 'answer' };
    if (i === oIdx) return { v, cls: 'active' };
    if (i === tIdx) return { v, cls: 'compare' };
    if (v === '?') return { v: '?', cls: 'placeholder' };
    return { v, cls: 'dim' };
  }),
  pointers: [
    ...(tIdx >= 0 ? [{ idx: tIdx, label: 'twoBack', pos: 'bottom', color: 'orange' }] : []),
    ...(oIdx >= 0 ? [{ idx: oIdx, label: 'oneBack', pos: 'top', color: 'blue' }] : []),
    ...(cur >= 0 && hiCur ? [{ idx: cur, label: `pos=${cur}`, pos: 'top', color: 'green' }] : [])
  ],
  boxes: []
});

frames.push({
  rows: [makeRow(-1, 0, 1, false)],
  lines: [6, 7],
  vars: { num, twoBack, oneBack },
  caption: '初值：第 0 格 1 种，第 1 格 1 种（与斐波那契不同，twoBack=1, oneBack=1）',
  title: '初始化滚动状态',
  text: '到达第 `p` 格只有两种最后一步：从 `p-1` 跳 1 格，或从 `p-2` 跳 2 格。'
});

for (let p = 2; p <= num; p++) {
  const current = (twoBack + oneBack) % MOD;
  ways[p] = current;
  frames.push({
    rows: [makeRow(p, p - 2, p - 1, true)],
    line: 9,
    vars: { position: p, twoBack, oneBack, current },
    caption: `ways[${p}] = (${twoBack} + ${oneBack}) % MOD = ${current}`,
    title: `计算第 ${p} 格：${current} 种`,
    text: `合并从 \`${p - 2}\` 与 \`${p - 1}\` 到达 \`${p}\` 的方案数。`
  });
  twoBack = oneBack;
  oneBack = current;
  if (p < num) {
    frames.push({
      rows: [makeRow(-1, p - 1, p, false)],
      lines: [10, 11],
      vars: { position: p, twoBack, oneBack },
      caption: `滚动更新：twoBack = ${twoBack}，oneBack = ${oneBack}`,
      title: `滚动推进到第 ${p + 1} 格`,
      text: '只保留最近两格的结果。'
    });
  }
}

frames.push({
  rows: [makeRow(num, -1, -1, true)],
  line: 13,
  vars: { num, ret: oneBack },
  caption: `循环结束，返回 oneBack = ${oneBack}`,
  title: `结束：共 ${oneBack} 种跳法`,
  text: '时间 O(num)，额外空间 O(1)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const num = Number(String(text).trim());
if (!Number.isInteger(num) || num < 0 || num > 12) {
  throw new Error('请输入 0~12 的整数 num');
}
return { num };
"""

SPEC = {
    "id": "LCR127",
    "title": "LCR 127 跳跃训练（爬楼梯滚动双变量）",
    "code": CODE,
    "input_label": "选格数：",
    "custom_placeholder": "输入整数 num（0~12），如：5",
    "legend": LEGEND,
    "cases": [
        {"label": "num = 5（→ 8）", "input": {"num": 5}, "customText": "5"},
        {"label": "num = 7（→ 21）", "input": {"num": 7}, "customText": "7"},
        {"label": "边界 num = 0（→ 1）", "input": {"num": 0}, "customText": "0"},
        {"label": "边界 num = 1（→ 1）", "input": {"num": 1}, "customText": "1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
