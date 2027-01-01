from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR178.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前遍历到的 actions[i]"},
    {"type": "fill", "color": "orange", "text": "counts 中刚更新或正在检查的编号"},
    {"type": "fill", "color": "green", "text": "找到次数为 1 的唯一编号"},
]

GENERATOR_JS = r"""
const actions = input.actions.slice();
const keys = [];
const counts = new Map();
const frames = [];

const makeRows = (hiIdx, hiKey, foundIdx, foundKey) => {
  const cCells = keys.map(k => ({
    v: counts.get(k),
    text: `${k}:${counts.get(k)}`,
    hideIndex: true,
    cls: k === foundKey ? 'answer' : (k === hiKey ? 'compare' : '')
  }));
  return [
    {
      label: 'actions',
      cells: actions.map((v, i) => ({
        v,
        cls: i === foundIdx ? 'answer' : (i === hiIdx ? 'active' : '')
      })),
      pointers: hiIdx >= 0 ? [{ idx: hiIdx, label: `i=${hiIdx}`, pos: 'top', color: hiIdx === foundIdx ? 'green' : 'blue' }] : []
    },
    {
      label: 'counts',
      cells: cCells
    }
  ];
};

frames.push({
  rows: makeRows(-1, null, -1, null),
  line: 7,
  vars: { n: actions.length, '不同编号数': 0 },
  caption: '与 submit/LCR178.hpp 一致：先用哈希表 counts 统计每个编号出现次数',
  title: '创建空哈希表 counts',
  text: '第 1 遍遍历累加 `++counts[value]`；第 2 遍按原顺序检查 `counts[value] == 1`。'
});

for (let i = 0; i < actions.length; i++) {
  const v = actions[i];
  if (!counts.has(v)) keys.push(v);
  counts.set(v, (counts.get(v) || 0) + 1);
  frames.push({
    rows: makeRows(i, v, -1, null),
    lines: [8, 9],
    vars: { i, value: v, [`counts[${v}]`]: counts.get(v) },
    caption: `统计阶段：counts[${v}] 加 1 后变为 ${counts.get(v)}`,
    title: `计数：actions[${i}] = ${v}`,
    text: `哈希表 \`counts\` 记录编号 \`${v}\` 累计出现了 \`${counts.get(v)}\` 次。`
  });
}

for (let i = 0; i < actions.length; i++) {
  const v = actions[i];
  const c = counts.get(v);
  if (c === 1) {
    frames.push({
      rows: makeRows(i, v, i, v),
      lines: [10, 11],
      vars: { i, value: v, [`counts[${v}]`]: c, '返回': v },
      caption: `找到 counts[${v}] == 1，直接返回 ${v}`,
      title: `结束：唯一编号是 ${v}`,
      text: `第 2 遍遍历到 \`actions[${i}] = ${v}\`，查表得 \`counts[${v}] == 1\`，返回 \`${v}\`。时间 O(n)，哈希表空间 O(n)。`,
      tone: 'success'
    });
    return frames;
  }
  frames.push({
    rows: makeRows(i, v, -1, null),
    lines: [10, 11],
    vars: { i, value: v, [`counts[${v}]`]: c },
    caption: `检查阶段：counts[${v}] = ${c} ≠ 1，继续看下一个`,
    title: `跳过 actions[${i}] = ${v}（出现 ${c} 次）`,
    text: `\`counts[${v}] = ${c}\` 不是 1，说明是学员跟做记录，继续向后查找。`
  });
}

frames.push({
  rows: makeRows(-1, null, -1, null),
  line: 12,
  vars: { '返回': 0 },
  caption: '未找到次数为 1 的编号，返回 0',
  title: '结束：返回兜底值 0',
  text: '循环结束仍未命中 `counts[value] == 1`，返回 `0`。',
  tone: 'warn'
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 12 || nums.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 1~12 个整数，如：5 7 5 5');
}
return { actions: nums };
"""

SPEC = {
    "id": "LCR178",
    "title": "LCR 178 训练计划 VI（哈希计数）",
    "code": CODE,
    "input_label": "选记录：",
    "custom_placeholder": "1~12 个整数，如：5 7 5 5",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 [5,7,5,5]", "input": {"actions": [5, 7, 5, 5]}, "customText": "5 7 5 5"},
        {"label": "示例 2 [12,1,6,12,6,12,6]", "input": {"actions": [12, 1, 6, 12, 6, 12, 6]}, "customText": "12 1 6 12 6 12 6"},
        {"label": "单元素 [9]", "input": {"actions": [9]}, "customText": "9"},
        {"label": "答案在末尾 [3,3,3,8]", "input": {"actions": [3, 3, 3, 8]}, "customText": "3 3 3 8"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
