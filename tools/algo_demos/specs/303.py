from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/303.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "已算好的前缀和 / 目标查询区间"},
    {"type": "badge", "color": "blue", "text": "left（减 prefix[left]）"},
    {"type": "badge", "color": "orange", "text": "right+1（取 prefix[right+1]）"},
]

GENERATOR_JS = r"""
const nums = input.nums, l = input.left, r = input.right;
const prefix = new Array(nums.length + 1).fill(0);
const frames = [];

frames.push({
  rows: [
    { label: 'nums', cells: nums.slice() },
    { label: 'prefix', cells: prefix.slice() }
  ],
  line: 7,
  vars: { size: nums.length, prefixSize: nums.length + 1 },
  caption: 'prefix 长度为 n+1，prefix[0] = 0（哨兵，让 left=0 时不用特判）',
  title: '初始化前缀和数组 prefix',
  text: '`prefix[k]` 表示原数组前 `k` 个元素 `nums[0..k-1]` 之和，构建后任意区间和只需一次减法 **O(1)**。'
});

for (let i = 0; i < nums.length; i++) {
  prefix[i + 1] = prefix[i] + nums[i];
  frames.push({
    rows: [
      { label: 'nums', cells: nums.map((v, k) => ({ v, cls: k === i ? 'active' : '' })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }] },
      { label: 'prefix', cells: prefix.map((v, k) => ({ v, cls: k === i + 1 ? 'compare' : (k <= i ? 'answer' : '') })), pointers: [{ idx: i + 1, label: `${i + 1}`, pos: 'bottom', color: 'orange' }] }
    ],
    line: 9,
    vars: { i, 'prefix[i]': prefix[i], 'nums[i]': nums[i], 'prefix[i+1]': prefix[i + 1] },
    caption: `prefix[${i + 1}] = ${prefix[i]} + (${nums[i]}) = ${prefix[i + 1]}`,
    title: `计算 prefix[${i + 1}]`,
    text: `累加 \`nums[${i}] = ${nums[i]}\`，更新前 \`${i + 1}\` 项和。`
  });
}

const ans = prefix[r + 1] - prefix[l];
frames.push({
  rows: [
    {
      label: 'nums',
      cells: nums.map((v, k) => ({ v, cls: (k >= l && k <= r) ? 'answer' : 'dim' })),
      boxes: [{ from: l, to: r, color: 'green', style: 'solid', label: `[${l},${r}]` }]
    },
    {
      label: 'prefix',
      cells: prefix.map((v, k) => ({ v, cls: k === r + 1 ? 'compare' : (k === l ? 'active' : '') })),
      pointers: [
        { idx: l, label: `L=${l}`, pos: 'bottom', color: 'blue' },
        { idx: r + 1, label: `R+1=${r + 1}`, pos: 'top', color: 'orange' }
      ]
    }
  ],
  line: 12,
  vars: { left: l, right: r, 'prefix[r+1]': prefix[r + 1], 'prefix[l]': prefix[l], sum: ans },
  caption: `sumRange(${l}, ${r}) = prefix[${r + 1}] - prefix[${l}] = ${prefix[r + 1]} - (${prefix[l]}) = ${ans}`,
  title: `结束：区间和 = ${ans}`,
  text: `预处理 O(n)，之后每次查询只需一次减法 **O(1)**。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 3) throw new Error('格式：数组 | left | right，如：-2 0 3 -5 2 -1 | 2 | 5');
const nums = parts[0].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 8 || nums.some(x => !Number.isInteger(x))) throw new Error('数组需 1~8 个整数');
const left = Number(parts[1].trim()), right = Number(parts[2].trim());
if (!Number.isInteger(left) || !Number.isInteger(right) || left < 0 || right < left || right >= nums.length) {
  throw new Error('区间需满足 0 <= left <= right < n');
}
return { nums, left, right };
"""

SPEC = {
    "id": "303",
    "title": "力扣 303 区域和检索（前缀和哨兵数组）",
    "code": CODE,
    "input_label": "选查询：",
    "custom_placeholder": "数组 | left | right，如：-2 0 3 -5 2 -1 | 2 | 5",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 [0,2] → 1", "input": {"nums": [-2, 0, 3, -5, 2, -1], "left": 0, "right": 2}, "customText": "-2 0 3 -5 2 -1 | 0 | 2"},
        {"label": "示例 [2,5] → -1", "input": {"nums": [-2, 0, 3, -5, 2, -1], "left": 2, "right": 5}, "customText": "-2 0 3 -5 2 -1 | 2 | 5"},
        {"label": "全区间 [0,5] → -3", "input": {"nums": [-2, 0, 3, -5, 2, -1], "left": 0, "right": 5}, "customText": "-2 0 3 -5 2 -1 | 0 | 5"},
        {"label": "单元素 [3,3] → -5", "input": {"nums": [-2, 0, 3, -5, 2, -1], "left": 3, "right": 3}, "customText": "-2 0 3 -5 2 -1 | 3 | 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
