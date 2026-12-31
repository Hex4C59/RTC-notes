from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/224.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "subtotal = outer.subtotal + outer.sign * subtotal;",
    "subtotal = outer.subtotal + subtotal;",
    1,
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在读的运算符 / 括号；蓝虚线框：一次读完的多位数字"},
    {"type": "fill", "color": "blue", "text": "蓝框格：当前最内层括号对应的栈顶 Frame（累计栈与符号栈同一位置共同描述一个 Frame）"},
    {"type": "fill", "color": "green", "text": "绿底格：左括号刚压入的外层累计值，或最终合并收敛到的答案"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底说明 / 橙框提醒：当外层符号是 -1 时，错法漏乘 outer.sign 把括号整体算成了相加"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前处理位置；「符号栈」保存的是括号前那个运算符的正负号（1 或 -1）"},
    {"type": "fill", "color": "green", "text": "绿底格：括号内子表达式的计算结果（括号里第一项的符号从 sign=1 重新算起）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const s = input;
const chars = s.split('');
const pending = []; // { subtotal, sign }
let subtotal = 0, sign = 1, i = 0;

// 独立暴力参考解：递归下降解析表达式（expr := term (('+'|'-') term)*），完全不使用符号栈
const refAns = (() => {
  let p = 0;
  const parseExpr = () => {
    let val = parseTerm();
    while (p < s.length) {
      while (p < s.length && s[p] === ' ') p++;
      if (s[p] !== '+' && s[p] !== '-') break;
      const op = s[p++];
      const r = parseTerm();
      val = op === '+' ? val + r : val - r;
    }
    return val;
  };
  const parseTerm = () => {
    while (p < s.length && s[p] === ' ') p++;
    let neg = 1;
    if (s[p] === '-') { neg = -1; p++; }
    while (p < s.length && s[p] === ' ') p++;
    if (s[p] === '(') { p++; const v = parseExpr(); while (p < s.length && s[p] !== ')') p++; p++; return neg * v; }
    let num = 0;
    while (p < s.length && s[p] >= '0' && s[p] <= '9') { num = num * 10 + Number(s[p]); p++; }
    return neg * num;
  };
  return parseExpr();
})();

const frames = [];
const fmtShort = (v) => {
  const str = String(v);
  return str.length > 7 ? str.slice(0, 6) + '…' : v;
};

const makeRows = (curI, hiLast, numRange, done) => {
  const cells0 = chars.map((c, idx) => {
    let cls = idx < curI ? 'dim' : '';
    if (idx === curI) cls = 'compare';
    return { v: c === ' ' ? '␣' : c, cls };
  });
  const p0 = (curI >= 0 && curI < chars.length) ? [{ idx: curI, label: 'i', color: 'blue' }] : [];
  const boxes = numRange && numRange[1] >= numRange[0] ? [{ from: numRange[0], to: numRange[1], color: 'blue', style: 'dashed' }] : [];
  const cells1 = pending.map((f, idx) => ({
    v: fmtShort(f.subtotal),
    cls: hiLast && idx === pending.length - 1 ? 'compare' : (idx === pending.length - 1 ? 'active' : ''),
  }));
  const cells2 = pending.map((f, idx) => ({
    v: f.sign,
    cls: hiLast && idx === pending.length - 1 ? 'compare' : (idx === pending.length - 1 ? 'active' : ''),
  }));
  return [
    { label: '算式', cells: cells0, pointers: p0, boxes },
    { label: '累计栈', cells: cells1, pointers: [], boxes: [] },
    { label: '符号栈', cells: cells2, pointers: [], boxes: [] },
  ];
};

frames.push({
  rows: makeRows(0, false, null, false),
  lines: [11, 12, 13, 14, 15],
  vars: { subtotal, sign, i, 括号栈深: 0 },
  caption: `初始 subtotal = 0，待用符号 sign = +1，i = 0`,
  title: '同一层只有加减：用 subtotal 累计值和 sign 待用符号逐层计算',
  text: '遇到左括号时把外层的 (subtotal, sign) 一起压栈，然后 subtotal 归零、sign 归 +1 开始算括号里面；遇到右括号时把括号整体结果乘回外层的 sign 再加回外层 subtotal。',
});

while (i < s.length) {
  const symbol = s[i];
  if (symbol >= '0' && symbol <= '9') {
    const startI = i;
    let number = 0;
    while (i < s.length && s[i] >= '0' && s[i] <= '9') {
      number = number * 10 + (s[i].charCodeAt(0) - 48);
      i++;
    }
    const before = subtotal;
    subtotal += sign * number;
    frames.push({
      rows: makeRows(i, false, [startI, i - 1], false),
      lines: [17, 18, 19, 20, 21, 23],
      vars: { 读到的多位数: number, 待用符号sign: sign, 原subtotal: before, 新subtotal: subtotal },
      caption: `读多位数 ${number}：subtotal = ${before} + (${sign}) × ${number} = ${subtotal}`,
      title: `一次读完整个数字 ${number}，乘上待用符号 ${sign > 0 ? '+1' : '-1'} 并入本层累计`,
      text: `内层 while 连续吞掉所有数字位，i 直接跳到 ${i}（指向下一个非数字字符，所以外层不再 ++i，而是 continue）。本层累计值从 ${before} 变成 ${subtotal}。`,
    });
    continue;
  }

  if (symbol === '+' || symbol === '-') {
    sign = symbol === '+' ? 1 : -1;
    i++;
    frames.push({
      rows: makeRows(i, false, null, false),
      lines: [26, 27, 37],
      vars: { 运算符: symbol, 新sign: sign, subtotal },
      caption: `读运算符 '${symbol}'：更新待用符号 sign = ${sign}，本层 subtotal 保持 ${subtotal} 不变`,
      title: `符号 '${symbol}' 只改待用符号 sign，留给下一个数字或括号`,
      text: `外层 sign 表示「下一个数（或下一对括号整体）要以正号还是负号加入本层 subtotal」。这里把 sign 设为 ${sign}，等读下一个数或右括号合并时再用。`,
    });
  } else if (symbol === '(') {
    pending.push({ subtotal, sign });
    subtotal = 0; sign = 1;
    i++;
    frames.push({
      rows: makeRows(i, true, null, false),
      lines: [28, 29, 30, 31],
      vars: { 压入外层subtotal: pending[pending.length - 1].subtotal, 压入外层sign: pending[pending.length - 1].sign, 新subtotal: 0, 新sign: 1 },
      caption: `左括号 (：把外层 {${pending[pending.length - 1].subtotal}, ${pending[pending.length - 1].sign}} 压栈，本层从 0 和 sign=1 重新算`,
      title: '左括号 (：外层现场打包进栈，括号内部从干净的 0 和 +1 开始',
      text: `括号外已经累积的 subtotal 和外层符号一起存进 Frame。为什么 sign 要重置为 1？因为外层待减的是整个括号结果，括号里的第一项本身并不带外层的负号。`,
    });
  } else if (symbol === ')') {
    const outer = pending.pop();
    const innerBefore = subtotal;
    const merged = buggy ? outer.subtotal + innerBefore : outer.subtotal + outer.sign * innerBefore;
    subtotal = merged;
    i++;
    const wrongMerge = buggy && outer.sign === -1 && merged !== outer.subtotal + outer.sign * innerBefore;
    frames.push({
      rows: makeRows(i, true, null, false),
      lines: [32, 33, 34, 35, 37],
      vars: { 外层subtotal: outer.subtotal, 外层sign: outer.sign, 括号内结果: innerBefore, 合并后subtotal: subtotal },
      caption: `右括号 )：合并外层 ${outer.subtotal} 与内层结果 ${innerBefore} → subtotal = ${subtotal}`,
      title: wrongMerge
        ? `错法漏乘 outer.sign(${outer.sign})：把 ${outer.subtotal} + (${outer.sign}) × (${innerBefore}) 算成了 ${merged}`
        : `右括号 )：内层算得 ${innerBefore}，按外层符号 ${outer.sign > 0 ? '+1' : '-1'} 合并成 ${subtotal}`,
      text: wrongMerge
        ? `正确公式第 35 行是 subtotal = outer.subtotal + outer.sign * subtotal = ${outer.subtotal} + (${outer.sign}) × (${innerBefore}) = ${outer.subtotal + outer.sign * innerBefore}。错法只写了 outer.subtotal + subtotal，丢掉了括号前的负号！`
        : `弹出栈顶 Frame {subtotal=${outer.subtotal}, sign=${outer.sign}}，把刚算好的括号整体结果 ${innerBefore} 当作一个数乘上 ${outer.sign} 再加回外层累计：${outer.subtotal} + (${outer.sign}) × (${innerBefore}) = ${subtotal}。`,
      tone: wrongMerge ? 'warn' : 'info',
    });
  } else {
    i++;
  }
}

const ans = subtotal;
const same = ans === refAns;
frames.push({
  rows: makeRows(chars.length, false, null, true),
  lines: [39],
  vars: { 返回值: ans, 正确答案: refAns },
  caption: `扫描结束返回 subtotal = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: same ? (buggy ? `错法碰巧得到正确值 ${ans}` : `正解结果 ${ans}（与独立递归解析一致）`) : `错法返回 ${ans}，正确答案应为 ${refAns}`,
  text: same
    ? (buggy ? '这个表达式遇到 ) 时外层符号恰好是 +1（或括号内结果正负抵消），漏乘 outer.sign 没改变数值。换 1-(2-3) 或 -(1+5) 看负号合并。' : '每个括号把内层结果当作一个带符号的数带回外层，多层嵌套也能一趟扫描算对。')
    : '右括号合并漏乘了括号前的负号 outer.sign，导致「减去一个负括号」或「取反整个括号」被错误地算成直接相加。',
  tone: same ? 'success' : 'warn',
});

return frames;
"""

PARSE_JS = r"""
const s = text.trim();
if (!s) throw new Error('表达式不能为空');
if (s.length > 32) throw new Error('表达式长度请控制在 32 个字符以内');
if (!/^[0-9+\-() ]+$/.test(s)) throw new Error('只允许数字、+、-、(、) 和空格');

const toks = [];
for (let i = 0; i < s.length; i++) {
  const c = s[i];
  if (c === ' ') continue;
  if (c >= '0' && c <= '9') {
    let num = '';
    while (i < s.length && s[i] >= '0' && s[i] <= '9') { num += s[i]; i++; }
    i--;
    if (Number(num) > 2147483647) throw new Error(`整数 ${num} 超出 32 位范围`);
    toks.push(num);
  } else toks.push(c);
}
let p = 0;
const expectVal = (allowUnaryMinus) => {
  if (p >= toks.length) throw new Error('运算符或左括号后面缺少数字或括号');
  if (toks[p] === '+') throw new Error('不允许用单独的正号 + 开头表示正数（与题面一致）');
  if (toks[p] === '-') {
    if (!allowUnaryMinus) throw new Error('二元运算符后不能直接紧跟负号（如 1--2 或 1+-2），请用括号写成 1-(-2)');
    p++;
    if (p >= toks.length || toks[p] === '+' || toks[p] === '-') {
      throw new Error('不允许连续两个运算符（如 --2 或 -+2）');
    }
  }
  const t = toks[p];
  if (t === '(') {
    p++;
    parseExpr();
    if (toks[p] !== ')') throw new Error('括号未闭合 () 位置不正确');
    p++;
  } else if (/^\d+$/.test(t || '')) {
    p++;
  } else {
    throw new Error(`这里不应出现 "${t}"（不允许空括号 () 或连续运算符）`);
  }
};
function parseExpr() {
  expectVal(true);
  while (p < toks.length && (toks[p] === '+' || toks[p] === '-')) {
    p++;
    expectVal(false);
  }
}
parseExpr();
if (p !== toks.length) throw new Error(`多余符号 "${toks[p]}"：括号不匹配或缺少运算符`);

// 用正解栈逻辑模拟一遍核对中间值范围
const pending = [];
let subtotal = 0, sign = 1, i = 0;
while (i < s.length) {
  const c = s[i];
  if (c >= '0' && c <= '9') {
    let num = 0;
    while (i < s.length && s[i] >= '0' && s[i] <= '9') { num = num * 10 + Number(s[i]); i++; }
    subtotal += sign * num;
    if (subtotal < -2147483648 || subtotal > 2147483647) throw new Error('中间结果超出 32 位整数范围');
    continue;
  }
  if (c === '+' || c === '-') sign = c === '+' ? 1 : -1;
  else if (c === '(') { pending.push({ subtotal, sign }); subtotal = 0; sign = 1; }
  else if (c === ')') { const o = pending.pop(); subtotal = o.subtotal + o.sign * subtotal; }
  i++;
}
return s;
"""

SPEC = {
    "id": "224",
    "title": "力扣 224 基本计算器（括号前存累计值与符号）",
    "modes": [
        {"key": "main", "label": "与提交版一致：合并时乘回 outer.sign", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：合并只加 outer.subtotal + subtotal", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选表达式：",
    "custom_placeholder": "自定义算式（如 1-(2-3)、8-(3-(-2))、12 - 3 + 2，最长 32 字符）",
    "cases": [
        {"label": "笔记最小反例 1-(2-3)（正 2 错 0）", "input": "1-(2-3)", "customText": "1-(2-3)"},
        {"label": "笔记手算 8-(3-(-2))（正 3 错 9）", "input": "8-(3-(-2))", "customText": "8-(3-(-2))"},
        {"label": "整段取反 -(1+5)（正 -6 错 6）", "input": "-(1+5)", "customText": "-(1+5)"},
        {"label": "多位与空格 12 - 3 + 2（正 11 错碰巧 11）", "input": "12 - 3 + 2", "customText": "12 - 3 + 2"},
        {"label": "单项 0（正 0 错碰巧 0）", "input": "0", "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
