from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/704.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "blue", "text": "当前搜索闭区间 [left, right]"},
    {"type": "fill", "color": "orange", "text": "本轮比较的 middle"},
    {"type": "fill", "color": "green", "text": "命中 target"},
]

GENERATOR_JS = r"""
const nums = input.nums, target = input.target;
let left = 0, right = nums.length - 1;
const frames = [];

frames.push({
  array: nums.slice(),
  arrayLabel: 'nums',
  boxes: nums.length ? [{ from: 0, to: nums.length - 1, color: 'blue', style: 'dashed', label: `[0,${nums.length - 1}]` }] : [],
  lines: [6, 7],
  vars: { target, left, right },
  caption: `闭区间 [left, right]，循环条件 left <= right`,
  title: `二分查找 target = ${target}`,
  text: '每次比较中点 `nums[middle]` 与 `target`：小了右移 `left = mid + 1`，大了左移 `right = mid - 1`。'
});

while (left <= right) {
  const mid = left + Math.floor((right - left) / 2);
  if (nums[mid] === target) {
    frames.push({
      array: nums.map((v, i) => ({ v, cls: i === mid ? 'answer' : 'dim' })),
      arrayLabel: 'nums',
      pointers: [{ idx: mid, label: `mid=${mid}`, pos: 'top', color: 'green' }],
      line: 10,
      vars: { left, right, middle: mid, 'nums[mid]': nums[mid] },
      caption: `nums[${mid}] == ${target}，返回下标 ${mid}！`,
      title: `结束：找到 target，下标 = ${mid}`,
      text: `时间复杂度 O(log n)，空间复杂度 O(1)。`,
      tone: 'success'
    });
    return frames;
  }
  const goRight = nums[mid] < target;
  frames.push({
    array: nums.map((v, i) => ({ v, cls: i === mid ? 'compare' : (i < left || i > right ? 'dim' : '') })),
    arrayLabel: 'nums',
    boxes: [{ from: left, to: right, color: 'blue', style: 'dashed', label: `[${left},${right}]` }],
    pointers: [{ idx: mid, label: `mid=${mid}`, pos: 'top', color: 'orange' }],
    line: goRight ? 12 : 14,
    vars: { left, right, middle: mid, 'nums[mid]': nums[mid], target },
    caption: goRight
      ? `${nums[mid]} < ${target}：舍弃左半，left = ${mid + 1}`
      : `${nums[mid]} > ${target}：舍弃右半，right = ${mid - 1}`,
    title: `比较 nums[${mid}]=${nums[mid]} → ${goRight ? '往右找' : '往左找'}`,
    text: `因为数组严格升序，可以一次性排除包含 \`mid\` 在内的一半区间。`
  });
  if (goRight) left = mid + 1;
  else right = mid - 1;
}

frames.push({
  array: nums.map(v => ({ v, cls: 'dim' })),
  arrayLabel: 'nums',
  line: 16,
  vars: { left, right, ret: -1 },
  caption: `left(${left}) > right(${right})，区间为空，返回 -1`,
  title: `结束：未找到 ${target}（返回 -1）`,
  text: '循环条件 `left <= right` 终止时仍未命中，确认目标不存在。',
  tone: 'warn'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：target | 有序数组，如：9 | -1 0 3 5 9 12');
const target = Number(parts[0].trim());
const nums = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!Number.isInteger(target) || nums.length > 10 || nums.some(x => !Number.isInteger(x))) {
  throw new Error('请输入整数 target 与最多 10 个整数数组');
}
for (let i = 1; i < nums.length; i++) if (nums[i] < nums[i - 1]) throw new Error('数组需按升序排列');
return { nums, target };
"""

SPEC = {
    "id": "704",
    "title": "力扣 704 二分查找（闭区间模板）",
    "code": CODE,
    "input_label": "选查找：",
    "custom_placeholder": "target | 升序数组，如：9 | -1 0 3 5 9 12",
    "legend": LEGEND,
    "cases": [
        {"label": "命中 target=9 → 4", "input": {"nums": [-1, 0, 3, 5, 9, 12], "target": 9}, "customText": "9 | -1 0 3 5 9 12"},
        {"label": "未命中 target=2 → -1", "input": {"nums": [-1, 0, 3, 5, 9, 12], "target": 2}, "customText": "2 | -1 0 3 5 9 12"},
        {"label": "最左边界 target=-1", "input": {"nums": [-1, 0, 3, 5, 9, 12], "target": -1}, "customText": "-1 | -1 0 3 5 9 12"},
        {"label": "单元素未中", "input": {"nums": [5], "target": 3}, "customText": "3 | 5"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
