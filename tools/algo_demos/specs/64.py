from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/64.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "cost[col] = cost[col - 1] + grid[0][col];",
    "cost[col] = grid[0][col];",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：正在处理的网格格 grid[row][col] 与 cost[col]"},
    {"type": "fill", "color": "active", "text": "蓝框格：左邻 cost[col-1]（左方路径的累计最小费用）"},
    {"type": "fill", "color": "green", "text": "绿底格：cost 数组已更新的最小累计费用"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：正在处理的网格格与 cost[col]"},
    {"type": "fill", "color": "rose", "text": "错法：第一行 cost[col] 直接抄 grid[0][col]，没把前序格子费用累加进去"},
    {"type": "fill", "color": "green", "text": "绿底格：cost 数组当前内容"},
]

GENERATOR_JS = r"""
const grid = input.grid.map(row => row.map(Number));
const buggy = modeKey === 'buggy';
const m = grid.length, n = grid[0].length;
const frames = [];

// 独立参考解：完整二维 DP 表
const dp = grid.map(row => row.slice());
for (let c = 1; c < n; c++) dp[0][c] += dp[0][c - 1];
for (let r = 1; r < m; r++) dp[r][0] += dp[r - 1][0];
for (let r = 1; r < m; r++) for (let c = 1; c < n; c++) dp[r][c] += Math.min(dp[r - 1][c], dp[r][c - 1]);
const refAns = dp[m - 1][n - 1];

const cost = new Array(n).fill(0);
let curR = -1, curC = -1, cCur = -1, cLeft = -1, badCell = false;

const makeRows = (opt = {}) => {
  const rows = grid.map((rowArr, r) => {
    const cells = rowArr.map((v, c) => {
      let cls = '';
      if (r < curR || (r === curR && c < curC)) cls = 'dim';
      if (r === curR && c === curC) cls = 'compare';
      return { v, cls };
    });
    const ptrs = (r === curR && curC >= 0 && curC < n)
      ? [{ idx: curC, label: `col=${curC}`, pos: 'top', color: 'orange' }] : [];
    return { label: `行${r}`, cells, pointers: ptrs, boxes: [] };
  });
  const costCells = cost.map((v, i) => {
    let cls = opt.initPhase ? 'written' : 'answer';
    if (i === cLeft) cls = 'active';
    if (i === cCur) cls = badCell ? 'warn' : 'compare';
    return { v, cls };
  });
  const ptrs = [];
  if (cCur >= 0 && cCur < n) ptrs.push({ idx: cCur, label: `col=${cCur}`, pos: 'top', color: 'orange' });
  if (cLeft >= 0 && cLeft < n && cLeft !== cCur) ptrs.push({ idx: cLeft, label: `左${cLeft}`, pos: 'bottom', color: 'blue' });
  rows.push({ label: 'cost', cells: costCells, pointers: ptrs, boxes: [] });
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

cost[0] = grid[0][0];
curR = 0; curC = 0; cCur = 0; cLeft = -1;
pushF({
  initPhase: true, lines: [7, 8],
  vars: { n, 'cost[0] = grid[0][0]': cost[0] },
  caption: `第 7–8 行：cost 开 ${n} 格，起点 cost[0] = grid[0][0] = ${cost[0]}`,
  title: '初始化 cost：cost[col] 存「到当前格子为止的最小累计费用」',
  text: 'cost[col] 的含义是：从起点 (0,0) 走到「当前正在处理的这一行、第 col 列」所花的最少总费用。它和路径计数一样要分清「上方旧值」（上一行算出的 cost[col]）和「左方新值」（本行刚算出的 cost[col-1]）。先把第一行初始化好。',
});

for (let col = 1; col < n; col++) {
  curR = 0; curC = col; cCur = col; cLeft = col - 1;
  const prevLeft = cost[col - 1];
  const cellVal = grid[0][col];
  cost[col] = buggy ? cellVal : prevLeft + cellVal;
  const trueCost = dp[0][col];
  badCell = buggy && cost[col] !== trueCost;
  pushF({
    initPhase: true,
    lines: [9, 10],
    vars: {
      col, 当前格数字: cellVal,
      ...(buggy ? { 错法来源: `只看 grid[0][${col}]=${cellVal}，漏加前面累计 ${prevLeft}` } : { 左邻累计: prevLeft, 本格数字: cellVal }),
      ['cost[' + col + ']']: cost[col], 正确应为: trueCost,
    },
    caption: buggy
      ? `错法第一行 cost[${col}] = grid[0][${col}] = ${cellVal}（正确累计值应为 ${trueCost}）`
      : `第 10 行 cost[${col}] = cost[${col - 1}] + grid[0][${col}] = ${prevLeft} + ${cellVal} = ${cost[col]}`,
    title: buggy
      ? `错法初始化第一行：cost[${col}] = ${cost[col]}，忘了累加左邻 ${prevLeft}`
      : `初始化第一行 cost[${col}] = ${cost[col]}`,
    text: buggy
      ? `第一行每个格子只能从左边一路走过来，到 (0, ${col}) 的最小费用必须是「到左边那格的总费用 ${prevLeft} + 本格 ${cellVal} = ${trueCost}」。错法写成 cost[col] = grid[0][col] 只记了这一格的单价 ${cellVal}，把前面花掉的 ${prevLeft} 全扔了。后面第 2 行开始 min(cost[col], cost[col-1]) 会读到被低估的第一行费用，错误会一路传到终点。`
      : `第一行只有左边一个来源，所以直接把左邻的累计费用 ${prevLeft} 加上当前格数字 ${cellVal}，得到 ${cost[col]}。`,
    tone: badCell ? 'warn' : 'info',
  });
}

for (let row = 1; row < m; row++) {
  curR = row; curC = 0; cCur = 0; cLeft = -1; badCell = false;
  const old0 = cost[0], add0 = grid[row][0];
  cost[0] += add0;
  pushF({
    lines: [12, 13],
    vars: { row, '原 cost[0]': old0, ['grid[' + row + '][0]']: add0, '新 cost[0]': cost[0] },
    caption: `第 13 行首列 cost[0] += grid[${row}][0]：${old0} + ${add0} = ${cost[0]}（第一列只能从上方来）`,
    title: `第 ${row} 行首列只能向下走：cost[0] = ${cost[0]}`,
    text: `第 ${row} 行第 0 列左边没有格子，唯一来源是正上方。cost[0] 本来就是上一行第 0 列的最小费用 ${old0}，加上本格 ${add0} 就是 ${cost[0]}。接下来处理中间列时，cost[0] 已经变成第 ${row} 行的新左邻值了。`,
  });

  for (let col = 1; col < n; col++) {
    curC = col; cCur = col; cLeft = col - 1;
    const above = cost[col], left = cost[col - 1], cellVal = grid[row][col];
    const chosen = Math.min(above, left);
    cost[col] = chosen + cellVal;
    badCell = buggy && cost[col] !== dp[row][col];
    pushF({
      lines: [14, 15],
      vars: {
        row, col, 本格数字: cellVal,
        'cost[col] 上方旧费用': above, ['cost[' + (col - 1) + '] 左方新费用']: left,
        选较小前缀: chosen, ['新 cost[' + col + ']']: cost[col],
      },
      caption: `第 15 行 cost[${col}] = min(${above}, ${left}) + ${cellVal} = ${chosen} + ${cellVal} = ${cost[col]}`,
      title: `上方旧费用 ${above} 与左方新费用 ${left} 取小，再加本格 ${cellVal} → ${cost[col]}`,
      text: `比较进入当前格的两条路线：从上方来要付前缀费用 ${above}，从左方来要付左邻刚更新的前缀费用 ${left}。较小的是 ${chosen}，再加上本格本身的数字 ${cellVal}，得到新 cost[${col}] = ${cost[col]}。` +
        (badCell ? `注意！本格算出的 ${cost[col]} 与完整二维 DP 的真实最小费用 ${dp[row][col]} 不一致，这正是第一行初始化漏累加留下的后果。` : ''),
      tone: badCell ? 'warn' : 'info',
    });
  }
}

const ans = cost[n - 1];
const wrong = buggy && ans !== refAns;
curR = m - 1; curC = n - 1; cCur = n - 1; cLeft = -1; badCell = wrong;
pushF({
  lines: [18],
  vars: buggy ? { 错法返回: ans, 正确答案: refAns, 最终cost: '[' + cost.join(', ') + ']' } : { 返回: ans, 最终cost: '[' + cost.join(', ') + ']' },
  caption: `第 18 行 return cost.back() = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，正确答案是 ${refAns}` : `返回 cost.back() = ${ans}`,
  text: wrong
    ? `错法把第一行初始化写成了直接抄格子值（没加前面格子的累计费用），导致第一行的 cost 普遍偏小。后续行用 min(cost[col], cost[col-1]) 比较时，误以为「从上方来」很便宜，走了实际更贵的路线，最后返回 ${ans} 而真实最小费用是 ${refAns}。`
    : (buggy
      ? `本例虽然错法第一行没做累加，但后续取最小值与路径恰好绕开了被低估的位置（例如第一行各格本身单调递增或只有 1 行/特殊排列），最终返回 ${ans} 与正确答案碰巧一致。试试 [[1,2]] 或官方示例 [[1,2,1],[1,9,1],[8,1,1]] 看分歧。`
      : `第一行与第一列先单独累计，之后每格取上方旧值与左方新值的较小者再加本格数字，cost 数组最终精确保存最后一行的最小费用。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const rawRows = String(text).trim().split(/\s*(?:\/|;|\n)\s*/).filter(Boolean);
if (rawRows.length < 1 || rawRows.length > 8) throw new Error('请用 / 分隔各行（1~8 行），例如 1 2 1 / 1 9 1 / 8 1 1');
const grid = rawRows.map(r => r.trim().split(/[\s,，]+/).filter(Boolean).map(x => {
  if (!/^\d+$/.test(x)) throw new Error('格子数字必须是非负整数：' + x);
  const v = Number(x);
  if (v > 200) throw new Error('每格数字请取 0~200（与题目约束一致）：' + v);
  return v;
}));
const n = grid[0].length;
if (n < 1 || n > 8) throw new Error('每行需有 1~8 个整数（空格分隔）');
for (const r of grid) if (r.length !== n) throw new Error('每一行的列数必须一致（当前有行是 ' + r.length + ' 列，首行是 ' + n + ' 列）');
if (grid.length * n > 36) throw new Error('总格子数请不超过 36，以便逐格播放');
return { grid };
"""

SPEC = {
    "id": "64",
    "title": "力扣 64 最小路径和（一维 cost 数组初始化与滚动更新）",
    "input_label": "选网格（用 / 分行）：",
    "mode_label": "写法对比：",
    "custom_placeholder": "各行用 / 分隔，如 1 2 1 / 1 9 1 / 8 1 1",
    "modes": [
        {"key": "main", "label": "与提交版一致：首行 cost[col] = cost[col-1] + grid[0][col]", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：首行直接写 cost[col] = grid[0][col]", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 1 2（正 3 错 2）", "input": {"grid": [[1, 2]]}, "customText": "1 2"},
        {"label": "官方例 1 2 1 / 1 9 1 / 8 1 1（正 6 错 3）", "input": {"grid": [[1, 2, 1], [1, 9, 1], [8, 1, 1]]}, "customText": "1 2 1 / 1 9 1 / 8 1 1"},
        {"label": "经典例 1 3 1 / 1 5 1 / 4 2 1（正 7 错 3）", "input": {"grid": [[1, 3, 1], [1, 5, 1], [4, 2, 1]]}, "customText": "1 3 1 / 1 5 1 / 4 2 1"},
        {"label": "2 3 / 4 5（正 10 错 8）", "input": {"grid": [[2, 3], [4, 5]]}, "customText": "2 3 / 4 5"},
        {"label": "竖列 1 / 0 / 5（碰巧一致：正错同 6）", "input": {"grid": [[1], [0], [5]]}, "customText": "1 / 0 / 5"},
        {"label": "单格 7（碰巧一致：正错同 7）", "input": {"grid": [[7]]}, "customText": "7"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
