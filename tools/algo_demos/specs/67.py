# -*- coding: utf-8 -*-
"""力扣 67 —— 动画 spec（第 22 组：整数表示与数值边界 / 二进制求和）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/67.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        while (i >= 0 || j >= 0 || carry != 0) {",
    "        while (i >= 0 || j >= 0) { // 错法：漏掉 carry != 0，最后剩余进位被丢掉"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在读取的位 a[i] 或 b[j]"},
    {"type": "fill", "color": "blue", "text": "蓝底格：本轮刚向 result 末尾追加的低位（低位在前存放）"},
    {"type": "fill", "color": "green", "text": "绿底格：反转后最终返回的结果"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在读取的位 a[i] 或 b[j]"},
    {"type": "fill", "color": "rose", "text": "红底格：错法提前退出后仍残留的进位 carry 没有写入结果"},
    {"type": "fill", "color": "blue", "text": "蓝底格：本轮刚向 result 末尾追加的低位"},
]

PARSE_JS = r"""
const t = String(text || '').trim();
if (!t) throw new Error('请输入两个二进制串，用 | 隔开，例如 111 | 10');
const parts = t.split('|').map(s => s.trim().replace(/^["']|["']$/g, ''));
if (parts.length !== 2) throw new Error('请按「a | b」格式输入两个二进制串，例如 111 | 10');
const bad = parts.find(s => !/^[01]+$/.test(s));
if (bad !== undefined) throw new Error(`二进制串 "${bad}" 只能包含字符 0 和 1`);
for (const s of parts) {
  if (s.length > 1 && s[0] === '0') throw new Error(`二进制串 "${s}" 不能带前导零（只有 "0" 本身可以以 0 开头）`);
  if (s.length > 12) throw new Error(`二进制串 "${s}" 过长：演示限每个串 1~12 位（题面可达 10000 位，用 BigInt 或逐位模拟，不要转 int）`);
}
return { a: parts[0], b: parts[1] };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const a = input.a, b = input.b;
const nA = a.length, nB = b.length;
const L = Math.max(nA, nB) + 1; // 预留最高位进位格
const frames = [];

const A = a.split('').map(Number);
const B = b.split('').map(Number);
const resultRev = []; // push_back 的先后顺序（低位在前）
let i = nA - 1, j = nB - 1, carry = 0;
let lostCarry = false;
let lastWrittenIdx = -1;

const fmt = arr => arr.join('');
const refBig = (BigInt('0b' + a) + BigInt('0b' + b)).toString(2);

function rows(opt = {}) {
  const aCells = [];
  const bCells = [];
  for (let k = 0; k < L; k++) {
    const ai = k - (L - nA);
    const bi = k - (L - nB);
    const hasA = ai >= 0 && ai < nA;
    const hasB = bi >= 0 && bi < nB;
    let ac = !hasA ? 'placeholder' : (ai > i ? 'dim' : '');
    let bc = !hasB ? 'placeholder' : (bi > j ? 'dim' : '');
    if (opt.curA === ai) ac = 'compare';
    if (opt.curB === bi) bc = 'compare';
    aCells.push({ v: hasA ? A[ai] : '·', cls: ac, hideIndex: true });
    bCells.push({ v: hasB ? B[bi] : '·', cls: bc, hideIndex: true });
  }
  const aPtrs = [];
  const bPtrs = [];
  if (opt.showI && i >= 0) aPtrs.push({ idx: i + (L - nA), label: `i=${i}`, color: 'orange' });
  if (opt.showJ && j >= 0) bPtrs.push({ idx: j + (L - nB), label: `j=${j}`, color: 'orange' });
  const resCells = [];
  for (let k = 0; k < L; k++) {
    if (k < resultRev.length) {
      const cls = k === resultRev.length - 1 ? (opt.lastBlue ? 'active' : 'written') : 'written';
      resCells.push({ v: resultRev[k], cls, hideIndex: true });
    } else {
      resCells.push({ v: '·', cls: 'placeholder', hideIndex: true });
    }
  }
  const out = [
    { label: '串a', cells: aCells, pointers: aPtrs, boxes: [] },
    { label: '串b', cells: bCells, pointers: bPtrs, boxes: [] },
    { label: '结果', cells: resCells, pointers: [], boxes: [] },
  ];
  return out;
}

function pushF(opt) {
  const opt2 = Object.assign({ showI: true, showJ: true, lastBlue: false }, opt);
  frames.push({
    rows: opt.rows || rows(opt2),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

pushF({
  showI: false, showJ: false,
  lines: [7, 8, 9, 10],
  vars: { a, b, i, j, carry, result: '""' },
  caption: `a = "${a}"（${nA} 位），b = "${b}"（${nB} 位）：从末位下标 i=${i}、j=${j} 开始，carry 初始 0`,
  title: '初始化：从两个二进制串的末位（最低位）开始模拟竖式加法',
  text: `每列最多是 a[i] + b[j] + carry，最大 1+1+1=3。total % 2 写本位，total / 2 得 0 或 1 作为下一列进位；先追加到 result 末尾（低位在前），循环结束后整体反转。不能用 int 直接转：题面长度可达 10000 位。`,
});

let rounds = 0;
while (i >= 0 || j >= 0 || carry !== 0) {
  if (buggy && i < 0 && j < 0 && carry !== 0) {
    // 错法 while 条件不含 carry，循环直接退出
    lostCarry = true;
    break;
  }
  rounds++;
  const curA = i >= 0 ? i : null;
  const curB = j >= 0 ? j : null;
  let total = carry;
  const parts = [`carry=${carry}`];
  if (i >= 0) { total += A[i]; parts.push(`a[${i}]=${A[i]}`); }
  if (j >= 0) { total += B[j]; parts.push(`b[${j}]=${B[j]}`); }
  // 先展示读入 a[i]、b[j]（尚未递减下标）
  const iBefore = i, jBefore = j;
  pushF({
    curA, curB,
    lines: [11, 12, 13, 14, 15, 17, 18, 19],
    vars: { i: iBefore, j: jBefore, carry, total, 组合: parts.join(' + ') },
    caption: `第 ${rounds} 轮：${parts.join(' + ')} = ${total}（i=${iBefore}、j=${jBefore} 读完后各自减一）`,
    title: `第 ${rounds} 轮：${parts.join(' + ')} = ${total}`,
    text: i < 0 ? 'a 已经读完，这一列只加 b 的当前位和进位。' : (j < 0 ? 'b 已经读完，这一列只加 a 的当前位和进位。' : '两串都还有位，读入后把对应下标减一。'),
  });
  if (i >= 0) i--;
  if (j >= 0) j--;
  const bit = total % 2;
  carry = Math.floor(total / 2);
  resultRev.push(bit);
  pushF({
    lines: [21, 22],
    vars: { i, j, total, 写本位: `${total} % 2 = ${bit}`, carry: `${total} / 2 = ${carry}`, 结果: `"${fmt(resultRev)}"（低位在前）` },
    caption: `写本位 '0' + ${total} % 2 = ${bit} 追加到 result 末尾，carry = ${total} / 2 = ${carry}`,
    title: `写入第 ${rounds} 位：本位 ${bit}，进位 ${carry}`,
    text: `result 里现在是低位在前的 "${fmt(resultRev)}"，最后要整体反转才符合人类阅读顺序。`,
    lastBlue: true,
    tone: 'info',
  });
  if (rounds > 40) break;
}

if (buggy && lostCarry) {
  pushF({
    showI: false, showJ: false,
    lines: [23],
    vars: { i, j, carry, result: `"${fmt(resultRev)}"`, 后果: `carry=${carry} 被丢掉` },
    caption: `i=${i}、j=${j} 都小于 0，错法的 while 条件不含 carry != 0，循环提前结束，剩余进位 carry=${carry} 没有写入结果`,
    title: `错法提前退出：最后剩下的进位 carry=${carry} 被丢了`,
    text: `正确版循环条件写 i >= 0 || j >= 0 || carry != 0，会再执行一轮把最后的进位 1 写进去。错法漏掉 carry != 0，像 "1" + "1" 会在写出一个 0 后直接退出，得到 "0" 而不是 "10"。`,
    tone: 'warn',
  });
}

// 第 24 行反转
const finalArr = resultRev.slice().reverse();
const finalStr = fmt(finalArr);
const refArr = refBig.split('').map(Number);
const wrong = finalStr !== refBig;
const finalCells = [];
const finalLen = Math.max(L, refArr.length);
for (let k = 0; k < finalLen; k++) {
  const val = k < finalArr.length ? finalArr[k] : '·';
  let cls = k < finalArr.length ? 'answer' : 'placeholder';
  if (buggy && wrong) cls = k < finalArr.length ? 'warn' : 'placeholder';
  finalCells.push({ v: val, cls, hideIndex: true });
}
pushF({
  showI: false, showJ: false,
  lines: [24, 25],
  rows: [{ label: '最终', cells: finalCells, pointers: [], boxes: [] }],
  vars: { result: `"${finalStr}"`, 正确答案: `"${refBig}"`, 是否一致: wrong ? '否' : '是' },
  caption: (buggy
    ? (wrong ? `错法返回 "${finalStr}"，正确应为 "${refBig}"` : `错法碰巧返回正确结果 "${finalStr}"`)
    : `std::reverse 反转低位序列，返回 "${finalStr}"`) + ` · 答案JSON：${JSON.stringify(finalStr)}`,
  title: buggy
    ? (wrong ? `错法结果 "${finalStr}" ≠ 正确 "${refBig}"` : `错法碰巧得到 "${finalStr}"`)
    : `反转低位序列，得到 "${finalStr}"`,
  text: buggy
    ? (wrong
      ? `错法在 i、j 都小于 0 时直接停止，漏掉了最后的进位。正确结果是 "${refBig}"，错法得到 "${finalStr}"。`
      : `本例没有在退出时留下进位（或进位恰好被前面的步骤吸收），错法碰巧与正确结果 "${refBig}" 一致。`)
    : `反转后得到 "${finalStr}"（十进制 ${BigInt('0b' + a)} + ${BigInt('0b' + b)} = ${BigInt('0b' + refBig)}）。整个过程逐位处理，时间与较长串长度线性相关。`,
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info'),
});
return frames;
"""

SPEC = {
    "id": "67",
    "title": "力扣 67 二进制求和（逐位竖式模拟与最后进位）",
    "input_label": "选二进制串：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 111 | 10（1~12 位二进制串，| 隔开）",
    "modes": [
        {"key": "main", "label": "与提交版一致：while 条件含 carry != 0", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：while 条件漏掉 carry != 0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 1+1（正 10 错 0）", "input": {"a": "1", "b": "1"}, "customText": "1 | 1"},
        {"label": "官方示例 11+1（正 100 错 0）", "input": {"a": "11", "b": "1"}, "customText": "11 | 1"},
        {"label": "连续进位 111+10（正 1001 错 1）", "input": {"a": "111", "b": "10"}, "customText": "111 | 10"},
        {"label": "一边先结束 1+10（正 11 错 11，碰巧）", "input": {"a": "1", "b": "10"}, "customText": "1 | 10"},
        {"label": "全零 0+0（碰巧一致）", "input": {"a": "0", "b": "0"}, "customText": "0 | 0"},
        {"label": "不进位 1010+101（正 1111 碰巧一致）", "input": {"a": "1010", "b": "101"}, "customText": "1010 | 101"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
