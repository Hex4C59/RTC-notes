# -*- coding: utf-8 -*-
"""力扣 149 —— 动画 spec（第 22 组：整数表示与数值边界 / 直线上最多的点数）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/149.hpp").read_text(encoding="utf-8").strip()

_old_norm = """                int common = std::gcd(dx, dy);
                dx /= common;
                dy /= common;
                if (dx < 0 || (dx == 0 && dy < 0)) {
                    dx = -dx;
                    dy = -dy;
                }"""
_new_norm = """                // 错法：用 int 保存斜率 dy/dx，1/2、1/3 等小数全截成 0
                int slope = (dx == 0) ? 1000000 : (dy / dx);
                dx = slope;
                dy = 0;
                // 竖直方向给固定大数避免演示除零崩溃；真实裸写 dy/dx 还会除零
                // 不同分数斜率经整数除法后可能落到同一个 key（如都变成 0）
                // 于是被错误地计入同一组，直线点数偏大"""
assert CODE_MAIN.count(_old_norm) == 1
CODE_BUGGY = CODE_MAIN.replace(_old_norm, _new_norm)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底节点 / 橙边：当前固定点 origin（橙色底）与正在查看的点 point"},
    {"type": "fill", "color": "blue", "text": "蓝底节点 / 蓝边：与当前方向归为同一组的点（同一条直线）"},
    {"type": "fill", "color": "green", "text": "绿底节点：最终找到的共线点数最多那条直线上的点"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底节点 / 橙边：当前固定点 origin 与正在查看的点 point"},
    {"type": "fill", "color": "rose", "text": "红底节点 / 红边：错法把不同分数斜率（如 1/2 与 1/3 都被截成 0）错误归进同一组"},
]

PARSE_JS = r"""
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入点坐标，如 (0,0) (2,1) (3,1) 或 0,0; 2,1; 3,1');
const nums = (raw.match(/-?\d+/g) || []).map(Number);
if (!nums.length) throw new Error('未找到整数坐标，请输入形如 (0,0) (2,1) (3,1) 的点列表');
if (nums.length % 2 !== 0) throw new Error('坐标个数需为偶数（每两个数组成一个点 (x,y)）');
if (nums.length < 2) throw new Error('至少输入 1 个点，每个点写成 (x,y)');
const points = [];
for (let k = 0; k < nums.length; k += 2) points.push([nums[k], nums[k + 1]]);
if (points.length > 10) throw new Error('演示限 1~10 个点');
if (points.some(p => p[0] < -50 || p[0] > 50 || p[1] < -50 || p[1] > 50)) throw new Error('坐标需在 -50 ~ 50 之间');
const seen = new Set();
for (const [x, y] of points) {
  const key = x + ',' + y;
  if (seen.has(key)) throw new Error(`题面保证所有点互不重合，但出现了重复点 (${x},${y})`);
  seen.add(key);
}
return { points };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const points = input.points.map(p => p.slice());
const n = points.length;
const frames = [];

// 独立参考：暴力枚举所有点对，统计与点对共线的点数（叉积为 0，整数精确）
function refMaxPoints(pts) {
  if (pts.length <= 1) return pts.length;
  let best = 1;
  for (let i = 0; i < pts.length; i++) {
    for (let j = i + 1; j < pts.length; j++) {
      const ax = pts[j][0] - pts[i][0];
      const ay = pts[j][1] - pts[i][1];
      let cnt = 0;
      for (let k = 0; k < pts.length; k++) {
        const bx = pts[k][0] - pts[i][0];
        const by = pts[k][1] - pts[i][1];
        if (ax * by - ay * bx === 0) cnt++;
      }
      if (cnt > best) best = cnt;
    }
  }
  return best;
}
const refAns = refMaxPoints(points);

const gcd = (a, b) => {
  a = Math.abs(a); b = Math.abs(b);
  while (b) { const t = a % b; a = b; b = t; }
  return a;
};

// 坐标映射到 SVG（保持横纵同比例，共线关系在图上仍为直线）
const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
const minX = Math.min(...xs), maxX = Math.max(...xs);
const minY = Math.min(...ys), maxY = Math.max(...ys);
const spanX = Math.max(maxX - minX, 1);
const spanY = Math.max(maxY - minY, 1);
const W = 560, H = 260;
const padX = 70, padY = 46;
const availW = W - padX * 2, availH = H - padY * 2;
const scale = Math.min(availW / spanX, availH / spanY, 42);
const cx = W / 2, cy = H / 2;
const midX = (minX + maxX) / 2, midY = (minY + maxY) / 2;
const toSvg = p => ({
  x: +(cx + (p[0] - midX) * scale).toFixed(1),
  y: +(cy - (p[1] - midY) * scale).toFixed(1),
});
const svgPos = points.map(toSvg);

function makeGraph(opt = {}) {
  const nodes = points.map((p, idx) => {
    let cls = '';
    if (idx === opt.origin) cls = 'compare';
    if (opt.originGroup && opt.originGroup.has(idx) && idx !== opt.origin) cls = 'active';
    if (opt.currentPoint === idx) cls = 'compare';
    if (opt.bestSet && opt.bestSet.has(idx) && !opt.origin && !opt.currentPoint) cls = 'answer';
    return {
      id: 'p' + idx,
      x: svgPos[idx].x, y: svgPos[idx].y,
      shape: 'circle', r: 15,
      label: String(idx),
      fontSize: 12,
      cls,
    };
  });
  const edges = [];
  if (opt.origin !== undefined) {
    // 把当前分组内的点都从 origin 连出直线
    for (const j of (opt.originGroup || [])) {
      if (j === opt.origin) continue;
      edges.push({
        from: 'p' + opt.origin, to: 'p' + j,
        color: buggy && opt.badGroup ? 'rose' : (opt.bestGroupNow ? 'green' : 'blue'),
        width: 2.2,
        dashed: j !== opt.currentPoint,
      });
    }
  }
  if (opt.bestSet && !opt.origin) {
    // 最终最佳直线：连接最佳组内所有点（按 origin 连到每个成员）
    const arr = [...opt.bestSet];
    for (let k = 1; k < arr.length; k++) {
      edges.push({ from: 'p' + arr[0], to: 'p' + arr[k], color: best !== refAns ? 'rose' : 'green', width: 2.6 });
    }
  }
  return { width: W, height: H, nodes, edges };
}

function coordRow(opt = {}) {
  const cells = points.map((p, idx) => {
    let cls = '';
    if (opt.origin === idx) cls = 'compare';
    if (opt.currentPoint === idx) cls = 'compare';
    if (opt.originGroup && opt.originGroup.has(idx) && idx !== opt.origin) cls = 'active';
    if (opt.bestSet && !opt.origin && opt.bestSet.has(idx)) cls = best !== refAns ? 'warn' : 'answer';
    return { v: `(${p[0]},${p[1]})`, cls };
  });
  const ptrs = [];
  if (opt.origin !== undefined) ptrs.push({ idx: opt.origin, label: 'origin', pos: 'top', color: 'orange' });
  if (opt.currentPoint !== undefined) ptrs.push({ idx: opt.currentPoint, label: 'point', pos: 'bottom', color: 'purple' });
  return { label: '坐标', cells, pointers: ptrs, boxes: [] };
}

function mapRow(countMap, opt = {}) {
  let entries = [...countMap.entries()];
  if (!entries.length) return { label: '方向', cells: [{ v: '空', cls: 'dim' }], pointers: [], boxes: [] };
  if (entries.length > 8) {
    // 保留最新出现的键附近的 8 个桶
    const latestIdx = entries.findIndex(([k]) => k === opt.latestKey);
    const start = Math.max(0, Math.min(latestIdx - 5, entries.length - 8));
    entries = entries.slice(start, start + 8);
  }
  const cells = entries.map(([key, cnt], idx) => {
    const isLatest = key === opt.latestKey;
    let shortKey = key;
    if (buggy) {
      shortKey = key === '(1000000,0)' ? '竖' : '斜' + key.slice(1, key.indexOf(','));
    } else {
      shortKey = key.slice(1, -1);
    }
    return { v: `${shortKey}×${cnt}`, cls: isLatest ? (buggy && opt.badLatest ? 'warn' : 'compare') : 'written', title: key };
  });
  return { label: '方向', cells, pointers: [], boxes: [] };
}

function pushF(opt) {
  frames.push({
    graph: opt.graph !== undefined ? opt.graph : makeGraph(opt),
    rows: opt.rows || [coordRow(opt), mapRow(opt.countMap || new Map(), opt)],
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

let best = 1;
let bestSet = new Set([0]);
let bestDesc = '初始只取任意 1 个点';

pushF({
  origin: undefined, currentPoint: undefined,
  countMap: new Map(),
  graph: makeGraph({}),
  rows: [coordRow({}), mapRow(new Map(), {})],
  lines: [10],
  vars: { best: 1, 点数: n },
  caption: `共 ${n} 个点，best 初始 1；接下来依次把每个点固定为 origin，看其他点相对它的方向`,
  title: '初始化：枚举固定点 origin，按相对方向分组计数',
  text: '两个点相对 origin 的方向用位移 (dx, dy) 表示。把所有点相对 origin 的位移除以最大公约数并统一正负号，得到最简整数对，同一个方向对就落在同一条过 origin 的直线上。枚举每个 origin 后取最大点数。',
});

for (let oi = 0; oi < n; oi++) {
  const origin = points[oi];
  const count = new Map();
  pushF({
    origin: oi, countMap: count,
    lines: [11, 12],
    vars: { origin: `P${oi} (${origin[0]},${origin[1]})`, best, '方向桶': '空' },
    caption: `固定 origin = P${oi} (${origin[0]},${origin[1]})，清空方向计数 map`,
    title: `固定 origin = P${oi}(${origin[0]},${origin[1]})，开始统计其他点的方向`,
    text: `每换一个 origin 都要清空 count：同一个方向对 (dx, dy) 只有在相对同一个固定点时，才代表同一条直线。`,
  });
  let originBest = 0;
  let originBestKey = null;
  for (let pi = 0; pi < n; pi++) {
    if (pi === oi) continue;
    const point = points[pi];
    const dx0 = point[0] - origin[0];
    const dy0 = point[1] - origin[1];
    if (dx0 === 0 && dy0 === 0) continue;
    let dx, dy;
    if (buggy) {
      const slope = dx0 === 0 ? 1000000 : Math.trunc(dy0 / dx0);
      dx = slope;
      dy = 0;
    } else {
      const common = gcd(dx0, dy0);
      dx = dx0 / common;
      dy = dy0 / common;
      if (dx < 0 || (dx === 0 && dy < 0)) { dx = -dx; dy = -dy; }
    }
    const key = `(${dx},${dy})`;
    const others = (count.get(key) || 0) + 1;
    count.set(key, others);
    if (others + 1 > best) {
      best = others + 1;
      bestSet = new Set([oi]);
      for (let k = 0; k < n; k++) {
        if (k === oi) continue;
        const ddx = points[k][0] - origin[0];
        const ddy = points[k][1] - origin[1];
        if (ddx === 0 && ddy === 0) continue;
        let kx, ky;
        if (buggy) {
          kx = ddx === 0 ? 1000000 : Math.trunc(ddy / ddx);
          ky = 0;
        } else {
          const g = gcd(ddx, ddy);
          kx = ddx / g; ky = ddy / g;
          if (kx < 0 || (kx === 0 && ky < 0)) { kx = -kx; ky = -ky; }
        }
        if (`(${kx},${ky})` === key) bestSet.add(k);
      }
      bestDesc = `origin P${oi} 方向 ${key} 上共 ${best} 个点`;
    }
    if (others + 1 > originBest) { originBest = others + 1; originBestKey = key; }
    // 高亮当前 origin 下同方向的点（含 origin 自身）
    const groupSet = new Set([oi]);
    for (let k = 0; k < n; k++) {
      if (k === oi) continue;
      const ddx = points[k][0] - origin[0];
      const ddy = points[k][1] - origin[1];
      if (ddx === 0 && ddy === 0) continue;
      let kx, ky;
      if (buggy) {
        kx = ddx === 0 ? 1000000 : Math.trunc(ddy / ddx);
        ky = 0;
      } else {
        const g = gcd(ddx, ddy);
        kx = ddx / g; ky = ddy / g;
        if (kx < 0 || (kx === 0 && ky < 0)) { kx = -kx; ky = -ky; }
      }
      if (`(${kx},${ky})` === key) groupSet.add(k);
    }
    const badLatest = buggy && (key === '(0,0)' || key === '(1,0)' || key === '(-1,0)') && count.size >= 1 && groupSet.size > 2;
    pushF({
      origin: oi, currentPoint: pi, originGroup: groupSet, countMap: count, latestKey: key, badLatest,
      lines: [13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25],
      vars: {
        origin: `P${oi}(${origin[0]},${origin[1]})`,
        point: `P${pi}(${point[0]},${point[1]})`,
        'dx, dy': `(${dx0}, ${dy0})`,
        方向键: buggy ? `整数斜率 ${dx}` : key,
        本组点数: `${others} + origin = ${others + 1}`,
        best,
      },
      caption: buggy
        ? `P${oi}→P${pi}：位移 (${dx0},${dy0})，错法用 int 斜率 dy/dx = ${dx} 分组，当前方向 ${key} 共 ${others + 1} 个点，best = ${best}`
        : `P${oi}→P${pi}：位移 (${dx0},${dy0}) 除以 gcd 并统一正负号得方向 ${key}，该方向共 ${others} 个其他点，加 origin 共 ${others + 1} 个，best = ${best}`,
      title: buggy
        ? `P${oi}→P${pi}：错法按整数斜率 ${dx} 分组，当前组 ${others + 1} 个点`
        : `P${oi}→P${pi}：方向 ${key}，同线共 ${others + 1} 个点`,
      text: buggy
        ? `错法直接用 int 保存 dy/dx：${dx0 === 0 ? '竖直方向用固定大数 ' + dx + ' 代替（否则整数除以 0 会崩溃）' : `(${dy0}) / (${dx0}) 整数除法截断成 ${dx}`}，不同分数斜率可能得到同一个键，被错误地合并进同一组。`
        : `dx = ${dx0}、dy = ${dy0} 先除以最大公约数 ${gcd(dx0, dy0)} 约成最简比，再统一让 dx > 0（dx=0 时 dy > 0），这样相反方向 (−dx,−dy) 也会归到同一组。`,
      tone: buggy && badLatest ? 'warn' : 'info',
    });
  }
}

const wrong = best !== refAns;
pushF({
  origin: undefined, currentPoint: undefined, bestSet,
  countMap: new Map(),
  graph: makeGraph({ bestSet }),
  rows: [coordRow({ bestSet }), { label: '结论', cells: [{ v: `best=${best}`, cls: wrong ? 'warn' : 'answer' }, { v: `正确=${refAns}`, cls: 'answer' }], pointers: [], boxes: [] }],
  lines: [28],
  vars: { 返回best: best, 正确结果: refAns, 是否一致: wrong ? '否' : '是', 最佳来源: bestDesc },
  caption: (buggy
    ? (wrong ? `错法返回 ${best}，正确应为 ${refAns}（整数斜率截断把不同方向的点错误合并）` : `错法碰巧返回 ${best}，与正确结果一致`)
    : `所有 origin 遍历完毕，返回 best = ${best}（${bestDesc}）`) + ` · 答案JSON：${best}`,
  title: buggy
    ? (wrong ? `错法返回 ${best} ≠ 正确 ${refAns}` : `错法碰巧返回 ${best}`)
    : `返回 ${best}：最多有 ${best} 个点在同一条直线上`,
  text: buggy
    ? (wrong
      ? `错法用整数除法 dy/dx 当斜率键，像 1/2 和 1/3 都被截断成 0，从同一个 origin 出发方向不同的点被算进了同一组，点数偏大（返回 ${best}，正确是 ${refAns}）。正确做法是除以 gcd 得到最简整数对，完全避免浮点和分数截断；竖直方向 dx=0 时若真写 dy/dx 还会除零崩溃。`
      : `本例碰巧一致（所有点方向简单或只有 1 个点），换成 (0,0)、(2,1)、(3,1) 可以看到错法把方向不同的点算成一条线。`)
    : `对每个固定点，把其他点相对它的位移约成最简整数对并统一方向符号，同方向对计数加 origin 即该直线点数，取所有固定点的最大值。不依赖浮点斜率，时间 O(n² log C)，空间 O(n)。`,
  tone: !buggy ? (wrong ? 'warn' : 'success') : (wrong ? 'warn' : 'info'),
});
return frames;
"""

SPEC = {
    "id": "149",
    "title": "力扣 149 直线上最多的点数（最简整数方向对分组）",
    "input_label": "选点集：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 (0,0) (2,1) (3,1)（1~10 个互不重合的点，坐标 -50~50）",
    "modes": [
        {"key": "main", "label": "与提交版一致：gcd 约分 + 统一正负方向", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：用 int 斜率 dy/dx 分组", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 (0,0)(2,1)(3,1)（正 2 错 3）", "input": {"points": [[0, 0], [2, 1], [3, 1]]}, "customText": "(0,0) (2,1) (3,1)"},
        {"label": "官方示例 A(1,1) B(-1,-1) C(3,3) D(1,4)（正 3 错 3 碰巧）", "input": {"points": [[1, 1], [-1, -1], [3, 3], [1, 4]]}, "customText": "(1,1) (-1,-1) (3,3) (1,4)"},
        {"label": "只有一点 (0,0)（碰巧同 1）", "input": {"points": [[0, 0]]}, "customText": "(0,0)"},
        {"label": "竖线 (1,3)(1,-4)(1,1)（正 3 错 3 碰巧）", "input": {"points": [[1, 3], [1, -4], [1, 1]]}, "customText": "(1,3) (1,-4) (1,1)"},
        {"label": "水平线 4 点 y=2（正 4 错 4 碰巧）", "input": {"points": [[-3, 2], [0, 2], [2, 2], [5, 2]]}, "customText": "(-3,2) (0,2) (2,2) (5,2)"},
        {"label": "分数反例 (0,0)(4,2)(6,2)(3,1)（正 3 错 4）", "input": {"points": [[0, 0], [4, 2], [6, 2], [3, 1]]}, "customText": "(0,0) (4,2) (6,2) (3,1)"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
