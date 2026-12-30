from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/88.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "first（nums1 有效部分右端）"},
    {"type": "badge", "color": "green", "text": "second（nums2 右端）"},
    {"type": "badge", "color": "orange", "text": "write（当前写入位置）"},
    {"type": "fill", "color": "green", "text": "绿底格（已填好、位置固定的尾部）"},
]

GENERATOR_JS = r"""
const m = input.m, n = input.n;
const a1 = input.nums1.slice();
const b2 = input.nums2.slice();

const buildRows = (first, second, write, writtenIdx) => {
  const r1 = a1.map((v, idx) => {
    let cls = '';
    if (idx >= m && writtenIdx === null) cls = 'placeholder';
    if (idx > write && write >= 0) cls = 'answer';
    if (writtenIdx !== null && idx === writtenIdx) cls = 'answer';
    if (first >= 0 && idx === first) cls = cls ? cls + ' compare' : 'compare';
    return { v: v, cls: cls };
  });
  const r2 = b2.map((v, idx) => ({ v: v, cls: idx === second ? 'compare' : (idx > second ? 'dim' : '') }));
  const p1 = [];
  if (first >= 0) p1.push({ idx: first, label: `first=${first}`, pos: 'top', color: 'blue' });
  if (write >= 0) p1.push({ idx: write, label: `write=${write}`, pos: 'bottom', color: 'orange' });
  const p2 = second >= 0 ? [{ idx: second, label: `second=${second}`, pos: 'bottom', color: 'green' }] : [];
  return [
    { label: 'nums1', cells: r1, pointers: p1, boxes: [] },
    { label: 'nums2', cells: r2, pointers: p2, boxes: [] }
  ];
};

let first = m - 1, second = n - 1, write = m + n - 1;
const frames = [];

frames.push({
  rows: buildRows(first, second, write, null),
  lines: [7, 8, 9],
  vars: { first: first, second: second, write: write },
  caption: `m=${m}，n=${n}；nums1 后 ${n} 个 0 只是占位，比较时只看前 m=${m} 格`,
  title: '三个指针都从右往左就位',
  text: '从尾部往头部写，新写入的位置 write 永远在 nums1 还没读的元素（下标 ≤ first）后面，因此不会覆盖待读数据。这也是本题最关键的动机。'
});

if (n === 0) {
  frames.push({
    rows: [
      { label: 'nums1', cells: a1.map(v => ({ v: v, cls: 'answer' })), pointers: [], boxes: [] },
      { label: 'nums2', cells: [], pointers: [], boxes: [] }
    ],
    lines: [10],
    vars: { first: first, second: second, write: write },
    caption: 'n = 0，second = n − 1 = −1，while (second >= 0) 一次也不执行',
    title: 'nums2 是空数组，直接进入末尾检查',
    text: '循环条件 second >= 0 一开始就不成立，nums1 保持原样。'
  });
}

let guard = 0;
while (second >= 0 && guard++ < 50) {
  const condA = first >= 0;
  const condB = condA && a1[first] > b2[second];
  let why = '';
  if (!condA) {
    why = `first = ${first} 已经小于 0，nums1 的有效元素已经全部搬完；左边 \`first >= 0\` 不成立，右边不会访问 nums1[first]（短路保护）。只能取 nums2[second] = ${b2[second]}。`;
  } else if (condB) {
    why = `nums1[first] = nums1[${first}] = ${a1[first]}，大于 nums2[second] = nums2[${second}] = ${b2[second]}。较大的数应该放在当前最后的位置 write = ${write}。`;
  } else {
    why = `nums1[first] = ${a1[first]} 不大于 nums2[second] = ${b2[second]}（${a1[first]} ≤ ${b2[second]}），所以 if 条件不成立，走 else 分支取 nums2 的数。`;
  }
  frames.push({
    rows: buildRows(first, second, write, null),
    line: 11,
    vars: { first: first, second: second, write: write },
    caption: `当前待写位置 nums1[${write}]，右边已填好的格子不再变动`,
    title: !condA ? `nums1 已读完，直接拿 nums2[${second}]` : (condB ? `分支成立：nums1[${first}] > nums2[${second}]` : `走 else：nums2[${second}] 更大或相等`),
    text: why
  });

  const oldWrite = write, oldFirst = first, oldSecond = second;
  let picked = 0, srcLabel = '';
  if (condB) {
    picked = a1[first];
    a1[write] = picked;
    srcLabel = `nums1[${first}]`;
    first--;
  } else {
    picked = b2[second];
    a1[write] = picked;
    srcLabel = `nums2[${second}]`;
    second--;
  }
  write--;

  frames.push({
    rows: buildRows(first, second, write, oldWrite),
    lines: condB ? [12, 18] : [15, 18],
    vars: { first: first, second: second, write: write },
    caption: `nums1[${oldWrite}] 填入 ${picked}（来自 ${srcLabel}），write 从 ${oldWrite} 减到 ${write}`,
    title: `写入 ${picked}，write 左移一格`,
    text: `执行 nums1[${oldWrite}] = ${picked}，然后 --write 让写入位置从 ${oldWrite} 变成 ${write}。` +
          (condB ? `同时 --first：first 从 ${oldFirst} 变成 ${first}。` : `同时 --second：second 从 ${oldSecond} 变成 ${second}。`)
  });
}

frames.push({
  rows: [
    { label: 'nums1', cells: a1.map(v => ({ v: v, cls: 'answer' })), pointers: [], boxes: [] },
    { label: 'nums2', cells: b2.map(v => ({ v: v, cls: 'dim' })), pointers: [], boxes: [] }
  ],
  lines: [],
  vars: { write: write, first: first, second: second },
  caption: second < 0 ? `nums2 已全部读完（second = ${second} < 0），循环结束` : '循环结束',
  title: `完成：nums1 = [${a1.join(', ')}]`,
  text: second < 0
    ? `循环条件是 second >= 0，现在 second=${second} 所以退出循环。nums1 里剩余还没被覆盖的原元素本来就排在正确位置上，无需再动。最终 nums1 为 [${a1.join(', ')}]。`
    : `合并完成，最终 nums1 为 [${a1.join(', ')}]。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = text.split('|');
if (parts.length !== 2) throw new Error('请用竖线 | 分开两段，例如：1 3 5 | 2 4 6');
const parseList = s => {
  const t = s.trim();
  if (!t) return [];
  return t.split(/[\s,，]+/).filter(Boolean).map(x => {
    if (!/^-?\d+$/.test(x)) throw new Error(`“${x}” 不是整数`);
    return Number(x);
  });
};
const L = parseList(parts[0]);
const R = parseList(parts[1]);
if (!R.length) throw new Error('nums2 请至少放一个数（空数组可直接点预设示例 2）');
if (L.length + R.length > 14) throw new Error('合并后总长度最多 14，方便看清每一步');
return { nums1: L.concat(Array(R.length).fill(0)), m: L.length, nums2: R, n: R.length };
"""

SPEC = {
    "id": "88",
    "title": "力扣 88 合并两个有序数组（从后往前双指针）",
    "input_label": "选输入：",
    "custom_placeholder": "自定义如: 1 3 5 | 2 4 6",
    "legend": LEGEND,
    "code": CODE,
    "cases": [
        {
            "label": "示例1 [1,3,5] + [2,4,6]",
            "input": {"nums1": [1, 3, 5, 0, 0, 0], "m": 3, "nums2": [2, 4, 6], "n": 3},
            "customText": "1 3 5 | 2 4 6",
        },
        {
            "label": "示例2 [1] + []",
            "input": {"nums1": [1], "m": 1, "nums2": [], "n": 0},
        },
        {
            "label": "nums1 全空 m=0",
            "input": {"nums1": [0, 0, 0], "m": 0, "nums2": [1, 2, 3], "n": 3},
            "customText": " | 1 2 3",
        },
        {
            "label": "nums2 全更大 [1,3] + [4,5]",
            "input": {"nums1": [1, 3, 0, 0], "m": 2, "nums2": [4, 5], "n": 2},
            "customText": "1 3 | 4 5",
        },
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
