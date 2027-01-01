from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/43.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "i（num1 当前位）"},
    {"type": "badge", "color": "orange", "text": "j（num2 当前位）"},
    {"type": "fill", "color": "orange", "text": "本轮累加/进位的位置"},
    {"type": "fill", "color": "green", "text": "最终结果数字"},
]

GENERATOR_JS = r"""
const a = input.num1, b = input.num2;
const m = a.length, n = b.length;
const digits = new Array(m + n).fill(0);
const frames = [];

const makeRows = (i, j, focusPos, done) => [
  {
    label: 'num1',
    cells: a.split('').map((c, k) => ({ v: c, cls: k === i ? 'active' : '' })),
    pointers: i >= 0 ? [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'num2',
    cells: b.split('').map((c, k) => ({ v: c, cls: k === j ? 'compare' : '' })),
    pointers: j >= 0 ? [{ idx: j, label: `j=${j}`, pos: 'top', color: 'orange' }] : []
  },
  {
    label: 'digits',
    cells: digits.map((v, k) => ({
      v,
      cls: done ? (v === 0 && k < firstNonZero(digits) ? 'dim' : 'answer') : (k === focusPos ? 'compare' : (v > 0 ? 'answer' : ''))
    })),
    pointers: focusPos >= 0 ? [{ idx: focusPos, label: `pos=${focusPos}`, pos: 'bottom', color: 'orange' }] : []
  }
];
const firstNonZero = arr => {
  const idx = arr.findIndex(x => x !== 0);
  return idx === -1 ? arr.length - 1 : idx;
};

frames.push({
  rows: makeRows(-1, -1, -1, false),
  line: 9,
  vars: { m, n, len: m + n },
  caption: `申请长度 m+n=${m + n} 的 digits 数组；先累加乘积，再统一处理进位`,
  title: `竖式乘法：${a} × ${b}`,
  text: '核心规律：`num1[i]` 与 `num2[j]` 的乘积固定落在下标 **`i + j + 1`**，最后从右向左统一进位。'
});

for (let i = m - 1; i >= 0; i--) {
  const first = Number(a[i]);
  for (let j = n - 1; j >= 0; j--) {
    const second = Number(b[j]);
    const pos = i + j + 1;
    digits[pos] += first * second;
    frames.push({
      rows: makeRows(i, j, pos, false),
      line: 14,
      vars: { i, j, prod: `${first}×${second}=${first * second}`, pos, 'digits[pos]': digits[pos] },
      caption: `${first}×${second}=${first * second} 累加到 digits[${i}+${j}+1]=digits[${pos}] → ${digits[pos]}`,
      title: `累加 num1[${i}] × num2[${j}]`,
      text: `暂不处理进位，直接把 \`${first * second}\` 加到 \`digits[${pos}]\`。`
    });
  }
}

for (let pos = m + n - 1; pos > 0; pos--) {
  if (digits[pos] >= 10) {
    const carry = Math.floor(digits[pos] / 10);
    const rem = digits[pos] % 10;
    digits[pos - 1] += carry;
    digits[pos] = rem;
    frames.push({
      rows: makeRows(-1, -1, pos, false),
      lines: [18, 19],
      vars: { pos, carry, remain: rem },
      caption: `digits[${pos}] 进位 +${carry} 到下标 ${pos - 1}，保留 ${rem}`,
      title: `进位：pos=${pos} → 前一位 +${carry}`,
      text: `从右向左把 \`${carry}\` 加给 \`digits[${pos - 1}]\`，当前位留 \`${rem}\`。`
    });
  }
}

const out = digits.join('').replace(/^0+/, '') || '0';
frames.push({
  rows: makeRows(-1, -1, -1, true),
  line: 26,
  vars: { result: out },
  caption: `去掉前导零，返回 "${out}"`,
  title: `结束：${a} × ${b} = ${out}`,
  text: `全程不转整数，避免 64 位溢出；时间 O(mn)，空间 O(m+n)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s×*x,|]+/).filter(Boolean);
if (parts.length !== 2 || !/^\d+$/.test(parts[0]) || !/^\d+$/.test(parts[1])) {
  throw new Error('请输入两个非负整数，如：123 * 45');
}
if (parts[0].length > 4 || parts[1].length > 4) throw new Error('每位数字最多 4 位，便于逐步观察');
return { num1: parts[0], num2: parts[1] };
"""

SPEC = {
    "id": "43",
    "title": "力扣 43 字符串相乘（先累加后进位）",
    "code": CODE,
    "input_label": "选输入：",
    "custom_placeholder": "两非负整数，如：123 * 45",
    "legend": LEGEND,
    "cases": [
        {"label": "12 × 34 = 408", "input": {"num1": "12", "num2": "34"}, "customText": "12 * 34"},
        {"label": "123 × 45 = 5535", "input": {"num1": "123", "num2": "45"}, "customText": "123 * 45"},
        {"label": "含零 99 × 0 = 0", "input": {"num1": "99", "num2": "0"}, "customText": "99 * 0"},
        {"label": "进位连锁 99 × 9", "input": {"num1": "99", "num2": "9"}, "customText": "99 * 9"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
