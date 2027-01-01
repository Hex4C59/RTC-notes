from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/51.hpp").read_text(encoding="utf-8").strip()
# 错法：只查同列和相邻上一行的左右斜角。同行数替换第 14~16 行（3 行替换为 3 行）
old_block = "            int down = row - col + n - 1;\n            int up = row + col;\n            if (column[col] || falling[down] || rising[up]) continue;"
new_block = "            int down = row - col + n - 1, up = row + col; // 错法仍算编号但不查斜线表\n            bool prevDiag = (row > 0 && col > 0 && board[row - 1][col - 1] == 'Q') || (row > 0 && col + 1 < n && board[row - 1][col + 1] == 'Q');\n            if (column[col] || prevDiag) continue;"
assert old_block in CODE_MAIN
CODE_BUGGY = CODE_MAIN.replace(old_block, new_block)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "正在检查冲突的格子 (row, col)"},
    {"type": "fill", "color": "blue", "text": "已摆好皇后的行 / 当前占用的 Q"},
    {"type": "fill", "color": "green", "text": "安全可放，已落 Q 并标记三张占用表"},
    {"type": "fill", "color": "rose", "text": "列或两条斜线冲突，continue 跳过"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "正在检查的格子 (row, col)"},
    {"type": "fill", "color": "green", "text": "错法放进 result 的棋盘方案"},
    {"type": "fill", "color": "rose", "text": "跨行长斜线冲突、却因错法只查相邻斜角而漏检的格子"},
]

PARSE_JS = r"""
const t = String(text).trim().replace(/^n\s*[=＝:]?\s*/i, '');
if (!/^\d+$/.test(t)) throw new Error('请输入 1~5 的正整数 n（不能含负号、小数或其他字符）');
const n = Number(t);
if (!Number.isInteger(n) || n < 1 || n > 5) throw new Error('n 需为 1~5 的整数（限 <=5 保证帧数适中）');
return { n };
"""

GENERATOR_JS = r"""
const n = input.n;
const buggy = modeKey === 'buggy';

const board = Array.from({ length: n }, () => new Array(n).fill('.'));
const colUsed = new Array(n).fill(false);
const downUsed = new Array(2 * n - 1).fill(false); // falling: row - col + n - 1
const upUsed = new Array(2 * n - 1).fill(false);   // rising: row + col
const pathCols = [];
const result = [];
const frames = [];
const doneColsByRow = Array.from({ length: n }, () => new Set());
let pendingSkips = [];

function flushSkips(row) {
  if (!pendingSkips.length) return;
  const items = pendingSkips.slice();
  pendingSkips = [];
  const desc = items.map(it => it.desc).join('；');
  frames.push({
    graph: makeBoardGraph(row, items[items.length - 1].col, { curCls: 'dim' }),
    rows: makeRows(row, items[items.length - 1].col, result),
    line: 16,
    vars: { row, 本批跳过列: '[' + items.map(it => it.col).join(',') + ']', 动作: 'continue' },
    caption: `第 ${row} 行连续跳过 ${items.length} 个冲突列 [${items.map(it => it.col).join(',')}]`,
    title: `第 ${row} 行：连续跳过 ${items.length} 个不安全列 [${items.map(it => it.col).join(',')}]`,
    text: `这些列都在第 16 行冲突检查失败，执行 continue 直接略过，不改动棋盘：\n` + items.map(it => `列 ${it.col}：${it.desc}`).join('\n'),
    tone: 'info'
  });
}
let lastFocus = null;

const makeBoardGraph = (row, col, opts = {}) => {
  const cell = 54, gap = 6, x0 = 110, y0 = 44;
  const W = Math.max(460, x0 + n * (cell + gap) + 230);
  const H = Math.max(250, y0 + n * (cell + gap) + 40);
  const nodes = [];
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      const isQ = board[r][c] === 'Q';
      const isCur = r === row && c === col;
      let cls = '';
      if (isQ) cls = opts.saved ? 'answer' : 'active';
      if (opts.attackSet && opts.attackSet.has(r + ',' + c)) cls = 'warn';
      if (isCur) cls = opts.curCls || (isQ ? 'active' : 'compare');
      nodes.push({
        id: `c_${r}_${c}`, x: x0 + c * (cell + gap), y: y0 + r * (cell + gap),
        w: cell, h: cell, rx: 8,
        label: board[r][c], fontSize: 20,
        cls
      });
    }
  }
  // 在右侧放三个占用表的紧凑状态块（每 6 个一组横向排列，行高 44，互不重叠）
  const bx = x0 + n * (cell + gap) + 20;
  const miniW = 22, miniGap = 4;
  const addBar = (title, arr, baseId, startY) => {
    // 用 label 文字展示整组状态更省空间：单行大格显示 true/false 序列
    nodes.push({
      id: baseId + '_title', x: bx + 72, y: startY, w: 168, h: 24, rx: 6,
      label: title, fontSize: 11, cls: ''
    });
    nodes.push({
      id: baseId + '_val', x: bx + 72, y: startY + 32, w: 168, h: 34, rx: 8,
      label: arr.map(b => b ? '1' : '0').join(' '), fontSize: 12, cls: opts.barWarn && opts.barWarn[baseId] ? 'warn' : 'dim'
    });
  };
  addBar('column 列占用(0..n-1)', colUsed, 'colbar', y0 + 10);
  addBar('falling 行-列+n-1 斜线', downUsed, 'downbar', y0 + 84);
  addBar('rising 行+列 斜线', upUsed, 'upbar', y0 + 158);
  nodes.push({
    id: 'cols_title', x: bx + 72, y: y0 + 240, w: 168, h: 24, rx: 6,
    label: '已选列序列', fontSize: 11, cls: ''
  });
  nodes.push({
    id: 'cols_val', x: bx + 72, y: y0 + 272, w: 168, h: 34, rx: 8,
    label: '[' + pathCols.join(',') + ']', fontSize: 12, cls: 'active'
  });
  return { width: W, height: Math.max(H, y0 + 310), nodes, edges: [] };
};

const makeRows = (row, col, resultArr, opts = {}) => [
  ...board.map((rArr, r) => ({
    label: `行${r}`,
    cells: rArr.map((ch, c) => {
      let cls = '';
      if (ch === 'Q') cls = 'answer';
      if (opts.markSet && opts.markSet.has(r + ',' + c)) cls = opts.markCls || 'warn';
      if (r === row && c === col) cls = opts.focusCls || 'compare';
      return { v: ch, cls };
    }),
    pointers: r === row && col !== undefined && col !== null
      ? [{ idx: col, label: `col=${col}`, pos: 'bottom', color: opts.focusColor || 'orange' }]
      : [],
    boxes: []
  })),
  {
    label: `解${resultArr.length}`,
    cells: resultArr.length
      ? resultArr.map(sol => ({ v: sol.map(s => s.indexOf('Q')).join(''), text: sol.map(s => s.indexOf('Q')).join(''), cls: opts.resultWarn ? 'warn' : 'answer' }))
      : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

frames.push({
  graph: makeBoardGraph(-1, -1),
  rows: makeRows(-1, -1, result),
  lines: [33, 34, 35, 36, 37],
  vars: { n, column表长度: n, 斜线表长度: `2n-1=${2 * n - 1}`, 对角线编号规则: 'down=row-col+n-1，up=row+col' },
  caption: `solveNQueens(${n})：初始化 n×n 全 '.' 棋盘和三张 false 占用表，从第 0 行开始放`,
  title: 'N 皇后：每行放一个，用三张表 O(1) 排除列和两条长斜线',
  text: `一次 place 调用只负责第 row 行，所以同一行绝不会出现两枚皇后，无需再记「行占用表」。真正要查重的是：列号 col 是否用过、从左上到右下的斜线（行−列 是常数，加 n−1 平移成 0..2n−2 下标）、从右上到左下的斜线（行+列 是常数）。任何一个为 true 就 continue。`,
  tone: 'info'
});

function place(row) {
  if (row === n) {
    const snap = board.map(r => r.join(''));
    result.push(snap);
    frames.push({
      graph: makeBoardGraph(-1, -1, { saved: true }),
      rows: makeRows(n, undefined, result),
      lines: [9, 10, 11],
      vars: { row, 列序列: '[' + pathCols.join(',') + ']', 'result.size()': result.length },
      caption: `row == ${n}：已摆满 ${n} 行，保存第 ${result.length} 张棋盘`,
      title: `摆满 ${n} 行：保存完整棋盘（第 ${result.length} 个解）`,
      text: `当前棋盘各行依次为：${snap.join('，')}。复制 board 的一份独立快照存入 result，随后 return。后面撤销当前工作棋盘不会影响这张已存快照。`,
      tone: 'info'
    });
    return;
  }

  for (let col = 0; col < n; col++) {
    const down = row - col + n - 1;
    const up = row + col;
    let isBad, reason;
    if (!buggy) {
      const cBad = colUsed[col], dBad = downUsed[down], uBad = upUsed[up];
      isBad = cBad || dBad || uBad;
      reason = [cBad ? `同列(${col}列已有Q)` : '', dBad ? `falling斜线编号down=${down}已占` : '', uBad ? `rising斜线编号up=${up}已占` : ''].filter(Boolean).join('、');
    } else {
      const pLeft = row > 0 && col > 0 && board[row - 1][col - 1] === 'Q';
      const pRight = row > 0 && col + 1 < n && board[row - 1][col + 1] === 'Q';
      isBad = colUsed[col] || pLeft || pRight;
      reason = colUsed[col] ? `同列(${col}列)` : (pLeft ? '正左上方相邻斜角' : (pRight ? '正右上方相邻斜角' : ''));

      // 额外检查真正的三条规则是否其实冲突（长斜线漏检！）
      const realConflict = colUsed[col] || downUsed[down] || upUsed[up];
      if (!isBad && realConflict) {
        const why = downUsed[down] && !colUsed[col] ? `falling 长斜线编号 ${down} 已占（相隔多行，不是正左/右斜邻）` : (upUsed[up] && !colUsed[col] ? `rising 长斜线编号 ${up} 已占` : `同列冲突`);
        frames.push({
          graph: makeBoardGraph(row, col, { curCls: 'warn' }),
          rows: makeRows(row, col, result, { focusCls: 'warn', focusColor: 'rose', markSet: new Set([row + ',' + col]), markCls: 'warn' }),
          line: 16,
          vars: { row, col, down, up, 错法判断: 'prevDiag 假、column 假', 真实冲突: why },
          caption: `错法漏检：(${row},${col}) 与更早行的皇后同在长斜线上（${why}），却放行！`,
          title: `错法漏掉跨行长斜线：(${row},${col}) 明明被前面的皇后攻击却没查出来`,
          text: `错法只看了紧邻上一行的两个斜角 (row−1, col±1)，没查跨多行的斜线。(${row},${col}) 的 down=row−col+n−1=${down}、up=row+col=${up}，其中斜线占用表已经是 true（例如首行皇后与它列号差等于行差），错法却以为没人攻击它而允许落子。`,
          tone: 'warn'
        });
      }
    }

    if (isBad) {
      pendingSkips.push({ col, desc: `(${row},${col}) 因${reason}冲突` });
      continue;
    }

    flushSkips(row);
    board[row][col] = 'Q';
    colUsed[col] = true; downUsed[down] = true; upUsed[up] = true;
    pathCols.push(col);
    frames.push({
      graph: makeBoardGraph(row, col, { curCls: 'answer' }),
      rows: makeRows(row, col, result, { focusCls: 'active' }),
      lines: [17, 18, 19, 20],
      vars: { row, col, down, up, 当前列序列: '[' + pathCols.join(',') + ']' },
      caption: `落子 (${row},${col})='Q'，标记 colUsed[${col}]、down[${down}]、up[${up}] = true，进入第 ${row + 1} 行`,
      title: `在 (${row},${col}) 放置皇后，更新三张占用表`,
      text: `落子后列标记 column[${col}]、falling[${down}]、rising[${up}] 全设为 true。接下来递归 place(row+1=${row + 1}) 给下一行挑位置；这四行都在改引用共享的 board 和占用表。`,
      tone: 'info'
    });

    place(row + 1);

    colUsed[col] = false; downUsed[down] = false; upUsed[up] = false;
    board[row][col] = '.';
    pathCols.pop();
    doneColsByRow[row].add(col);
    frames.push({
      graph: makeBoardGraph(row, col),
      rows: makeRows(row, col, result),
      lines: [22, 23, 24, 25],
      vars: { row, col, 撤销: 'Q→.，三表置 false', path列: '[' + pathCols.join(',') + ']' },
      caption: `下一行返回，恢复 column/falling/rising 三处为 false，并把 (${row},${col}) 写回 '.'`,
      title: `回溯恢复：撤掉 (${row},${col}) 的皇后与全部三项占用标记`,
      text: `子调用无论找到解还是无解返回后，都要把刚才改过的 4 个地方全部还原（column[${col}]、falling[${down}]、rising[${up}] 设回 false，board[${row}][${col}] 写回 '.'），然后 for 继续试本行下一列。`,
      tone: 'info'
    });
  }
  flushSkips(row);
}

place(0);

// 独立参考解（暴力全排列检验）
const refPerms = [];
(function permute(arr, used, cur) {
  if (cur.length === n) { refPerms.push(cur.slice()); return; }
  for (let c = 0; c < n; c++) {
    if (used[c]) continue;
    let bad = false;
    for (let r = 0; r < cur.length; r++) {
      if (Math.abs(cur[r] - c) === cur.length - r) { bad = true; break; }
    }
    if (bad) continue;
    used[c] = true; cur.push(c);
    permute(arr, used, cur);
    cur.pop(); used[c] = false;
  }
})([], new Array(n).fill(false), []);
const refBoards = refPerms.map(cols => cols.map(c => '.'.repeat(c) + 'Q' + '.'.repeat(n - 1 - c)));
const keySet = list => list.map(b => JSON.stringify(b)).sort().join('|');
const wrong = buggy && keySet(result) !== keySet(refBoards);
const extraBoards = wrong ? result.filter(b => !refBoards.some(rb => JSON.stringify(rb) === JSON.stringify(b))) : [];

frames.push({
  graph: makeBoardGraph(-1, -1, { saved: !wrong }),
  rows: [
    ...Array.from({ length: n }, (_, r) => ({
      label: `空${r}`,
      cells: Array.from({ length: n }, () => ({ v: '.', cls: 'placeholder' })),
      pointers: [], boxes: []
    })),
    {
      label: `共${result.length}解`,
      cells: result.length
        ? result.map(sol => ({ v: sol.map(s => s.indexOf('Q')).join(''), text: sol.map(s => s.indexOf('Q')).join(''), cls: wrong ? 'warn' : 'answer' }))
        : [{ v: result.length === 0 ? '0 个' : '0', cls: wrong ? 'warn' : 'dim' }],
      pointers: [], boxes: []
    }
  ],
  line: 38,
  vars: wrong
    ? { 错法棋盘数: result.length, 正确棋盘数: refBoards.length }
    : { 棋盘方案数: result.length, 正确答案数: refBoards.length },
  caption: `solveNQueens(${n}) 返回 ${result.length} 张棋盘（正确应为 ${refBoards.length} 张） · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法多收了 ${extraBoards.length} 张含长斜线攻击的棋盘：${result.length} vs ${refBoards.length}`
    : (buggy ? `n=${n} 时错法返回 ${result.length} 张棋盘（碰巧与正确解完全一致）` : `N 皇后完成：共 ${result.length} 种摆法`),
  text: wrong
    ? `正确方案只有 ${refBoards.length} 张，错法却返回了 ${result.length} 张。例如列序列 ${extraBoards.slice(0, 2).map(b => '[' + b.map(s => s.indexOf('Q')).join(',') + ']').join('、')} 里有相距不止一行的两枚皇后在同一斜线上互相攻击，正是一开始只查相邻斜角漏掉的。`
    : (buggy
      ? `实测 n=1、2、3、4 时「只查同列 + 相邻斜角」的结果刚好与正确答案一致：n=2,3 本来就无解；n=4 的两组解碰巧没有触发「隔行同斜线但相邻斜角干净」的组合。到了 n=5 会多出 4 张坏棋盘（14 vs 10），点「错法典型 n=5」查看。`
      : `三张占用表把同列与两个方向的全部斜线都严格检查到，每次落子后成对撤销，结果不重不漏。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "51",
    "title": "力扣 51 N 皇后（列 + 双斜线三表剪枝，逐行回溯）",
    "modes": [
        {"key": "main", "label": "与提交版一致（查列和两条长斜线）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：只查同列和相邻斜角", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选 n：",
    "custom_placeholder": "输入 1~5 的整数 n，如 4 或 5",
    "cases": [
        {"label": "示例1 n=4", "input": {"n": 4}, "customText": "4"},
        {"label": "示例2 n=1 碰巧同", "input": {"n": 1}, "customText": "1"},
        {"label": "无解 n=2", "input": {"n": 2}, "customText": "2"},
        {"label": "错法典型 n=5 多4张", "input": {"n": 5}, "customText": "5"},
        {"label": "无解 n=3", "input": {"n": 3}, "customText": "3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
