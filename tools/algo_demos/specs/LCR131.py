from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR131.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "length（当前求解竹子长度）"},
    {"type": "badge", "color": "orange", "text": "first / rest（本次拆分点）"},
    {"type": "fill", "color": "green", "text": "已刷新最大值 best[length]"},
]

GENERATOR_JS = r"""
const n = input.n;
const best = new Array(n + 1).fill(0);
const frames = [];

const makeRow = (len, first, rest, improved) => ({
  label: 'best',
  cells: best.map((v, i) => {
    if (i === len) return { v, cls: improved ? 'answer' : 'active' };
    if (i === rest && rest >= 0) return { v, cls: 'compare' };
    if (i < len && i >= 2) return { v, cls: 'dim' };
    return { v, cls: i < 2 ? 'placeholder' : '' };
  }),
  pointers: [
    ...(len >= 0 ? [{ idx: len, label: `len=${len}`, pos: 'top', color: improved ? 'green' : 'blue' }] : []),
    ...(rest >= 0 ? [{ idx: rest, label: `rest=${rest}`, pos: 'bottom', color: 'orange' }] : [])
  ],
  boxes: []
});

frames.push({
  rows: [makeRow(-1, -1, -1, false)],
  line: 7,
  vars: { bamboo_len: n },
  caption: `初始化 best[0..${n}] = 0，从小长度到大长度枚举第一刀 first`,
  title: '初始化 DP 表 best',
  text: '`best[len]` 表示长度为 `len` 的竹子**至少切一刀**后的最大乘积；剩余段 `rest` 可以不切（取 `rest`），也可以继续切（取 `best[rest]`）。'
});

for (let length = 2; length <= n; length++) {
  let bestCut = '';
  for (let first = 1; first < length; first++) {
    const rest = length - first;
    const restValue = Math.max(rest, best[rest]);
    const candidate = first * restValue;
    const improved = candidate > best[length];
    if (improved) {
      best[length] = candidate;
      bestCut = restValue > rest ? `${first}×best[${rest}](${restValue})` : `${first}×${rest}`;
    }
    frames.push({
      rows: [makeRow(length, first, rest, improved)],
      lines: [9, 10, 11, 12, 13],
      vars: { length, first, rest, restValue, candidate, best: best[length] },
      caption: improved
        ? `len=${length} 切 ${first}+${rest}：${first}×max(${rest}, ${best[rest]})=${candidate}，刷新 best[${length}]=${candidate}`
        : `len=${length} 切 ${first}+${rest}：${first}×max(${rest}, ${best[rest]})=${candidate} ≤ ${best[length]}`,
      title: improved ? `更新 best[${length}] = ${candidate}` : `尝试 len=${length}, first=${first}`,
      text: improved
        ? `当前最优拆分：\`${bestCut} = ${candidate}\`。`
        : `不如当前最优 \`best[${length}] = ${best[length]}\`，保持不变。`
    });
  }
}

frames.push({
  rows: [makeRow(n, -1, -1, true)],
  line: 16,
  vars: { bamboo_len: n, ret: best[n] },
  caption: `全部长度计算完毕，返回 best[${n}] = ${best[n]}`,
  title: `结束：最大乘积 ${best[n]}`,
  text: '两层循环，时间复杂度 O(n²)，DP 数组空间 O(n)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const n = Number(String(text).trim());
if (!Number.isInteger(n) || n < 2 || n > 10) {
  throw new Error('请输入 2~10 的整数 bamboo_len（如：6）');
}
return { n };
"""

SPEC = {
    "id": "LCR131",
    "title": "LCR 131 砍竹子 I（动态规划枚举第一刀）",
    "code": CODE,
    "input_label": "选长度：",
    "custom_placeholder": "输入竹子长度（2~10），如：6",
    "legend": LEGEND,
    "cases": [
        {"label": "len = 6（→ 9）", "input": {"n": 6}, "customText": "6"},
        {"label": "len = 8（→ 18）", "input": {"n": 8}, "customText": "8"},
        {"label": "len = 4（→ 4）", "input": {"n": 4}, "customText": "4"},
        {"label": "最小 len = 2（→ 1）", "input": {"n": 2}, "customText": "2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
