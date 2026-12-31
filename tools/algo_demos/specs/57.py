from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/57.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("intervals[i][1] < start", "intervals[i][1] <= start")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "intervals[i][1] <= start" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框 + i 徽章：当前下标 i 指向的旧区间"},
    {"type": "fill", "color": "orange", "text": "橙底格：正在合并进新段的旧区间或正在更新的 [start, end]"},
    {"type": "fill", "color": "green", "text": "绿底格：已并入合并结果的段或合并后的新段"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框 + i 徽章：当前下标 i 指向的旧区间"},
    {"type": "fill", "color": "rose", "text": "红底格：与新段共享端点、却被错法 <= 当成「不重叠」提前照抄进 result 的旧段"},
    {"type": "fill", "color": "green", "text": "绿底格：已并入 result 的段"},
]

GENERATOR_JS = r"""
const orig = input.intervals.map(x => x.slice());
const newInterval = input.newInterval.slice();
const n = orig.length;
const buggy = modeKey === 'buggy';
const result = [];
const pushedFlag = Array(n).fill(false);
const consumedMerge = Array(n).fill(false);
const wrongLeft = Array(n).fill(false);
const frames = [];

// 独立参考解：把新段加入列表统一按左端排序后合并所有相交/相接闭区间
const allIv = orig.map(x => x.slice()).concat([newInterval.slice()]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
const brute = [];
for (const iv of allIv) {
  if (!brute.length || iv[0] > brute[brute.length - 1][1]) brute.push(iv.slice());
  else brute[brute.length - 1][1] = Math.max(brute[brute.length - 1][1], iv[1]);
}

let start = newInterval[0], end = newInterval[1], i = 0;

const fmtIv = iv => `[${iv[0]},${iv[1]}]`;

const buildRows = (opt = {}) => {
  const boxes = [];
  if (i < n) boxes.push({ from: i, to: i, color: 'blue', style: 'dashed' });
  const oldCells = orig.map((iv, k) => {
    let cls = '';
    if (wrongLeft[k]) cls = 'warn';
    else if (opt.mergingIdx !== undefined && k === opt.mergingIdx) cls = 'compare';
    else if (consumedMerge[k]) cls = 'answer';
    else if (pushedFlag[k] && k < i) cls = 'dim';
    return { v: fmtIv(iv), cls };
  });
  const pointers = i < n ? [{ idx: i, label: 'i', pos: 'top', color: 'blue' }] : [];
  const newCell = [{ v: fmtIv([start, end]), cls: opt.newActive ? 'compare' : 'active', hideIndex: true }];
  const resCells = result.length
    ? result.map((r, k) => ({
        v: fmtIv(r.val),
        cls: opt.lastResultIdx === k ? (r.warn ? 'warn' : 'answer') : (r.warn ? 'warn' : (r.phase === 'merged' ? 'answer' : '')),
        hideIndex: true
      }))
    : [{ v: '暂无', cls: 'placeholder', hideIndex: true }];
  return [
    { label: '旧区间', cells: oldCells.length ? oldCells : [{ v: '空', cls: 'placeholder', hideIndex: true }], pointers: oldCells.length ? pointers : [], boxes: oldCells.length ? boxes : [] },
    { label: '新段', cells: newCell, pointers: [], boxes: [] },
    { label: 'result', cells: resCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  vars: { n, start, end, i },
  lines: [9, 10, 11, 12, 13],
  caption: `初始化：新段 [start, end] = [${start}, ${end}]，扫描下标 i = 0，result 为空`,
  title: '三段式扫描：左边照抄、中间合并、右边照抄',
  text: '旧区间已按起点升序且互不重叠。先跳过完全在新段左侧的旧段，再把所有与新段相交的旧段合并进 [start, end]，写出合并段后照抄剩余右侧旧段。',
  tone: 'info'
});

// 第一段：左边照抄
while (i < n && (buggy ? orig[i][1] <= start : orig[i][1] < start)) {
  const sharedEndpoint = orig[i][1] === start;
  pushedFlag[i] = true;
  if (sharedEndpoint && buggy) wrongLeft[i] = true;
  result.push({ val: orig[i].slice(), phase: 'left', warn: sharedEndpoint && buggy });
  frames.push({
    rows: buildRows({ lastResultIdx: result.length - 1 }),
    vars: { i, 旧段右端: orig[i][1], start, 判断条件: buggy ? `${orig[i][1]} <= ${start}` : `${orig[i][1]} < ${start}` },
    lines: [14, 15, 16, 17],
    caption: `旧段 ${fmtIv(orig[i])} 被左循环收入 result，i 移到 ${i + 1}${sharedEndpoint && buggy ? '（红底警告：端点重合却被误判不相交）' : ''}`,
    title: sharedEndpoint && buggy
      ? `错法 <= 把端点相接的 ${fmtIv(orig[i])} 提前照抄了`
      : `照抄左侧旧段 ${fmtIv(orig[i])}`,
    text: sharedEndpoint && buggy
      ? `错法写的是 intervals[i][1] <= start：旧段右端点 ${orig[i][1]} 恰好等于新段起点 ${start}。闭区间里它们共享一个端点，本应合并成一个连续区间，现在却被拆开照抄进了 result。`
      : `旧段终点 ${orig[i][1]} ${buggy ? '<=' : '<'} 新段起点 ${start}，说明这段与新段完全不沾边且位于左侧，直接原样放入 result。`,
    tone: sharedEndpoint && buggy ? 'warn' : 'info'
  });
  i++;
}

frames.push({
  rows: buildRows({}),
  vars: { i, start, end },
  lines: [14, 18],
  caption: i >= n
    ? `i = ${i} 已越过末尾，第一段结束，且没有右侧区间需要再合并`
    : `第一段停止：intervals[${i}][1] = ${orig[i][1]} 不再满足左照抄条件，进入合并循环`,
  title: i >= n ? '左侧照抄完成，无剩余旧段可合并' : `准备合并与新段相交的旧区间（从 i = ${i} 开始）`,
  text: i >= n
    ? '所有旧段都在左侧照抄阶段写进了 result，但新段 [start, end] 本身还没写入，稍后会由第 23 行写出。'
    : `接下来只要 intervals[i][0] <= end（新段当前终点 ${end}），这段就与新段有重叠或端点接触，需要合并。`,
  tone: 'info'
});

// 第二段：相交合并
while (i < n && orig[i][0] <= end) {
  const oldS = start, oldE = end;
  const mi = i;
  start = Math.min(start, orig[i][0]);
  end = Math.max(end, orig[i][1]);
  consumedMerge[mi] = true;
  i++;
  frames.push({
    rows: buildRows({ mergingIdx: mi, newActive: true }),
    vars: { i, 旧start: oldS, 新start: start, 旧end: oldE, 新end: end },
    lines: [18, 19, 20, 21, 22],
    caption: `吸收旧段 ${fmtIv(orig[mi])}：[start, end] 从 [${oldS}, ${oldE}] 扩为 [${start}, ${end}]，i 移到 ${i}`,
    title: `合并第 ${mi} 段：start 取更小、end 取更大`,
    text: `当前手里区间 [${oldS}, ${oldE}] 与 ${fmtIv(orig[mi])} 相交（或端点相接），并集仍是一个连续闭区间：左端取 min(${oldS}, ${orig[mi][0]}) = ${start}，右端取 max(${oldE}, ${orig[mi][1]}) = ${end}。`,
    tone: 'success'
  });
}

if (i < n) {
  frames.push({
    rows: buildRows({}),
    vars: { i, start, end },
    lines: [18],
    caption: `合并循环结束：intervals[${i}][0] = ${orig[i][0]} > end(${end})，后续旧段都在新段右侧`,
    title: `第 ${i} 段起与新段不再重叠`,
    text: `因为旧区间按起点升序排列，一旦 intervals[${i}][0](${orig[i][0]}) 大于手里的 end(${end})，后面所有段的起点只会更大，都不可能再和 [${start}, ${end}] 相交。`,
    tone: 'info'
  });
}

result.push({ val: [start, end], phase: 'merged' });
frames.push({
  rows: buildRows({ lastResultIdx: result.length - 1 }),
  vars: { start, end, 已写出: result.length },
  lines: [23],
  caption: `把合并后的新段 [${start}, ${end}] 写入 result 第 ${result.length - 1} 格`,
  title: `写出手里合并段 [${start}, ${end}]`,
  text: '无论新段被扩大过还是原封不动，都在此刻一次性写入 result，位于左侧照抄段与右侧剩余段之间。',
  tone: 'success'
});

while (i < n) {
  result.push({ val: orig[i].slice(), phase: 'right' });
  frames.push({
    rows: buildRows({ lastResultIdx: result.length - 1 }),
    vars: { i, 照抄区间: fmtIv(orig[i]) },
    lines: [24, 25, 26, 27],
    caption: `照抄右侧旧段 ${fmtIv(orig[i])} 到 result，i 移到 ${i + 1}`,
    title: `右侧剩余段 ${fmtIv(orig[i])} 原样保留`,
    text: `区间右端在新段终点 ${end} 之后，且没有重叠，直接 push_back 进 result。`,
    tone: 'info'
  });
  i++;
}

const got = result.map(r => r.val);
const same = JSON.stringify(got) === JSON.stringify(brute);
frames.push({
  rows: buildRows({}),
  vars: { 返回: JSON.stringify(got), 正确答案: JSON.stringify(brute) },
  lines: [28],
  caption: `三段扫描全部完成 · 答案JSON：${JSON.stringify(got)}`,
  title: buggy
    ? (same ? `错法本例碰巧返回正确结果 ${JSON.stringify(got)}` : `错法返回 ${JSON.stringify(got)}（正确应为 ${JSON.stringify(brute)}）`)
    : `返回合并结果 ${JSON.stringify(got)}`,
  text: buggy
    ? (same
        ? '本例没有出现「旧段终点恰好等于新段起点」的边界，<= 与 < 表现一致，所以结果碰巧正确。可切换到「共享端点」或「笔记手算」看错法如何把相接区间拆成两段。'
        : '错法在左照抄循环里写了 <=，把终点恰好等于 start 的旧段提前抄进了 result。随后手里的新段又从被拆断的位置继续向右合并，导致 result 里出现两个端点重叠、本应合成一段的区间。')
    : '三段循环各只扫描一遍下标 i，每个旧区间要么整段照抄、要么被合并进唯一的新段一次，结果严格递增且互不重叠。',
  tone: buggy && !same ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = text.split('|').map(x => x.trim());
if (parts.length !== 2) throw new Error('请按 “旧区间1; 旧区间2 | 新左 新右” 格式输入，例如 0 1; 3 5 | 5 7（左侧留空表示空数组）');
const parsePair = seg => {
  const t = seg.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
  if (t.length !== 2 || t.some(x => !Number.isInteger(x))) throw new Error('每个区间需要两个整数，如 3 5');
  if (t[0] > t[1]) throw new Error(`区间左端不能大于右端：[${t[0]}, ${t[1]}]`);
  if (t[0] < -10000 || t[1] > 10000) throw new Error('坐标绝对值请控制在 10000 以内');
  return [t[0], t[1]];
};
const leftPart = parts[0];
const intervals = leftPart === '' ? [] : leftPart.split(/[;；\n]+/).map(s => s.trim()).filter(Boolean).map(parsePair);
if (intervals.length > 10) throw new Error('旧区间最多 10 段');
for (let k = 1; k < intervals.length; k++) {
  if (intervals[k][0] <= intervals[k - 1][1]) throw new Error('按题意旧区间必须互不相交且按起点升序排列（前段右端需严格小于后段左端）');
}
const newInterval = parsePair(parts[1]);
return { intervals, newInterval };
"""

SPEC = {
    "id": "57",
    "title": "力扣 57 插入区间（左照抄·中合并·右照抄）",
    "mode_label": "写法对比：",
    "input_label": "选旧区间与新段：",
    "custom_placeholder": "自定义如 0 1; 3 5; 7 9 | 5 7（左侧可留空）",
    "modes": [
        {"key": "main", "label": "与提交版一致：左端条件 < start", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：左端条件 <= start", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 4 段插 [5,7]（正 3 段 错 4 段）", "input": {"intervals": [[0,1],[3,5],[7,9],[12,13]], "newInterval": [5,7]}, "customText": "0 1; 3 5; 7 9; 12 13 | 5 7"},
        {"label": "共享端点 [1,2] 插 [2,3]（正 [[1,3]]）", "input": {"intervals": [[1,2]], "newInterval": [2,3]}, "customText": "1 2 | 2 3"},
        {"label": "连续吞并 [1,2][5,6] 插 [2,5]", "input": {"intervals": [[1,2],[5,6]], "newInterval": [2,5]}, "customText": "1 2; 5 6 | 2 5"},
        {"label": "被旧段包含 [0,9] 插 [3,4]（正 [[0,9]]）", "input": {"intervals": [[0,9]], "newInterval": [3,4]}, "customText": "0 9 | 3 4"},
        {"label": "空旧段 插 [0,0]（正 [[0,0]]）", "input": {"intervals": [], "newInterval": [0,0]}, "customText": " | 0 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
