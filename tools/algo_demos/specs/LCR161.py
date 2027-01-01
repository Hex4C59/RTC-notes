from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR161.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "当前遍历的 sales[i]"},
    {"type": "badge", "color": "blue", "text": "当前前缀和位置"},
    {"type": "badge", "color": "purple", "text": "minimumPrefix（此前最小前缀和）"},
    {"type": "dashed", "color": "green", "text": "目前为止最佳连续子数组"},
]

GENERATOR_JS = r"""
const sales = input.sales;
const n = sales.length;
const prefixes = [0];
let prefix = 0;
let minimumPrefix = 0;
let minIdx = 0;
let best = sales[0];
let bestL = 0, bestR = 0;
const frames = [];

const makeRows = (i, showBestBox) => {
  const sRow = {
    label: 'sales',
    cells: sales.map((v, k) => ({
      v,
      cls: k === i ? 'compare' : (showBestBox && k >= bestL && k <= bestR ? 'answer' : (k < i ? 'dim' : '')),
    })),
    pointers: i >= 0 && i < n ? [{ idx: i, label: `i=${i}`, pos: 'top', color: 'orange' }] : [],
    boxes: showBestBox ? [{ from: bestL, to: bestR, color: 'green', style: 'dashed', label: `best=${best}` }] : [],
  };
  const pCells = Array.from({ length: n + 1 }, (_, k) => ({
    v: k < prefixes.length ? prefixes[k] : '·',
    cls: k >= prefixes.length ? 'placeholder' : (k === minIdx ? 'active' : ''),
  }));
  const pPtrs = [{ idx: minIdx, label: `min=${minimumPrefix}`, pos: 'bottom', color: 'purple' }];
  if (i >= 0 && i < n && prefixes.length > i + 1) {
    pPtrs.push({ idx: i + 1, label: `P=${prefixes[i + 1]}`, pos: 'top', color: 'blue' });
  }
  return [sRow, { label: 'prefix', cells: pCells, pointers: pPtrs, boxes: [] }];
};

frames.push({
  rows: makeRows(-1, false),
  lines: [7, 8, 9],
  vars: { prefix: 0, minimumPrefix: 0, best },
  caption: `P[0] = 0 表示还没开始营业；best 初始化为 sales[0] = ${best}（不能初始化为 0）`,
  title: `初始化：prefix = 0，minimumPrefix = 0，best = ${best}`,
  text: '连续子数组 `[l, r]` 的和等于 `P[r+1] - P[l]`。固定右端点后，减去此前最小的 `P[l]` 就能得到以今天结尾的最大和。',
});

for (let i = 0; i < n; i++) {
  const today = sales[i];
  const oldMin = minimumPrefix;
  const oldMinIdx = minIdx;
  prefix += today;
  prefixes.push(prefix);
  const endingHere = prefix - oldMin;
  const improved = i === 0 || endingHere > best;
  if (endingHere > best) {
    best = endingHere;
    bestL = oldMinIdx;
    bestR = i;
  } else if (i === 0) {
    best = endingHere;
    bestL = 0;
    bestR = 0;
  }
  const updatedMin = prefix < minimumPrefix;
  if (updatedMin) {
    minimumPrefix = prefix;
    minIdx = i + 1;
  }

  frames.push({
    rows: makeRows(i, true),
    lines: updatedMin ? [11, 12, 13, 14] : [11, 12, 13],
    vars: {
      i,
      today,
      prefix,
      oldMin,
      endingHere,
      best,
      newMin: minimumPrefix,
    },
    caption: `prefix=${prefix}，endingHere=${prefix}-(${oldMin})=${endingHere}${improved ? '，更新 best!' : ''}${updatedMin ? '；更新 minimumPrefix!' : ''}`,
    title: `第 ${i + 1} 天（sales[${i}]=${today}）：endingHere = ${endingHere}`,
    text: `先用**旧**的 \`minimumPrefix = ${oldMin}\` 计算 \`${prefix} - (${oldMin}) = ${endingHere}\`（保证子数组非空），再更新 \`best = ${best}\`。${updatedMin ? `随后 \`prefix(${prefix}) < ${oldMin}\`，把 \`minimumPrefix\` 更新为 \`${prefix}\`。` : `\`prefix(${prefix})\` 未更小，\`minimumPrefix\` 保持 \`${oldMin}\`。`}`,
  });
}

frames.push({
  rows: makeRows(n, true),
  line: 16,
  vars: { best, 最优区间: `[${bestL},${bestR}]` },
  caption: `最优连续段 [${bestL}, ${bestR}] 总和为 ${best}`,
  title: `结束：最高销售额为 ${best}`,
  text: `时间复杂度 O(n)，空间复杂度 O(1)（动画额外画出前缀和数组便于对照）。`,
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!parts.length || parts.length > 10) {
  throw new Error('请输入 1~10 个整数，如：-3 4 -1 3 -5');
}
const sales = parts.map(Number);
if (sales.some(x => !Number.isInteger(x))) {
  throw new Error('销售额必须是整数');
}
return { sales };
"""

SPEC = {
    "id": "LCR161",
    "title": "LCR 161 连续天数的最高销售额（前缀和差值法）",
    "code": CODE,
    "input_label": "选销售额：",
    "custom_placeholder": "空格分隔整数（1~10 个），如：-3 4 -1 3 -5",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 [-2,1,-3,4,-1,2,1,-5,4] → 6", "input": {"sales": [-2, 1, -3, 4, -1, 2, 1, -5, 4]}, "customText": "-2 1 -3 4 -1 2 1 -5 4"},
        {"label": "示例2 [5,4,-1,7,8] → 23", "input": {"sales": [5, 4, -1, 7, 8]}, "customText": "5 4 -1 7 8"},
        {"label": "笔记手算 [-3,4,-1,3,-5] → 6", "input": {"sales": [-3, 4, -1, 3, -5]}, "customText": "-3 4 -1 3 -5"},
        {"label": "单日负数 [-9] → -9", "input": {"sales": [-9]}, "customText": "-9"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
