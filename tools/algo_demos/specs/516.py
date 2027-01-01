from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/516.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "left（倒序枚举左端点）"},
    {"type": "badge", "color": "orange", "text": "right（正序枚举右端点）"},
    {"type": "fill", "color": "green", "text": "一维压缩 DP 表 length[]"},
]

GENERATOR_JS = r"""
const s = input.s;
const n = s.length;
const dp = new Array(n).fill(0);
const frames = [];

frames.push({
  rows: [
    { label: 's', cells: s.split('') },
    { label: 'length', cells: dp.slice() }
  ],
  line: 9,
  vars: { n, s },
  caption: '一维压缩：left 从 n-1 倒序到 0；inside 暂存左下角旧值 dp[left+1][right-1]',
  title: `最长回文子序列："${s}"`,
  text: '两端字符相等 → `inside + 2`；不等 → `max(below, length[right - 1])`。'
});

for (let left = n - 1; left >= 0; left--) {
  dp[left] = 1;
  let inside = 0;
  frames.push({
    rows: [
      { label: 's', cells: s.split('').map((c, i) => ({ v: c, cls: i === left ? 'active' : '' })), pointers: [{ idx: left, label: `L=${left}`, pos: 'top', color: 'blue' }] },
      { label: 'length', cells: dp.map((v, i) => ({ v, cls: i === left ? 'answer' : (i > left ? 'dim' : '') })) }
    ],
    lines: [11, 12],
    vars: { left, 's[left]': s[left], inside: 0 },
    caption: `初始化单字符 length[${left}] = 1，inside = 0`,
    title: `固定左端 left=${left} ('${s[left]}')`,
    text: '单个字符本身就是长度为 1 的回文子序列。'
  });
  for (let right = left + 1; right < n; right++) {
    const below = dp[right];
    const eq = s[left] === s[right];
    if (eq) dp[right] = inside + 2;
    else dp[right] = Math.max(below, dp[right - 1]);
    frames.push({
      rows: [
        { label: 's', cells: s.split('').map((c, i) => ({ v: c, cls: (i === left || i === right) ? 'compare' : '' })), pointers: [{ idx: left, label: `L=${left}`, pos: 'top', color: 'blue' }, { idx: right, label: `R=${right}`, pos: 'bottom', color: 'orange' }] },
        { label: 'length', cells: dp.map((v, i) => ({ v, cls: i === right ? 'compare' : (i >= left && i < right ? 'answer' : '') })) }
      ],
      line: eq ? 16 : 18,
      vars: { left, right, eq, below, inside, 'dp[R]': dp[right] },
      caption: eq
        ? `'${s[left]}' == '${s[right]}'：length[${right}] = inside(${inside}) + 2 = ${dp[right]}`
        : `'${s[left]}' != '${s[right]}'：length[${right}] = max(below=${below}, left=${dp[right - 1]}) = ${dp[right]}`,
      title: `区间 [${left}, ${right}] → ${dp[right]}`,
      text: `随后把 \`below=${below}\` 存给 \`inside\`，供下一个 \`right+1\` 使用。`
    });
    inside = below;
  }
}

frames.push({
  rows: [
    { label: 's', cells: s.split('') },
    { label: 'length', cells: dp.map((v, i) => ({ v, cls: i === n - 1 ? 'answer' : 'dim' })) }
  ],
  line: 23,
  vars: { answer: dp[n - 1] },
  caption: `返回 length[${n - 1}] = ${dp[n - 1]}`,
  title: `结束：最长回文子序列长度 = ${dp[n - 1]}`,
  text: '通过 `inside` 滚动保存被覆盖的对角值，空间压缩到 **O(n)**。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!s.length || s.length > 6) throw new Error('请输入 1~6 个字符，如：bbbab');
return { s };
"""

SPEC = {
    "id": "516",
    "title": "力扣 516 最长回文子序列（一维滚动 DP）",
    "code": CODE,
    "input_label": "选字符串：",
    "custom_placeholder": "1~6 个字符，如：bbbab",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 bbbab → 4", "input": {"s": "bbbab"}, "customText": "bbbab"},
        {"label": "示例 cbbd → 2", "input": {"s": "cbbd"}, "customText": "cbbd"},
        {"label": "本身回文 aba → 3", "input": {"s": "aba"}, "customText": "aba"},
        {"label": "单字符 a → 1", "input": {"s": "a"}, "customText": "a"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
