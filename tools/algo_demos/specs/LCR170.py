from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR170.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "blue", "text": "左半有序段 [first, middle)"},
    {"type": "dashed", "color": "orange", "text": "右半有序段 [middle, last)"},
    {"type": "fill", "color": "rose", "text": "右值 < 左值，触发 pairs += middle - left"},
    {"type": "fill", "color": "green", "text": "已写回 buffer / 排序完成的区间"},
]

GENERATOR_JS = r"""
const values = input.nums.slice();
const n = values.length;
const buffer = new Array(n).fill(null);
const frames = [];
let totalPairs = 0;

const makeRows = (first, mid, last, left, right, write, warnRight, done) => {
  const vBoxes = [];
  if (!done && first >= 0 && mid > first && mid - 1 < n) {
    vBoxes.push({ from: first, to: mid - 1, color: 'blue', style: 'dashed', label: '左' });
  }
  if (!done && mid >= 0 && last > mid && last - 1 < n) {
    vBoxes.push({ from: mid, to: last - 1, color: 'orange', style: 'dashed', label: '右' });
  }
  const vPtrs = [];
  if (!done && left >= 0 && left < mid && left < n) vPtrs.push({ idx: left, label: `L=${left}`, pos: 'top', color: 'blue' });
  if (!done && right >= 0 && right < last && right < n) vPtrs.push({ idx: right, label: `R=${right}`, pos: 'bottom', color: 'orange' });
  const vRow = {
    label: 'values',
    cells: values.map((v, k) => ({
      v,
      cls: done
        ? 'answer'
        : (warnRight && k === right ? 'warn' : (k >= first && k < last ? '' : 'dim')),
    })),
    pointers: vPtrs,
    boxes: vBoxes,
  };
  const bRow = {
    label: 'buffer',
    cells: buffer.map((v, k) => ({
      v: v === null ? '·' : v,
      cls: v === null ? 'placeholder' : (k >= first && k < write ? 'answer' : 'dim'),
    })),
    pointers: !done && write >= 0 && write <= n && first >= 0
      ? [{ idx: write, label: `w=${write}`, pos: 'bottom', color: 'green' }]
      : [],
    boxes: [],
  };
  return [vRow, bRow];
};

if (n === 0) {
  frames.push({
    rows: [
      { label: 'values', cells: [], pointers: [], boxes: [] },
      { label: 'buffer', cells: [], pointers: [], boxes: [] },
    ],
    line: 7,
    vars: { n: 0, totalPairs: 0 },
    caption: '空数组，区间长度 < 2，直接返回 0',
    title: '初始化：空数组 record = []',
    text: '`last - first == 0 < 2`，递归立即返回 `0`。',
  });
  frames.push({
    rows: [
      { label: 'values', cells: [], pointers: [], boxes: [] },
      { label: 'buffer', cells: [], pointers: [], boxes: [] },
    ],
    line: 43,
    vars: { 返回: 0 },
    caption: '逆序对总数为 0',
    title: '结束：返回 0',
    text: '没有元素可以组成逆序对。',
    tone: 'success',
  });
  return frames;
}

frames.push({
  rows: makeRows(-1, -1, -1, -1, -1, -1, false, false),
  lines: [42, 43],
  vars: { n, totalPairs: 0 },
  caption: '归并排序分治：在合并两个有序半段时批量统计跨段逆序对',
  title: `初始化：record = [${values.join(', ')}]`,
  text: '左半和右半各自有序后，一旦发现 `values[left] > values[right]`，左半从 `left` 到 `middle - 1` 的**所有剩余元素**都比 `values[right]` 大，一次性加上 `middle - left`。',
});

function sortAndCount(first, last) {
  if (last - first < 2) return 0;
  const middle = first + Math.floor((last - first) / 2);
  let pairs = sortAndCount(first, middle);
  pairs += sortAndCount(middle, last);

  let left = first, right = middle, write = first;
  while (left < middle && right < last) {
    if (values[left] <= values[right]) {
      const val = values[left];
      buffer[write] = val;
      frames.push({
        rows: makeRows(first, middle, last, left, right, write + 1, false, false),
        lines: [13, 14, 15, 16],
        vars: { 区间: `[${first},${last})`, left, right, '本段pairs': pairs, 累计: totalPairs },
        caption: `[${first},${last})：${val} <= ${values[right]}，取左值 ${val}，不计逆序`,
        title: `合并 [${first},${last})：取左值 ${val}`,
        text: `相等也取左边（\`<=\`），避免把相同价格错算成逆序对。`,
      });
      write++;
      left++;
    } else {
      const valR = values[right];
      const add = middle - left;
      buffer[write] = valR;
      pairs += add;
      totalPairs += add;
      frames.push({
        rows: makeRows(first, middle, last, left, right, write + 1, true, false),
        lines: [18, 19, 20, 21],
        vars: { 区间: `[${first},${last})`, left, right, 新增: add, '本段pairs': pairs, 累计: totalPairs },
        caption: `[${first},${last})：${values[left]} > ${valR}，取右值 ${valR}，pairs += ${middle} - ${left} = ${add}！`,
        title: `发现跨段逆序：+${add} 对（累计 ${totalPairs}）`,
        text: `左半 \`[${values.slice(left, middle).join(', ')}]\` 共 \`${add}\` 个数都严格大于右值 \`${valR}\`，一次性计入 \`pairs\`。`,
        tone: 'warn',
      });
      write++;
      right++;
    }
  }
  while (left < middle) {
    buffer[write++] = values[left++];
  }
  while (right < last) {
    buffer[write++] = values[right++];
  }
  for (let i = first; i < last; i++) values[i] = buffer[i];
  frames.push({
    rows: makeRows(first, middle, last, -1, -1, last, false, false),
    lines: [34, 35],
    vars: { 区间: `[${first},${last})`, 写回后: `[${values.slice(first, last).join(',')}]`, '本段pairs': pairs, 累计: totalPairs },
    caption: `合并收尾并写回 values[${first}..${last - 1}] = [${values.slice(first, last).join(', ')}]`,
    title: `写回有序段 [${first}, ${last})`,
    text: `剩余元素补齐后，把 \`buffer\` 对应区间复制回 \`values\`，返回本段逆序对数 \`${pairs}\`。`,
  });
  return pairs;
}

const ans = sortAndCount(0, n);
frames.push({
  rows: makeRows(0, 0, n, -1, -1, n, false, true),
  line: 43,
  vars: { 最终排序: `[${values.join(',')}]`, 逆序对总数: ans },
  caption: `归并排序完成，逆序对总数 = ${ans}`,
  title: `结束：返回 ${ans}`,
  text: '时间复杂度 O(n log n)，空间复杂度 O(n)（复用同一个 `buffer`）。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!s) return { nums: [] };
const nums = s.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length > 6 || nums.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 0~6 个整数（空输入表示空数组），如：9 7 5 4 6');
}
return { nums };
"""

SPEC = {
    "id": "LCR170",
    "title": "LCR 170 交易逆序对的总数（归并排序分治计数）",
    "code": CODE,
    "input_label": "选股价：",
    "custom_placeholder": "空格分隔整数（0~6 个），如：9 7 5 4 6",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 [9,7,5,4,6] → 8", "input": {"nums": [9, 7, 5, 4, 6]}, "customText": "9 7 5 4 6"},
        {"label": "笔记手算 [4,1,3,2] → 4", "input": {"nums": [4, 1, 3, 2]}, "customText": "4 1 3 2"},
        {"label": "升序无逆序 [1,2,3,4] → 0", "input": {"nums": [1, 2, 3, 4]}, "customText": "1 2 3 4"},
        {"label": "空数组 [] → 0", "input": {"nums": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
