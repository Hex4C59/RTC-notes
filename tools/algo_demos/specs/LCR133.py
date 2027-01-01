from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR133.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前数字 n 的二进制位（1）"},
    {"type": "fill", "color": "orange", "text": "本轮会被清零的最低位 1"},
    {"type": "fill", "color": "green", "text": "n & (n - 1) 结果中的剩余 1"},
]

GENERATOR_JS = r"""
let n = input.n >>> 0;
const orig = n;
const width = Math.max(4, orig.toString(2).length);
const toBits = v => (v >>> 0).toString(2).padStart(width, '0').split('');
const frames = [];

const findLowBit = v => {
  if (v === 0) return -1;
  const bits = toBits(v);
  for (let i = bits.length - 1; i >= 0; i--) if (bits[i] === '1') return i;
  return -1;
};

if (n === 0) {
  frames.push({
    array: toBits(0).map(b => ({ v: b, cls: 'dim' })),
    arrayLabel: 'n',
    line: 7,
    vars: { n: 0, count: 0 },
    caption: 'n == 0，循环条件不成立，直接跳过',
    title: '边界：n = 0',
    text: '二进制中没有 `1`，不进入 `while (n != 0)`。'
  });
  frames.push({
    array: toBits(0).map(b => ({ v: b, cls: 'answer' })),
    arrayLabel: 'return',
    line: 11,
    vars: { ret: 0 },
    caption: '返回 count = 0',
    title: '结束：0 个 1',
    text: '时间 O(k)，其中 k 为二进制中 1 的个数，这里 k = 0。',
    tone: 'success'
  });
  return frames;
}

frames.push({
  array: toBits(n).map(b => ({ v: b, cls: b === '1' ? 'active' : 'dim' })),
  arrayLabel: 'n',
  line: 6,
  vars: { n, binary: '0b' + n.toString(2), count: 0 },
  caption: `核心技巧：n & (n - 1) 每次恰好抹掉最右侧的一个 1`,
  title: `初始化：n = ${n}`,
  text: '有多少个 `1` 就循环多少次，不必把 32 位全部扫一遍。'
});

let count = 0;
while (n !== 0) {
  const prev = n;
  const prevMinus1 = (n - 1) >>> 0;
  const next = (prev & prevMinus1) >>> 0;
  const lowIdx = findLowBit(prev);
  count++;
  frames.push({
    rows: [
      {
        label: 'n',
        cells: toBits(prev).map((b, i) => ({ v: b, cls: i === lowIdx ? 'compare' : (b === '1' ? 'active' : 'dim') })),
        pointers: [{ idx: lowIdx, label: '最低1', pos: 'top', color: 'orange' }],
        boxes: []
      },
      {
        label: 'n-1',
        cells: toBits(prevMinus1).map((b, i) => ({ v: b, cls: i >= lowIdx ? 'compare' : 'dim' })),
        pointers: [],
        boxes: []
      },
      {
        label: 'n&(n-1)',
        cells: toBits(next).map((b, i) => ({ v: b, cls: i === lowIdx ? 'placeholder' : (b === '1' ? 'answer' : 'dim') })),
        pointers: [{ idx: lowIdx, label: '已清0', pos: 'bottom', color: 'green' }],
        boxes: []
      }
    ],
    lines: [8, 9],
    vars: { round: count, prev, 'n-1': prevMinus1, next, count },
    caption: `第 ${count} 轮：${prev} & ${prevMinus1} = ${next}（最低位 1 已清零），count = ${count}`,
    title: `清零第 ${count} 个 1`,
    text: `\`n - 1\` 会借位把最右侧的 \`1\` 变成 \`0\`、它右边的 \`0\` 全变成 \`1\`，按位与后正好只消掉这一个 \`1\`。`
  });
  n = next;
}

frames.push({
  array: toBits(0).map(b => ({ v: b, cls: 'answer' })),
  arrayLabel: 'n',
  line: 11,
  vars: { orig, ret: count },
  caption: `n 变为 0，循环结束，共清掉 ${count} 个 1`,
  title: `结束：hammingWeight(${orig}) = ${count}`,
  text: `仅执行 \`${count}\` 次循环，时间 O(k)，空间 O(1)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
let n;
if (/^0b[01]+$/i.test(s)) n = parseInt(s.slice(2), 2);
else n = Number(s);
if (!Number.isInteger(n) || n < 0 || n > 65535) {
  throw new Error('请输入 0~65535 的非负整数（或 0b 二进制），如：11 或 0b1011');
}
return { n };
"""

SPEC = {
    "id": "LCR133",
    "title": "LCR 133 位 1 的个数（n & (n - 1) 消最低位 1）",
    "code": CODE,
    "input_label": "选数值：",
    "custom_placeholder": "非负整数或 0b 二进制，如：11",
    "legend": LEGEND,
    "cases": [
        {"label": "11 (1011₂ → 3)", "input": {"n": 11}, "customText": "11"},
        {"label": "42 (101010₂ → 3)", "input": {"n": 42}, "customText": "42"},
        {"label": "128 (2⁷ → 1)", "input": {"n": 128}, "customText": "128"},
        {"label": "边界 0 (→ 0)", "input": {"n": 0}, "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
