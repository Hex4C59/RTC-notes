from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR162.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "high（高位部分）"},
    {"type": "fill", "color": "orange", "text": "cur（当前正在统计的位）"},
    {"type": "fill", "color": "green", "text": "low（低位部分）"},
]

GENERATOR_JS = r"""
const num = input.num;
const digits = String(num).split('').map(Number);
const len = digits.length;
const frames = [];
const contribs = [];

frames.push({
  rows: [
    { label: 'num各位', cells: digits.map(d => ({ v: d })), pointers: [], boxes: [] },
    { label: '各位置贡献', cells: [], pointers: [], boxes: [] },
  ],
  line: 4,
  vars: { num, factor: 1, answer: 0 },
  caption: `从个位 factor=1 开始，逐位拆成 high / cur / low 计算数字 1 的出现次数`,
  title: `初始化：num = ${num}，answer = 0`,
  text: '不逐个枚举 `1..num`，而是固定每一位 `factor`，按 `cur == 0`、`cur == 1`、`cur >= 2` 三种情况直接算出这一位出现 `1` 的总次数。',
});

let factor = 1;
let answer = 0;
while (factor <= num) {
  const high = Math.floor(num / (factor * 10));
  const cur = Math.floor(num / factor) % 10;
  const low = num % factor;
  const posFromRight = Math.round(Math.log10(factor));
  const curIdx = len - 1 - posFromRight;
  let add = 0;
  let rule = '';
  if (cur === 0) {
    add = high * factor;
    rule = `cur == 0：high × factor = ${high} × ${factor} = ${add}`;
  } else if (cur === 1) {
    add = high * factor + low + 1;
    rule = `cur == 1：high × factor + low + 1 = ${high} × ${factor} + ${low} + 1 = ${add}`;
  } else {
    add = (high + 1) * factor;
    rule = `cur >= 2：(high + 1) × factor = (${high} + 1) × ${factor} = ${add}`;
  }
  answer += add;
  contribs.push({ label: `10^${posFromRight}`, add });

  const cells = digits.map((d, k) => ({
    v: d,
    cls: k === curIdx ? 'compare' : (k < curIdx ? 'active' : 'answer'),
  }));
  const boxes = [];
  if (curIdx > 0) boxes.push({ from: 0, to: curIdx - 1, color: 'blue', style: 'dashed', label: `high=${high}` });
  if (curIdx + 1 < len) boxes.push({ from: curIdx + 1, to: len - 1, color: 'green', style: 'dashed', label: `low=${low}` });

  frames.push({
    rows: [
      {
        label: 'num各位',
        cells,
        pointers: [{ idx: curIdx, label: `cur=${cur}`, pos: 'top', color: 'orange' }],
        boxes,
      },
      {
        label: '各位置贡献',
        cells: contribs.map((c, idx) => ({
          v: `${c.label}:+${c.add}`,
          text: `${c.label}:+${c.add}`,
          hideIndex: true,
          cls: idx === contribs.length - 1 ? 'compare' : 'answer',
        })),
        pointers: [],
        boxes: [],
      },
    ],
    lines: [5, 6],
    vars: { factor, high, cur, low, 新增贡献: add, answer },
    caption: rule,
    title: `factor = ${factor}：${cur === 0 ? 'cur==0 少一轮' : cur === 1 ? 'cur==1 加上低位' : 'cur>=2 多一整轮'}（+${add}）`,
    text: `高位 \`high = ${high}\`，当前位 \`cur = ${cur}\`，低位 \`low = ${low}\`。这一位贡献 \`${add}\` 次，累计 \`answer = ${answer}\`。`,
  });

  factor *= 10;
}

frames.push({
  rows: [
    { label: 'num各位', cells: digits.map(d => ({ v: d, cls: 'answer' })), pointers: [], boxes: [] },
    {
      label: '各位置贡献',
      cells: contribs.map(c => ({ v: `${c.label}:+${c.add}`, text: `${c.label}:+${c.add}`, hideIndex: true, cls: 'answer' })),
      pointers: [],
      boxes: [],
    },
  ],
  line: 9,
  vars: { num, answer },
  caption: `factor(${factor}) > num(${num})，循环结束，总计 ${answer} 次`,
  title: `结束：1..${num} 中数字 1 共出现 ${answer} 次`,
  text: num === 0
    ? '`num = 0` 时 `while (factor <= num)` 一次都不进入，直接返回 `0`。'
    : `时间复杂度 O(log₁₀ num)，空间复杂度 O(1)。`,
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!/^\d+$/.test(s)) throw new Error('请输入非负整数，如：13');
const num = Number(s);
if (!Number.isSafeInteger(num) || num < 0 || num > 999999999) {
  throw new Error('请输入 0 ~ 999999999 的整数');
}
return { num };
"""

SPEC = {
    "id": "LCR162",
    "title": "LCR 162 数字 1 的个数（按十进制位统计贡献）",
    "code": CODE,
    "input_label": "选 num：",
    "custom_placeholder": "非负整数（0~999999999），如：13",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 num=0 → 0", "input": {"num": 0}, "customText": "0"},
        {"label": "示例2 num=13 → 6", "input": {"num": 13}, "customText": "13"},
        {"label": "cur=0 例 num=20 → 12", "input": {"num": 20}, "customText": "20"},
        {"label": "三位例 num=125 → 59", "input": {"num": 125}, "customText": "125"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
