from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/42.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("while (left <= right) {", "while (left < right) {")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "while (left < right) {" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "柱子上方蓝块：已经算出的这一格积水深度"},
    {"type": "badge", "color": "blue", "text": "蓝徽章 left：尚未处理区间的左端"},
    {"type": "badge", "color": "orange", "text": "橙徽章 right：尚未处理区间的右端"},
    {"type": "fill", "color": "green", "text": "水深行绿底格：本格积水已计算完毕"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "柱子上方蓝块：已经算出的这一格积水深度"},
    {"type": "fill", "color": "rose", "text": "红底格「漏算」：left == right 时被错法循环条件跳过的最后一格"},
]

GENERATOR_JS = r"""
const h = input.slice();
const n = h.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：逐格向左向右找最高墙（含自己），取 min 减柱高
const refWater = () => {
  let total = 0;
  for (let i = 0; i < n; i++) {
    let lMax = 0, rMax = 0;
    for (let k = 0; k <= i; k++) if (h[k] > lMax) lMax = h[k];
    for (let k = i; k < n; k++) if (h[k] > rMax) rMax = h[k];
    total += Math.min(lMax, rMax) - h[i];
  }
  return total;
};
const correctAns = refWater();

let left = 0, right = n - 1, leftMax = 0, rightMax = 0, water = 0;
const depths = new Array(n).fill(undefined);

const buildGraph = (opt = {}) => {
  const maxH = Math.max(1, ...h);
  const scale = 125 / maxH;
  const step = n <= 10 ? 56 : Math.max(38, Math.floor(520 / n));
  const baseY = 204;
  const barW = Math.min(36, step - 12);
  const W = Math.max(560, n * step + 80);
  const H = 260;
  const barH = h.map(v => Math.max(26, Math.round(v * scale)));
  const xOf = i => 44 + i * step;
  const nodes = [];
  const edges = [];

  // 先画水块，让柱子在交叠处盖在上面
  for (let i = 0; i < n; i++) {
    if (depths[i] !== undefined && depths[i] > 0) {
      const wp = depths[i] * scale;
      nodes.push({
        id: 'w' + i,
        x: xOf(i),
        y: (baseY - barH[i]) - wp / 2,
        w: barW,
        h: Math.max(2, wp),
        rx: 2,
        label: wp >= 15 ? '+' + depths[i] : '',
        fontSize: 11,
        cls: 'active'
      });
    }
  }

  for (let i = 0; i < n; i++) {
    let cls = '';
    if (opt.missIdx !== undefined && i === opt.missIdx) cls = 'warn';
    else if (i >= left && i <= right) cls = 'compare';
    else cls = 'dim';
    const badges = [];
    if (i === left) badges.push({ text: 'left', color: 'blue', pos: 'top' });
    if (i === right) badges.push({ text: 'right', color: 'orange', pos: 'top' });
    nodes.push({
      id: 'b' + i,
      x: xOf(i),
      y: baseY - barH[i] / 2,
      w: barW,
      h: barH[i],
      rx: 3,
      label: String(h[i]),
      fontSize: 13,
      cls,
      badges
    });
  }
  return { width: W, height: H, nodes, edges };
};

const buildRows = (opt = {}) => {
  const hCells = h.map((v, k) => {
    let cls = k >= left && k <= right ? '' : 'dim';
    if (opt.curIdx !== undefined && k === opt.curIdx) cls = 'compare';
    if (opt.missIdx !== undefined && k === opt.missIdx) cls = 'warn';
    return { v, cls };
  });
  const dCells = depths.map((d, k) => {
    if (d === undefined) {
      return { v: opt.missIdx === k ? '漏算' : '?', cls: opt.missIdx === k ? 'warn' : 'placeholder' };
    }
    return { v: d, cls: opt.justIdx === k ? 'answer' : (d > 0 ? 'answer' : '') };
  });
  const pointers = [];
  if (left >= 0 && left < n && opt.missIdx === undefined) pointers.push({ idx: left, label: 'left', pos: 'top', color: 'blue' });
  if (right >= 0 && right < n && opt.missIdx === undefined) pointers.push({ idx: right, label: 'right', pos: 'bottom', color: 'orange' });
  const boxes = (left <= right && opt.missIdx === undefined) ? [{ from: left, to: right, color: 'slate', style: 'dashed' }] : [];
  return [
    { label: 'height', cells: hCells, pointers, boxes },
    { label: '水深', cells: dCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows(),
  graph: buildGraph({}),
  lines: [7, 8, 9, 10, 11],
  vars: { left, right, leftMax, rightMax, water },
  caption: '未算闭区间 [left, right] 包含两端；leftMax 与 rightMax 都初始化为 0，水位按 0 起算',
  title: '初始化两端指针、两侧已知最高墙与累计水量',
  text: `每格上方能留多少水，取决于它左边最高墙和右边最高墙里较矮的那个（含自己，所以用 max 更新后相减不会算出负数）。先把已处理两侧的最高值记在 leftMax / rightMax，每轮选已知最高墙较低的一侧结算一格。`,
  tone: 'info'
});

let guard = 0;
while ((buggy ? left < right : left <= right) && guard++ < 60) {
  const takeLeft = leftMax <= rightMax;
  frames.push({
    rows: buildRows(),
    graph: buildGraph({}),
    lines: [12, 13],
    vars: { left, right, leftMax, rightMax, 选哪侧: takeLeft ? '左侧' : '右侧' },
    caption: `第 13 行判断 leftMax(${leftMax}) <= rightMax(${rightMax}) → ${takeLeft}（选${takeLeft ? '左' : '右'}侧未算端点）`,
    title: `两侧已知最高墙比较：${leftMax} ${takeLeft ? '≤' : '>'} ${rightMax}，先算${takeLeft ? '左' : '右'}端`,
    text: takeLeft
      ? `leftMax(${leftMax}) 不大于 rightMax(${rightMax})。右边既然已经见过不低于 ${leftMax} 的墙，那么左侧端点下标 ${left} 上方的水位上限就由左边这堵墙决定了（另一侧墙更高，挡不住上限反而更低的左墙），现在就能算出水深，不必知道右边中间还有什么。`
      : `rightMax(${rightMax}) 比 leftMax(${leftMax}) 小。左边已知有 ${leftMax} 的高墙挡着，右侧端点下标 ${right} 的水位上限由右边这堵较矮的墙决定，现在结算右侧这一格。`,
    tone: 'info'
  });

  const pos = takeLeft ? left : right;
  const oldLMax = leftMax, oldRMax = rightMax, oldWater = water;
  let lines;
  if (takeLeft) {
    leftMax = Math.max(leftMax, h[left]);
    const add = leftMax - h[left];
    water += add;
    depths[left] = add;
    lines = [14, 15, 16];
    ++left;
    frames.push({
      rows: buildRows({ curIdx: pos, justIdx: pos }),
      graph: buildGraph({}),
      lines,
      vars: { 结算下标: pos, 原柱高: h[pos], leftMax, 新增水深: add, water },
      caption: `leftMax = max(${oldLMax}, ${h[pos]}) = ${leftMax}；新增水深 = ${leftMax} − ${h[pos]} = ${add}，累计 water = ${oldWater} + ${add} = ${water}`,
      title: `结算下标 ${pos}：柱高 ${h[pos]}，积下 ${add} 单位水`,
      text: add > 0
        ? `本格高度 ${h[pos]} 低于左墙最高值 ${leftMax}，加上左边/右边的挡板保证，水深为 ${leftMax} − ${h[pos]} = ${add}。蓝块高度就是这部分水，左指针 ++left 前进一步。`
        : `本格高度 ${h[pos]} 不低于之前的 leftMax(${oldLMax})，它自己成了新的左侧最高墙（leftMax 更新为 ${leftMax}），上方留不住水，新增水深为 0。`,
      tone: 'info'
    });
  } else {
    rightMax = Math.max(rightMax, h[right]);
    const add = rightMax - h[right];
    water += add;
    depths[right] = add;
    lines = [18, 19, 20];
    --right;
    frames.push({
      rows: buildRows({ curIdx: pos, justIdx: pos }),
      graph: buildGraph({}),
      lines,
      vars: { 结算下标: pos, 原柱高: h[pos], rightMax, 新增水深: add, water },
      caption: `rightMax = max(${oldRMax}, ${h[pos]}) = ${rightMax}；新增水深 = ${rightMax} − ${h[pos]} = ${add}，累计 water = ${oldWater} + ${add} = ${water}`,
      title: `结算下标 ${pos}：柱高 ${h[pos]}，积下 ${add} 单位水`,
      text: add > 0
        ? `本格高度 ${h[pos]} 低于右墙最高值 ${rightMax}，水深为 ${rightMax} − ${h[pos]} = ${add}。右指针 --right 回退一格。`
        : `本格高度 ${h[pos]} 不低于之前的 rightMax(${oldRMax})，它自己成为新的右侧最高墙，新增水深为 0。`,
      tone: 'info'
    });
  }
}

const missed = [];
for (let k = 0; k < n; k++) if (depths[k] === undefined) missed.push(k);
const diff = water !== correctAns;
frames.push({
  rows: buildRows({ missIdx: missed.length ? missed[0] : undefined }),
  graph: buildGraph({ missIdx: missed.length ? missed[0] : undefined }),
  line: 23,
  vars: { 返回值: water, 正确答案: correctAns, left, right },
  caption: buggy
    ? (missed.length
        ? `错法在 left(${left}) == right(${right}) 时因 left < right 退出，漏算了下标 ${missed.join(', ')}，返回 ${water}${diff ? `（正确为 ${correctAns}）` : '（恰好正确值不受影响）'} · 答案JSON：${water}`
        : `错法正常算完所有格子，返回 ${water} · 答案JSON：${water}`)
    : `第 12 行 left(${left}) <= right(${right}) 不再成立，所有格子都已结算，第 23 行返回 water = ${water} · 答案JSON：${water}`,
  title: (buggy && missed.length)
    ? (diff ? `错法漏算了最后一格，返回 ${water}（正解 ${correctAns}）` : `错法漏算了最后一格，但它水深为 0，碰巧仍对`)
    : `全部格子结算完成，总水量 = ${water}`,
  text: buggy && missed.length
    ? `正解循环条件是 left <= right，闭区间剩下最后一格（left == right = ${missed[0]}）时还要进去算一次。错法改成 left < right 后，两端指针一相遇就提前退出。本例被漏掉格子的正确水深是 ${correctAns - water}，所以最终返回 ${water}（正确应为 ${correctAns}）。`
    : (buggy
        ? `本例错法虽然提前退出循环，但提前相遇时未算格子数为 0，所有格子都已算过，结果与正解一致。`
        : `区间外的左右墙高与已算水量都是准确的；每格水位受两侧最高墙里较矮者限制，累加起来正好是 ${water}，与暴力逐格求积的结果一致。`),
  tone: (buggy && diff) ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t) throw new Error('请输入至少 1 个非负整数高度，例如 2 0 2');
const parts = t.split(/[\s,，]+/).filter(Boolean);
if (parts.length > 14) throw new Error('最多 14 根柱子（方便看清每格水位）');
const nums = parts.map(s => Number(s));
if (nums.some((v, i) => !/^\d+$/.test(parts[i]) || v > 1000)) throw new Error('高度需为 0~1000 的非负整数');
return nums;
"""

SPEC = {
    "id": "42",
    "title": "力扣 42 接雨水（两侧最高墙与较低侧先结算）",
    "input_label": "选柱子高度数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 2 0 2 或 0 1 0 2 1 0 1 3（1~14 个 0~1000 整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：while (left <= right)", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：while (left < right)", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记反例 [2,0,2]（正 2，错 0）", "input": [2, 0, 2], "customText": "2 0 2"},
        {"label": "笔记手算 [2,0,3,1,2]（正 3）", "input": [2, 0, 3, 1, 2], "customText": "2 0 3 1 2"},
        {"label": "官方例2 [4,2,0,3,2,5]（正 9）", "input": [4, 2, 0, 3, 2, 5], "customText": "4 2 0 3 2 5"},
        {"label": "官方例1 十二根柱（正 6 错碰巧 6）", "input": [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1], "customText": "0 1 0 2 1 0 1 3 2 1 2 1"},
        {"label": "递增坡无积水 [1,2,3]（正 0）", "input": [1, 2, 3], "customText": "1 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
