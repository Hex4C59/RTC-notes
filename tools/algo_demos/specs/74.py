from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/74.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("                right = mid;", "                right = mid - 1;", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙色高亮格：本轮 mid 对应的矩阵格，格内小字 #k 为该格按行拉平的编号（行 = mid / cols，列 = mid % cols）"},
    {"type": "fill", "color": "blue", "text": "蓝虚线框与 L/R 指针：左闭右开区间 [left, right)；灰底格为已排除的编号"},
    {"type": "fill", "color": "green", "text": "绿底格：命中 target 的格子（此时立即返回 true）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮 mid 对应的格子；蓝虚线框：更新后的 [left, right) 区间"},
    {"type": "fill", "color": "rose", "text": "红底格：真实藏着 target、却被错法新缩的 [left, right) 排除在外，或错法被连带跳过的 mid-1 格"},
    {"type": "fill", "color": "green", "text": "绿底格：命中 target（错法若漏找会在末帧标红说明）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const mat = input.matrix.map(r => r.slice());
const target = input.target;
const R = mat.length, C = mat[0].length;
const N = R * C;
const flat = [];
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) flat.push(mat[r][c]);

let trueFlat = -1;
for (let i = 0; i < N; i++) if (flat[i] === target) { trueFlat = i; break; }
const bruteAns = trueFlat >= 0;
const bruteRC = trueFlat >= 0 ? [Math.floor(trueFlat / C), trueFlat % C] : null;
const frames = [];

const buildGraph = (left, right, mid, foundIdx) => {
  const cell = C <= 4 ? 54 : 46, gap = 9, x0 = 44, y0 = 44;
  const colX = c => x0 + c * (cell + gap) + cell / 2;
  const rowY = r => y0 + r * (cell + gap) + cell / 2;
  const nodes = [];
  for (let r = 0; r < R; r++) {
    for (let c = 0; c < C; c++) {
      const idx = r * C + c;
      let cls = (idx < left || idx >= right) ? 'dim' : '';
      if (idx === mid) cls = 'compare';
      if (foundIdx !== null && idx === foundIdx) cls = 'answer';
      if (buggy && trueFlat >= 0 && idx === trueFlat && (trueFlat < left || trueFlat >= right)) cls = 'warn';
      nodes.push({
        id: `m_${r}_${c}`, x: colX(c), y: rowY(r), w: cell, h: cell, rx: 8, cls,
        label: String(mat[r][c]), fontSize: 14, sub: `#${idx}`,
      });
    }
  }
  return {
    width: Math.ceil(x0 * 2 + C * cell + (C - 1) * gap + 10),
    height: Math.ceil(y0 + R * (cell + gap) + 34),
    nodes, edges: [],
  };
};

const buildRows = (left, right, mid, foundIdx, extraWarnSet) => {
  const cells = flat.map((v, i) => {
    let cls = (i < left || i >= right) ? 'dim' : '';
    if (mid !== null && i === mid) cls = 'compare';
    if (extraWarnSet && extraWarnSet.has(i) && i !== mid) cls = 'warn';
    if (foundIdx !== null && i === foundIdx) cls = 'answer';
    if (buggy && i === trueFlat && (i < left || i >= right)) cls = 'warn';
    return { v, cls };
  });
  cells.push({ v: '·', cls: 'dim', hideIndex: true });
  const ps = [];
  if (left >= 0 && left < cells.length) ps.push({ idx: left, label: 'L', color: 'blue' });
  if (right >= 0 && right < cells.length) ps.push({ idx: right, label: 'R', color: 'orange' });
  if (mid !== null && mid >= 0 && mid < cells.length) ps.push({ idx: mid, label: 'mid', color: 'purple' });
  return [{ label: '拉平行', cells, pointers: ps, boxes: left < right ? [{ from: left, to: right - 1, color: 'blue', style: 'dashed' }] : [] }];
};

const pushF = (opt) => {
  frames.push({
    graph: buildGraph(opt.left, opt.right, opt.mid ?? null, opt.found ?? null),
    rows: buildRows(opt.left, opt.right, opt.mid ?? null, opt.found ?? null, opt.warnSet || null),
    vars: opt.vars || { target },
    lines: opt.lines,
    caption: opt.caption,
    title: opt.title,
    text: opt.text || '',
    tone: opt.tone || 'info',
  });
};

pushF({
  left: 0, right: N, lines: [7, 8, 9],
  vars: { 行数: R, 列数: C, 编号总数: N, target },
  caption: `${R}×${C} 矩阵共 ${N} 格，编号 0~${N - 1}；每格小字 #k 即拉平编号。左闭右开区间初始为 [0, ${N})`,
  title: '把矩阵按行拉成一条严格递增序列，只在编号上二分',
  text: '编号 mid 对应矩阵第 mid / cols 行、第 mid % cols 列。左闭右开区间 [left, right) 包含 left、不包含 right，所以缩右端时写 right = mid 就已经排除了 mid，不能再减 1。',
});

let left = 0, right = N;
let finished = false;
while (left < right) {
  const mid = left + Math.floor((right - left) / 2);
  const r = Math.floor(mid / C), c = mid % C;
  const value = mat[r][c];
  if (value === target) {
    finished = true;
    pushF({
      left, right, mid, found: mid, lines: [12, 13], tone: 'success',
      vars: { mid, 矩阵坐标: `(${r},${c})`, 读到值: value, target },
      caption: `mid = ${mid} → 第 ${r} 行第 ${c} 列（${mid} / ${C} = ${r} 余 ${mid % C}），matrix[${r}][${c}] = ${value} == target，第 13 行立即 return true · 答案JSON：true`,
      title: `在编号 ${mid}（位置 (${r}, ${c})）命中 ${target}`,
      text: '目标在矩阵中的真实位置被当前 mid 直接读到，提前结束搜索。',
    });
    break;
  }
  if (value < target) {
    const oldLeft = left;
    left = mid + 1;
    pushF({
      left, right, mid, lines: [14, 15],
      vars: { mid, 坐标: `(${r},${c})`, 读到值: value, 新区间: `[${left}, ${right})` },
      caption: `编号 ${mid}（位置 (${r},${c})）的值 ${value} < target ${target} → left = mid + 1 = ${left}，排除编号 ${oldLeft}~${mid}，候选缩为 [${left}, ${right})`,
      title: `中点值 ${value} 偏小，左边界移到 mid + 1 = ${left}`,
      text: `因为拉平后序列严格递增，编号 ≤ ${mid} 的格子都比 ${value} 小、更比 target 小，全部排除。`,
    });
  } else {
    right = buggy ? mid - 1 : mid;
    const lostTrue = buggy && trueFlat >= 0 && (trueFlat < left || trueFlat >= right);
    const wset = new Set();
    if (buggy && mid - 1 >= left) wset.add(mid - 1);
    pushF({
      left, right, mid, warnSet: wset, lines: [16, 17], tone: lostTrue ? 'warn' : 'info',
      vars: { mid, 坐标: `(${r},${c})`, 读到值: value, 新区间: `[${left}, ${right})` },
      caption: buggy
        ? `编号 ${mid} 的值 ${value} > target ${target}：正解写 right = mid = ${mid} 即可排除中点；错法写 right = mid - 1 = ${right}，把 mid 左侧的编号 ${mid - 1} 也连带排除${lostTrue ? `（target 就在编号 ${trueFlat}！）` : ''}`
        : `编号 ${mid}（位置 (${r},${c})）的值 ${value} > target ${target} → 左闭右开区间把 right 设为 mid = ${mid}，mid 本身已不在 [left, right) 内`,
      title: buggy ? `错法写 right = mid - 1，额外砍掉编号 ${mid - 1}` : `中点值 ${value} 偏大，右边界收到 right = mid = ${mid}`,
      text: buggy
        ? `左闭右开区间 [left, right) 本来就不含 right。写 right = mid - 1 会让新区间的最后一个候选变成 ${mid - 2}（编号 ${mid - 1} 也不在区间内）${lostTrue ? '，而 target 恰好就在那里' : '，多排除了一个未检查的候选'}。`
        : `新区间为 [${left}, ${right})，R 指针落在编号 ${right}（即第一个被排除的右界位置），中点 ${mid} 刚好排在 R 左侧被排除。`,
    });
  }
}
if (!finished) {
  const same = bruteAns === false;
  pushF({
    left, right, warnSet: buggy && trueFlat >= 0 ? new Set([trueFlat]) : null, lines: [19], tone: same ? 'success' : 'warn',
    vars: { left, right, 正确结果: bruteAns ? 'true' : 'false' },
    caption: `循环结束 left(${left}) >= right(${right})，区间为空仍未命中 target → return false · 答案JSON：false`,
    title: same ? '目标确实不在矩阵中（正错一致返回 false）' : `错法漏掉了存在的 target = ${target}（应为 true，错返回 false）`,
    text: !same
      ? `target = ${target} 实际位于第 ${bruteRC[0]} 行第 ${bruteRC[1]} 列（编号 ${trueFlat}，红格处）。错法执行 right = mid - 1 把紧挨 mid 左侧的候选提前砍掉，使区间过早变空。`
      : '左闭右开区间变空说明所有候选都已被安全排除，目标确实不在矩阵中。',
  });
}
return frames;
"""

PARSE_JS = r"""
const raw = text.trim();
if (!raw) throw new Error('请输入「矩阵行用 / 分隔 | target」，如 1 2 4 / 6 9 12 | 9');
const lastBar = raw.lastIndexOf('|');
if (lastBar < 0) throw new Error('请在末尾用 | 分隔目标值，如 1 2 4 / 6 9 12 | 9');
const matPart = raw.slice(0, lastBar).trim();
const tRaw = raw.slice(lastBar + 1).trim();
if (!/^[+-]?\d+$/.test(tRaw)) throw new Error('target 需为 -1000~1000 的整数');
const target = Number(tRaw);
if (!Number.isInteger(target) || target < -1000 || target > 1000) throw new Error('target 需为 -1000~1000 的整数');
const rowStrs = matPart.split(/[\/;；\n]+/).map(s => s.trim()).filter(Boolean);
if (rowStrs.length < 1 || rowStrs.length > 4) throw new Error('矩阵需为 1~4 行');
const matrix = rowStrs.map(s => {
  const toks = s.split(/[\s,，]+/).filter(Boolean);
  if (toks.some(tk => !/^[+-]?\d+$/.test(tk))) throw new Error('矩阵元素需为整数');
  return toks.map(Number);
});
const C = matrix[0].length;
if (C < 1 || C > 6) throw new Error('每行需 1~6 个整数');
for (const row of matrix) {
  if (row.length !== C) throw new Error('各行长度必须一致（矩阵需为矩形）');
  if (row.some(x => !Number.isInteger(x) || x < -1000 || x > 1000)) throw new Error('元素需为 -1000~1000 的整数');
}
if (matrix.length * C > 18) throw new Error('总格数最多 18 格，便于同屏展示');
const flat = matrix.flat();
for (let i = 1; i < flat.length; i++) {
  if (flat[i] <= flat[i - 1]) throw new Error('第 74 题要求拉平后严格递增：每行递增，且下一行首值大于上一行末值（若含重复请换用允许重复的矩阵演示）');
}
return { matrix, target };
"""

SPEC = {
    "id": "74",
    "title": "力扣 74 搜索二维矩阵（一维编号拉平二分）",
    "mode_label": "写法对比：",
    "input_label": "选矩阵与目标：",
    "custom_placeholder": "自定义：行用 / 分隔，| 后写目标（如 1 2 4 / 6 9 12 | 9，要求拉平严格递增）",
    "modes": [
        {"key": "main", "label": "与提交版一致：左闭右开区间 right = mid", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：左闭右开却写 right = mid - 1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "一行 [1,2,4] 找 1（正 true 错 false）", "input": {"matrix": [[1, 2, 4]], "target": 1}, "customText": "1 2 4 | 1"},
        {"label": "笔记 2×3 找 9（正 true 错 false）", "input": {"matrix": [[1, 2, 4], [6, 9, 12]], "target": 9}, "customText": "1 2 4 / 6 9 12 | 9"},
        {"label": "一行 [1,2,4] 找 4（正 true 错 false）", "input": {"matrix": [[1, 2, 4]], "target": 4}, "customText": "1 2 4 | 4"},
        {"label": "找非目标 0 于 [[-3],[5]]（正 false 错 false）", "input": {"matrix": [[-3], [5]], "target": 0}, "customText": "-3 / 5 | 0"},
        {"label": "单格 [[1]] 找 1（正 true 错碰巧 true）", "input": {"matrix": [[1]], "target": 1}, "customText": "1 | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
