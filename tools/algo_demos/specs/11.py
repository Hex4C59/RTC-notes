from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/11.hpp").read_text(encoding="utf-8").strip()
OLD_BLOCK = """            if (height[left] <= height[right])
                ++left;
            else
                --right;"""
NEW_BLOCK = """            if (height[left] <= height[right])
                --right;
            else
                ++left;"""
CODE_BUGGY = CODE_MAIN.replace(OLD_BLOCK, NEW_BLOCK)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert NEW_BLOCK in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "left 所在竖线（蓝徽章）"},
    {"type": "badge", "color": "orange", "text": "right 所在竖线（橙徽章）"},
    {"type": "fill", "color": "orange", "text": "橙底柱：当前左右端点所在柱子（出界淘汰的变灰）"},
    {"type": "fill", "color": "blue", "text": "水面块：本轮两端围出的水位（刷新历史最高时变绿）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "left 所在竖线（蓝徽章）"},
    {"type": "badge", "color": "orange", "text": "right 所在竖线（橙徽章）"},
    {"type": "fill", "color": "rose", "text": "红底格：错法丢掉的较高竖线（导致漏掉更优配对）"},
]

GENERATOR_JS = r"""
const h = input.slice();
const n = h.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：枚举所有两根线的组合
let refBest = 0;
for (let i = 0; i < n; i++) {
  for (let j = i + 1; j < n; j++) {
    const area = (j - i) * Math.min(h[i], h[j]);
    if (area > refBest) refBest = area;
  }
}

let left = 0;
let right = n - 1;
let best = 0;

const buildGraph = (opt = {}) => {
  const maxH = Math.max(1, ...h);
  const scale = 130 / maxH;
  const step = n <= 9 ? 64 : Math.max(44, Math.floor(520 / n));
  const baseY = 198;
  const barW = Math.min(42, step - 14);
  const W = Math.max(560, n * step + 80);
  const H = 254;
  const barH = h.map(v => Math.max(28, Math.round(v * scale)));
  const xOf = i => 46 + i * step;
  const nodes = [];
  const edges = [];

  if (opt.showWater && right > left) {
    const level = Math.min(h[left], h[right]);
    if (level > 0) {
      const waterPx = Math.min(barH[left], barH[right]);
      nodes.push({
        id: 'water',
        x: (xOf(left) + xOf(right)) / 2,
        y: baseY - waterPx / 2,
        w: Math.max(4, (right - left) * step - barW * 0.3),
        h: waterPx,
        rx: 2,
        label: level,
        fontSize: 13,
        cls: opt.waterCls || 'active'
      });
    }
  }

  for (let i = 0; i < n; i++) {
    let cls = '';
    if (opt.badIdx !== undefined && i === opt.badIdx) cls = 'warn';
    else if (i < left || i > right) cls = 'dim';
    else if (i === left || i === right) cls = 'compare';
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
      fontSize: 14,
      cls,
      badges
    });
  }
  return { width: W, height: H, nodes, edges };
};

const buildRows = (opt = {}) => [{
  label: 'height',
  cells: h.map((v, k) => {
    let cls = k < left || k > right ? 'dim' : '';
    if (k === left || k === right) cls = 'compare';
    if (opt.badIdx !== undefined && k === opt.badIdx) cls = 'warn';
    return { v, cls };
  }),
  pointers: [],
  boxes: left <= right ? [{ from: left, to: right, color: 'blue', style: 'dashed' }] : []
}];

frames.push({
  rows: buildRows(),
  graph: buildGraph({}),
  lines: [7, 8, 9],
  vars: { left, right, best },
  caption: '初始 left = 0，right = n - 1，best = 0：先拿最外侧、最宽的一对',
  title: '第 7–9 行：左右指针与历史最大值初始化',
  text: `容器面积 = 两线下标差（宽度）× 两边较矮的高度。注意宽度是 right - left，不加 1；中间的柱子不影响围成矩形的高度。柱形下方格子里的数字是对应高度。`,
  tone: 'info'
});

let guard = 0;
while (left < right && guard++ < 30) {
  const level = Math.min(h[left], h[right]);
  const area = (right - left) * level;
  const prevBest = best;
  best = Math.max(best, area);

  frames.push({
    rows: buildRows(),
    graph: buildGraph({ showWater: true, waterCls: area >= prevBest ? 'answer' : 'active' }),
    lines: [11, 12, 13],
    vars: { left, right, level, 宽right减left: right - left, area, best },
    caption: `水位取较矮边 min(${h[left]}, ${h[right]}) = ${level}，宽 = ${right} - ${left} = ${right - left}，面积 = ${area}，best 更新为 ${best}`,
    title: `计算 [${left}, ${right}] 面积 ${area}，更新 best`,
    text: `两端高度分别是 ${h[left]} 和 ${h[right]}，水面最高只能停在较矮的 ${level}（再高就会从矮边溢出去）。蓝色块就是这对边围出的矩形面积。第 13 行先把它和 best 取最大：best 从 ${prevBest} 变为 ${best}。`,
    tone: 'info'
  });

  const oldL = left, oldR = right;
  let discardIdx, discardVal;
  let lines;
  if (h[left] <= h[right]) {
    if (buggy) { right--; discardIdx = oldR; discardVal = h[oldR]; lines = [14, 15]; }
    else { left++; discardIdx = oldL; discardVal = h[oldL]; lines = [14, 15]; }
  } else {
    if (buggy) { left++; discardIdx = oldL; discardVal = h[oldL]; lines = [14, 16, 17]; }
    else { right--; discardIdx = oldR; discardVal = h[oldR]; lines = [14, 16, 17]; }
  }

  const discardedHigher = discardVal > Math.min(h[oldL], h[oldR]);

  frames.push({
    rows: buildRows({ badIdx: buggy && discardedHigher ? discardIdx : undefined }),
    graph: buildGraph({ badIdx: buggy && discardedHigher ? discardIdx : undefined }),
    lines,
    vars: buggy
      ? { 丢弃位置: discardIdx, 丢弃高度: discardVal, left, right, best }
      : { 丢弃矮边位置: discardIdx, 矮边高度: discardVal, left, right, best },
    caption: buggy
      ? `错法执行移动后丢弃了下标 ${discardIdx}（高度 ${discardVal}）${discardedHigher ? '——丢的是较高的一边！' : ''}`
      : `height[${oldL}]=${h[oldL]} 与 height[${oldR}]=${h[oldR]} 比较：${discardIdx === oldL ? `左端不更高 → ++left 排除下标 ${oldL}` : `右端更矮 → --right 排除下标 ${oldR}`}`,
    title: (buggy && discardedHigher)
      ? `错法丢掉了较高的边（高度 ${discardVal}）！`
      : `排除下标 ${discardIdx}（高度 ${discardVal}）的边`,
    text: buggy
      ? (discardedHigher
          ? `正确策略应该排除较矮的一端，但错法把两个移动语句调换了位置，结果把较高的边（下标 ${discardIdx}，高度 ${discardVal}）淘汰了。固定矮边再缩短宽度，水面也不会超过矮边原来的高度；而高边一旦丢掉，它以后和所有更宽位置的组合就永远失去了。`
          : `本步两端高度为 ${h[oldL]} 和 ${h[oldR]}，错法把移动语句对调后淘汰了右端（下标 ${discardIdx}）。两端同高时淘汰任意一端在正解里也允许，所以这一步没有错杀更高的边。`)
      : `固定较矮的边不动、只把另一端往里挪，宽度一定变小，水面高度又被这条矮边限制住，所以保留下来的配法不可能比刚才更大，可以放心把矮边排除。接下来在新区间 [${left}, ${right}] 继续。`,
    tone: discardedHigher && buggy ? 'warn' : 'info'
  });
}

const diff = buggy && best !== refBest;
frames.push({
  rows: buildRows(),
  graph: buildGraph({}),
  line: 19,
  vars: { 返回值: best, 正确答案: refBest, left, right },
  caption: buggy
    ? `错法循环结束返回 ${best}${diff ? `，但正确最大面积应为 ${refBest}` : '，本例碰巧与正确解一致'} · 答案JSON：${best}`
    : `left >= right，候选范围不足两条线，第 19 行返回 best = ${best} · 答案JSON：${best}`,
  title: diff ? `错法返回 ${best}，正确答案应为 ${refBest}` : `最大盛水面积 = ${best}`,
  text: diff
    ? `错法每次都淘汰较高的边，留下矮边后宽度不断缩小，面积很难超越最初的纪录。本例正确答案是 ${refBest}，错法只得到 ${best}。`
    : (buggy ? `本例错法返回 ${best} 与正确答案相同（比如第一次最宽矩形的面积已经是全局最大，后面没有更高的组合超过它）。` : `所有可能超过当前 best 的配对都已在过程中被排除或计算过，返回历史最大值 ${best}。`),
  tone: diff ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 2 || parts.length > 12) throw new Error('请输入 2~12 个竖线高度（方便看清柱形变化）');
const nums = parts.map(s => Number(s));
if (nums.some((v, i) => !/^\d+$/.test(parts[i]) || v > 10000)) throw new Error('高度需为 0~10000 的非负整数');
return nums;
"""

SPEC = {
    "id": "11",
    "title": "力扣 11 盛最多水的容器（两端宽度与排除矮边）",
    "input_label": "选竖线高度数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 1 4 3 或 1,8,6,2,5（2~12 个 0~10000 整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：排除较矮的一边", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：移动较高的一边", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记反例 [1,4,3]（正 3，错 2）", "input": [1, 4, 3], "customText": "1 4 3"},
        {"label": "官方例1 [1,8,6,2,5,4,8,3,7]（正 49）", "input": [1, 8, 6, 2, 5, 4, 8, 3, 7], "customText": "1 8 6 2 5 4 8 3 7"},
        {"label": "笔记手算 [2,0,3,1,2]（正 8）", "input": [2, 0, 3, 1, 2], "customText": "2 0 3 1 2"},
        {"label": "零高度边界 [0,0]（正 0）", "input": [0, 0], "customText": "0 0"},
        {"label": "宽度为 1 [2,9]（正 2）", "input": [2, 9], "customText": "2 9"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
