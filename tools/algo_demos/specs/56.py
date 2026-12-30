from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/56.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("start > merged.back()[1]", "start >= merged.back()[1]")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前读到的区间序号 idx"},
    {"type": "fill", "color": "orange", "text": "本轮正在判断的区间（start / end 同一列）"},
    {"type": "dashed", "color": "green", "text": "虚线框 = merged 里已合并好的一段"},
    {"type": "fill", "color": "purple", "text": "本轮刚新建或刚修改右端点的格子"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前区间序号 idx"},
    {"type": "fill", "color": "orange", "text": "本轮区间"},
    {"type": "fill", "color": "rose", "text": "本可接上却被 >= 拆开的相邻端点"},
    {"type": "dashed", "color": "green", "text": "merged 中已生成的区间段"},
]

GENERATOR_JS = r"""
const inputIntervals = input.map(p => [p[0], p[1]]);
const buggy = modeKey === 'buggy';

const correctMerge = (arr) => {
  const a = arr.map(p => p.slice()).sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  const out = [];
  for (const [s, e] of a) {
    if (!out.length || s > out[out.length - 1][1]) out.push([s, e]);
    else out[out.length - 1][1] = Math.max(out[out.length - 1][1], e);
  }
  return out;
};
const refMerged = correctMerge(inputIntervals);

const pairs = inputIntervals.map(p => p.slice());
const originalOrder = pairs.map(p => p.slice());

const makeRows = (opts = {}) => {
  const starts = pairs.map(p => p[0]);
  const ends = pairs.map(p => p[1]);
  const flat = [];
  mergedList.forEach(m => { flat.push(m[0], m[1]); });
  const boxes = mergedList.map((m, k) => ({
    from: 2 * k, to: 2 * k + 1,
    color: opts.mergedKind === 'warn' && k === mergedList.length - 1 ? 'rose' : 'green',
    style: 'dashed', label: ''
  }));
  const mCells = flat.map((v, i) => {
    const pairIdx = Math.floor(i / 2);
    let cls = opts.doneAll ? 'answer' : 'answer';
    if (opts.changedPair === pairIdx && i % 2 === (opts.changedEndOnly ? 1 : 0)) cls = 'written';
    else if (opts.doneAll) cls = opts.mergedKind === 'warn' && pairIdx === mergedList.length - 1 ? 'warn' : 'answer';
    return { v, cls };
  });
  return [
    {
      label: 'start', cells: starts.map((v, j) => ({
        v,
        cls: opts.doneAll ? 'dim' : (j === opts.curIdx ? 'compare' : (j < (opts.curIdx || 0) ? 'dim' : ''))
      })),
      pointers: opts.curIdx !== undefined ? [{ idx: opts.curIdx, label: `i=${opts.curIdx}`, pos: 'top', color: 'blue' }] : [],
      boxes: []
    },
    {
      label: 'end', cells: ends.map((v, j) => ({
        v,
        cls: (opts.touchWarn && j === opts.curIdx) ? 'warn' : (opts.doneAll ? 'dim' : (j === opts.curIdx ? 'compare' : (j < (opts.curIdx || 0) ? 'dim' : '')))
      })),
      pointers: [], boxes: []
    },
    { label: 'merged', cells: mCells, pointers: [], boxes: opts.doneAll ? [] : boxes }
  ];
};

let mergedList = [];
const frames = [];

frames.push({
  rows: [
    { label: 'start', cells: pairs.map(p => ({ v: p[0] })), pointers: [{ idx: 0, label: '0', pos: 'top', color: 'blue' }], boxes: [] },
    { label: 'end', cells: pairs.map(p => ({ v: p[1] })), pointers: [], boxes: [] },
    { label: 'merged', cells: [], pointers: [], boxes: [] }
  ],
  line: 6,
  vars: { 区间个数: pairs.length },
  caption: 'start 和 end 两行同一列合起来表示一个区间 [start, end]；merged 每两格加虚线框表示一段结果',
  title: '按列看每个区间：上方是左端，下方是右端',
  text: '每一列上下两格是一组区间 [start[i], end[i]]。第三行 merged 把合并结果按 `左端、右端` 两个格子一组排开，每组外的虚线框就是一段已合并区间。当前输入还没排序，顺序是乱的。'
});

pairs.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
const moved = pairs.map((p, j) => p[0] !== originalOrder[j][0] || p[1] !== originalOrder[j][1]);

frames.push({
  rows: [
    { label: 'start', cells: pairs.map((p, j) => ({ v: p[0], cls: moved[j] ? 'written' : '' })), pointers: [], boxes: [] },
    { label: 'end', cells: pairs.map((p, j) => ({ v: p[1], cls: moved[j] ? 'written' : '' })), pointers: [], boxes: [] },
    { label: 'merged', cells: [], pointers: [], boxes: [] }
  ],
  line: 8,
  vars: { 排序后: pairs.map(p => `[${p[0]},${p[1]}]`).join(' ') },
  caption: `按左端点升序排好：${pairs.map(p => '[' + p[0] + ',' + p[1] + ']').join(' → ')}`,
  title: '第 8 行排序：先按左端从小到大排（黄底是换过位置的区间）',
  text: '只有先按左端点排好序，重叠或相接的区间才一定相邻出现，后面从左往右扫一遍就能合并。start 和 end 必须成对交换（注意看黄底列的上下两格一起移动了）。'
});

for (let idx = 0; idx < pairs.length; idx++) {
  const start = pairs[idx][0], end = pairs[idx][1];
  const prevBackEnd = mergedList.length ? mergedList[mergedList.length - 1][1] : null;
  const takePush = mergedList.length === 0 || (buggy ? start >= prevBackEnd : start > prevBackEnd);
  const touchingBug = buggy && mergedList.length > 0 && start === prevBackEnd;

  if (takePush) {
    mergedList.push([start, end]);
    frames.push({
      rows: makeRows({ curIdx: idx, changedPair: mergedList.length - 1, changedEndOnly: false, touchWarn: touchingBug }),
      lines: [11, 12, 13, 14],
      vars: { start, end, back右端: prevBackEnd === null ? '空' : prevBackEnd, 判断: touchingBug ? 'start >= back右端（错）' : 'start > back右端' },
      caption: touchingBug
        ? `start = ${start} 正好接上上一段末尾 ${prevBackEnd}，本应合并，错法 >= 却新建了一段`
        : (prevBackEnd === null ? 'merged 为空，第一段直接放进结果' : `当前左端 ${start} 超出上一段右端 ${prevBackEnd}，不重叠，另起一段`),
      title: touchingBug ? `错法：${start} == ${prevBackEnd} 被当成不重叠` : `新建一段 [${start}, ${end}]`,
      text: touchingBug
        ? `错法把第 13 行条件写成了 \`start >= merged.back()[1]\`。上一段右端是 ${prevBackEnd}，当前左端是 ${start}，两者相等说明在端点 ${start} 处是相接重叠的（题目明确 [1,4] 与 [4,5] 算重叠），应该合并，错法却直接 push 了一个新区间。`
        : (prevBackEnd === null
          ? '结果数组 merged 一开始是空的（第 13 行前半 \`merged.empty()\` 成立，`||` 短路），第 14 行把整个区间放进 merged。'
          : `当前区间左端 ${start} 大于上一段已覆盖到的最远右端 ${prevBackEnd}，中间有缝隙没重叠，第 14 行把它作为新的一段放进 merged。`),
      tone: touchingBug ? 'warn' : 'info'
    });
  } else {
    const newEnd = Math.max(prevBackEnd, end);
    mergedList[mergedList.length - 1][1] = newEnd;
    const nested = end <= prevBackEnd;
    frames.push({
      rows: makeRows({ curIdx: idx, changedPair: mergedList.length - 1, changedEndOnly: true }),
      lines: [11, 12, 13, 16],
      vars: { start, end, 旧右端: prevBackEnd, 新右端: newEnd },
      caption: `有重叠：merged 最后一段右端从 ${prevBackEnd} 扩到 max(${prevBackEnd}, ${end}) = ${newEnd}`,
      title: nested ? `被上一段包住：右端保持 ${newEnd} 不变` : `扩展右端点：更新为 ${newEnd}`,
      text: `当前左端 ${start} ≤ 上一段右端 ${prevBackEnd}，两段有重叠，走第 16 行 else 分支。新右端取两者的较大值 \`max(${prevBackEnd}, ${end}) = ${newEnd}\`（紫底格是刚更新的 merged 右端点）。` + (nested ? '因为当前区间完全包在上一段里，所以右端点不变。' : ''),
      tone: 'info'
    });
  }
}

const flatActual = mergedList.map(p => '[' + p[0] + ',' + p[1] + ']').join(', ');
const flatRef = refMerged.map(p => '[' + p[0] + ',' + p[1] + ']').join(', ');
const wrong = JSON.stringify(mergedList) !== JSON.stringify(refMerged);

frames.push({
  rows: makeRows({ doneAll: true, mergedKind: wrong ? 'warn' : 'ok' }),
  line: 19,
  vars: buggy ? { 错法段数: mergedList.length, 正确段数: refMerged.length } : { 结果段数: mergedList.length },
  caption: `合并完成，返回 [${flatActual}]`,
  title: wrong ? `错法结果：返回 ${flatActual}，正确应为 ${flatRef}` : `返回合并结果：${flatActual}`,
  text: wrong
    ? `错法用 \`>=\` 把首尾相接的区间拆成了多段（红底那几段本应与前面一段连起来）。正确结果应该是 ${flatRef}。`
    : `所有重叠或相接的区间都已合并成互不重叠的段（绿底框出的每一对格子就是一段）：${flatRef}。`,
  tone: wrong ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const groups = text.split('|').map(s => s.trim()).filter(Boolean);
if (!groups.length || groups.length > 8) throw new Error('区间个数需在 1~8 之间');
const out = groups.map(g => {
  const nums = g.split(/[\s,]+/).filter(Boolean).map(Number);
  if (nums.length !== 2 || nums.some(x => !Number.isInteger(x))) throw new Error('每个区间写两个整数，如 1,3');
  if (nums[0] < 0 || nums[1] < nums[0]) throw new Error('区间需满足 0 <= start <= end');
  return [nums[0], nums[1]];
});
return out;
"""

SPEC = {
    "id": "56",
    "title": "力扣 56 合并区间（先排序，再扩展右端点）",
    "modes": [
        {"key": "main", "label": "与提交版一致（start > 右端）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：start >= 右端", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选区间：",
    "custom_placeholder": "格式: 左,右 多组用 | 分隔，如 1,4 | 4,5",
    "cases": [
        {"label": "示例1 [1,3][2,6][8,10][15,18]", "input": [[1, 3], [2, 6], [8, 10], [15, 18]], "customText": "1,3 | 2,6 | 8,10 | 15,18"},
        {"label": "示例2 [1,4][4,5]（错法典型）", "input": [[1, 4], [4, 5]], "customText": "1,4 | 4,5"},
        {"label": "示例3 未排序 [4,7][1,4]", "input": [[4, 7], [1, 4]], "customText": "4,7 | 1,4"},
        {"label": "手算 5 区间", "input": [[5, 7], [1, 4], [2, 3], [4, 5], [9, 9]], "customText": "5,7 | 1,4 | 2,3 | 4,5 | 9,9"},
        {"label": "被包住 [1,8][2,4]", "input": [[1, 8], [2, 4]], "customText": "1,8 | 2,4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
