from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/12.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("while (num >= values[i]) {", "if (num >= values[i]) {")
assert "if (num >= values[i]) {" in CODE_BUGGY and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "蓝色 i 指针：当前考察的面值档位（共 13 档，下标 0..12）"},
    {"type": "fill", "color": "green", "text": "绿底格：本轮被选中减去的面值与拼上的符号"},
    {"type": "fill", "color": "slate", "text": "第三行：目前已拼出的罗马字符串 result"},
]
LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "蓝色 i 指针：当前考察的面值档位"},
    {"type": "fill", "color": "green", "text": "绿底格：本次 if 取走一次的面值"},
    {"type": "fill", "color": "rose", "text": "错法：每档最多取 1 次，num 仍大于 0 时 i 继续涨到 13 越界"},
]

GENERATOR_JS = r"""
const values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
const symbols = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"];
const buggy = modeKey === 'buggy';
const frames = [];

let num = input;
const num0 = input;
let result = '';
let pieces = [];

const refIntToRoman = n0 => {
  let n = n0, out = '';
  for (let k = 0; k < 13; k++) {
    while (n >= values[k]) { n -= values[k]; out += symbols[k]; }
  }
  return out;
};
const correctStr = refIntToRoman(num0);

const makeRows = (i, takenFlag = -1, doneIdx = -1) => {
  const valCells = values.map((v, idx) => {
    let cls = '';
    if (idx === doneIdx) cls = 'dim';
    if (idx === i && i < 13) cls = 'active';
    if (idx === takenFlag) cls = 'answer';
    return { v: v, cls, ring: '' };
  });
  const symCells = symbols.map((s, idx) => {
    let cls = '';
    if (idx === doneIdx) cls = 'dim';
    if (idx === i && i < 13) cls = 'active';
    if (idx === takenFlag) cls = 'answer';
    return { v: s, cls, ring: '' };
  });
  const ptrs = (i >= 0 && i < 13) ? [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }] : [];
  const resCells = pieces.length
    ? pieces.map(p => ({ v: p, cls: 'answer' }))
    : [{ v: '·', cls: 'placeholder', hideIndex: true }];
  return [
    { label: 'values（面值表）', cells: valCells, pointers: ptrs, boxes: [] },
    { label: 'symbols', cells: symCells, pointers: [], boxes: [] },
    { label: 'result', cells: resCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: makeRows(-1),
  line: 7,
  vars: { num: num, result: '""' },
  caption: `num = ${num}，面值表 values 从大到小排了 13 档（含 900/400/90/40/9/4 六个特殊减写档），i 从 0 开始`,
  title: `整数转罗马数字：从最大面值 1000 开始逐档往下减`,
  text: '贪心原则：只要剩下的 num 还够减当前档面值 values[i]，就减掉它、拼上对应符号 symbols[i]（while 循环会反复取同一档直到不够为止）；不够减时再换下一档。',
  tone: 'info'
});

for (let i = 0; num > 0; i++) {
  if (i >= values.length) {
    frames.push({
      rows: (() => {
        const rs = makeRows(-1);
        rs[0].cells[12].cls = 'warn';
        rs[0].cells[12].ring = 'rose-solid';
        rs[0].label = 'values（长度只有 13，下标 13 已越界！）';
        return rs;
      })(),
      line: 12,
      vars: { i: i, num: num, result: `"${result}"`, 合法下标范围: '0..12' },
      caption: `i 增加到 ${i} 时 num 仍剩 ${num}（> 0），第 11 行 for 条件 num > 0 继续成立，第 12 行去读 values[${i}] —— 数组越界！ · 答案JSON："越界未定义行为"`,
      title: `错法越界：i = ${i} 超出 values[0..12] 合法范围（C++ 未定义行为）`,
      text: `错法把第 12 行的 while 改成了 if，每档最多只减一次。当前 0..12 档各取过一次后 num 还剩 ${num}，外层 for 的循环条件写的是 num > 0（并没有 i < 13 保护），于是 i 一路涨到 ${i}，下一刻就会访问不存在的 values[${i}]。在真实 C++ 里数组越界读取属于未定义行为：轻则拼出莫名其妙的字符串，重则程序崩溃。这里停止动画，不把偶然跑出的乱码当作确定答案。正确答案应为 "${correctStr}"。`,
      tone: 'warn'
    });
    return frames;
  }

  const ok = num >= values[i];
  if (!ok) {
    frames.push({
      rows: makeRows(i, -1, i - 1),
      line: 12,
      vars: { i: i, num: num, 'values[i]': values[i], 条件: false },
      caption: `第 12 行：num(${num}) < values[${i}](${values[i]})，条件不成立，本档一次也不取，进入 ++i`,
      title: `第 ${i} 档面值 ${values[i]} 太大：num = ${num} 不够减`,
      text: `剩下的 num = ${num} 已经比当前档面值 ${values[i]} 小了，${buggy ? 'if 条件不成立，直接跳到 ++i。' : 'while 条件为假，退出内层循环，跳到 ++i。'}`,
      tone: 'info'
    });
    continue;
  }

  if (buggy) {
    const before = num;
    num -= values[i];
    result += symbols[i];
    pieces.push(symbols[i]);
    frames.push({
      rows: makeRows(i, i, i - 1),
      lines: [12, 13, 14],
      vars: { i: i, 'values[i]': values[i], 减前num: before, 减后num: num, result: `"${result}"` },
      caption: `错法 if (num >= values[i]) 成立一次：num ${before} → ${num}，result 拼上 "${symbols[i]}"（只取一次，不重复减！）`,
      title: `错法第 ${i} 档（${symbols[i]} = ${values[i]}）只取 1 次`,
      text: `if 语句不会重复执行：减完一次后不管 num 还剩多少（现在还剩 ${num}），都会直接执行 for 的 ++i 换到下一档。`,
      tone: 'info'
    });
  } else {
    while (num >= values[i]) {
      const before = num;
      num -= values[i];
      result += symbols[i];
      pieces.push(symbols[i]);
      frames.push({
        rows: makeRows(i, i, i - 1),
        lines: [12, 13, 14],
        vars: { i: i, 'values[i]': values[i], 减前num: before, 减后num: num, result: `"${result}"` },
        caption: `while (num >= values[i]) 成立：num ${before} − ${values[i]} = ${num}，result += "${symbols[i]}" → "${result}"`,
        title: `第 ${i} 档再取一次：拼上 ${symbols[i]}`,
        text: `while 是循环：只要减完以后剩下的 num = ${num} 仍然 ≥ ${values[i]}，马上还会在同一个 i = ${i} 上继续减。这就是为什么 XXX 能拼出 XXX 而不是乱序组合。`,
        tone: 'info'
      });
    }
    frames.push({
      rows: makeRows(i, -1, i),
      line: 12,
      vars: { i: i, num: num, 'values[i]': values[i], 条件: false },
      caption: `内层 while 停止：num(${num}) < values[${i}](${values[i]})，执行 ++i 进入第 ${i + 1} 档`,
      title: `第 ${i} 档已经减干净了（剩 num = ${num}），换下一档`,
      text: num === 0 ? 'num 已经减到 0，回到外层 for 第 11 行检查时 num > 0 为 false，整个循环结束。' : `剩余 num = ${num} 比当前档面值 ${values[i]} 小，内层循环结束，外层 i 加 1 后 num > 0 仍成立，继续往更小面值找。`,
      tone: 'info'
    });
  }
}

frames.push({
  rows: makeRows(-1),
  line: 17,
  vars: { result: `"${result}"`, ...(buggy ? { 正确答案: `"${correctStr}"` } : {}) },
  caption: `num = ${num}，第 11 行 num > 0 不成立，第 17 行 return "${result}"` + (buggy ? `（正确应为 "${correctStr}"）` : '') + ` · 答案JSON：${JSON.stringify(result)}`,
  title: buggy
    ? (result !== correctStr ? `错法返回 "${result}"，正确答案应为 "${correctStr}"` : `错法碰巧也返回 "${result}"`)
    : `返回 result = "${result}"`,
  text: buggy
    ? (result !== correctStr
      ? `本例在数组范围内（i ≤ 12）就把 num 减到了 0（没有触发 i=13 越界），但错法用 if 每档只取一次，不得不用后面的零碎小面值去凑剩下的数，拼出的 "${result}" 完全不符合罗马数字规范。正确答案是 "${correctStr}"。想看笔记点名的越界例请切到预设「3」。`
      : '本例错法各档恰好只取 1 次就把 num 减完了（或结果碰巧相同），最终与正确答案一致。')
    : '每一档都在内层 while 里把能减的都减完再进下一档，大面值在前、小面值在后，得到的罗马数字最简且合法。',
  tone: buggy ? (result !== correctStr ? 'warn' : 'info') : 'success'
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!/^\d+$/.test(t)) throw new Error('请输入一个正整数（1~3999）');
const n = Number(t);
if (!Number.isInteger(n) || n < 1 || n > 3999) throw new Error('输入范围必须是 1~3999 的整数');
return n;
"""

SPEC = {
    "id": "12",
    "title": "力扣 12 整数转罗马数字（面值贪心减法）",
    "input_label": "选整数：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~3999 的整数，如 1994",
    "modes": [
        {"key": "main", "label": "与提交版一致：while 重复取当前档", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：if 每档只取一次", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记点名 num=3（正确 III，错法 i=13 越界）", "input": 3, "customText": "3"},
        {"label": "num=20（正确 XX，错法不越界输出 XIXI）", "input": 20, "customText": "20"},
        {"label": "官方例 1994（错法越界）", "input": 1994, "customText": "1994"},
        {"label": "碰巧一致 num=944（CMXLIV）", "input": 944, "customText": "944"},
        {"label": "碰巧一致 num=4（IV）", "input": 4, "customText": "4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
