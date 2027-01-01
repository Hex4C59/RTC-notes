# -*- coding: utf-8 -*-
"""力扣 66 —— 动画 spec（第 22 组：整数表示与数值边界 / 加一）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/66.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        for (int i = static_cast<int>(digits.size()) - 1; i >= 0; --i) {",
    "        for (int i = static_cast<int>(digits.size()) - 1; i > 0; --i) { // 错法：漏掉下标 0"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在处理的位 digits[i]（指针 i 指向它）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：原来是 9，被写成 0 并向左传递进位"},
    {"type": "fill", "color": "green", "text": "绿底格：加一后不再进位，或最终插入开头的 1"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在处理的位 digits[i]"},
    {"type": "fill", "color": "rose", "text": "红底格：错法循环条件写成 i > 0，下标 0 从未被处理，结果错误"},
]

PARSE_JS = r"""
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入数字数组，如 1 9 9 或 [1,9,9]');
const inner = raw.replace(/^\[|\]$/g, '').trim();
const toks = inner.split(/[\s,，]+/).filter(Boolean);
if (!toks.length) throw new Error('数组不能为空');
if (toks.some(s => !/^\d+$/.test(s))) throw new Error('每一位需为 0~9 的单个数字');
const digits = toks.map(Number);
if (digits.length < 1 || digits.length > 16) throw new Error('演示限 1~16 位数字（题面可达 100 位，不能直接转 int）');
if (digits.some(d => d < 0 || d > 9)) throw new Error('每一位需为 0~9 的单个数字');
if (digits.length > 1 && digits[0] === 0) throw new Error('整数不能以 0 开头（如 [0,1] 不合法；单个 [0] 可以）');
return { digits };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const orig = input.digits.slice();
const digits = input.digits.slice();
const n = digits.length;
const frames = [];

// 独立参考：BigInt 转数字加一，再拆回数组
const refDigits = (BigInt(digits.join('')) + 1n).toString().split('').map(Number);

function makeRows(opt = {}) {
  const cells = digits.map((v, idx) => {
    let cls = '';
    if (opt.processedZero && opt.processedZero.includes(idx)) cls = 'active';
    if (opt.doneIdx === idx) cls = 'answer';
    if (opt.inserted && idx === 0) cls = 'answer';
    if (opt.hlIdx === idx) cls = 'compare';
    if (opt.warnIdx === idx) cls = 'warn';
    return { v, cls };
  });
  const ptrs = [];
  if (opt.i !== undefined && opt.i >= 0 && opt.i < n) {
    ptrs.push({ idx: opt.i, label: `i=${opt.i}`, pos: 'top', color: opt.buggyStop ? 'rose' : 'orange' });
  }
  return [{ label: 'digits', cells, pointers: ptrs, boxes: [] }];
}

function pushF(opt) {
  frames.push({
    rows: opt.rows || makeRows(opt),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

pushF({
  i: n - 1,
  lines: [6],
  vars: { i: n - 1, digits: '[' + digits.join(', ') + ']', n },
  caption: `第 6 行：i 从末尾下标 ${n - 1} 开始往左走（${buggy ? '错法条件是 i > 0，到下标 0 就会停' : '条件是 i >= 0，下标 0 也会处理'}）`,
  title: '初始化：从个位（最右端）开始加一',
  text: '十进制加法从最低位（数组末尾）开始。遇到 9 就写 0 并向左进 1；遇到小于 9 的数字直接加一并立刻返回，不再动左边的高位。',
});

let i = n - 1;
let returned = false;
let loopRounds = 0;
while ((buggy ? i > 0 : i >= 0) && loopRounds < 30) {
  loopRounds++;
  if (digits[i] < 9) {
    const before = digits[i];
    digits[i] = digits[i] + 1;
    pushF({
      i, hlIdx: i, doneIdx: i,
      lines: [7, 8, 9],
      vars: { i, 'digits[i]': `${before} < 9`, 新值: `${before} + 1 = ${digits[i]}`, 动作: 'return digits' },
      caption: `第 7–9 行：digits[${i}] = ${before} < 9，加一变 ${digits[i]} 后立刻 return`,
      title: `digits[${i}] = ${before} < 9：加一变 ${digits[i]}，直接返回`,
      text: '当前位不是 9，加一不会产生进位，左边所有高位保持原样，所以第 9 行立即返回，不再继续循环。',
      tone: 'success',
    });
    returned = true;
    break;
  }
  // digits[i] == 9 -> 写 0 继续向左
  digits[i] = 0;
  pushF({
    i, hlIdx: i, processedZero: [i],
    lines: [7, 11, 6],
    vars: { i, 'digits[i]': '9 == 9', 新值: '9 写 0 并进位', 下一步: `i 减一到 ${i - 1}` },
    caption: `第 7、11 行：digits[${i}] = 9，写成 0 并向左进 1；i 减一变为 ${i - 1}`,
    title: `digits[${i}] = 9：写 0 并向左进位`,
    text: '9 + 1 = 10，本位写 0，进位 1 传给左边一位（循环下一轮自然体现为继续处理 i-1）。',
    tone: 'info',
  });
  i--;
}

if (!returned) {
  // 走到循环结束仍未返回：正解 i = -1（所有位都是 9）；错法 i = 0（下标 0 没处理！）
  if (buggy) {
    // 检查是否下标 0 未处理而其他位全是 9 被置 0
    pushF({
      i: 0, buggyStop: true, warnIdx: 0,
      lines: [6, 12],
      vars: { i: 0, 跳过下标: 'digits[0] 从未检查', 动作: '循环条件 i > 0 不成立，退出循环' },
      caption: `错法第 6 行循环条件 i > 0 在下标 0 处停止：digits[0] = ${digits[0]} 从未检查是否小于 9，也没被加一`,
      title: `错法在下标 0 停下：digits[0] = ${digits[0]} 被跳过`,
      text: '正确版条件 i >= 0 会继续处理下标 0。错法写成 i > 0 后，无论输入是 [1] 还是 [1,9,9] 还是 [9,9]，下标 0 都原封不动，直接执行下面的 insert 1，导致结果多出一个 1 或把 9 留在最高位。',
      tone: 'warn',
    });
  } else {
    pushF({
      i: -1,
      lines: [6, 12],
      vars: { i: -1, digits: '[' + digits.join(', ') + ']', 说明: '所有位原来都是 9' },
      caption: `正解一路处理到 i = -1：所有位原来都是 9，现在全变成 0，必须补最高位的 1`,
      title: '所有位都是 9：循环走完，需要扩展一位',
      text: '每一位都写成了 0 并继续向左进位，i 减到 -1 退出循环。说明最高位也进位了，数组长度要增加 1。',
      tone: 'info',
    });
  }
  // 第 13 行 insert 1
  digits.unshift(1);
  const insertedIdx = 0;
  pushF({
    inserted: true,
    rows: [{
      label: 'digits',
      cells: digits.map((v, idx) => ({ v, cls: idx === 0 ? (buggy ? 'warn' : 'answer') : (buggy ? (digits[idx] === 0 ? 'active' : 'warn') : 'active') })),
      pointers: [],
      boxes: [],
    }],
    lines: [13, 14],
    vars: { 动作: 'digits.insert(digits.begin(), 1)', digits: '[' + digits.join(', ') + ']' },
    caption: `第 13–14 行：digits.insert(digits.begin(), 1) 在最前面插入 1，得到 [${digits.join(', ')}]`,
    title: buggy ? `错法插入 1 后得到 [${digits.join(', ')}]` : `在开头插入 1，得到 [${digits.join(', ')}]`,
    text: buggy
      ? `注意开头的 1 是 insert 补的进位，但原来的最高位 digits[0] 没被处理：它可能是 9（如 [9] → [1,9]）或小于 9（如 [1] → [1,1]），都错在漏掉了下标 0。`
      : `全 9 时数组长度会从 ${n} 变成 ${n + 1}，新最高位是 1，其余位全是 0。不能用 int 先把整个数组转成数字再加一（题面数组长度可达 100）。`,
    tone: buggy ? 'warn' : 'success',
  });
}

const wrong = JSON.stringify(digits) !== JSON.stringify(refDigits);
pushF({
  rows: [{
    label: '结果',
    cells: digits.map((v, idx) => ({
      v,
      cls: wrong && buggy
        ? (idx < refDigits.length && v === refDigits[idx] && idx > 0 ? '' : 'warn')
        : 'answer',
    })),
    pointers: [],
    boxes: [],
  }],
  lines: [14],
  vars: { 返回: '[' + digits.join(', ') + ']', 正确答案: '[' + refDigits.join(', ') + ']', 是否一致: wrong ? '否' : '是' },
  caption: (buggy
    ? (wrong ? `错法返回 [${digits.join(', ')}]，正确应为 [${refDigits.join(', ')}]` : `错法碰巧返回 [${digits.join(', ')}]`)
    : `返回 [${digits.join(', ')}]（${orig.join('')} + 1 = ${digits.join('')}）`) + ` · 答案JSON：${JSON.stringify(digits)}`,
  title: buggy
    ? (wrong ? `错法 [${digits.join(', ')}] ≠ 正确 [${refDigits.join(', ')}]` : `错法碰巧得到 [${digits.join(', ')}]`)
    : `返回 [${digits.join(', ')}]`,
  text: buggy
    ? (wrong
      ? `错法循环条件写成 i > 0，下标 0 永远进不了循环：输入 ${JSON.stringify(orig)} 时，下标 0 的值没有加一也没有检查，最后还无条件在最前面插入了 1，得到 [${digits.join(', ')}]；正确结果是 [${refDigits.join(', ')}]。`
      : `本例碰巧一致（例如最高位处理结果与插入后巧合相同），换 [1] 或 [9] 立刻出错。`)
    : `从右向左模拟加一，下标 0 也包含在循环里；只有全部为 9 才走完循环并在开头插入 1。时间 O(n)，最坏在开头插入时移动 n 个元素。`,
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info'),
});
return frames;
"""

SPEC = {
    "id": "66",
    "title": "力扣 66 加一（从末位进位并处理下标 0）",
    "input_label": "选数字数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 1 9 9 或 [9,9]（1~16 位，每位 0~9）",
    "modes": [
        {"key": "main", "label": "与提交版一致：循环条件 i >= 0", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：循环条件写成 i > 0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 [1]（正 [2] 错 [1,1]）", "input": {"digits": [1]}, "customText": "1"},
        {"label": "单项 9（正 [1,0] 错 [1,9]）", "input": {"digits": [9]}, "customText": "9"},
        {"label": "官方示例 [1,9,9]（正 [2,0,0] 错 [1,2,0,0]）", "input": {"digits": [1, 9, 9]}, "customText": "1 9 9"},
        {"label": "无进位 [5,8]（正 [5,9] 错 [5,9] 碰巧）", "input": {"digits": [5, 8]}, "customText": "5 8"},
        {"label": "连续进位 [9,9]（正 [1,0,0] 错 [1,9,0]）", "input": {"digits": [9, 9]}, "customText": "9 9"},
        {"label": "零 [0]（正 [1] 错 [1,0]）", "input": {"digits": [0]}, "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
