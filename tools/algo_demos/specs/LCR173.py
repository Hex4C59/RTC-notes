from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR173.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "blue", "text": "当前待查半开区间 [left, right)"},
    {"type": "fill", "color": "green", "text": "records[i] == i（前方无缺席）"},
    {"type": "fill", "color": "orange", "text": "records[i] != i（已提前一位）"},
]

GENERATOR_JS = r"""
const records = input.nums;
const n = records.length;
let left = 0, right = n;
const frames = [];

const makeRow = (l, r, mid, done) => {
  const cells = records.map((v, i) => ({
    v,
    cls: done
      ? (i < l ? 'answer' : 'compare')
      : (i === mid ? (v === i ? 'answer' : 'compare') : (i < l || i >= r ? 'dim' : '')),
  }));
  const ptrs = [];
  if (done) {
    ptrs.push({ idx: l, label: `缺席=${l}`, pos: 'top', color: 'orange' });
  } else {
    if (mid >= 0 && mid < n) ptrs.push({ idx: mid, label: `mid=${mid}`, pos: 'top', color: 'blue' });
    ptrs.push({ idx: l, label: `L=${l}`, pos: 'bottom', color: 'purple' });
  }
  const boxes = !done && l < r && r - 1 < n
    ? [{ from: l, to: r - 1, color: 'blue', style: 'dashed', label: `[${l},${r})` }]
    : [];
  return { label: 'records', cells, pointers: ptrs, boxes };
};

frames.push({
  rows: [makeRow(left, right, -1, false)],
  lines: [6, 7],
  vars: { left, right, n },
  caption: `寻找第一格 records[i] != i；若全部对齐则缺席号为末尾 ${n}`,
  title: `初始化半开区间 [0, ${n})`,
  text: '缺席者前面的学号都等于下标 `i`，从缺席者开始全部前移 1 位（`records[i] == i + 1`）。用二分寻找这个分界点。',
});

while (left < right) {
  const mid = left + Math.floor((right - left) / 2);
  const aligned = records[mid] === mid;
  frames.push({
    rows: [makeRow(left, right, mid, false)],
    lines: aligned ? [9, 10, 11] : [9, 12, 13],
    vars: { left, right, middle: mid, 'records[mid]': records[mid], 对齐: aligned ? '是' : '否' },
    caption: aligned
      ? `records[${mid}] == ${mid}，前面无人缺席 → left = ${mid + 1}`
      : `records[${mid}] = ${records[mid]} != ${mid}，缺席号 <= ${mid} → right = ${mid}`,
    title: `比较 records[${mid}]=${records[mid]} 与下标 ${mid}`,
    text: aligned
      ? `中点学号与下标对齐，说明缺席者在右侧，收缩为 \`[${mid + 1}, ${right})\`。`
      : `中点已经前移一位，缺席者就是 \`${mid}\` 或更靠左，收缩为 \`[${left}, ${mid})\`。`,
  });
  if (aligned) left = mid + 1;
  else right = mid;
}

frames.push({
  rows: [makeRow(left, right, -1, true)],
  line: 15,
  vars: { left, right, 缺席学号: left },
  caption: left === n
    ? `全部 ${n} 位同学均对齐，缺席的是末尾 ${n} 号！`
    : `left == right == ${left}，缺席学号为 ${left}！`,
  title: `结束：返回缺失学号 ${left}`,
  text: '时间复杂度 O(log n)，空间复杂度 O(1)。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 10 || nums.some(x => !Number.isInteger(x) || x < 0)) {
  throw new Error('请输入 1~10 个升序非负整数，如：0 1 2 3 5');
}
for (let i = 1; i < nums.length; i++) if (nums[i] <= nums[i - 1]) throw new Error('学号必须严格升序且无重复');
return { nums };
"""

SPEC = {
    "id": "LCR173",
    "title": "LCR 173 点名（二分寻找缺失学号）",
    "code": CODE,
    "input_label": "选点名表：",
    "custom_placeholder": "严格升序学号（1~10 个），如：0 1 3 4 5 6",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 [0,1,2,3,5] → 4", "input": {"nums": [0, 1, 2, 3, 5]}, "customText": "0 1 2 3 5"},
        {"label": "笔记手算 [0,1,3,4,5,6] → 2", "input": {"nums": [0, 1, 3, 4, 5, 6]}, "customText": "0 1 3 4 5 6"},
        {"label": "缺末尾 [0] → 1", "input": {"nums": [0]}, "customText": "0"},
        {"label": "缺首位 [1,2,3] → 0", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
