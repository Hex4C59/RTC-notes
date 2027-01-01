from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR138.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "i（当前扫描字符）"},
    {"type": "fill", "color": "green", "text": "标志位为 true / 合法收尾"},
    {"type": "fill", "color": "orange", "text": "遇到正负号 / 小数点 / 指数 e"},
    {"type": "fill", "color": "rose", "text": "非法字符或结尾缺数字"},
]

GENERATOR_JS = r"""
const s = input.s;
const chars = Array.from(s);
const n = chars.length;
const frames = [];

const makeRows = (idx, digit, dot, exp, expDigit, clsAtIdx) => [
  {
    label: 's',
    cells: n
      ? chars.map((ch, k) => ({
          v: ch === ' ' ? '␣' : ch,
          cls: k === idx ? (clsAtIdx || 'active') : (k < idx ? 'dim' : '')
        }))
      : [{ v: '∅', cls: 'placeholder' }],
    pointers: idx >= 0 && idx < n ? [{ idx, label: `i=${idx}`, pos: 'top', color: clsAtIdx === 'warn' ? 'rose' : (clsAtIdx === 'compare' ? 'orange' : 'blue') }] : [],
    boxes: []
  },
  {
    label: 'flags',
    cells: [
      { v: `d:${digit ? 'T' : 'F'}`, cls: digit ? 'answer' : 'dim' },
      { v: `.:${dot ? 'T' : 'F'}`, cls: dot ? 'compare' : 'dim' },
      { v: `e:${exp ? 'T' : 'F'}`, cls: exp ? 'compare' : 'dim' },
      { v: `eD:${expDigit ? 'T' : 'F'}`, cls: expDigit ? 'answer' : 'warn' }
    ],
    pointers: [],
    boxes: []
  }
];

let i = 0;
while (i < n && chars[i] === ' ') i++;
if (i === n) {
  frames.push({
    rows: makeRows(-1, false, false, false, true, 'warn'),
    line: 5,
    vars: { i, n, ret: false },
    caption: '跳过前导空格后已到末尾（全空或全空格），直接返回 false',
    title: '边界：无有效字符',
    text: '第 5 行拦截空字符串和纯空格字符串。',
    tone: 'warn'
  });
  frames.push({
    rows: makeRows(-1, false, false, false, true, 'warn'),
    line: 5,
    vars: { ret: false },
    caption: '返回 false',
    title: '结束：不是有效数字',
    text: '时间 O(n)，空间 O(1)。',
    tone: 'warn'
  });
  return frames;
}

if (i > 0) {
  frames.push({
    rows: makeRows(i, false, false, false, true, 'active'),
    line: 5,
    vars: { skippedSpaces: i, nextChar: chars[i] },
    caption: `跳过 ${i} 个前导空格，停在 i=${i}（'${chars[i]}'）`,
    title: '跳过前导空格',
    text: '有效数字允许前后带空格，但不允许中间出现空格。'
  });
}

if (chars[i] === '+' || chars[i] === '-') {
  frames.push({
    rows: makeRows(i, false, false, false, true, 'compare'),
    line: 6,
    vars: { i, sign: chars[i] },
    caption: `消费开头符号 '${chars[i]}'，进入主循环`,
    title: `读取正负号 '${chars[i]}'`,
    text: '开头最多允许一个 `+` 或 `-`。'
  });
  i++;
}

let digit = false, dot = false, exp = false, expDigit = true;
frames.push({
  rows: makeRows(Math.min(i, Math.max(0, n - 1)), digit, dot, exp, expDigit, 'active'),
  line: 7,
  vars: { digit, dot, exp, expDigit },
  caption: '初始化 4 个状态标志：digit=F, dot=F, exp=F, expDigit=T',
  title: '初始化状态机标志',
  text: '只要出现 `e/E`，立刻把 `expDigit` 置为 `false`，强迫后面至少再读到一位数字。'
});

for (; i < n; i++) {
  const c = chars[i];
  if (c >= '0' && c <= '9') {
    digit = true;
    if (exp) expDigit = true;
    frames.push({
      rows: makeRows(i, digit, dot, exp, expDigit, 'answer'),
      line: 9,
      vars: { i, c, digit, exp, expDigit },
      caption: `读到数字 '${c}'：digit = true${exp ? '，且已在指数部分故 expDigit = true' : ''}`,
      title: `数字 '${c}'`,
      text: '第 9 行更新 `digit` 与（如果已过 `e/E`）`expDigit`。'
    });
  } else if (c === '.' && !dot && !exp) {
    dot = true;
    frames.push({
      rows: makeRows(i, digit, dot, exp, expDigit, 'compare'),
      line: 10,
      vars: { i, c, dot: true },
      caption: `首次在指数前读到小数点 '.'，dot = true`,
      title: "小数点 '.'",
      text: '小数点只能出现一次，且不能出现在 `e/E` 之后。'
    });
  } else if ((c === 'e' || c === 'E') && !exp && digit) {
    exp = true;
    expDigit = false;
    let extra = '';
    if (i + 1 < n && (chars[i + 1] === '+' || chars[i + 1] === '-')) {
      extra = ` 并紧接消费指数符号 '${chars[i + 1]}'`;
      i++;
    }
    frames.push({
      rows: makeRows(i, digit, dot, exp, expDigit, 'compare'),
      line: 11,
      vars: { i, c, exp: true, expDigit: false },
      caption: `读到指数标记 '${c}'${extra}；等待指数数字（expDigit = false）`,
      title: `进入指数部分 '${c}'`,
      text: '第 11 行要求指数前必须已有数字（`digit == true`），且指数只能出现一次。'
    });
  } else if (c === ' ') {
    while (i < n && chars[i] === ' ') i++;
    const ok = i === n && digit && expDigit;
    frames.push({
      rows: makeRows(Math.min(i, n - 1), digit, dot, exp, expDigit, ok ? 'answer' : 'warn'),
      line: 12,
      vars: { i, n, digit, expDigit, ret: ok },
      caption: ok
        ? `尾部全是空格且 digit=T, expDigit=T → 返回 true`
        : `空格后仍有非空格或缺少数字 → 返回 false`,
      title: ok ? '结束：有效数字' : '结束：无效数字',
      text: '遇到空格后只允许再出现空格。',
      tone: ok ? 'success' : 'warn'
    });
    return frames;
  } else {
    frames.push({
      rows: makeRows(i, digit, dot, exp, expDigit, 'warn'),
      line: 13,
      vars: { i, c, dot, exp, digit, ret: false },
      caption: `位置 i=${i} 的字符 '${c}' 违反当前状态规则 → 返回 false`,
      title: `非法字符 '${c}'`,
      text: '可能原因：重复小数点、指数后出现小数点、重复 `e/E`、`e` 前无数字或遇到字母。',
      tone: 'warn'
    });
    return frames;
  }
}

const ok = digit && expDigit;
frames.push({
  rows: makeRows(-1, digit, dot, exp, expDigit, ''),
  line: 15,
  vars: { digit, expDigit, ret: ok },
  caption: `扫描完毕：返回 digit(${digit}) && expDigit(${expDigit}) = ${ok}`,
  title: ok ? '结束：有效数字 (true)' : '结束：无效数字 (false)',
  text: '时间 O(n)，状态标志空间 O(1)。',
  tone: ok ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length > 16) throw new Error('请输入不超过 16 个字符的字符串，如：  +3.14e-2  ');
return { s };
"""

SPEC = {
    "id": "LCR138",
    "title": "LCR 138 有效数字（四标志状态机解析）",
    "code": CODE,
    "input_label": "选字符串：",
    "custom_placeholder": "输入待测字符串（0~16 字符），如：+3.14e-2",
    "legend": LEGEND,
    "cases": [
        {"label": "\"  +3.14e-2  \" → T", "input": {"s": "  +3.14e-2  "}, "customText": "  +3.14e-2  "},
        {"label": "\".5\" → T", "input": {"s": ".5"}, "customText": ".5"},
        {"label": "\"1e\" → F", "input": {"s": "1e"}, "customText": "1e"},
        {"label": "\"1.2.3\" → F", "input": {"s": "1.2.3"}, "customText": "1.2.3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
