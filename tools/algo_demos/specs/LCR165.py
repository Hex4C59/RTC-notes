from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR165.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "当前处理的末尾字符 digits[end]"},
    {"type": "dashed", "color": "blue", "text": "尝试合并的两位 pairValue"},
    {"type": "fill", "color": "green", "text": "已算出的 ways[i]（合法翻译数）"},
    {"type": "badge", "color": "purple", "text": "twoBack（ways[i-2]）"},
    {"type": "badge", "color": "blue", "text": "oneBack（ways[i-1]）"},
]

GENERATOR_JS = r"""
const s = String(input.num);
const len = s.length;
const waysArr = [1, 1];
let twoBack = 1, oneBack = 1;
const frames = [];

const makeRows = (endIdx, pairOk, done) => {
  const dRow = {
    label: 'digits',
    cells: s.split('').map((ch, k) => ({
      v: ch,
      cls: done ? 'answer' : (k === endIdx ? 'compare' : (k < endIdx ? 'dim' : '')),
    })),
    pointers: endIdx >= 1 && endIdx < len ? [{ idx: endIdx, label: `end=${endIdx}`, pos: 'top', color: 'orange' }] : [],
    boxes: endIdx >= 1 && endIdx < len
      ? [{ from: endIdx - 1, to: endIdx, color: pairOk ? 'green' : 'blue', style: 'dashed', label: s.slice(endIdx - 1, endIdx + 1) }]
      : [],
  };
  const wCells = Array.from({ length: len + 1 }, (_, i) => ({
    v: i < waysArr.length ? waysArr[i] : '·',
    cls: i >= waysArr.length ? 'placeholder' : (i === waysArr.length - 1 && done ? 'answer' : ''),
  }));
  const wPtrs = [];
  if (waysArr.length >= 2) {
    wPtrs.push({ idx: waysArr.length - 2, label: `two=${twoBack}`, pos: 'bottom', color: 'purple' });
    wPtrs.push({ idx: waysArr.length - 1, label: `one=${oneBack}`, pos: 'top', color: 'blue' });
  }
  return [dRow, { label: 'ways', cells: wCells, pointers: wPtrs, boxes: [] }];
};

frames.push({
  rows: makeRows(-1, false, false),
  lines: [7, 8, 9],
  vars: { digits: `"${s}"`, twoBack: 1, oneBack: 1 },
  caption: 'ways[0] = 1（空前缀），ways[1] = 1（第一位单独译出）',
  title: `初始化：密文 "${s}"，twoBack=1，oneBack=1`,
  text: '每次向右多看一位 `digits[end]`：单译这一位总能继承 `oneBack` 种方案；若末尾两位组成 `10..25`，还能额外加上 `twoBack` 种方案。',
});

for (let end = 1; end < len; end++) {
  const pairStr = s.slice(end - 1, end + 1);
  const pairValue = Number(pairStr);
  const ok = pairValue >= 10 && pairValue <= 25;
  const oldTwo = twoBack;
  const oldOne = oneBack;
  const ways = oldOne + (ok ? oldTwo : 0);
  twoBack = oldOne;
  oneBack = ways;
  waysArr.push(ways);

  frames.push({
    rows: makeRows(end, ok, false),
    lines: ok ? [11, 12, 13, 14, 15] : [11, 12, 14, 15],
    vars: {
      end,
      pairValue,
      合法两位: ok ? '是 (10..25)' : '否',
      ways,
      twoBack,
      oneBack,
    },
    caption: ok
      ? `"${pairStr}" ∈ [10,25]：ways = ${oldOne} + ${oldTwo} = ${ways}`
      : `"${pairStr}" 不在 [10,25]（如前导0或>25）：只能单译，ways = ${oldOne}`,
    title: `end=${end}（末尾两位 "${pairStr}"）：ways = ${ways}`,
    text: ok
      ? `\`${pairValue}\` 合法，既可以单独译 \`'${s[end]}'\`（\`${oldOne}\` 种），也可以合译 \`"${pairStr}"\`（\`${oldTwo}\` 种），合计 \`${ways}\` 种。`
      : `\`"${pairStr}"\` ${pairValue < 10 ? '有前导 0，不能当两位数' : '大于 25，没有对应字母'}，只能继承 \`oneBack = ${oldOne}\`。`,
  });
}

frames.push({
  rows: makeRows(len, false, true),
  line: 17,
  vars: { ciphertext: input.num, 返回: oneBack },
  caption: `全部 ${len} 位处理完毕，共 ${oneBack} 种解密结果`,
  title: `结束：返回 oneBack = ${oneBack}`,
  text: len === 1
    ? '只有 1 位数字时 `for` 循环不执行，直接返回初值 `oneBack = 1`。'
    : '只需保留最近两个状态变量，时间复杂度 O(log₁₀ n)、空间复杂度 O(1)（忽略字符串）。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!/^\d+$/.test(s)) throw new Error('请输入非负整数，如：216612');
const num = Number(s);
if (!Number.isSafeInteger(num) || num < 0 || num > 2147483647) {
  throw new Error('请输入 0 ~ 2147483647 的非负整数');
}
return { num };
"""

SPEC = {
    "id": "LCR165",
    "title": "LCR 165 解密数字（滚动变量动态规划）",
    "code": CODE,
    "input_label": "选密文：",
    "custom_placeholder": "非负整数（0~2147483647），如：216612",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 216612 → 6", "input": {"num": 216612}, "customText": "216612"},
        {"label": "含0边界 1203 → 3", "input": {"num": 1203}, "customText": "1203"},
        {"label": "单数字 0 → 1", "input": {"num": 0}, "customText": "0"},
        {"label": "上限边界 25 → 2", "input": {"num": 25}, "customText": "25"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
