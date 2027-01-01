from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/312.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "区间端点 left / right（边界哨兵不戳破）"},
    {"type": "fill", "color": "orange", "text": "枚举最后戳破的 last"},
    {"type": "fill", "color": "green", "text": "最终最优解 best[0][n+1]"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const n = nums.length;
const val = [1, ...nums, 1];
const best = Array.from({ length: n + 2 }, () => new Array(n + 2).fill(0));
const frames = [];

frames.push({
  array: val.map((v, i) => ({ v, cls: (i === 0 || i === n + 1) ? 'dim' : 'answer' })),
  arrayLabel: 'value',
  line: 11,
  vars: { n, padded: `[${val.join(',')}]` },
  caption: '两端各补哨兵 1；逆向思考：枚举开区间 (left, right) 内“最后一个戳破”的 last',
  title: '区间 DP：补边界哨兵 1',
  text: '因为 `last` 是最后戳破的，戳破它时左右相邻恰好就是固定不变的 `left` 和 `right`，子问题 `(left, last)` 与 `(last, right)` 互不干扰！'
});

for (let width = 2; width <= n + 1; width++) {
  for (let left = 0; left + width <= n + 1; left++) {
    const right = left + width;
    let pickLast = left + 1;
    for (let last = left + 1; last < right; last++) {
      const reward = val[left] * val[last] * val[right];
      const cand = best[left][last] + best[last][right] + reward;
      if (cand > best[left][right]) {
        best[left][right] = cand;
        pickLast = last;
      }
    }
    frames.push({
      array: val.map((v, idx) => ({
        v,
        cls: idx === pickLast ? 'compare' : ((idx === left || idx === right) ? 'active' : (idx > left && idx < right ? 'answer' : 'dim'))
      })),
      arrayLabel: 'value',
      boxes: [{ from: left, to: right, color: 'blue', style: 'dashed', label: `(${left},${right})` }],
      pointers: [{ idx: pickLast, label: `last=${pickLast}`, pos: 'bottom', color: 'orange' }],
      lines: [16, 17, 18],
      vars: { width, interval: `(${left},${right})`, bestLast: pickLast, 'best[l][r]': best[left][right] },
      caption: `区间 (${left},${right}) 最优 = ${best[left][right]}（最后戳破下标 ${pickLast}，值 ${val[pickLast]}）`,
      title: `算出 best[${left}][${right}] = ${best[left][right]}`,
      text: `枚举 \`last ∈ (${left}, ${right})\` 后，选 \`last=${pickLast}\` 得分最高：\`best[${left}][${pickLast}] + best[${pickLast}][${right}] + ${val[left]}×${val[pickLast]}×${val[right]} = ${best[left][right]}\`。`
    });
  }
}

frames.push({
  array: val.map((v, idx) => ({ v, cls: (idx === 0 || idx === n + 1) ? 'dim' : 'answer' })),
  arrayLabel: 'value',
  line: 22,
  vars: { maxCoins: best[0][n + 1] },
  caption: `返回 best[0][${n + 1}] = ${best[0][n + 1]}`,
  title: `结束：最大硬币数 = ${best[0][n + 1]}`,
  text: '按区间宽度从小到大填表，时间 O(n³)、空间 O(n²)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 5 || nums.some(x => !Number.isInteger(x) || x < 0 || x > 20)) {
  throw new Error('请输入 1~5 个 0~20 的整数，如：3 1 5 8');
}
return { nums };
"""

SPEC = {
    "id": "312",
    "title": "力扣 312 戳气球（区间 DP 逆向枚举 last）",
    "code": CODE,
    "input_label": "选气球：",
    "custom_placeholder": "1~5 个整数，如：3 1 5 8",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 [3,1,5,8] → 167", "input": {"nums": [3, 1, 5, 8]}, "customText": "3 1 5 8"},
        {"label": "双气球 [1,5] → 10", "input": {"nums": [1, 5]}, "customText": "1 5"},
        {"label": "三气球 [3,1,5] → 35", "input": {"nums": [3, 1, 5]}, "customText": "3 1 5"},
        {"label": "单气球 [7] → 7", "input": {"nums": [7]}, "customText": "7"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
