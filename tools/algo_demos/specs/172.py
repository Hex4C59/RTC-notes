# -*- coding: utf-8 -*-
"""力扣 172 —— 动画 spec（第 22 组：整数表示与数值边界 / 阶乘后的零）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/172.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    """        while (n >= 5) {
            n /= 5;
            zeros += n;
        }
        return zeros;""",
    """        return n / 5; // 错法：只算第一层 5 的倍数，漏掉 25、125 等额外贡献



        return zeros;"""
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在数的倍数清单（当前 n 内所有 5 的倍数）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：本轮 n /= 5 得到的商，也是本轮累加进 zeros 的数"},
    {"type": "fill", "color": "green", "text": "绿底格：累计的 zeros 或最终返回结果"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底格：错法只算 n / 5，漏掉了 25、125 等更高层贡献的 5"},
]

PARSE_JS = r"""
const t = String(text || '').trim();
if (!t) throw new Error('请输入一个非负整数 n，例如 26');
if (!/^\d+$/.test(t)) throw new Error('请输入非负十进制整数，例如 26');
const n = Number(t);
if (!Number.isSafeInteger(n) || n > 10000) throw new Error('输入需在 0 ~ 10000 范围内（题面约束 n <= 10^4）');
return { n };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const n0 = input.n;
const frames = [];

// 独立参考：逐个枚举 1..n，把每个数里能整除出几个 5 全部数出来
function refTrailingZeros(n) {
  let total = 0;
  for (let k = 5; k <= n; k++) {
    let m = k;
    while (m % 5 === 0) { total++; m /= 5; }
  }
  return total;
}
const refAns = refTrailingZeros(n0);

// 把 1..limit 中 5 的倍数做成格子清单（超过 12 个时只展示首尾并压缩）
function multiplesRow(limit) {
  const count = Math.floor(limit / 5);
  if (count === 0) {
    return { label: '5的倍数', cells: [{ v: '无', cls: 'dim', hideIndex: true }], pointers: [], boxes: [] };
  }
  const list = [];
  for (let k = 1; k <= count; k++) list.push(k * 5);
  let shown = list;
  if (list.length > 12) {
    shown = list.slice(0, 6).concat(['…'], list.slice(-4));
  }
  const cells = shown.map((v, idx) => {
    const is25 = v !== '…' && v % 25 === 0;
    return { v, cls: is25 ? 'compare' : (v === '…' ? 'dim' : ''), hideIndex: true };
  });
  return { label: '5的倍数', cells, pointers: [], boxes: [] };
}

function pushF(opt) {
  frames.push({
    rows: opt.rows,
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

if (buggy) {
  const ans = Math.floor(n0 / 5);
  pushF({
    rows: [
      multiplesRow(n0),
      { label: '结果', cells: [{ v: ans, cls: 'warn', hideIndex: true }], pointers: [], boxes: [] },
    ],
    lines: [4, 5],
    vars: { n: n0, 'n / 5': ans, zeros: ans },
    caption: `错法直接 return n / 5 = ${n0} / 5 = ${ans}：只数了 5 的倍数这一层`,
    title: '错法：只数一层 5 的倍数就返回',
    text: `每个 10 需要一个因数 2 和一个因数 5，阶乘里 2 总是够，只需数 5。n / 5 只数了「每个数贡献的第一个 5」，像 25 = 5×5 还会再贡献一个 5、125 贡献第三个 5，这些更高层的 5 被错法漏掉了。`,
    tone: 'warn',
  });
  const wrong = ans !== refAns;
  pushF({
    rows: [
      multiplesRow(n0),
      { label: '结果', cells: [{ v: ans, cls: wrong ? 'warn' : 'answer', hideIndex: true }], pointers: [], boxes: [] },
    ],
    lines: [5],
    vars: { 错法返回: ans, 正确答案: refAns, 是否一致: wrong ? '否' : '是' },
    caption: (wrong ? `错法返回 ${ans}，正确应为 ${refAns}` : `错法碰巧返回 ${ans}（n < 25 时没有第二层 5）`) + ` · 答案JSON：${ans}`,
    title: wrong ? `错法返回 ${ans} ≠ 正确 ${refAns}` : `错法碰巧返回 ${ans}`,
    text: wrong
      ? `n = ${n0} 时，25 的倍数还会在第二层再贡献 5，正确尾零数应为 ${refAns}，错法少了 ${refAns - ans} 个。`
      : `n = ${n0} < 25，没有 25 的倍数需要第二次计入，错法碰巧与正确结果一致。换成 25、26 或 125 立刻出错。`,
    tone: wrong ? 'warn' : 'info',
  });
  return frames;
}

let n = n0;
let zeros = 0;
const layerCells = [];
const quotients = [];

pushF({
  rows: [
    multiplesRow(n),
    { label: '各层商', cells: [{ v: '·', cls: 'placeholder', hideIndex: true }], pointers: [], boxes: [] },
    { label: '累计', cells: [{ v: 0, cls: 'answer', hideIndex: true }], pointers: [], boxes: [] },
  ],
  lines: [4, 5],
  vars: { n, zeros, 公式: 'zeros = n/5 + n/25 + n/125 + …' },
  caption: `n = ${n0}，zeros 初始 0；只要 n >= 5 就执行 n /= 5 并把新 n 累加进 zeros`,
  title: '初始化：用连续除 5 代替真的算阶乘',
  text: '每层分别数 5、25、125… 的倍数：第一轮 n/5 数所有 5 的倍数，第二轮再 /5 数所有 25 的倍数，依此类推。25 在第一层被数一次、第二层又被数一次，恰好对应它含两个因数 5。',
});

let round = 0;
while (n >= 5 && round < 20) {
  round++;
  const before = n;
  n = Math.floor(n / 5);
  quotients.push(n);
  pushF({
    rows: [
      multiplesRow(before),
      { label: '各层商', cells: quotients.map((q, idx) => ({ v: q, cls: idx === quotients.length - 1 ? 'active' : 'written', hideIndex: true })), pointers: [], boxes: [] },
      { label: '累计', cells: [{ v: zeros, cls: 'answer', hideIndex: true }], pointers: [], boxes: [] },
    ],
    lines: [5, 6],
    vars: { 轮次: round, '进入时 n': before, 'n /= 5': n, zeros },
    caption: `第 ${round} 轮：n = ${before} >= 5，n /= 5 得到 ${n}（即 ${before} 以内 ${Math.pow(5, round)} 的倍数个数）`,
    title: `第 ${round} 轮：n = ${before} / 5 = ${n}`,
    text: `这一轮数的是 ${Math.pow(5, round)} 的倍数。清单里带橙圈的 25、125 等会被多次数到，对应它们含有多个因数 5。`,
  });
  zeros += n;
  pushF({
    rows: [
      multiplesRow(before),
      { label: '各层商', cells: quotients.map((q, idx) => ({ v: q, cls: idx === quotients.length - 1 ? 'active' : 'written', hideIndex: true })), pointers: [], boxes: [] },
      { label: '累计', cells: [{ v: zeros, cls: 'answer', hideIndex: true }], pointers: [], boxes: [] },
    ],
    lines: [7],
    vars: { 轮次: round, 本轮加: n, zeros, 下一步: n >= 5 ? `n=${n} >= 5，继续除 5` : `n=${n} < 5，循环结束` },
    caption: `zeros += ${n} 变为 ${zeros}；${n >= 5 ? `当前 n = ${n} 仍 >= 5，继续下一轮` : `当前 n = ${n} < 5，不再有新的 5 的倍数`}`,
    title: `zeros += ${n} → ${zeros}`,
    text: n >= 5
      ? `n = ${n} 里还有 ${Math.floor(n / 5)} 个 5 的倍数（即更高一层），下一轮继续。`
      : `n = ${n} 已不足 5，后面不会再产生新的因数 5，循环结束。`,
    tone: 'info',
  });
}

pushF({
  rows: [
    multiplesRow(n0),
    { label: '各层商', cells: quotients.map(q => ({ v: q, cls: 'written', hideIndex: true })), pointers: [], boxes: [] },
    { label: '累计', cells: [{ v: zeros, cls: 'answer', hideIndex: true }], pointers: [], boxes: [] },
  ],
  lines: [9],
  vars: { 返回: zeros, 正确答案: refAns, 各层商之和: quotients.join(' + ') + ' = ' + zeros },
  caption: `循环结束，第 9 行返回 zeros = ${quotients.join(' + ')} = ${zeros}` + ` · 答案JSON：${zeros}`,
  title: `返回 ${zeros}：各层商相加`,
  text: `n = ${n0} 时，各层商为 ${quotients.join('、')}，相加得到 ${zeros}。每轮 n 缩小到约五分之一，最多做 O(log₅ n) 轮，不用真的计算巨大阶乘。`,
  tone: zeros === refAns ? 'success' : 'warn',
});
return frames;
"""

SPEC = {
    "id": "172",
    "title": "力扣 172 阶乘后的零（逐层除以 5 统计因数 5）",
    "input_label": "选输入 n：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义 0~10000 的整数，如 26",
    "modes": [
        {"key": "main", "label": "与提交版一致：循环 n /= 5 累加各层商", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只返回 n / 5", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 n=26（正 6 错 5）", "input": {"n": 26}, "customText": "26"},
        {"label": "n=25（正 6 错 5）", "input": {"n": 25}, "customText": "25"},
        {"label": "n=5（正 1 错 1 碰巧）", "input": {"n": 5}, "customText": "5"},
        {"label": "n=4（碰巧同 0）", "input": {"n": 4}, "customText": "4"},
        {"label": "n=0（碰巧同 0）", "input": {"n": 0}, "customText": "0"},
        {"label": "n=125（正 31 错 25）", "input": {"n": 125}, "customText": "125"},
        {"label": "上限 n=10000（正 2499 错 2000）", "input": {"n": 10000}, "customText": "10000"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
