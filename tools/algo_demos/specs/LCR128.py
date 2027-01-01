from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR128.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "blue", "text": "当前搜索区间 [left, right]"},
    {"type": "badge", "color": "purple", "text": "middle（中点）"},
    {"type": "badge", "color": "orange", "text": "right（比较基准）"},
    {"type": "fill", "color": "green", "text": "最终最小值 stock[left]"},
]

GENERATOR_JS = r"""
const stock = input.stock.slice();
const n = stock.length;
const frames = [];
let left = 0, right = n - 1;

const makeRow = (l, r, m, done) => ({
  label: 'stock',
  cells: stock.map((v, i) => {
    if (done && i === l) return { v, cls: 'answer' };
    if (i < l || i > r) return { v, cls: 'dim' };
    if (i === m) return { v, cls: 'active' };
    if (i === r) return { v, cls: 'compare' };
    return { v, cls: '' };
  }),
  pointers: done
    ? [{ idx: l, label: `min=${stock[l]}`, pos: 'top', color: 'green' }]
    : [
        ...(l <= r ? [{ idx: l, label: `L=${l}`, pos: 'top', color: 'blue' }] : []),
        ...(m >= 0 ? [{ idx: m, label: `M=${m}`, pos: 'bottom', color: 'purple' }] : []),
        ...(r >= l ? [{ idx: r, label: `R=${r}`, pos: 'top', color: 'orange' }] : [])
      ],
  boxes: !done && l <= r ? [{ from: l, to: r, color: 'blue', style: 'dashed', label: `[${l},${r}]` }] : []
});

frames.push({
  rows: [makeRow(left, right, -1, false)],
  lines: [6, 7],
  vars: { left, right, n },
  caption: `旋转升序数组二分找最小值：拿 stock[middle] 与右端点 stock[right] 比较`,
  title: '初始化搜索区间',
  text: '始终保持最小值落在闭区间 `[left, right]` 内，直到 `left == right`。'
});

while (left < right) {
  const middle = left + Math.floor((right - left) / 2);
  const vm = stock[middle], vr = stock[right];
  if (vm > vr) {
    frames.push({
      rows: [makeRow(left, right, middle, false)],
      lines: [9, 10, 11],
      vars: { left, middle, right, 'stock[M]': vm, 'stock[R]': vr, next: `left=${middle + 1}` },
      caption: `${vm} > ${vr}：中点在左半高段，最小值必在 (${middle}, ${right}]，令 left = ${middle + 1}`,
      title: `右移左边界 → left = ${middle + 1}`,
      text: `中点严格大于右端点，说明旋转断点在 \`middle\` 右侧，连同 \`middle\` 一起排除。`
    });
    left = middle + 1;
  } else if (vm < vr) {
    frames.push({
      rows: [makeRow(left, right, middle, false)],
      lines: [9, 12, 13],
      vars: { left, middle, right, 'stock[M]': vm, 'stock[R]': vr, next: `right=${middle}` },
      caption: `${vm} < ${vr}：右半段有序，middle 可能是最小值，令 right = ${middle}`,
      title: `收缩右边界 → right = ${middle}`,
      text: `不能跳过 \`middle\`，因此是 \`right = middle\` 而不是 \`middle - 1\`。`
    });
    right = middle;
  } else {
    frames.push({
      rows: [makeRow(left, right, middle, false)],
      lines: [9, 14, 15],
      vars: { left, middle, right, 'stock[M]': vm, 'stock[R]': vr, next: `right=${right - 1}` },
      caption: `${vm} == ${vr}：重复值无法判定方向，安全删除右端一份，--right`,
      title: `重复值退化 → right = ${right - 1}`,
      text: `因为 \`middle < right\` 且两值相等，删去 \`right\` 不会丢掉最小值。`
    });
    right--;
  }
}

frames.push({
  rows: [makeRow(left, right, -1, true)],
  line: 17,
  vars: { left, right, ret: stock[left] },
  caption: `left == right == ${left}，返回最小值 stock[${left}] = ${stock[left]}`,
  title: `结束：最小值 ${stock[left]}`,
  text: '平均 O(log n)；全是重复元素时最坏退化到 O(n)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const arr = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.length > 10 || arr.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 1~10 个整数，如：4 5 8 3 4');
}
return { stock: arr };
"""

SPEC = {
    "id": "LCR128",
    "title": "LCR 128 库存管理 I（含重复值的旋转数组二分）",
    "code": CODE,
    "input_label": "选数组：",
    "custom_placeholder": "空格分隔整数（1~10个），如：4 5 8 3 4",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 [4,5,8,3,4]", "input": {"stock": [4, 5, 8, 3, 4]}, "customText": "4 5 8 3 4"},
        {"label": "无重复 [7,9,10,5,6]", "input": {"stock": [7, 9, 10, 5, 6]}, "customText": "7 9 10 5 6"},
        {"label": "重复退化 [2,2,2,0,1]", "input": {"stock": [2, 2, 2, 0, 1]}, "customText": "2 2 2 0 1"},
        {"label": "单元素 [3]", "input": {"stock": [3]}, "customText": "3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
