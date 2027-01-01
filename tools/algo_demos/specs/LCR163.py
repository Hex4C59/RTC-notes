from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR163.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "slate", "text": "已跳过的位数块"},
    {"type": "fill", "color": "orange", "text": "目标所在的位数块"},
    {"type": "fill", "color": "green", "text": "最终取出的数字字符"},
]

GENERATOR_JS = r"""
const k = input.k;
let index = k;
let digits = 1;
let count = 9;
let start = 1;
const blocks = [];
const frames = [];

// 预先计算将经过的位数块，便于可视化展示
let tmpIdx = k, tmpD = 1, tmpC = 9, tmpS = 1;
while (true) {
  const chars = tmpD * tmpC;
  blocks.push({ d: tmpD, start: tmpS, end: tmpS + tmpC - 1, chars });
  if (tmpIdx <= chars) break;
  tmpIdx -= chars;
  tmpD++;
  tmpC *= 10;
  tmpS *= 10;
}

const makeBlockRow = (curD, done) => ({
  label: '位数块',
  cells: blocks.map(b => ({
    v: `${b.d}位:${b.chars}字`,
    text: `${b.d}位:${b.chars}字`,
    hideIndex: true,
    cls: b.d < curD ? 'dim' : (b.d === curD ? (done ? 'answer' : 'compare') : ''),
  })),
  pointers: curD <= blocks.length ? [{ idx: curD - 1, label: `digits=${curD}`, pos: 'top', color: 'orange' }] : [],
  boxes: [],
});

frames.push({
  rows: [makeBlockRow(1, false)],
  line: 4,
  vars: { index, digits, count, start },
  caption: `从 1 位数块开始：共 9 个数、占用 1×9 = 9 个字符`,
  title: `初始化：查找第 k = ${k} 位数字`,
  text: '把正整数序列按位数分块：1 位数占 `9` 位，2 位数占 `180` 位，3 位数占 `2700` 位……整块跳过后再精确取字。',
});

while (index > digits * count) {
  const blockChars = digits * count;
  const oldIdx = index;
  index -= blockChars;
  digits++;
  count *= 10;
  start *= 10;
  frames.push({
    rows: [makeBlockRow(digits, false)],
    line: 5,
    vars: { 原index: oldIdx, 跳过字符: blockChars, 新index: index, digits, start },
    caption: `${oldIdx} > ${blockChars}，跳过整个 ${digits - 1} 位数块，剩 index = ${index}`,
    title: `跳过 ${digits - 1} 位数块，进入 ${digits} 位数块`,
    text: `\`index\` 减去 \`${blockChars}\` 后还剩 \`${index}\`，继续在从 \`${start}\` 开始的 \`${digits}\` 位数中定位。`,
  });
}

const number = start + Math.floor((index - 1) / digits);
const offset = (index - 1) % digits;
const numStr = String(number);
const ans = Number(numStr[offset]);

frames.push({
  rows: [
    makeBlockRow(digits, true),
    {
      label: '定位数字',
      cells: numStr.split('').map((ch, idx) => ({
        v: ch,
        cls: idx === offset ? 'answer' : 'active',
      })),
      pointers: [],
      boxes: [],
    },
  ],
  lines: [6, 7],
  vars: { index, digits, start, number, offset },
  caption: `number = ${start} + floor((${index}-1)/${digits}) = ${number}，offset = (${index}-1)%${digits} = ${offset}`,
  title: `定位到整数 ${number} 的第 ${offset} 位（从 0 起）`,
  text: `因为 \`index\` 从 1 开始计数，先减 1 变成 0-based 偏移再做除法和取余，避免正好整除时跳到下一个数。`,
});

frames.push({
  rows: [
    makeBlockRow(digits, true),
    {
      label: '定位数字',
      cells: numStr.split('').map((ch, idx) => ({
        v: ch,
        cls: idx === offset ? 'answer' : 'dim',
      })),
      pointers: [{ idx: offset, label: `ans=${ans}`, pos: 'top', color: 'green' }],
      boxes: [],
    },
  ],
  line: 8,
  vars: { k, number, offset, 返回: ans },
  caption: `to_string(${number})[${offset}] = '${ans}' → 返回 ${ans}`,
  title: `结束：第 ${k} 位数字是 ${ans}`,
  text: `时间复杂度 O(log₁₀ k)，空间复杂度 O(1)。`,
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!/^\d+$/.test(s)) throw new Error('请输入正整数 k，如：12');
const k = Number(s);
if (!Number.isSafeInteger(k) || k < 1 || k > 2147483647) {
  throw new Error('请输入 1 ~ 2147483647 的正整数');
}
return { k };
"""

SPEC = {
    "id": "LCR163",
    "title": "LCR 163 找到第 k 位数字（按位数块跳过定位）",
    "code": CODE,
    "input_label": "选 k：",
    "custom_placeholder": "正整数 k（1~2147483647），如：12",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 k=5 → 5", "input": {"k": 5}, "customText": "5"},
        {"label": "示例2 k=12 → 1", "input": {"k": 12}, "customText": "12"},
        {"label": "2位末边界 k=189 → 9", "input": {"k": 189}, "customText": "189"},
        {"label": "进入3位首字 k=190 → 1", "input": {"k": 190}, "customText": "190"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
