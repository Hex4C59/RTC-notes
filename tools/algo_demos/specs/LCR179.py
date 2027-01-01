from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR179.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "left（当前候选最小值）"},
    {"type": "badge", "color": "orange", "text": "right（当前候选最大值）"},
    {"type": "fill", "color": "dim", "text": "已排除的区间"},
    {"type": "fill", "color": "green", "text": "相加等于 target 的一对价格"},
]

GENERATOR_JS = r"""
const price = input.price.slice();
const target = input.target;
let left = 0, right = price.length - 1;
const frames = [];

const makeCells = (l, r, found) => price.map((v, i) => ({
  v,
  cls: found && (i === l || i === r) ? 'answer' : ((i < l || i > r) ? 'dim' : ((i === l || i === r) ? 'compare' : ''))
}));

frames.push({
  array: makeCells(left, right, false),
  arrayLabel: 'price',
  pointers: price.length > 0 ? [
    { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
    { idx: right, label: `right=${right}`, pos: 'bottom', color: 'orange' }
  ] : [],
  lines: [6, 7],
  vars: { target, left, right },
  caption: `升序数组两端放双指针：left=0, right=${right}`,
  title: `初始化相向双指针（target=${target}）`,
  text: '数组已按升序排列：两数之和太小时只能右移 `left` 增大总和；太大时只能左移 `right` 减小总和。'
});

while (left < right) {
  const total = price[left] + price[right];
  if (total === target) {
    frames.push({
      array: makeCells(left, right, true),
      arrayLabel: 'price',
      pointers: [
        { idx: left, label: `left=${left}`, pos: 'top', color: 'green' },
        { idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' }
      ],
      lines: [9, 10],
      vars: { target, left, right, total, '返回': `[${price[left]}, ${price[right]}]` },
      caption: `price[${left}] + price[${right}] = ${price[left]} + ${price[right]} = ${target}，命中！`,
      title: `结束：返回 [${price[left]}, ${price[right]}]`,
      text: `两数之和恰好等于 \`target = ${target}\`，直接返回 \`{${price[left]}, ${price[right]}}\`。时间 O(n)，额外空间 O(1)。`,
      tone: 'success'
    });
    return frames;
  }
  const tooSmall = total < target;
  frames.push({
    array: makeCells(left, right, false),
    arrayLabel: 'price',
    pointers: [
      { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
      { idx: right, label: `right=${right}`, pos: 'bottom', color: 'orange' }
    ],
    lines: tooSmall ? [9, 11, 12] : [9, 13, 14],
    vars: { target, left, right, total, '操作': tooSmall ? '++left' : '--right' },
    caption: `${price[left]} + ${price[right]} = ${total} ${tooSmall ? '<' : '>'} ${target} → ${tooSmall ? '排除 left，++left' : '排除 right，--right'}`,
    title: tooSmall ? `total=${total} 太小，left 右移` : `total=${total} 太大，right 左移`,
    text: tooSmall
      ? `即使搭配当前最大的 \`price[${right}] = ${price[right]}\`，\`price[${left}] = ${price[left]}\` 的和仍不够 \`${target}\`，所以排除下标 \`${left}\`。`
      : `即使搭配当前最小的 \`price[${left}] = ${price[left]}\`，\`price[${right}] = ${price[right]}\` 的和仍超过 \`${target}\`，所以排除下标 \`${right}\`。`
  });
  if (tooSmall) left++;
  else right--;
}

frames.push({
  array: price.map(v => ({ v, cls: 'dim' })),
  arrayLabel: 'price',
  line: 16,
  vars: { target, left, right, '返回': '[]' },
  caption: `left=${left} 与 right=${right} 相遇，没有满足条件的一对，返回 {}`,
  title: '结束：无解，返回空数组',
  text: '所有候选组合都已被排除，返回空数组 `{}`。',
  tone: 'warn'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：target | 升序数组，如：18 | 3 9 12 15');
const target = Number(parts[0].trim());
const price = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!Number.isInteger(target)) throw new Error('target 必须是整数');
if (price.length < 1 || price.length > 12 || price.some(x => !Number.isInteger(x))) {
  throw new Error('price 需包含 1~12 个整数');
}
for (let i = 1; i < price.length; i++) {
  if (price[i] < price[i - 1]) throw new Error('price 必须按升序排列');
}
return { target, price };
"""

SPEC = {
    "id": "LCR179",
    "title": "LCR 179 查找总价格为目标值的两个商品（相向双指针）",
    "code": CODE,
    "input_label": "选价格：",
    "custom_placeholder": "target | 升序数组，如：18 | 3 9 12 15",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 (18)", "input": {"target": 18, "price": [3, 9, 12, 15]}, "customText": "18 | 3 9 12 15"},
        {"label": "示例 2 (61)", "input": {"target": 61, "price": [8, 21, 27, 34, 52, 66]}, "customText": "61 | 8 21 27 34 52 66"},
        {"label": "含同价商品 (10)", "input": {"target": 10, "price": [2, 5, 5, 8]}, "customText": "10 | 2 5 5 8"},
        {"label": "无解返回空 (99)", "input": {"target": 99, "price": [1, 2, 4, 8]}, "customText": "99 | 1 2 4 8"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
