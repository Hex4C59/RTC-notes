from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR168.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "index2（下一位 ×2 来源）"},
    {"type": "badge", "color": "orange", "text": "index3（下一位 ×3 来源）"},
    {"type": "badge", "color": "purple", "text": "index5（下一位 ×5 来源）"},
    {"type": "fill", "color": "green", "text": "本轮新确定的丑数 / 最终答案"},
]

GENERATOR_JS = r"""
const n = input.n;
const ugly = new Array(n).fill(null);
ugly[0] = 1;
let i2 = 0, i3 = 0, i5 = 0;
const frames = [];

const makeRows = (pos, cands, pickedIdx, done) => {
  const uRow = {
    label: 'ugly',
    cells: ugly.map((v, k) => ({
      v: v === null ? '·' : v,
      cls: v === null ? 'placeholder' : (done && k === n - 1 ? 'answer' : (k === pos ? 'answer' : '')),
    })),
    pointers: [
      { idx: i2, label: `i2=${i2}`, pos: 'top', color: 'blue' },
      { idx: i3, label: `i3=${i3}`, pos: 'bottom', color: 'orange' },
      { idx: i5, label: `i5=${i5}`, pos: 'top', color: 'purple' },
    ],
    boxes: [],
  };
  const cRow = {
    label: '候选',
    cells: cands
      ? [
          { v: `×2:${cands[0]}`, text: `×2:${cands[0]}`, hideIndex: true, cls: pickedIdx.includes(0) ? 'answer' : '' },
          { v: `×3:${cands[1]}`, text: `×3:${cands[1]}`, hideIndex: true, cls: pickedIdx.includes(1) ? 'answer' : '' },
          { v: `×5:${cands[2]}`, text: `×5:${cands[2]}`, hideIndex: true, cls: pickedIdx.includes(2) ? 'answer' : '' },
        ]
      : [],
    pointers: [],
    boxes: [],
  };
  return [uRow, cRow];
};

frames.push({
  rows: makeRows(0, null, [], false),
  lines: [7, 8, 9],
  vars: { n, 'ugly[0]': 1, index2: 0, index3: 0, index5: 0 },
  caption: '第 1 个丑数为 1，三条候选指针全部指向下标 0',
  title: `初始化：求第 n = ${n} 个丑数`,
  text: '用 `index2`、`index3`、`index5` 分别记录「还没用过的最小 ×2 / ×3 / ×5 来源」，每轮取三者最小值并把**所有等于该最小值的指针**同时前移。',
});

for (let pos = 1; pos < n; pos++) {
  const by2 = ugly[i2] * 2;
  const by3 = ugly[i3] * 3;
  const by5 = ugly[i5] * 5;
  const next = Math.min(by2, by3, by5);
  const picked = [];
  const adv = [];
  ugly[pos] = next;
  if (by2 === next) { picked.push(0); adv.push('index2'); i2++; }
  if (by3 === next) { picked.push(1); adv.push('index3'); i3++; }
  if (by5 === next) { picked.push(2); adv.push('index5'); i5++; }

  const lines = [11, 12, 13, 14, 15];
  if (picked.includes(0)) lines.push(16);
  if (picked.includes(1)) lines.push(17);
  if (picked.includes(2)) lines.push(18);

  frames.push({
    rows: makeRows(pos, [by2, by3, by5], picked, false),
    lines,
    vars: { pos, by2, by3, by5, next, 前移: adv.join('+') },
    caption: `min(${by2}, ${by3}, ${by5}) = ${next} → 写入 ugly[${pos}]，前移 ${adv.join('、')}`,
    title: `第 ${pos + 1} 个丑数 = ${next}${picked.length > 1 ? '（去重！）' : ''}`,
    text: picked.length > 1
      ? `同时命中 ${adv.join(' 和 ')}，三个独立的 \`if\` 把它们**全部前移**，避免下一轮把 \`${next}\` 再次写入序列。`
      : `仅 ${adv[0]} 产生最小值 \`${next}\`，前移 \`${adv[0]}\`。`,
  });
}

frames.push({
  rows: makeRows(n - 1, null, [], true),
  line: 20,
  vars: { n, 返回: ugly[n - 1] },
  caption: `第 ${n} 个丑数 ugly[${n - 1}] = ${ugly[n - 1]}`,
  title: `结束：返回 ${ugly[n - 1]}`,
  text: '时间复杂度 O(n)，空间复杂度 O(n)，无需优先队列或哈希集合去重。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!/^\d+$/.test(s)) throw new Error('请输入 1~15 之间的正整数，如：10');
const n = Number(s);
if (!Number.isInteger(n) || n < 1 || n > 15) {
  throw new Error('为便于展示完整数组，请输入 n ∈ [1, 15]');
}
return { n };
"""

SPEC = {
    "id": "LCR168",
    "title": "LCR 168 丑数（三指针合并去重）",
    "code": CODE,
    "input_label": "选 n：",
    "custom_placeholder": "正整数 n（1~15），如：10",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 n=10 → 12", "input": {"n": 10}, "customText": "10"},
        {"label": "边界 n=1 → 1", "input": {"n": 1}, "customText": "1"},
        {"label": "首次去重 n=6 → 6", "input": {"n": 6}, "customText": "6"},
        {"label": "n=12 → 16", "input": {"n": 12}, "customText": "12"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
