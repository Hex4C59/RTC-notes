from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/84.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "for (int right = 0; right <= n; ++right)",
    "for (int right = 0; right < n; ++right)"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "for (int right = 0; right < n; ++right)" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "蓝徽章 right：当前右边界（right = n 时是收尾哨兵）"},
    {"type": "fill", "color": "orange", "text": "橙底柱：正在弹出或刚压入的柱下标"},
    {"type": "outline", "color": "green", "text": "绿实线框：本次结算矩形覆盖的列范围 [left+1, right-1]"},
    {"type": "fill", "color": "green", "text": "绿底格：矩形最低高度来源柱（面积贡献核心）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "蓝徽章 right：只走到 n-1（缺少 right = n 收尾轮）"},
    {"type": "fill", "color": "slate", "text": "灰底格：错法循环结束后仍留在栈里、永远没被结算的柱"},
]

GENERATOR_JS = r"""
const h = input.slice();
const n = h.length;
const buggy = modeKey === 'buggy';
let best = 0;
const pending = [];
const frames = [];

// 独立暴力参考解：枚举每个区间 [i,j] 的最矮高度
let refBest = 0;
for (let i = 0; i < n; i++) {
  let minH = h[i];
  for (let j = i; j < n; j++) {
    if (h[j] < minH) minH = h[j];
    refBest = Math.max(refBest, minH * (j - i + 1));
  }
}

const buildRows = (opt = {}) => {
  const { right } = opt;
  const boxes = [];
  if (opt.leftBound !== undefined && opt.rightBound !== undefined && opt.leftBound <= opt.rightBound && opt.leftBound >= 0 && opt.rightBound < n) {
    boxes.push({ from: opt.leftBound, to: opt.rightBound, color: 'green', style: 'solid' });
  }
  const hCells = h.map((v, idx) => {
    let cls = '';
    if (idx === opt.popIdx) cls = opt.isBuggySkip ? '' : 'compare';
    else if (idx === opt.pushIdx) cls = 'compare';
    else if (opt.leftBound !== undefined && opt.rightBound !== undefined && idx >= opt.leftBound && idx <= opt.rightBound) cls = 'answer';
    else if (right !== undefined && idx > right) cls = 'dim';
    else if (pending.includes(idx)) cls = '';
    else cls = 'dim';
    return { v, cls };
  });
  const sCells = pending.length
    ? pending.map((idx, pos) => ({
        v: `${idx}:${h[idx]}`,
        cls: pos === pending.length - 1 ? 'compare' : '',
        hideIndex: true
      }))
    : [{ v: '空栈', cls: 'placeholder', hideIndex: true }];

  const ptrs = [];
  if (right !== undefined && right >= 0 && right <= n) ptrs.push({ idx: right, label: `right=${right}`, pos: 'top', color: 'blue' });
  return [
    { label: 'heights', cells: hCells, pointers: ptrs, boxes },
    { label: '待结算栈', cells: sCells, pointers: [], boxes: [] }
  ];
};

const stackDesc = () => pending.map(idx => `${idx}:${h[idx]}`).join('  ') || '空';

frames.push({
  rows: buildRows({}),
  vars: { best, pending: stackDesc() },
  line: 10,
  caption: '栈 pending 从左到右是「底 → 顶」，存柱下标；栈内对应高度严格递增',
  title: '准备高度严格递增的单调栈',
  text: 'pending 存下标而不存高度，因为算宽度要用下标差。栈里保存的是「还没遇到右侧更矮（或等高）障碍」的柱子下标，栈底到栈顶高度严格递增。等右边界一到，就可以一次性算出中间高柱能撑多宽。',
  tone: 'info'
});

const maxRightLoop = buggy ? n - 1 : n;
for (let right = 0; right <= maxRightLoop; right++) {
  let poppedAny = false;
  while (pending.length > 0 && (right === n || h[pending[pending.length - 1]] >= h[right])) {
    const stackTopBefore = pending[pending.length - 1];
    const height = h[stackTopBefore];
    pending.pop();
    const left = pending.length ? pending[pending.length - 1] : -1;
    const width = right - left - 1;
    const area = height * width;
    const improved = area > best;
    if (improved) best = area;
    poppedAny = true;

    frames.push({
      rows: buildRows({ right, popIdx: stackTopBefore, leftBound: left + 1, rightBound: right - 1 }),
      vars: { right, 弹出柱: `${stackTopBefore}(高${height})`, 左矮界left: left, 宽width: width, 面积: `${height}×${width}=${area}`, best },
      lines: [13, 14, 15, 16, 17, 18],
      caption: `弹出下标 ${stackTopBefore}：有效列 [${left + 1}, ${right - 1}] 宽 ${right}-(${left})-1 = ${width}，面积 ${height} × ${width} = ${area}`,
      title: `结算高为 ${height} 的柱子：面积 ${area}` + (improved ? `（刷新 best = ${best}）` : ''),
      text: (right === n
        ? `收尾轮 right = n（循环后占位哨兵），不用再比高度，直接清理栈顶剩余柱子。`
        : `当前右柱 s 高度 ${h[right]}（下标 ${right}）不高于栈顶 ${height}，说明栈顶柱向右延伸到 ${right} 前就必须停下。`) +
        ` 弹出它以后，新栈顶下标是 ${left}（${left === -1 ? '栈空说明左边没有更矮的柱，假想左界在 -1' : `高度 ${h[left]}，是它左边最近的更矮柱`}）。` +
        `能填满的列是从 left+1 = ${left + 1} 到 right-1 = ${right - 1}，宽 width = right - left - 1 = ${right} - (${left}) - 1 = ${width}（两端矮柱本身不算进宽度），面积 = ${height} × ${width} = ${area}。`,
      tone: improved ? 'success' : 'info'
    });
  }

  if (right < n) {
    pending.push(right);
    frames.push({
      rows: buildRows({ right, pushIdx: right }),
      vars: { right, pending: stackDesc(), best },
      lines: poppedAny ? [11, 12, 19] : [11, 12, 19],
      caption: `第 ${right} 根柱（高 ${h[right]}）压入栈顶，栈内高度序列：${pending.map(i => h[i]).join(' < ')}`,
      title: poppedAny ? `结算完毕，压入下标 ${right}` : `右柱更高，暂不结算，压入下标 ${right}`,
      text: (right < n && pending.length >= 2
        ? `栈内剩余柱子的最高高度 ${h[pending[pending.length - 2]]} < 新柱高 ${h[right]}（或未触发弹出），不满足 >= heights[right]，while 结束。`
        : `栈空或栈顶高度已小于当前高度，无需再弹。`) + ` 把真实柱子下标 ${right}（高 ${h[right]}）压入 pending，等右边更矮的柱子出现再回来给它算宽度。`,
      tone: 'info'
    });
  }
}

const got = best;
const same = got === refBest;
frames.push({
  rows: buildRows({}),
  vars: { 返回best: got, 正确答案: refBest },
  line: 21,
  caption: buggy
    ? `错法循环在 right = ${n - 1} 后就结束，栈里还留着 [${stackDesc()}] 未结算 · 答案JSON：${got}`
    : `所有柱子都已结算并出栈，最大面积为 ${got} · 答案JSON：${got}`,
  title: same
    ? (buggy ? `错法本例碰巧也是 ${got}` : `最大矩形面积为 ${got}`)
    : `错法漏了收尾清栈：返回 ${got}（正解 ${refBest}）`,
  text: same
    ? (buggy
        ? `错法虽然少了 right = n 的收尾轮，但中途每次遇到等高/更矮柱时已经把关键柱弹出算过了（本例 best 已足够大），所以碰巧结果一致。换成递增数组 [1,2,3] 就会漏算。`
        : `right 走到 n 的收尾轮把所有剩余的柱子都弹出结算了一次，保证没有任何一根柱子的潜力被漏掉，最大面积为 ${refBest}。`)
    : `错法把 for 条件改成 right < n 后，循环结束时栈里还留着从未遇到的右障碍（递增序列尾部）的柱子下标 ${JSON.stringify(pending)}，它们对应的矩形根本没机会参与 best 比较。若加上 right = n 一轮清栈（同时短路条件 right == n 保护不读越界的 heights[n]），就能算对 ${refBest}。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const arr = text.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.some(x => !Number.isInteger(x))) throw new Error('请输入空格分隔的整数柱高');
if (arr.length > 12) throw new Error('柱子数量最多 12 根');
if (arr.some(x => x < 0 || x > 10000)) throw new Error('柱高需在 0~10000 之间');
return arr;
"""

SPEC = {
    "id": "84",
    "title": "力扣 84 柱状图中最大的矩形（单调递增栈结算宽度）",
    "mode_label": "写法对比：",
    "input_label": "选柱子高度：",
    "custom_placeholder": "自定义如 2 1 3 3 2（1~12 个 0~10000 整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：right 走到 n 收尾清栈", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只走到 n-1 不清栈", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "错法反例 [1,2,3]（正 4 错 0）", "input": [1, 2, 3], "customText": "1 2 3"},
        {"label": "等高合并 [2,2]（正 4 错 2）", "input": [2, 2], "customText": "2 2"},
        {"label": "覆盖全宽 [2,1,2]（正 3 错 2）", "input": [2, 1, 2], "customText": "2 1 2"},
        {"label": "笔记手算 [2,1,3,3,2]（正 6 错碰巧 6）", "input": [2, 1, 3, 3, 2], "customText": "2 1 3 3 2"},
        {"label": "官方例1 [2,1,5,6,2,3]（正 10 错碰巧 10）", "input": [2, 1, 5, 6, 2, 3], "customText": "2 1 5 6 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
