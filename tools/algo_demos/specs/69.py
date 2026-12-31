from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/69.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("while (left + 1 < right) {", "while (left < right) {", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "绿底格 + 绿指针 L：已知满足 r² ≤ x 的左端 left（本题找最后一个可行的整数边长）"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮试算的候选整数 mid（mid 指针指向它），mid² 与 x 的大小比较见徽章与下方说明"},
    {"type": "fill", "color": "rose", "text": "红底格 + 红指针 R：已知平方超过 x 的失败右端 right（灰底格为区间外已排除候选）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "绿底格 + 绿 L：当前 left；橙底格：本轮中点 mid（错法平方通过时也执行 left = mid）"},
    {"type": "fill", "color": "rose", "text": "红底格：left 与 mid 重叠在同一格、L 和 mid 徽章并排叠住；末帧哨兵 -999999 代表死循环不收敛"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const x = input;
const bruteSqrt = (() => {
  let b = Math.floor(Math.sqrt(x));
  while ((b + 1) * (b + 1) <= x) b++;
  while (b * b > x) b--;
  return b;
})();

const frames = [];
let left = 0, right = x + 1;

const candidateList = (l, m, r) => {
  if (x <= 20) {
    const arr = [];
    for (let i = 0; i <= x + 1; i++) arr.push(i);
    return arr;
  }
  const set = new Set();
  for (const v of [Math.max(0, l - 2), l - 1, l, l + 1, m !== null ? m - 1 : l, m !== null ? m : l, m !== null ? m + 1 : l, r - 1, r]) {
    if (v >= 0 && v <= x + 1) set.add(v);
  }
  return Array.from(set).sort((a, b) => a - b);
};

const makeRows = (l, m, r) => {
  const cand = candidateList(l, m, r);
  const cells = cand.map(v => {
    let cls = '';
    if (v === l) cls = 'answer';
    if (v === m && m !== l) cls = 'compare';
    if (v === r && r !== l) cls = 'warn';
    if (m !== null && v === l && v === m) cls = 'warn';
    if (v < l || v > r) cls = 'dim';
    return { v, cls, hideIndex: true };
  });
  const ptrs = [];
  const li = cand.indexOf(l), mi = m === null ? -1 : cand.indexOf(m), ri = cand.indexOf(r);
  if (li >= 0) ptrs.push({ idx: li, label: 'L', color: 'green' });
  if (ri >= 0 && ri !== li) ptrs.push({ idx: ri, label: 'R', color: 'rose' });
  if (mi >= 0) ptrs.push({ idx: mi, label: 'mid', color: 'purple' });
  return [{ label: '候选根', cells, pointers: ptrs, boxes: [] }];
};

frames.push({
  rows: makeRows(left, null, right),
  vars: { x, left, right, 不变量: 'left 可行 / right 失败' },
  lines: [5, 6],
  caption: `x = ${x}：left = 0（0² = 0 ≤ x 必可行），right = x + 1 = ${right}（必不满足平方 ≤ x），找最后一个可行的整数边长`,
  title: '在单调递增的 r² 序列里找最后一个 r² ≤ x 的整数 r',
  text: (x <= 20 ? '下方「候选根」列出全部整数候选 0 ~ x+1。' : 'x 较大时下方「候选根」只显示当前 left、right 附近的代表候选（非连续全量）。') +
    '绿底 L 是已知可行的左端，红底 R 是已知失败的右端，最终答案收敛到 L 所在位置。',
});

if (!buggy) {
  while (left + 1 < right) {
    const mid = left + Math.floor((right - left) / 2);
    const sq = mid * mid;
    const ok = sq <= x;
    const oldL = left, oldR = right;
    if (ok) left = mid;
    else right = mid;
    frames.push({
      rows: makeRows(left, mid, right),
      vars: { x, 原两端: `[${oldL}, ${oldR}]`, mid, 'mid²': sq, 判定: ok ? `${sq} ≤ ${x} 通过` : `${sq} > ${x} 过大` },
      lines: ok ? [8, 9, 10] : [8, 9, 12],
      caption: `mid = ${mid}，${mid}² = ${sq} ${ok ? '≤' : '>'} ${x} → ${ok ? `left 更新为 mid = ${mid}（保留中点本身）` : `right 更新为 mid = ${mid}（排除中点作为更大值）`}，当前 left = ${left}、right = ${right}`,
      title: ok ? `试根 ${mid} 可行：把下界提到 ${mid}` : `试根 ${mid} 过大：把上界压到 ${mid}`,
      text: '每次区间长度 (right - left) 都在严格变小，因为循环条件是 left + 1 < right，进入循环时区间至少含 2 个整数，mid 不可能同时等于 left 和 right。',
    });
  }
  const ans = left;
  frames.push({
    rows: makeRows(left, left, right),
    vars: { x, left, right, 独立开方核对: bruteSqrt },
    lines: [7, 14],
    caption: `left(${left}) + 1 已不小于 right(${right})，两端相邻停止，返回 left = ${ans}（${ans}² = ${ans * ans} ≤ ${x}，而 ${left + 1}² = ${(left + 1) * (left + 1)} > ${x}） · 答案JSON：${ans}`,
    title: `向下取整的平方根为 ${ans}`,
    text: `独立检验：x 的平方根向下取整为 ${bruteSqrt}，与二分返回值一致。`,
    tone: 'success',
  });
} else {
  // 错法 while (left < right) 且两端都用 mid 自身更新。护栏与 C++ 校验端一致：第 33 次迭代开始前仍未退出则返回 -999999 表示死循环
  let guard = 0;
  let pushed = 0;
  while (left < right) {
    guard++;
    if (guard > 32) break;
    const mid = left + Math.floor((right - left) / 2);
    const sq = mid * mid;
    const ok = sq <= x;
    const prevL = left, prevR = right;
    if (ok) left = mid;
    else right = mid;
    const stuck = (left === prevL && left === mid);
    if (pushed < 6 || (stuck && pushed < 8)) {
      frames.push({
        rows: makeRows(left, mid, right),
        vars: { x, 护栏计数: guard, left, right, 'mid²': sq, 动作: ok ? 'left = mid' : 'right = mid' },
        lines: [7, ok ? 10 : 12],
        caption: `第 ${guard} 次循环：mid = ${mid}，mid² = ${sq} ${ok ? '≤' : '>'} ${x} → ${ok ? `left = mid = ${left}` : `right = mid = ${right}`}，更新后 left=${left}、right=${right}${left === right - 1 ? '（两端已相邻，但 left < right 仍为真！）' : ''}`,
        title: stuck ? 'left 开始原地踏步：左端值不再变化' : (left === right - 1 ? '两端已相邻，错法循环仍不退出' : '错法每轮把中点本身写回某一端'),
        text: ok
          ? '错法写 while (left < right)，同时平方可行时执行 left = mid。当 left 和 right 只差 1 时，整数除法使 mid 恒等于 left，这一轮相当于什么都没移动。'
          : '平方过大时执行 right = mid，右端仍向 mid 靠拢；一旦区间缩到只剩 left 和 right = left+1 两格，就会进入下一轮的死循环状态。',
        tone: 'warn',
      });
      pushed++;
    }
  }
  frames.push({
    rows: makeRows(left, left, right),
    vars: { x, left, mid: left, right, 状态: 'mid 恒等于 left，原地不动' },
    lines: [7, 9, 10],
    caption: `此时 left = ${left}、right = ${right}（right - left = 1），中点 mid = left + (right-left)/2 = ${left}。因 ${left}² = ${left * left} ≤ ${x} 必成立，每轮都执行 left = mid（${left} → ${left}），后续重复步已折叠`,
    title: '循环条件写成 left < right，两端相邻后永远卡住',
    text: '从第 32 次迭代起，每一轮的 mid、left、right 都与这一轮完全相同，函数既不会跳出循环也不会执行第 14 行 return。',
    tone: 'warn',
  });
  frames.push({
    rows: makeRows(left, left, right),
    vars: { x, left, right, 中止哨兵: -999999, 正确平方根: bruteSqrt },
    lines: [7],
    caption: `错法真实运行将死循环永不返回。演示与校验统一在 32 次迭代护栏处强制中止，用哨兵 -999999 表示「死循环不收敛」 · 答案JSON：-999999`,
    title: `死循环不收敛：正确平方根本应是 ${bruteSqrt}，错法永远走不到 return`,
    text: '只要二分把区间缩到 left = k、right = k+1（k 就是答案），mid 就恒等于 k，且 k² ≤ x 必成立，于是 left = mid 把左端又写回 k。结论：「两端都保留 mid」必须配 while (left + 1 < right)。',
    tone: 'warn',
  });
}
return frames;
"""

PARSE_JS = r"""
const t = text.trim();
if (!t) throw new Error('请输入一个非负整数，如 15');
if (!/^\d+$/.test(t)) throw new Error('x 需为非负整数（0 ~ 2147483647）');
const x = Number(t);
if (!Number.isSafeInteger(x) || x > 2147483647) throw new Error('x 不能超过 32 位有符号整数上限 2147483647');
return x;
"""

SPEC = {
    "id": "69",
    "title": "力扣 69 x 的平方根（找最后一个平方不超过 x 的整数）",
    "mode_label": "写法对比：",
    "input_label": "选非负整数 x：",
    "custom_placeholder": "自定义：非负整数 0 ~ 2147483647（如 15）",
    "modes": [
        {"key": "main", "label": "与提交版一致：while (left + 1 < right) 两端相邻即停", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：保留 mid 却写 while (left < right)（死循环）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "x=15（正 3 错死循环）", "input": 15, "customText": "15"},
        {"label": "x=0（正 0 错死循环）", "input": 0, "customText": "0"},
        {"label": "x=1（正 1 错死循环）", "input": 1, "customText": "1"},
        {"label": "完全平方 x=4（正 2 错死循环）", "input": 4, "customText": "4"},
        {"label": "46340²=2147395600（正 46340 错死循环）", "input": 2147395600, "customText": "2147395600"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
