from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/136.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("answer ^= value;", "answer |= value;")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "index（当前读到的位置）"},
    {"type": "fill", "color": "orange", "text": "当前参与异或的数 value"},
    {"type": "fill", "color": "purple", "text": "本轮发生变化的二进制位"},
    {"type": "fill", "color": "green", "text": "最终结果（未成对的那个数）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "index（当前读到的位置）"},
    {"type": "fill", "color": "orange", "text": "当前参与按位或的数 value"},
    {"type": "fill", "color": "purple", "text": "本轮从 0 变 1 的二进制位（只进不出）"},
    {"type": "fill", "color": "rose", "text": "按位或留下的多余 1 位"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const n = nums.length;
const buggy = modeKey === 'buggy';
const L = (m, b) => buggy ? b : m;

const correctXor = nums.reduce((a, b) => a ^ b, 0);

let answer = 0;
const frames = [];
const bitCells = (val, prevVal, mark) => {
  const arr = [];
  for (let bit = 3; bit >= 0; bit--) {
    const b = (val >> bit) & 1;
    const pb = (prevVal >> bit) & 1;
    arr.push({ v: b, cls: mark && b !== pb ? 'written' : '', hideIndex: true });
  }
  return arr;
};

frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v })), pointers: n ? [{ idx: 0, label: 'i=0', pos: 'top', color: 'blue' }] : [], boxes: [] },
    { label: '二进制', cells: bitCells(0, 0, false), pointers: [], boxes: [] }
  ],
  line: 7,
  vars: { answer: 0, 二进制: '0000' },
  caption: '初始 answer = 0（二进制 0000，4 个格子从左到右是位 3、2、1、0）',
  title: 'answer 从 0 开始累加异或',
  text: '异或运算 `^` 的规则是「相同为 0，不同为 1」，并且满足交换律和结合律。所以同一个数异或两次就会变回 0（`x ^ x = 0`），而 `0 ^ x = x`。把数组全异或一遍，成对出现的数会互相消掉。'
});

for (let i = 0; i < n; i++) {
  const value = nums[i];
  const prev = answer;
  answer = buggy ? (answer | value) : (answer ^ value);
  const dupIdx = nums.findIndex((v, j) => j < i && v === value);

  frames.push({
    rows: [
      { label: 'nums', cells: nums.map((v, j) => {
          let cls = j === i ? 'compare' : (j < i ? 'dim' : '');
          return { v, cls, ring: j === dupIdx ? 'orange-dashed' : '' };
        }), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
      { label: '二进制', cells: bitCells(answer, prev, true), pointers: [], boxes: [] }
    ],
    lines: [8, 9],
    vars: { value, 运算前: prev, answer, 二进制: answer.toString(2).padStart(4, '0') },
    caption: buggy ? `${prev} (${prev.toString(2).padStart(4, '0')}) | ${value} (${value.toString(2).padStart(4, '0')}) = ${answer}` : `${prev} ^ ${value} = ${answer}（橙色虚线框是之前出现过的相同值，若存在）`,
    title: buggy ? `按位或：${prev} | ${value} = ${answer}` : `异或：${prev} ^ ${value} = ${answer}`,
    text: buggy
      ? `错法用按位或 \`|=\`：只要某一位在任何一个数里出现过 1，结果里这一位就永远是 1，后面的 1 不会再把它清回 0。黄底格就是这次被置成 1 的位。`
      : (dupIdx >= 0
        ? `值 ${value} 之前在下标 ${dupIdx} 也出现过（橙色虚线框）。每一位上相同的两个 1 异或后变 0，这一对 ${value} 的影响被抵消掉了。`
        : `当前 value = ${value}，逐位异或后 answer 变为 ${answer}。二进制里发生 0/1 变化的位标成了黄底。`),
    tone: buggy ? 'warn' : 'info'
  });
}

const wrong = buggy && answer !== correctXor;
const finalBits = bitCells(answer, answer, false).map((c, idx) => {
  const bit = 3 - idx;
  const extra = buggy && ((answer >> bit) & 1) === 1 && ((correctXor >> bit) & 1) === 0;
  return Object.assign({}, c, { cls: wrong && extra ? 'warn' : 'answer' });
});

frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v, cls: 'dim' })), pointers: [], boxes: [] },
    { label: '二进制', cells: finalBits, pointers: [], boxes: [] }
  ],
  line: 11,
  vars: { answer, 二进制: answer.toString(2).padStart(4, '0'), 正确答案: correctXor },
  caption: wrong ? `错法返回 ${answer}，正确异或结果应为 ${correctXor}` : `循环结束：answer = ${answer}，二进制 ${answer.toString(2).padStart(4, '0')}`,
  title: wrong ? `错法结果：返回 ${answer}，正确答案应为 ${correctXor}` : `返回 answer = ${answer}`,
  text: wrong
    ? `按位或把历史出现过的 1 全部留在了结果里（红底格就是多出来的 1 位）。正确做法用异或 \`^=\`，成对相同的数会在对应位上互相清零，只留下只出现一次的数 ${correctXor}。`
    : `数组里其余数都成对抵消了，最后剩下的 answer = ${answer} 就是那个只出现一次的元素。`,
  tone: wrong ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = text.trim().split(/\s+/).filter(Boolean);
if (!parts.length) throw new Error('请输入非空数组（元素范围 0~15）');
if (parts.length > 20) throw new Error('最多演示 20 个元素');
const nums = parts.map(Number);
if (nums.some(x => !Number.isInteger(x) || x < 0 || x > 15)) throw new Error('为了看清二进制位，演示输入限 0~15 的非负整数');
return { nums: nums };
"""

SPEC = {
    "id": "136",
    "title": "力扣 136 只出现一次的数字（异或消去 + 二进制位）",
    "modes": [
        {"key": "main", "label": "与提交版一致（按位异或 ^=）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：按位或 |=", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组：",
    "custom_placeholder": "格式: 0~15 整数数组（其余数成对），如 4 1 4 2 1",
    "cases": [
        {"label": "示例1 [2,2,1]", "input": {"nums": [2, 2, 1]}, "customText": "2 2 1"},
        {"label": "示例2 [4,1,2,1,2]", "input": {"nums": [4, 1, 2, 1, 2]}, "customText": "4 1 2 1 2"},
        {"label": "手算 [4,1,4,2,1]", "input": {"nums": [4, 1, 4, 2, 1]}, "customText": "4 1 4 2 1"},
        {"label": "错法典型 [6,6,3]", "input": {"nums": [6, 6, 3]}, "customText": "6 6 3"},
        {"label": "单个元素 [9]", "input": {"nums": [9]}, "customText": "9"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
