from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/643.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "当前长度为 k 的滑动窗口"},
    {"type": "badge", "color": "orange", "text": "leaving（移出左端）"},
    {"type": "badge", "color": "blue", "text": "right（进入右端）"},
]

GENERATOR_JS = r"""
const nums = input.nums, k = input.k;
let sum = 0;
for (let i = 0; i < k; i++) sum += nums[i];
let best = sum;
const frames = [];

frames.push({
  array: nums.map((v, i) => ({ v, cls: i < k ? 'answer' : '' })),
  arrayLabel: 'nums',
  boxes: [{ from: 0, to: k - 1, color: 'green', style: 'solid', label: `sum=${sum}` }],
  lines: [8, 9, 10],
  vars: { k, sum, best },
  caption: `初始窗口 [0, ${k - 1}] 和为 ${sum}，best = ${best}`,
  title: `先算首个窗口和：sum = ${sum}`,
  text: '每次向右滑动 1 格，只需“减去离开的左端、加上进入的右端”，不用重新求 k 个数的和。'
});

for (let right = k; right < nums.length; right++) {
  const leaving = right - k;
  sum = sum - nums[leaving] + nums[right];
  const improved = sum > best;
  if (improved) best = sum;
  frames.push({
    array: nums.map((v, i) => ({ v, cls: (i === leaving || i === right) ? 'compare' : (i > leaving && i < right ? 'answer' : 'dim') })),
    arrayLabel: 'nums',
    boxes: [{ from: leaving + 1, to: right, color: 'green', style: 'solid', label: `sum=${sum}` }],
    pointers: [
      { idx: leaving, label: `-${nums[leaving]}`, pos: 'bottom', color: 'orange' },
      { idx: right, label: `+${nums[right]}`, pos: 'top', color: 'blue' }
    ],
    lines: [13, 14, 15],
    vars: { right, leaving, sum, best },
    caption: `窗口移到 [${leaving + 1}, ${right}]：sum = ${sum}${improved ? '（更新 best!）' : ''}`,
    title: `滑动至 right=${right} → sum=${sum}`,
    text: `减去离开的 \`nums[${leaving}]=${nums[leaving]}\`，加上新进来的 \`nums[${right}]=${nums[right]}\`，\`best=${best}\`。`
  });
}

const avg = (best / k).toFixed(4).replace(/\.?0+$/, '');
frames.push({
  array: nums.map(v => ({ v, cls: 'dim' })),
  arrayLabel: 'nums',
  line: 17,
  vars: { best, k, average: avg },
  caption: `最大平均数 = ${best} / ${k} = ${avg}`,
  title: `结束：返回 ${avg}`,
  text: '只需求最大窗口和，最后统一除以 `k` 避免循环里反复做浮点除法。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：k | 数组，如：4 | 1 12 -5 -6 50 3');
const k = Number(parts[0].trim());
const nums = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 10 || nums.some(x => !Number.isInteger(x))) throw new Error('数组需 1~10 个整数');
if (!Number.isInteger(k) || k < 1 || k > nums.length) throw new Error('k 需满足 1 <= k <= n');
return { nums, k };
"""

SPEC = {
    "id": "643",
    "title": "力扣 643 子数组最大平均数 I（定长滑动窗口）",
    "code": CODE,
    "input_label": "选数组：",
    "custom_placeholder": "k | 数组，如：4 | 1 12 -5 -6 50 3",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 [1,12,-5,-6,50,3] k=4", "input": {"nums": [1, 12, -5, -6, 50, 3], "k": 4}, "customText": "4 | 1 12 -5 -6 50 3"},
        {"label": "全负数 [-5,-2,-8,-1] k=2", "input": {"nums": [-5, -2, -8, -1], "k": 2}, "customText": "2 | -5 -2 -8 -1"},
        {"label": "单元素 [5] k=1", "input": {"nums": [5], "k": 1}, "customText": "1 | 5"},
        {"label": "窗口等于全长 k=3", "input": {"nums": [2, 4, 6], "k": 3}, "customText": "3 | 2 4 6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
