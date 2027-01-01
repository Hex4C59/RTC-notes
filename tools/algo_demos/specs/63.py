from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/63.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("                    ways[col] = 0;", "                    continue;")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前检查的网格格与 ways[col]"},
    {"type": "fill", "color": "warn", "text": "红底格：障碍物（ways[col] 必须清零）"},
    {"type": "fill", "color": "active", "text": "蓝框格：左邻来源 ways[col-1]"},
    {"type": "fill", "color": "green", "text": "绿底格：已更新的 ways 路径计数"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "错法：遇障碍只 continue 不清零，上一行留在 ways[col] 里的旧数字被保留下来"},
    {"type": "fill", "color": "warn", "text": "红底格：被错误跳过、残留旧值的障碍格"},
    {"type": "fill", "color": "green", "text": "绿底格：ways 数组当前内容"},
]

GENERATOR_JS = r"""
const g = input.grid.map(row => row.map(Number));
const buggy = modeKey === 'buggy';
const m = g.length, n = g[0].length;
const limit = 2000000000;
const frames = [];

// 独立参考解：完整二维 DP
const dp = Array.from({ length: m }, () => new Array(n).fill(0));
for (let r = 0; r < m; r++) {
  for (let c = 0; c < n; c++) {
    if (g[r][c] === 1) { dp[r][c] = 0; continue; }
    if (r === 0 && c === 0) { dp[r][c] = 1; continue; }
    dp[r][c] = (r > 0 ? dp[r - 1][c] : 0) + (c > 0 ? dp[r][c - 1] : 0);
  }
}
const refAns = dp[m - 1][n - 1];

const ways = new Array(n).fill(0);
ways[0] = 1;
let curR = -1, curC = -1, wCur = -1, wLeft = -1, wBad = false;

const makeRows = (opt = {}) => {
  const rows = g.map((rowArr, r) => {
    const cells = rowArr.map((v, c) => {
      let cls = '';
      if (r < curR || (r === curR && c < curC)) cls = 'dim';
      if (r === curR && c === curC) cls = v === 1 ? 'warn' : 'compare';
      return { v, cls };
    });
    const ptrs = (r === curR && curC >= 0 && curC < n)
      ? [{ idx: curC, label: `col=${curC}`, pos: 'top', color: 'orange' }] : [];
    return { label: `行${r}`, cells, pointers: ptrs, boxes: [] };
  });
  const wCells = ways.map((v, i) => {
    let cls = v > 0 ? 'answer' : '';
    if (i === wLeft) cls = 'active';
    if (i === wCur) cls = wBad ? 'warn' : 'compare';
    return { v, cls };
  });
  const ptrs = [];
  if (wCur >= 0 && wCur < n) ptrs.push({ idx: wCur, label: `col=${wCur}`, pos: 'top', color: 'orange' });
  if (wLeft >= 0 && wLeft < n && wLeft !== wCur) ptrs.push({ idx: wLeft, label: `左${wLeft}`, pos: 'bottom', color: 'blue' });
  rows.push({ label: 'ways', cells: wCells, pointers: ptrs, boxes: [] });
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
  lines: [7, 8, 9],
  vars: { ways: '[' + ways.join(', ') + ']', limit, 约定: 'ways[col] 同时代表「到第 col 列的路径数」，但障碍格必须对应 0' },
  caption: `初始 ways 全 0，ways[0] = 1（起点若无障碍则有 1 种走法；若起点本身是障碍，进入第 0 行第 0 列时会被清成 0）`,
  title: '一维压缩 + 障碍清零：ways[col] 存当前列到本格的路径条数',
  text: '障碍物让状态转移多了一条规则：如果当前格是障碍，它不能站人，到达它的路径数必须强制写成 0，而且这个 0 还会成为右边格子的左邻来源（告诉右边「别指望从我这里走过来」）。初始 ways 全为 0 而不是全为 1，就是为了遇到首行障碍后能自然阻断右侧传播。',
});

for (let row = 0; row < m; row++) {
  for (let col = 0; col < n; col++) {
    curR = row; curC = col; wCur = col; wLeft = col - 1; wBad = false;
    if (g[row][col] === 1) {
      const stale = ways[col];
      if (buggy) {
        wBad = true;
        pushF({
          lines: [12, 13],
          vars: { row, col, 网格值: 1, '残留 ways[col]': stale, 正确值: 0, 行为: '错法 continue：保留旧值！' },
          caption: `错法：(${row}, ${col}) 是障碍却执行 continue，ways[${col}] 残留旧值 ${stale}（正确必须清零！）`,
          title: `错法漏清零：障碍格 ways[${col}] 还留着 ${stale} 条路径`,
          text: `ways[${col}] 里存的是上一行第 ${col} 列算出的路径数 ${stale}（若 col=0 则是初值或上一行首列结果）。当前格明明是障碍物，错法执行 continue 直接跳到下一列，没有把它清成 0。于是后面右边的格子做 ways[col+1] += ways[col] 时，会把这些「幽灵路径」当成从障碍格走过来的合法路径继续累加！`,
          tone: 'warn',
        });
        continue;
      }
      ways[col] = 0;
      pushF({
        lines: [12, 13],
        vars: { row, col, 网格值: 1, '原 ways[col]': stale, '清零后 ways[col]': 0 },
        caption: `第 13 行：(${row}, ${col}) 是障碍，ways[${col}] 由 ${stale} 清为 0`,
        title: `遇到障碍 (${row}, ${col})：ways[${col}] 清零`,
        text: `障碍物格子上不能有任何路径终点，所以必须显式把 ways[${col}] 从 ${stale} 改成 0。这样不仅当前格计数正确，右边格子的左邻来源 ways[col] 也变成 0，不会再有路径穿过这堵墙。`,
      });
    } else if (col > 0) {
      const above = ways[col], left = ways[col - 1];
      ways[col] = Math.min(limit, above + left);
      wBad = buggy && ways[col] !== dp[row][col];
      pushF({
        lines: [14, 15],
        vars: { row, col, 'ways[col] 上方来源': above, 'ways[col-1] 左方来源': left, ['新 ways[' + col + ']']: ways[col], ...(wBad ? { 真实应为: dp[row][col] } : {}) },
        caption: `第 15 行 ways[${col}] = min(limit, ${above} + ${left}) = ${ways[col]}` + (wBad ? `（已被左侧残留值污染，正确应为 ${dp[row][col]}）` : ''),
        title: `空地非首列：上方 ${above} + 左方 ${left} = ${ways[col]}`,
        text: `当前格不是障碍且 col > 0，可以把上方路径和左方路径都接过来：ways[${col}]（上方累计）${above} 加 ways[${col - 1}]（左方本行刚更新的值）${left}，共 ${above + left} 条` + (ways[col] === limit ? '，达到 20 亿保护上限截断' : '') + '。' +
          (wBad ? `这里左邻或上方已经被错法没清零的障碍格污染过，导致本格结果 ${ways[col]} 偏离真实值 ${dp[row][col]}。` : ''),
        tone: wBad ? 'warn' : 'info',
      });
    } else {
      // col === 0 且非障碍：ways[0] 保持上一行传下来的值
      wBad = buggy && ways[0] !== dp[row][0];
      pushF({
        lines: [11, 14],
        vars: { row, col: 0, 'ways[0] 保持': ways[0], 说明: '首列 col=0 不进入 else if (col > 0) 分支，保留上方来源' },
        caption: `首列空地 (row=${row}, col=0)：不走 else if 分支，ways[0] 保持上方传来的 ${ways[0]}`,
        title: `首列空地：ways[0] 保持 ${ways[0]}（只继承上方来源）`,
        text: `第一列没有左邻格，所以从上方一路向下能到就有原有路径数、不能到就是 0（例如上方是障碍时 ways[0] 已被清成 0）。因此代码对 col == 0 的空地什么都不做，直接沿用数组里现成的 ways[0]。`,
      });
    }
  }
}

const ans = ways[n - 1];
const wrong = buggy && ans !== refAns;
curR = m - 1; curC = n - 1; wCur = n - 1; wLeft = -1; wBad = wrong;
pushF({
  lines: [19],
  vars: buggy ? { 错法返回: ans, 正确答案: refAns, 最终ways: '[' + ways.join(', ') + ']' } : { 返回: ans, 最终ways: '[' + ways.join(', ') + ']' },
  caption: `第 19 行 return static_cast<int>(ways.back()) = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，正确答案是 ${refAns}` : `返回 ways.back() = ${ans}`,
  text: wrong
    ? `错法遇到障碍只写 continue，没有把对应列的 ways 清 0。结果就是：上一行好不容易累积下来的路径条数留在障碍列里没被抹掉，甚至当成来源往右、往下继续传染，最终多报出不存在的路径。真实二维表计算的路径总数是 ${refAns}，错法报了 ${ans}。`
    : (buggy
      ? `虽然错法遇到障碍没清零，但本例残留的数值恰好没改变终点 ways[${n - 1}]（例如被跳过的障碍左侧来源本来就和残留值一致，或后续没被走到），返回 ${ans} 与正确答案碰巧一致。试试 [[1]]（起点即障碍）或 [[0,0],[0,1]] 看分歧。`
      : `初始 ways 全 0、ways[0]=1，障碍格显式清零，空地非首列累加上左两来源，左到右遍历天然保证读左方新值、上方旧值，结果准确。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const rawRows = String(text).trim().split(/\s*(?:\/|;|\n)\s*/).filter(Boolean);
if (rawRows.length < 1 || rawRows.length > 8) throw new Error('请用 / 分隔各行（1~8 行），每行写 0/1，例如 0 1 0 / 0 0 0');
const grid = rawRows.map(r => {
  const parts = r.trim().split(/[\s,，]+/).filter(Boolean);
  return parts.map(p => {
    if (p !== '0' && p !== '1') throw new Error('格子只能是 0（空地）或 1（障碍）：' + p);
    return Number(p);
  });
});
const n = grid[0].length;
if (n < 1 || n > 8) throw new Error('每行需有 1~8 个 0 或 1（空格分隔）');
for (const r of grid) if (r.length !== n) throw new Error('每一行列数必须一致（首行 ' + n + ' 列，某行为 ' + r.length + ' 列）');
if (grid.length * n > 40) throw new Error('总格子数请不超过 40，以便逐格播放');
return { grid };
"""

SPEC = {
    "id": "63",
    "title": "力扣 63 不同路径 II（障碍格清零与一维左到右传递）",
    "input_label": "选障碍网格（1 为墙，用 / 分行）：",
    "mode_label": "写法对比：",
    "custom_placeholder": "0/1 矩阵用 / 分行，如 0 1 0 / 0 0 0",
    "modes": [
        {"key": "main", "label": "与提交版一致：障碍格 ways[col] = 0 清零", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：遇障碍只写 continue 跳过", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "起点是墙 [[1]]（正 0 错 1）", "input": {"grid": [[1]]}, "customText": "1"},
        {"label": "终点被挡 0 0 / 0 1（正 0 错 1）", "input": {"grid": [[0, 0], [0, 1]]}, "customText": "0 0 / 0 1"},
        {"label": "两格一列 0 / 1（正 0 错 1）", "input": {"grid": [[0], [1]]}, "customText": "0 / 1"},
        {"label": "0 0 / 1 0（正 1 错 2）", "input": {"grid": [[0, 0], [1, 0]]}, "customText": "0 0 / 1 0"},
        {"label": "中心有墙（正 2 错 4）", "input": {"grid": [[0, 0, 0], [0, 1, 0], [0, 0, 0]]}, "customText": "0 0 0 / 0 1 0 / 0 0 0"},
        {"label": "绕开障碍 0 1 0 / 0 0 0 / 0 0 0（碰巧一致：正错同 3）", "input": {"grid": [[0, 1, 0], [0, 0, 0], [0, 0, 0]]}, "customText": "0 1 0 / 0 0 0 / 0 0 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
