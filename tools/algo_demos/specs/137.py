# -*- coding: utf-8 -*-
"""力扣 137 —— 动画 spec（第 22 组：整数表示与数值边界 / 只出现一次的数字 II）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/137.hpp").read_text(encoding="utf-8").strip()

# 错法：照搬只出现一次时的 result ^= value 写法（替换第 7~21 行，保持行数一致）
_old_body = """        long long result = 0;
        for (int bit = 0; bit < 32; ++bit) {
            int ones = 0;
            for (int value : nums) {
                std::uint32_t bits = static_cast<std::uint32_t>(value);
                ones += static_cast<int>((bits >> bit) & 1u);
            }
            if (ones % 3 == 1) {
                long long weight = 1LL << bit;
                if (bit == 31)
                    result -= weight;
                else
                    result += weight;
            }
        }"""
_new_lines = [
    "        int result = 0; // 错法：照搬出现一次时的整体异或",
    "        for (int value : nums) {",
    "            result ^= value;",
    "        }",
    "        return result;",
]
_new_body = "\n".join(_new_lines + [""] * (len(_old_body.split("\n")) - len(_new_lines)))
assert CODE_MAIN.count(_old_body) == 1
CODE_BUGGY = CODE_MAIN.replace(_old_body, _new_body)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在统计的 bit 列上值为 1 的数组元素"},
    {"type": "fill", "color": "blue", "text": "蓝底格：已统计的非零 ones 计数（每行左起为 bit15…bit0，右侧「计低位」最右格是 bit0）"},
    {"type": "fill", "color": "green", "text": "绿底格：余数为 1、已写入 result 的位（bit31 权重为负）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在异或的数组元素"},
    {"type": "fill", "color": "rose", "text": "红底格：错法整体异或后，出现 3 次的数仍留下 1（异或只统计奇偶性）"},
]

PARSE_JS = r"""
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入数组，如 5 2 5 5（除一个数外，其余数都恰好出现 3 次）');
const inner = raw.replace(/^\[|\]$/g, '').trim();
const toks = inner.split(/[\s,，]+/).filter(Boolean);
if (!toks.length) throw new Error('数组不能为空');
if (toks.some(s => !/^[+-]?\d+$/.test(s))) throw new Error('元素需为十进制整数');
const nums = toks.map(Number);
if (nums.length < 1 || nums.length > 13) throw new Error('演示限 1~13 个整数（长度需满足 3k+1）');
if ((nums.length - 1) % 3 !== 0) throw new Error('除只出现一次的数外，其余数都应恰好出现 3 次（长度需为 3k+1，如 4、7、10）');
if (nums.some(v => !Number.isSafeInteger(v) || v < -2147483648 || v > 2147483647)) throw new Error('元素需在 int32 范围（-2147483648 ~ 2147483647）内');
const freq = new Map();
for (const v of nums) freq.set(v, (freq.get(v) || 0) + 1);
let singles = 0;
for (const [, c] of freq) {
  if (c === 1) singles++;
  else if (c !== 3) throw new Error('每个数只能出现 1 次或 3 次（题目保证恰好一个数出现 1 次，其余都出现 3 次）');
}
if (singles !== 1) throw new Error('题目保证恰好有一个数出现 1 次，其余数都出现 3 次');
return { nums };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const nums = input.nums.slice();
const n = nums.length;
const frames = [];
const toU32 = v => v >>> 0;
const bin32 = v => toU32(v).toString(2).padStart(32, '0');

// 独立参考：按出现次数找只出现 1 次的那个数
const freq = new Map();
for (const v of nums) freq.set(v, (freq.get(v) || 0) + 1);
let refAns = 0;
for (const [v, c] of freq) if (c === 1) refAns = v;

if (buggy) {
  // 精确模拟错法：整体异或
  let result = 0;
  const row = (hlIdx, doneUpTo) => {
    const cells = nums.map((v, idx) => {
      let cls = '';
      if (idx < doneUpTo) cls = 'dim';
      if (idx === hlIdx) cls = 'compare';
      return { v, cls };
    });
    return [
      { label: '数组', cells, pointers: hlIdx >= 0 ? [{ idx: hlIdx, label: 'value', color: 'orange' }] : [], boxes: [] },
      { label: '异或', cells: [{ v: result, cls: hlIdx >= 0 ? 'active' : 'answer' }], pointers: [], boxes: [] },
    ];
  };
  frames.push({
    rows: row(-1, 0),
    lines: [7, 8],
    vars: { result: 0, nums: '[' + nums.join(', ') + ']' },
    caption: '错法照搬「只出现一次」的写法：result 初始 0，准备依次与每个元素异或',
    title: '错法初始化：准备用整体异或代替逐位模 3',
    text: '异或只能记录每一位出现次数的奇偶性：出现偶数次会抵消为 0，出现奇数次会留下。出现 3 次是奇数次，异或后不会消失，会和只出现 1 次的目标混在一起。',
  });
  for (let idx = 0; idx < n; idx++) {
    result = (result ^ nums[idx]) | 0;
    frames.push({
      rows: row(idx, idx + 1),
      lines: [8, 9],
      vars: { 当前值: nums[idx], result, 已处理: `${idx + 1} / ${n}` },
      caption: `result ^= ${nums[idx]} → result = ${result}`,
      title: `异或 ${nums[idx]}：result 变为 ${result}`,
      text: idx === n - 1
        ? '全部元素异或结束，下面看错法的返回值与正确结果的差距。'
        : '继续把下一个元素按值异或进 result。',
      tone: 'info',
    });
  }
  const wrong = result !== refAns;
  frames.push({
    rows: [{ label: '数组', cells: nums.map(v => ({ v, cls: '' })), pointers: [], boxes: [] },
           { label: '异或', cells: [{ v: result, cls: wrong ? 'warn' : 'answer' }], pointers: [], boxes: [] }],
    lines: [11],
    vars: { 错法返回: result, 正确答案: refAns, 是否一致: wrong ? '否' : '是' },
    caption: (wrong ? `错法返回 ${result}，正确应为 ${refAns}` : `错法碰巧返回 ${result}（本例所有非目标值异或后恰好抵消）`) + ` · 答案JSON：${result}`,
    title: wrong ? `错法返回 ${result} ≠ 正确 ${refAns}` : `错法碰巧返回 ${result}`,
    text: wrong
      ? `出现 3 次的数在异或中按奇数次留下，结果混入了多余位（例如 3 个 5 异或得到 5）。正确解要统计每一位 1 的个数并对 3 取余，余 1 才写入该位。`
      : `本例碰巧一致：${result} 与正确答案相同。换成含 3 次出现的反例（如 1,1,1,2）即可看到分歧。`,
    tone: wrong ? 'warn' : 'info',
  });
  return frames;
}

// 主模式：逐位统计
let resultLL = 0; // 模拟 long long result
const resultBits = new Set();
const onesByBit = new Array(32).fill(0);

function makeRows(curBit, opt = {}) {
  const numsCells = nums.map((v, idx) => {
    const b = (toU32(v) >> curBit) & 1;
    let cls = '';
    if (opt.hl) {
      if (opt.hl.includes(idx)) cls = 'compare';
      else cls = 'dim';
    } else if (curBit !== null && curBit !== undefined) {
      cls = b === 1 ? 'compare' : '';
    }
    return { v, cls };
  });
  // 32 位计数拆成高 16 位和低 16 位两行（下标 0..15 表示低 16 位的 bit0..bit15？为直观按 bit0 在右）
  const countRow = (hi) => {
    const cells = [];
    for (let idx = 0; idx < 16; idx++) {
      const bitPos = hi ? 31 - idx : 15 - idx;
      const cnt = onesByBit[bitPos];
      let cls = '';
      if (bitPos === curBit) cls = 'compare';
      else if (cnt > 0) cls = 'active';
      if (resultBits.has(bitPos)) cls = 'answer';
      cells.push({ v: cnt, cls, hideIndex: true });
    }
    return cells;
  };
  const resRow = (hi) => {
    const cells = [];
    for (let idx = 0; idx < 16; idx++) {
      const bitPos = hi ? 31 - idx : 15 - idx;
      let cls = '';
      if (bitPos === curBit) cls = 'compare';
      else if (resultBits.has(bitPos)) cls = 'answer';
      cells.push({ v: resultBits.has(bitPos) ? 1 : 0, cls, hideIndex: true });
    }
    return cells;
  };
  return [
    { label: '数组', cells: numsCells, pointers: [], boxes: [] },
    { label: '计高位', cells: countRow(true), pointers: [], boxes: [] },
    { label: '计低位', cells: countRow(false), pointers: [], boxes: [] },
    { label: 'res高', cells: resRow(true), pointers: [], boxes: [] },
    { label: 'res低', cells: resRow(false), pointers: [], boxes: [] },
  ];
}

function pushF(opt) {
  frames.push({
    rows: makeRows(opt.curBit, opt),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

pushF({
  curBit: null,
  lines: [7],
  vars: { nums: '[' + nums.join(', ') + ']', result: 0 },
  caption: 'result 从 0 开始；接下来对 bit = 0..31 每一位，统计所有元素该位中 1 的个数',
  title: '初始化：把结果拆成 32 个独立的二进制列',
  text: '每个数出现 3 次时，它们对任意一位的贡献都是 0 或 3（3 的倍数）。所以统计所有元素在第 bit 位上 1 的个数 ones，再对 3 取余：余 1 说明只出现 1 次的那个数这一位是 1，否则这一位是 0。',
});

for (let bit = 0; bit < 32; bit++) {
  let ones = 0;
  const hlIdx = [];
  for (let idx = 0; idx < n; idx++) {
    if (((toU32(nums[idx]) >> bit) & 1) === 1) { ones++; hlIdx.push(idx); }
  }
  onesByBit[bit] = ones;
  const keep = ones % 3 === 1;
  pushF({
    curBit: bit, hl: hlIdx,
    lines: [8, 9, 10, 11, 12, 13, 14],
    vars: { bit, ones, 'ones % 3': ones % 3, 结论: keep ? '余 1 → 这一位写 1' : '余 0 或 2 → 这一位写 0' },
    caption: `bit = ${bit}：数组里该位为 1 的有 ${hlIdx.length} 个（橙格），ones = ${ones}，${ones} % 3 = ${ones % 3}${keep ? ' → 余 1，目标数这一位是 1' : ' → 目标数这一位是 0'}`,
    title: `bit = ${bit}：ones = ${ones}，${ones} % 3 = ${ones % 3}`,
    text: `逐元素取 (value >> bit) & 1 相加得到 ones。若只出现 1 次的数这一位为 1，3 个一组的数各贡献 0 或 3，总和必为 3k+1；否则为 3k。`,
  });
  if (keep) {
    const weight = 2 ** bit;
    if (bit === 31) resultLL -= weight;
    else resultLL += weight;
    resultBits.add(bit);
    pushF({
      curBit: bit, hl: hlIdx,
      lines: [14, 15, 16, 17, 18, 19],
      vars: { bit, weight: bit === 31 ? '-2^31（符号位负权重）' : `2^${bit} = ${weight}`, result: resultLL },
      caption: bit === 31
        ? `第 16–17 行：bit = 31 是符号位，result -= 2^31（1LL << 31），result = ${resultLL}`
        : `第 18–19 行：result += 1LL << ${bit}（${weight}），result = ${resultLL}`,
      title: bit === 31 ? 'bit = 31：最高位用负权重减去 2^31' : `bit = ${bit}：把 2^${bit} 加进 result`,
      text: bit === 31
        ? 'int 的第 31 位是符号位，权重是 -2^31 而不是 +2^31。用 long long 计算 1LL << 31 再按负权重处理，最后转回 int 才不会溢出。'
        : `该位余数为 1，把权重 2^${bit} 累加到 result。`,
      tone: 'info',
    });
  }
}

const ans = resultLL | 0;
const wrong = ans !== refAns;
pushF({
  curBit: null,
  lines: [22],
  vars: { 返回: ans, 正确答案: refAns, 是否一致: wrong ? '否' : '是' },
  caption: `32 位统计完毕，返回 static_cast<int>(result) = ${ans}` + ` · 答案JSON：${ans}`,
  title: `返回 ${ans}：32 列中余 1 的位拼出的数`,
  text: `每一位都独立按「出现次数模 3」还原，符号位单独按负权重处理。数组 [${nums.join(', ')}] 中只出现 1 次的数是 ${refAns}，返回 ${ans}。`,
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

SPEC = {
    "id": "137",
    "title": "力扣 137 只出现一次的数字 II（逐位统计 1 的个数模 3）",
    "input_label": "选数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 5 2 5 5（一个数出现 1 次，其余都出现 3 次）",
    "modes": [
        {"key": "main", "label": "与提交版一致：32 位逐列统计并对 3 取余", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：照搬整体异或 result ^= value", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 [1,1,1,2]（正 2 错 3）", "input": {"nums": [1, 1, 1, 2]}, "customText": "1 1 1 2"},
        {"label": "官方示例 [5,2,5,5]（正 2 错 7）", "input": {"nums": [5, 2, 5, 5]}, "customText": "5 2 5 5"},
        {"label": "含负数 [3,-2,3,3]（正 -2 错 3）", "input": {"nums": [3, -2, 3, 3]}, "customText": "3 -2 3 3"},
        {"label": "单个负数 [-1]（错法碰巧 -1）", "input": {"nums": [-1]}, "customText": "-1"},
        {"label": "结果为零 [-9,-9,-9,0]（正 0 错 -9）", "input": {"nums": [-9, -9, -9, 0]}, "customText": "-9 -9 -9 0"},
        {"label": "符号位反例 [0,0,0,-2147483648]（正错同 -2147483648）", "input": {"nums": [0, 0, 0, -2147483648]}, "customText": "0 0 0 -2147483648"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
