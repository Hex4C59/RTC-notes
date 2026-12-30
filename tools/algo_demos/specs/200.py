from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/200.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("const int rowStep[4] = {-1, 1, 0, 0};", "const int rowStep[8] = {-1, 1, 0, 0, -1, -1, 1, 1};")
CODE_BUGGY = CODE_BUGGY.replace("const int columnStep[4] = {0, 0, -1, 1};", "const int columnStep[8] = {0, 0, -1, 1, -1, 1, -1, 1};")
CODE_BUGGY = CODE_BUGGY.replace("direction < 4; ++direction", "direction < 8; ++direction")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "还没淹没的陆地（值 1）"},
    {"type": "fill", "color": "blue", "text": "本轮 BFS 涂成 0 的陆地"},
    {"type": "fill", "color": "orange", "text": "刚从队列取出处理的格子"},
    {"type": "outline", "color": "blue", "text": "彩色外圈 = 本次检查过的四方向邻居"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "还没涂掉的陆地（值 1）"},
    {"type": "fill", "color": "blue", "text": "已被 BFS 涂成 0 的陆地"},
    {"type": "outline", "color": "rose", "text": "红圈 = 斜角方向邻居（错法多加的 4 条斜线把两座岛连起来）"},
]

GENERATOR_JS = r"""
const R = input.grid.length, C = input.grid[0].length;
const buggy = modeKey === 'buggy';
const g = input.grid.map(s => s.split(''));
const turned = Array.from({ length: R }, () => new Array(C).fill(false));
const rStep = buggy ? [-1, 1, 0, 0, -1, -1, 1, 1] : [-1, 1, 0, 0];
const cStep = buggy ? [0, 0, -1, 1, -1, 1, -1, 1] : [0, 0, -1, 1];
const dirName = ['上', '下', '左', '右', '左上(斜)', '右上(斜)', '左下(斜)', '右下(斜)'];

// 独立 4 方向 DFS 参考正确答案
const refGrid = input.grid.map(s => s.split(''));
let refIslands = 0;
const dfs4 = (r, c) => {
  if (r < 0 || r >= R || c < 0 || c >= C || refGrid[r][c] !== '1') return;
  refGrid[r][c] = '0';
  dfs4(r - 1, c); dfs4(r + 1, c); dfs4(r, c - 1); dfs4(r, c + 1);
};
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) if (refGrid[r][c] === '1') { refIslands++; dfs4(r, c); }

let islands = 0;
let pending = [];
let skippedCells = 0;
const frames = [];

const makeRows = (opts = {}) => {
  const rows = [];
  for (let r = 0; r < R; r++) {
    const cells = [];
    for (let c = 0; c < C; c++) {
      let cls = g[r][c] === '1' ? 'answer' : (turned[r][c] ? 'active' : '');
      if (opts.popR === r && opts.popC === c) cls = 'compare';
      if (opts.foundR === r && opts.foundC === c) cls = 'compare';
      let ring = '';
      if (opts.rings && opts.rings[r + ',' + c]) ring = opts.rings[r + ',' + c];
      cells.push({ v: g[r][c], cls, ring });
    }
    const ptrs = [];
    if (opts.curR === r) ptrs.push({ idx: opts.curC, label: `(${r},${opts.curC})`, pos: 'top', color: 'blue' });
    if (opts.popR === r) ptrs.push({ idx: opts.popC, label: 'BFS', pos: 'bottom', color: 'orange' });
    rows.push({ label: '行' + r, cells, pointers: ptrs, boxes: [] });
  }
  const qCells = pending.length ? pending.map(p => ({ v: p[0] + ',' + p[1], text: p[0] + ',' + p[1], cls: '' })) : [{ v: '空', cls: 'placeholder', text: '空' }];
  rows.push({ label: '队列pending', cells: qCells, pointers: [], boxes: [] });
  return rows;
};

frames.push({
  rows: makeRows(),
  lines: [9, 10, 11],
  vars: { rows: R, columns: C, islands: 0 },
  caption: '绿色 1 是陆地，白底 0 是水；蓝底 0 表示被本轮 BFS 涂掉的陆地',
  title: `开始扫描 ${R}×${C} 网格（只允许上下左右四连通算同一座岛）`,
  text: '规则：上下左右相连的陆地算同一座岛；斜着相邻不算相连。外层双重循环只要遇到还没涂掉的 \'1\'，就说明发现了一座新岛，然后把它和它能四方向走到的所有陆地全部改成 \'0\'（相当于淹没这座岛），这样后面扫描到它们就不会再重复计数。',
  tone: 'info'
});

for (let row = 0; row < R; row++) {
  for (let column = 0; column < C; column++) {
    if (g[row][column] !== '1') { skippedCells++; continue; }
    islands++;
    g[row][column] = '0';
    turned[row][column] = true;
    pending.push([row, column]);
    frames.push({
      rows: makeRows({ foundR: row, foundC: column }),
      lines: [17, 18, 19, 20],
      vars: { islands, 坐标: `(${row},${column})`, 队列长度: pending.length },
      caption: `在 (${row},${column}) 发现第 ${islands} 座岛：涂成 '0' 并入队` + (skippedCells ? `（途中略过 ${skippedCells} 个非陆地格）` : ''),
      title: `第 18 行：islands 加 1 变成 ${islands}（新岛起点 (${row},${column})）`,
      text: (skippedCells ? `前面 ${skippedCells} 个格子是水或已涂掉的陆地，第 17 行 continue 跳过。` : '') +
        `格子 (${row},${column}) 现在是未涂掉的 '1'，说明找到了一座新岛：islands 变为 ${islands}，先把自己改成 '0' 防止重复访问，再 push 进队列开始四方向扩展。`,
      tone: 'info'
    });
    skippedCells = 0;

    while (pending.length) {
      const [r, c] = pending[0];
      pending.shift();
      frames.push({
        rows: makeRows({ popR: r, popC: c }),
        lines: [22, 23],
        vars: { 出队: `(${r},${c})`, 队列剩余: pending.length },
        caption: `从队列取出坐标 (${r},${c}) 并 pop`,
        title: `第 22–23 行：取出坐标 (${r},${c}) 检查邻居`,
        text: `从 pending 队首取出 (${r},${c})。接下来按方向表逐个检查它周围的邻居：越界的跳过，值不是 '1' 的跳过，是 '1' 的立刻涂成 '0' 并 push 进队列。`,
        tone: 'info'
      });

      const linesInfo = [];
      const rings = {};
      let added = 0, diagMerged = 0;
      for (let d = 0; d < (buggy ? 8 : 4); d++) {
        const nr = r + rStep[d], nc = c + cStep[d];
        const key = nr + ',' + nc;
        if (nr < 0 || nr >= R || nc < 0 || nc >= C) {
          linesInfo.push(`${dirName[d]} (${nr},${nc})：越界，第 29 行 continue`);
          continue;
        }
        if (g[nr][nc] !== '1') {
          linesInfo.push(`${dirName[d]} (${nr},${nc})：是水 '0'，第 30 行跳过`);
          continue;
        }
        g[nr][nc] = '0';
        turned[nr][nc] = true;
        pending.push([nr, nc]);
        added++;
        if (d >= 4) diagMerged++;
        rings[key] = d >= 4 ? 'rose-solid' : 'blue-solid';
        linesInfo.push(`${dirName[d]} (${nr},${nc})：是陆地 '1'，涂成 '0' 并入队`);
      }
      frames.push({
        rows: makeRows({ popR: r, popC: c, rings }),
        lines: buggy ? [24, 31, 32] : [24, 31, 32],
        vars: { 本次入队: added, 当前islands: islands, 队列长度: pending.length },
        caption: `处理 (${r},${c}) 的 ${buggy ? 8 : 4} 个方向：新涂 ${added} 块陆地，队列现有 ${pending.length} 项`,
        title: (buggy && diagMerged > 0 ? `错法通过斜线方向连上了 ${diagMerged} 块别的陆地` : `四方向扩展：从 (${r},${c}) 新收入 ${added} 块陆地`),
        text: linesInfo.join('\n') + (buggy && diagMerged > 0 ? '\n注意红圈：这些都是斜对角相邻的格子！题目规定斜着相邻不算同一座岛，错法把两座岛并成了一座。' : ''),
        tone: buggy && diagMerged > 0 ? 'warn' : 'info'
      });
    }
  }
}

const wrong = buggy && islands !== refIslands;
frames.push({
  rows: [
    ...makeRows(),
    { label: '岛屿总数', cells: [{ v: islands, cls: wrong ? 'warn' : 'answer' }], pointers: [], boxes: [] }
  ],
  line: 37,
  vars: wrong ? { 错法结果: islands, 正确答案: refIslands } : { 结果: islands },
  caption: `扫描结束返回 islands = ${islands} · 答案JSON：` + JSON.stringify(islands),
  title: wrong ? `错法结果：返回 ${islands} 座，正确应为 ${refIslands} 座` : (buggy ? `本例返回 ${islands} 座（碰巧与正确答案一致）` : `共找到 ${islands} 座岛`),
  text: wrong
    ? `方向表被多加 4 个斜方向后，斜对角挨着的陆地被连成同一座岛提前涂成了 '0'，等外层扫描走到它们时已经不是 '1' 了，所以总数从 ${refIslands} 少算成了 ${islands}。`
    : (buggy
      ? `这片网格里没有因为“斜角相连”被合并的不同岛（比如陆地全连成一整块，或者彼此斜着也不挨着），错法返回 ${islands} 碰巧正确。点「笔记手算 110/010/101」或「错法典型 10/01」看斜角并岛。`
      : `外层扫描结束后，所有陆地都已被各自所属的岛屿淹没并计数，第 37 行返回 islands = ${islands}。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t) throw new Error('请输入网格，例如 110 / 010 / 101');
const rows = t.split(/[\/|\n]+/).map(s => s.replace(/\s+/g, '')).filter(Boolean);
if (!rows.length || rows.length > 5) throw new Error('网格行数需为 1~5 行');
const C = rows[0].length;
if (C < 1 || C > 8) throw new Error('每行长度需为 1~8 个字符');
if (rows.some(r => r.length !== C)) throw new Error('每一行的字符个数必须相同（矩形网格）');
if (rows.some(r => /[^01]/.test(r))) throw new Error('网格只能由 0（水）和 1（陆地）组成');
return { grid: rows };
"""

SPEC = {
    "id": "200",
    "title": "力扣 200 岛屿数量（扫描 + 四方向 BFS 涂色）",
    "modes": [
        {"key": "main", "label": "与提交版一致（4 个上下左右方向）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：方向表多放 4 个斜线方向", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选网格：",
    "custom_placeholder": "用 / 分隔每一行（只含 0/1），如 110 / 010 / 101",
    "cases": [
        {"label": "笔记手算 110/010/101", "input": {"grid": ["110", "010", "101"]}, "customText": "110 / 010 / 101"},
        {"label": "官方示例1（一整座岛）", "input": {"grid": ["11110", "11010", "11000", "00000"]}, "customText": "11110 / 11010 / 11000 / 00000"},
        {"label": "官方示例2（3 座岛）", "input": {"grid": ["11000", "11000", "00100", "00011"]}, "customText": "11000 / 11000 / 00100 / 00011"},
        {"label": "错法典型 10/01", "input": {"grid": ["10", "01"]}, "customText": "10 / 01"},
        {"label": "全水 000/000", "input": {"grid": ["000", "000"]}, "customText": "000 / 000"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
