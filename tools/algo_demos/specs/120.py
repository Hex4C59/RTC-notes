from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/120.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "for (int col = 0; col <= row; ++col) {",
    "for (int col = row; col >= 0; --col) {",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前三角形格 triangle[row][col] 与 cost[col]"},
    {"type": "fill", "color": "active", "text": "蓝框格：右下方来源 cost[col+1]（左到右更新时仍是下一行旧值）"},
    {"type": "fill", "color": "green", "text": "绿底格：cost 当前保存的最小路径和"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前三角形格与 cost[col]"},
    {"type": "fill", "color": "rose", "text": "错法从右往左更新：cost[col+1] 已被改成本层右邻的答案，不再是下一行来源"},
    {"type": "fill", "color": "green", "text": "绿底格：cost 当前内容（越界外右侧变暗表示已超出当前层长度）"},
]

GENERATOR_JS = r"""
const tri = input.triangle.map(r => r.map(Number));
const buggy = modeKey === 'buggy';
const nRows = tri.length;
const N = tri[nRows - 1].length;
const frames = [];

// 独立参考解：自底向上二维 DP
const dp = tri.map(r => r.slice());
for (let r = nRows - 2; r >= 0; r--) {
  for (let c = 0; c <= r; c++) dp[r][c] = tri[r][c] + Math.min(dp[r + 1][c], dp[r + 1][c + 1]);
}
const refAns = dp[0][0];

let cost = tri[nRows - 1].slice();
let curR = nRows - 1, curC = -1, wCur = -1, wRight = -1, wBad = false;

const makeRows = (opt = {}) => {
  const rows = tri.map((rowArr, r) => {
    // 让三角形按层居中缩进视觉（用前导空格占位不必要，直接紧凑排列并标行号）
    const cells = rowArr.map((v, c) => {
      let cls = '';
      if (r > curR) cls = 'dim';
      if (r === curR && c === curC) cls = 'compare';
      if (r < curR) cls = '';
      return { v, cls };
    });
    const ptrs = (r === curR && curC >= 0) ? [{ idx: curC, label: `col=${curC}`, pos: 'top', color: 'orange' }] : [];
    return { label: `层${r}`, cells, pointers: ptrs, boxes: [] };
  });
  const activeCols = opt.initAll ? N : curR + 1;
  const cCells = cost.map((v, i) => {
    let cls = 'answer';
    if (!opt.initAll && i >= activeCols) cls = 'dim';
    if (i === wRight) cls = 'active';
    if (i === wCur) cls = wBad ? 'warn' : 'compare';
    return { v, cls };
  });
  const ptrs = [];
  if (wCur >= 0 && wCur < N) ptrs.push({ idx: wCur, label: `col=${wCur}`, pos: 'top', color: 'orange' });
  if (wRight >= 0 && wRight < N && wRight !== wCur) ptrs.push({ idx: wRight, label: `右${wRight}`, pos: 'bottom', color: 'blue' });
  rows.push({ label: 'cost', cells: cCells, pointers: ptrs, boxes: [] });
  return rows;
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  initAll: true, lines: [7],
  vars: { cost: '[' + cost.join(', ') + ']', 层数: nRows },
  caption: `第 7 行 cost = triangle.back()：先把最后一层 [${cost.join(', ')}] 原样拷进一维数组`,
  title: '自底向上压缩：cost[col] 表示「从当前位置走到底层的最小路径和」',
  text: '和「从起点向下走」反过来想更省事：如果定义 cost[col] 为「站在当前层第 col 格，一直走到底层的最小总和」，那么末层每格的答案就是它自己。上一层每格只需要看自己正下方两个格子的旧答案：triangle[row][col] + min(左下, 右下)。压成一行时，cost[col] 就是左下（下方同列），cost[col+1] 就是右下（下方右一列）。',
});

for (let row = nRows - 2; row >= 0; row--) {
  const cols = [];
  if (buggy) { for (let c = row; c >= 0; c--) cols.push(c); }
  else { for (let c = 0; c <= row; c++) cols.push(c); }

  curR = row; curC = -1;
  pushF({
    initAll: false, lines: [8],
    vars: { row, 更新顺序: buggy ? `错法从右往左 col = ${row} → 0` : `正解从左往右 col = 0 → ${row}` },
    caption: `回到第 ${row} 层（长度 ${row + 1}）：${buggy ? '从右往左更新 cost' : '从左往右更新 cost'}`,
    title: buggy ? `第 ${row} 层：错法从右往左覆盖 cost` : `第 ${row} 层：从左往右更新前 ${row + 1} 格 cost`,
    text: '更新第 row 层时，我们只需要下一层（第 row+1 层）相邻两格的答案。只要保证「写 cost[col] 时，cost[col] 和 cost[col+1] 都还没被本层改写」，一维数组就能安全复用。' + (buggy ? '但错法偏要从右往左写，右边的格子先被本层改掉了！' : '从左往右写时，col+1 在右边还没被本层碰到，因此 cost[col+1] 恰好还是下一层旧值。'),
  });

  for (const col of cols) {
    curC = col; wCur = col; wRight = col + 1; wBad = false;
    const selfOld = cost[col], rightOld = cost[col + 1], val = tri[row][col];
    cost[col] = val + Math.min(selfOld, rightOld);
    if (buggy && cost[col] !== dp[row][col]) wBad = true;

    pushF({
      lines: [9, 10],
      vars: {
        row, col, 本格值: val,
        'cost[col] (左下)': selfOld,
        ['cost[' + (col + 1) + '] ' + (buggy ? '(右邻已被本层改写!)' : '(右下旧值)')]: rightOld,
        新cost: cost[col],
      },
      caption: `第 10 行 cost[${col}] = ${val} + min(${selfOld}, ${rightOld}) = ${cost[col]}` + (buggy ? `（cost[${col + 1}]=${rightOld} 是本层刚写的右邻值！）` : ''),
      title: buggy
        ? (wBad ? `错法读错来源：cost[${col + 1}] 刚被本层覆盖成 ${rightOld}` : `更新 cost[${col}] = ${cost[col]}`)
        : `cost[${col}] = ${val} + min(左下 ${selfOld}, 右下 ${rightOld}) = ${cost[col]}`,
      text: `站在 (${row}, ${col}) 上的数字 ${val}，下一步可以往左下到 (${row + 1}, ${col}) 或右下到 (${row + 1}, ${col + 1})。` +
        (buggy
          ? `错法从右往左遍历，轮到 col = ${col} 时，下标 ${col + 1} 已经在本层更早一步被更新成了「本层右邻 (${row}, ${col + 1}) 的答案」${rightOld}，而不是「下一层右下格 (${row + 1}, ${col + 1}) 的旧答案」。结果它比较的是 cost[${col}](旧左下) 和「右邻格」的新值，来源张冠李戴` + (wBad ? `，导致 cost[${col}] 算成 ${cost[col]}，而真实应为 ${dp[row][col]}` : '（本格碰巧还没受影响）') + '。'
          : `当前从左往右更新，cost[${col + 1}] 还没被本层写过，里面仍是下一层右下格的旧值 ${rightOld}；cost[${col}] 是左下格旧值 ${selfOld}。两者取小加本格 ${val} 得到 ${cost[col]}。`),
      tone: wBad ? 'warn' : 'info',
    });
  }
}

const ans = cost[0];
const wrong = buggy && ans !== refAns;
curR = 0; curC = 0; wCur = 0; wRight = -1; wBad = wrong;
pushF({
  lines: [13],
  vars: buggy ? { 错法返回: ans, 正确答案: refAns, 最终cost前段: '[' + cost.slice(0, 1).join(', ') + ']' } : { 返回: ans, 'cost[0]': cost[0] },
  caption: `第 13 行 return cost[0] = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，正确答案是 ${refAns}` : `返回 cost[0] = ${ans}`,
  text: wrong
    ? `错法在每一层内部改成从右向左更新，右边的 cost 先被覆盖成本层结果，左边再拿它当「下方来源」比较，把本应往下走的路径改成了横着参考右邻的答案。以经典三层 [[0],[0,10],[50,1,40]] 为例，真实最优是 0 → 0 → 1 总和 1，错法却算出 11。正确做法是从左向右更新 cost[col]，保留右侧 cost[col+1] 的旧值。`
    : (buggy
      ? `虽然错法内层更新方向反了，但本三角形结构特殊（例如只有 1 层，或每一层所有格走到终点的最小和恰好相同/不受右邻覆盖影响），最终 cost[0] = ${ans} 与正确答案碰巧一致。试试笔记反例 [0]/[0,10]/[50,1,40] 看分歧。`
      : `从末行开始自底向上、每层从左到右原地更新，cost[col] 和 cost[col+1] 在被读取时始终是下一层的旧值，最终 cost[0] 就是整个三角形的最小路径和 ${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const rawRows = String(text).trim().split(/\s*(?:\/|;|\n)\s*/).filter(Boolean);
if (rawRows.length < 1 || rawRows.length > 6) throw new Error('请用 / 分隔各层（1~6 层），第 r 层写 r+1 个整数，例如 0 / 0 10 / 50 1 40');
const tri = rawRows.map((r, idx) => {
  const parts = r.trim().split(/[\s,，]+/).filter(Boolean);
  if (parts.length !== idx + 1) throw new Error('第 ' + idx + ' 层应有 ' + (idx + 1) + ' 个整数，当前写了 ' + parts.length + ' 个');
  return parts.map(p => {
    if (!/^-?\d+$/.test(p)) throw new Error('每格必须是整数：' + p);
    const v = Number(p);
    if (v < -10000 || v > 10000) throw new Error('每格数值请在 -10000~10000 之间：' + v);
    return v;
  });
});
return { triangle: tri };
"""

SPEC = {
    "id": "120",
    "title": "力扣 120 三角形最小路径和（自底向上一维压缩与从左往右更新）",
    "input_label": "选三角形（用 / 分层）：",
    "mode_label": "写法对比：",
    "custom_placeholder": "各层用 / 分隔，如 0 / 0 10 / 50 1 40",
    "modes": [
        {"key": "main", "label": "与提交版一致：每层内 col 从左往右 0 → row", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：每层内 col 从右往左 row → 0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 0 / 0 10 / 50 1 40（正 1 错 11）", "input": {"triangle": [[0], [0, 10], [50, 1, 40]]}, "customText": "0 / 0 10 / 50 1 40"},
        {"label": "经典 2 / 3 4 / 6 5 7 / 4 1 8 3（正 11 错 12）", "input": {"triangle": [[2], [3, 4], [6, 5, 7], [4, 1, 8, 3]]}, "customText": "2 / 3 4 / 6 5 7 / 4 1 8 3"},
        {"label": "1 / 3 2（碰巧一致：正错同 3）", "input": {"triangle": [[1], [3, 2]]}, "customText": "1 / 3 2"},
        {"label": "笔记自测 3 / 1 5 / 9 8 -4 / 1 3 2 0（碰巧一致：正错同 4）", "input": {"triangle": [[3], [1, 5], [9, 8, -4], [1, 3, 2, 0]]}, "customText": "3 / 1 5 / 9 8 -4 / 1 3 2 0"},
        {"label": "单层负值 -9（碰巧一致：正错同 -9）", "input": {"triangle": [[-9]]}, "customText": "-9"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
