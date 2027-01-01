from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/374.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "blue", "text": "当前搜索区间 [low, high]"},
    {"type": "fill", "color": "orange", "text": "本轮猜测 middle"},
    {"type": "fill", "color": "green", "text": "猜中目标 pick"},
]

GENERATOR_JS = r"""
const n = input.n, pick = input.pick;
const arr = Array.from({ length: n }, (_, i) => i + 1);
let low = 1, high = n;
const frames = [];

frames.push({
  array: arr.map(v => ({ v, cls: '' })),
  arrayLabel: '1..n',
  boxes: [{ from: 0, to: n - 1, color: 'blue', style: 'dashed', label: `[1,${n}]` }],
  lines: [4, 5],
  vars: { n, low, high, secret: '?' },
  caption: `闭区间二分 [1, ${n}]，每次问 guess(middle) 排除一半`,
  title: `开始猜数字（范围 1..${n}）`,
  text: '`guess(m) < 0` 表示猜大了（答案更小，缩右边界 `high = m - 1`）；`> 0` 表示猜小了（缩左边界 `low = m + 1`）。'
});

while (low <= high) {
  const mid = low + Math.floor((high - low) / 2);
  const reply = pick < mid ? -1 : (pick > mid ? 1 : 0);
  if (reply === 0) {
    frames.push({
      array: arr.map(v => ({ v, cls: v === mid ? 'answer' : 'dim' })),
      arrayLabel: '1..n',
      pointers: [{ idx: mid - 1, label: `mid=${mid}`, pos: 'top', color: 'green' }],
      line: 9,
      vars: { low, high, middle: mid, reply: '0(猜中)' },
      caption: `guess(${mid}) == 0，命中答案 ${mid}！`,
      title: `结束：猜中数字 ${mid}`,
      text: `只需 O(log n) 次调用即可找到答案。`,
      tone: 'success'
    });
    return frames;
  }
  frames.push({
    array: arr.map(v => ({ v, cls: v === mid ? 'compare' : (v < low || v > high ? 'dim' : '') })),
    arrayLabel: '1..n',
    boxes: [{ from: low - 1, to: high - 1, color: 'blue', style: 'dashed', label: `[${low},${high}]` }],
    pointers: [{ idx: mid - 1, label: `mid=${mid}`, pos: 'top', color: 'orange' }],
    line: reply < 0 ? 11 : 13,
    vars: { low, high, middle: mid, reply: reply < 0 ? '-1(猜大了)' : '+1(猜小了)' },
    caption: reply < 0
      ? `guess(${mid}) = -1（太大），令 high = ${mid - 1}`
      : `guess(${mid}) = +1（太小），令 low = ${mid + 1}`,
    title: `猜 ${mid} → ${reply < 0 ? '猜大了，往左找' : '猜小了，往右找'}`,
    text: `注意中点写作 \`low + (high - low) / 2\`，防止 \`low + high\` 在大整数范围下溢出。`
  });
  if (reply < 0) high = mid - 1;
  else low = mid + 1;
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,|]+/).filter(Boolean).map(Number);
if (parts.length !== 2 || !Number.isInteger(parts[0]) || !Number.isInteger(parts[1])) {
  throw new Error('格式：n | pick，如：10 | 6');
}
const [n, pick] = parts;
if (n < 1 || n > 12 || pick < 1 || pick > n) throw new Error('请满足 1 <= pick <= n <= 12');
return { n, pick };
"""

SPEC = {
    "id": "374",
    "title": "力扣 374 猜数字大小（防溢出二分）",
    "code": CODE,
    "input_label": "选范围：",
    "custom_placeholder": "n | pick（1≤pick≤n≤12），如：10 | 6",
    "legend": LEGEND,
    "cases": [
        {"label": "n=10, pick=6", "input": {"n": 10, "pick": 6}, "customText": "10 | 6"},
        {"label": "最小边界 pick=1", "input": {"n": 10, "pick": 1}, "customText": "10 | 1"},
        {"label": "最大边界 pick=10", "input": {"n": 10, "pick": 10}, "customText": "10 | 10"},
        {"label": "单数边界 n=1, pick=1", "input": {"n": 1, "pick": 1}, "customText": "1 | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
