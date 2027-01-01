from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR134.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "当前检查的二进制最低位"},
    {"type": "fill", "color": "green", "text": "位为 1：将当前 x 乘入 result"},
    {"type": "fill", "color": "slate", "text": "位为 0：跳过乘法，仅平方底数 x"},
]

GENERATOR_JS = r"""
let x = input.x;
const origX = x;
const origN = input.n;
let exp = Math.abs(origN);
const fmt = v => Number.isFinite(v) ? (Math.abs(v) >= 1e5 || (Math.abs(v) > 0 && Math.abs(v) < 1e-4) ? v.toExponential(3) : String(Math.round(v * 1e6) / 1e6)) : String(v);
const frames = [];

if (origN === 0) {
  frames.push({
    array: [{ v: 0, cls: 'active' }],
    arrayLabel: 'exp',
    lines: [7, 12, 13],
    vars: { x: fmt(x), n: 0, result: 1 },
    caption: 'exponent == 0，不进入 while 循环',
    title: '边界：n = 0',
    text: '任何非零数的 0 次幂都返回初始值 `result = 1.0`。'
  });
  frames.push({
    array: [{ v: 1, cls: 'answer' }],
    arrayLabel: 'return',
    line: 18,
    vars: { ret: 1 },
    caption: '返回 result = 1',
    title: '结束：返回 1',
    text: '时间 O(1)，空间 O(1)。',
    tone: 'success'
  });
  return frames;
}

if (origN < 0) {
  x = 1.0 / x;
  frames.push({
    array: exp.toString(2).split('').map(b => ({ v: b, cls: '' })),
    arrayLabel: 'exp₂',
    lines: [7, 8, 9, 10],
    vars: { origX: fmt(origX), n: origN, 'new x': fmt(x), exponent: exp },
    caption: `n=${origN} < 0：底数取倒数 x = 1/${fmt(origX)} = ${fmt(x)}，指数转正为 ${exp}`,
    title: '负指数预处理（转用 long long）',
    text: '代码先用 `long long exponent = n` 再取反，可安全处理 `INT_MIN` 避免溢出。'
  });
}

const bits = exp.toString(2).split('');
const states = bits.map(() => '');
let result = 1.0;

frames.push({
  array: bits.map(b => ({ v: b, cls: b === '1' ? 'active' : 'dim' })),
  arrayLabel: 'exp₂',
  pointers: [{ idx: bits.length - 1, label: '最低位', pos: 'top', color: 'blue' }],
  line: 12,
  vars: { x: fmt(x), exponent: exp, result: fmt(result) },
  caption: `指数 ${exp} 的二进制为 ${bits.join('')}，从右往左逐位推进`,
  title: '初始化快速幂',
  text: '每次右移相当于把底数平方（`x *= x`）；仅当最低位为 `1` 时把当前底数乘进 `result`。'
});

let curIdx = bits.length - 1;
while (exp > 0) {
  const odd = (exp & 1) === 1;
  const oldRes = result;
  const oldX = x;
  if (odd) {
    result *= x;
    states[curIdx] = 'answer';
  } else {
    states[curIdx] = 'dim';
  }
  frames.push({
    array: bits.map((b, i) => ({
      v: b,
      cls: i === curIdx ? (odd ? 'answer' : 'compare') : (states[i] || '')
    })),
    arrayLabel: 'exp₂',
    pointers: [{ idx: curIdx, label: odd ? '&1==1 乘' : '&1==0 跳', pos: 'top', color: odd ? 'green' : 'blue' }],
    lines: odd ? [14, 15, 16] : [15, 16],
    vars: {
      exponent: exp,
      x: fmt(oldX),
      result: odd ? `${fmt(oldRes)}×${fmt(oldX)}=${fmt(result)}` : fmt(result),
      nextX: fmt(oldX * oldX)
    },
    caption: odd
      ? `最低位是 1：result = ${fmt(oldRes)} × ${fmt(oldX)} = ${fmt(result)}；随后 x 平方为 ${fmt(oldX * oldX)}，指数右移`
      : `最低位是 0：跳过乘法；x 平方为 ${fmt(oldX * oldX)}，指数右移`,
    title: odd ? `位 1：乘入 ${fmt(oldX)}` : '位 0：跳过乘法',
    text: `剩余指数 \`${exp} >> 1 = ${exp >> 1}\`。`
  });
  x *= x;
  exp = exp >> 1;
  curIdx--;
}

frames.push({
  array: bits.map(b => ({ v: b, cls: b === '1' ? 'answer' : 'dim' })),
  arrayLabel: 'exp₂',
  line: 18,
  vars: { x: fmt(origX), n: origN, ret: fmt(result) },
  caption: `exponent 归零，返回 result = ${fmt(result)}`,
  title: `结束：myPow(${fmt(origX)}, ${origN}) = ${fmt(result)}`,
  text: '二进制快速幂时间复杂度 O(log |n|)，额外空间 O(1)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (parts.length !== 2 || !Number.isFinite(parts[0]) || !Number.isInteger(parts[1])) {
  throw new Error('请输入 x 和整数 n，如：2 10 或 2 -3');
}
if (parts[0] === 0 && parts[1] < 0) throw new Error('底数为 0 时指数不能为负');
if (Math.abs(parts[1]) > 20) throw new Error('为便于观察，|n| 请不超过 20');
return { x: parts[0], n: parts[1] };
"""

SPEC = {
    "id": "LCR134",
    "title": "LCR 134 Pow(x, n)（二进制快速幂）",
    "code": CODE,
    "input_label": "选案例：",
    "custom_placeholder": "x n，如：2 10 或 2 -3",
    "legend": LEGEND,
    "cases": [
        {"label": "2¹⁰ = 1024", "input": {"x": 2, "n": 10}, "customText": "2 10"},
        {"label": "2⁻³ = 0.125", "input": {"x": 2, "n": -3}, "customText": "2 -3"},
        {"label": "1.5⁵ = 7.59375", "input": {"x": 1.5, "n": 5}, "customText": "1.5 5"},
        {"label": "边界 3⁰ = 1", "input": {"x": 3, "n": 0}, "customText": "3 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
