from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/52.hpp").read_text(encoding="utf-8").strip()
# 把 if/else 分支 4 行（38-41）替换成 4 行错法：answer += 2 * ways; 无条件翻倍
old_block = "            if (col == n - 1 - col)\n                answer += ways;\n            else\n                answer += 2 * ways;"
new_block = "            if (true) // 错法：中间列也乘2\n                answer += 2 * ways;\n            else\n                answer += ways;"
assert old_block in CODE_MAIN
CODE_BUGGY = CODE_MAIN.replace(old_block, new_block)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "首行左半/中列待搜位置（col < (n+1)/2）"},
    {"type": "fill", "color": "green", "text": "当前已放皇后的行 / 已计入 answer 的方案"},
    {"type": "dashed", "color": "purple", "text": "右侧镜像列（不另搜，由左侧 ways 乘 2 补齐）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "首行尝试列（错法仍只搜前半段）"},
    {"type": "fill", "color": "green", "text": "错法计入的 ways 部分"},
    {"type": "fill", "color": "rose", "text": "中间列被错误乘 2 而多算的那一份 ways"},
]

PARSE_JS = r"""
const t = String(text).trim().replace(/^n\s*[=＝:]?\s*/i, '');
if (!/^\d+$/.test(t)) throw new Error('请输入 1~6 的正整数 n（不能含负号、小数或其他字符）');
const n = Number(t);
if (!Number.isInteger(n) || n < 1 || n > 6) throw new Error('n 需为 1~6 的整数（限 <=6 控制递归帧数）');
return { n };
"""

GENERATOR_JS = r"""
const n = input.n;
const buggy = modeKey === 'buggy';

const used = new Array(n).fill(false);
const diagonal = new Array(2 * n - 1).fill(false); // a = row - col + n - 1
const other = new Array(2 * n - 1).fill(false);     // b = row + col
const boardCols = [];
const frames = [];
let answer = 0;

const mirrorMemo = [];

const makeBoardGraph = (focusR, focusC, opts = {}) => {
  const cell = 52, gap = 6, x0 = 106, y0 = 42;
  const bx = x0 + n * (cell + gap) + 24;
  const W = Math.max(470, bx + 210);
  const H = Math.max(260, y0 + n * (cell + gap) + 40);
  const nodes = [];
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      const hasQ = boardCols[r] === c;
      const isCur = r === focusR && c === focusC;
      let cls = '';
      if (hasQ) cls = opts.mirrorFirst && r === 0 ? (opts.mirrorColor === 'rose' ? 'warn' : 'active') : 'active';
      if (isCur) cls = opts.curCls || (hasQ ? 'active' : 'compare');
      if (opts.mirrorGhostCol === c && r === 0 && !hasQ) cls = 'placeholder';
      nodes.push({
        id: `q_${r}_${c}`, x: x0 + c * (cell + gap), y: y0 + r * (cell + gap),
        w: cell, h: cell, rx: 8, label: hasQ ? 'Q' : '.', fontSize: 20, cls
      });
    }
  }
  nodes.push({ id: 'lab_used', x: bx + 90, y: y0 + 12, w: 190, h: 26, label: 'used 列占用', fontSize: 11.5, cls: '' });
  nodes.push({ id: 'val_used', x: bx + 90, y: y0 + 44, w: 190, h: 34, label: used.map(v => v ? 1 : 0).join(' '), fontSize: 12, cls: 'dim' });
  nodes.push({ id: 'lab_diag', x: bx + 90, y: y0 + 92, w: 190, h: 26, label: 'diagonal (r-c+n-1)', fontSize: 11.5, cls: '' });
  nodes.push({ id: 'val_diag', x: bx + 90, y: y0 + 124, w: 190, h: 34, label: diagonal.map(v => v ? 1 : 0).join(' '), fontSize: 11, cls: 'dim' });
  nodes.push({ id: 'lab_other', x: bx + 90, y: y0 + 172, w: 190, h: 26, label: 'other (r+c)', fontSize: 11.5, cls: '' });
  nodes.push({ id: 'val_other', x: bx + 90, y: y0 + 204, w: 190, h: 34, label: other.map(v => v ? 1 : 0).join(' '), fontSize: 11, cls: 'dim' });
  nodes.push({ id: 'lab_ans', x: bx + 90, y: y0 + 252, w: 190, h: 26, label: 'answer 累计方案数', fontSize: 11.5, cls: '' });
  nodes.push({ id: 'val_ans', x: bx + 90, y: y0 + 284, w: 190, h: 38, label: String(answer), fontSize: 15, cls: opts.ansWarn ? 'warn' : 'answer' });
  return { width: W, height: Math.max(H, y0 + 330), nodes, edges: [] };
};

const makeRows = (colFocus, ways, resCellsOpts = {}) => [
  {
    label: '首行',
    cells: used.map((u, i) => ({ v: u ? 1 : 0, cls: i === colFocus ? (resCellsOpts.colCls || 'compare') : (u ? 'active' : '') })),
    pointers: colFocus !== undefined && colFocus !== null && colFocus >= 0 && colFocus < n
      ? [{ idx: colFocus, label: `col=${colFocus}`, pos: 'top', color: resCellsOpts.color || 'orange' }]
      : [],
    boxes: (n + 1) / 2 - 1 >= 0
      ? [{ from: 0, to: Math.ceil((n + 1) / 2) - 1, color: 'blue', style: 'dashed', label: `首行只搜 [0..${Math.ceil((n + 1) / 2) - 1}]` }]
      : []
  },
  {
    label: 'ways',
    cells: [{ v: ways === undefined ? '—' : ways, text: ways === undefined ? '—' : String(ways), cls: ways !== undefined ? (resCellsOpts.waysCls || 'active') : 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: 'answer',
    cells: [{ v: answer, text: String(answer), cls: resCellsOpts.ansCls || 'answer' }],
    pointers: [], boxes: []
  }
];

frames.push({
  graph: makeBoardGraph(-1, -1),
  rows: makeRows(undefined, undefined),
  lines: [27, 28, 29, 30, 31],
  vars: { n, 首行搜索上界: `col < (n+1)/2 = ${(n + 1) / 2}（整数除法为 ${Math.floor((n + 1) / 2)}）`, 原理: '镜像对称：左半解镜像到右半' },
  caption: `totalNQueens(${n})：利用左右镜像对称，第一行只枚举前 ${Math.floor((n + 1) / 2)} 列`,
  title: 'N 皇后 II：只求数量，首行利用镜像对称减半搜索',
  text: `这题只返回一个整数。finish(row) 放满 n 行返回 1，某行无处可放时 total 保持 0 自然返回 0，无需保存任何棋盘字符串。另外，把一张合法棋盘关于竖直中线左右翻转仍合法；首行在 c 列的所有解与在 n−1−c 列的所有解一一对应。所以外层只搜左半列，镜像列的答案直接加 2×ways；只有正中间那一列（n 为奇数时）翻转后还是它自己，只能加 1 次 ways。`,
  tone: 'info'
});

let finishCallCount = 0;
function finish(row) {
  if (row === n) {
    frames.push({
      graph: makeBoardGraph(-1, -1),
      rows: makeRows(boardCols.length ? boardCols[0] : undefined, 1),
      line: 7,
      vars: { row, 本调用贡献: 1, 当前首行标记: '[' + boardCols.slice(0, 1) + ']' },
      caption: `finish 递归到 row == ${n}：一组合法摆法完成，返回 1`,
      title: `放满所有行：finish 返回 1`,
      text: `第 ${row - 1} 行放完后进入 row = ${n}，第 7 行 if (row == n) return 1; 返回这一支的 1 种方案，不给外层添加额外步骤（图中列出每个 finish 调用的返回贡献）。`,
      tone: 'info'
    });
    return 1;
  }

  let total = 0;
  for (let col = 0; col < n; col++) {
    const a = row - col + n - 1;
    const b = row + col;
    if (used[col] || diagonal[a] || other[b]) {
      continue;
    }
    used[col] = true; diagonal[a] = true; other[b] = true;
    boardCols[row] = col;
    frames.push({
      graph: makeBoardGraph(row, col, { curCls: 'answer' }),
      rows: makeRows(col, total),
      lines: [9, 10, 11, 12, 13, 14, 15, 16],
      vars: { row, col, a, b, 本层已累加total: total },
      caption: `finish(row=${row}) 放 (row=${row}, col=${col})，递归下一行并累加返回值`,
      title: `第 ${row} 行：在 (${row},${col}) 放皇后，进入下一行统计延伸方案`,
      text: `三张表都不冲突，标记占用并进入 finish(${row + 1})。finish 返回多少种，就通过第 16 行 total += finish(...) 全部累加进本层的 total（与 51 题找到一个就存不同，这里必须把本行所有合法分支的方案数加起来）。`,
      tone: 'info'
    });
    const subCount = finish(row + 1);
    total += subCount;
    used[col] = false; diagonal[a] = false; other[b] = false;
    delete boardCols[row];
    frames.push({
      graph: makeBoardGraph(row, col),
      rows: makeRows(col, total),
      lines: [16, 17, 18, 19],
      vars: { row, col, 子调用返回: subCount, 当前total: total },
      caption: `finish(${row + 1}) 返回 ${subCount}，累加后 total=${total}，恢复三表后 ++col`,
      title: `子调用贡献 ${subCount} 种：total 更新为 ${total}，撤销 (${row},${col})`,
      text: `第 16 行把子调用返回值加进了 total（现在本层累计 ${total}），接着第 17–19 行把 used[${col}]、diagonal[${a}]、other[${b}] 全部设回 false，本层循环试下一列。`,
      tone: 'info'
    });
  }
  return total;
}

// 外层按提交版：col 从 0 到 (n+1)/2 - 1
const outerLimit = Math.floor((n + 1) / 2);
for (let col = 0; col < outerLimit; ++col) {
  const a = n - 1 - col;
  const b = col;
  used[col] = true; diagonal[a] = true; other[b] = true;
  boardCols[0] = col;
  frames.push({
    graph: makeBoardGraph(0, col, { mirrorFirst: true, mirrorGhostCol: n - 1 - col }),
    rows: makeRows(col, undefined),
    lines: [31, 32, 33, 34, 35, 36],
    vars: { 首行col: col, 镜像列: `n-1-col=${n - 1 - col}`, 标记a: `diagonal[${a}]=true`, 标记b: `other[${b}]=true` },
    caption: `首行放在第 ${col} 列（标记斜线 a=${a}, b=${b}），搜索它向下延伸的所有方案`,
    title: `外层首行选第 ${col} 列：统计这一列向下的全部解`,
    text: `首行前面没有任何皇后，肯定不冲突。在首行第 ${col} 列落子后，它的镜像位置在第 ${n - 1 - col} 列（图中灰色虚框标出），那个位置的所有解和当前这半是一模一样的镜像，不用重复搜。下面从 row=1 调用 finish 统计完整摆法数。`,
    tone: 'info'
  });

  const ways = finish(1);
  const isMiddle = col === n - 1 - col;
  const added = buggy ? 2 * ways : (isMiddle ? ways : 2 * ways);
  const before = answer;
  answer += added;
  mirrorMemo.push({ col, ways, isMiddle });

  frames.push({
    graph: makeBoardGraph(0, col, { mirrorFirst: true, mirrorColor: buggy && isMiddle ? 'rose' : undefined, curCls: buggy && isMiddle ? 'warn' : 'answer', ansWarn: buggy && isMiddle }),
    rows: makeRows(col, ways, { waysCls: buggy && isMiddle ? 'warn' : 'active', ansCls: buggy && isMiddle ? 'warn' : 'answer', color: buggy && isMiddle ? 'rose' : 'orange', colCls: buggy && isMiddle ? 'warn' : 'compare' }),
    lines: buggy ? [38, 39] : (isMiddle ? [38, 39] : [38, 40, 41]),
    vars: { 首行col: col, ways, 是否正中列: String(isMiddle), 本次加入answer: added, 累计answer: answer },
    caption: buggy && isMiddle
      ? `错法第 38 行 if(true) 恒真：中间列 ways=${ways} 也被乘 2，answer 从 ${before} 变成 ${answer}（多加 ${ways}）！`
      : (isMiddle
        ? `col=${col} 正中列（col == n-1-col 成立）：只加 1×ways = ${ways}，answer = ${answer}`
        : `col=${col} 非中间列：左右镜像两列合计加 2×ways = ${added}，answer = ${answer}`),
    title: buggy && isMiddle
      ? `错法把正中间列也乘了 2：本组多算了一遍`
      : (isMiddle
        ? `正中列只计一次：answer 增加 ${ways} → ${answer}`
        : `镜像对补齐右侧：answer 增加 2×${ways} = ${added} → ${answer}`),
    text: buggy && isMiddle
      ? `n=${n} 为奇数时，列 ${col} 就是棋盘正中间列，满足 \`col == n - 1 - col\`。翻转后皇后仍落在同一列（不是映射到另一列），这一组解本身就是完整的一组，不能再乘 2。错法因为写成了 if(true) 恒走 answer += 2 * ways，多加了 ${ways}。`
      : (isMiddle
        ? `首行在正中列时，左右翻转映射到的还是自己这一组（组内不同摆法早已在 ways 里数全），所以只加 1 次 ways = ${ways}，answer 更新为 ${answer}。`
        : `首行在左侧第 ${col} 列搜到了 ${ways} 个解；把它们整体左右翻转后，正好一一对应首行在镜像列第 ${n - 1 - col} 列的 ${ways} 个解。因此一次性加 2×ways = ${added}，省去直接搜索右半列。`),
    tone: buggy && isMiddle ? 'warn' : 'success'
  });

  used[col] = false; diagonal[a] = false; other[b] = false;
  delete boardCols[0];
  frames.push({
    graph: makeBoardGraph(0, col),
    rows: makeRows(col, ways, { ansCls: buggy && isMiddle ? 'warn' : 'answer' }),
    lines: [42, 43, 44],
    vars: { 撤销首行: col, 当前answer: answer },
    caption: `撤销首行 col=${col} 的三项标记，准备进入下一个首列`,
    title: `外层循环末尾清理首行标记`,
    text: `统计完第 ${col} 列后，把首行占用的列与斜线表项恢复 false，让下一个外层首列从干净的首行状态开始统计。`,
    tone: 'info'
  });
}

// 独立暴力全排列参考
const refCount = (() => {
  let cnt = 0;
  const u = new Array(n).fill(false);
  const perm = cur => {
    if (cur.length === n) { cnt++; return; }
    for (let c = 0; c < n; c++) {
      if (u[c]) continue;
      let bad = false;
      for (let r = 0; r < cur.length; r++) if (Math.abs(cur[r] - c) === cur.length - r) bad = true;
      if (bad) continue;
      u[c] = true; cur.push(c); perm(cur); cur.pop(); u[c] = false;
    }
  };
  perm([]);
  return cnt;
})();
const correctAns = refCount;
const wrong = buggy && answer !== correctAns;

frames.push({
  graph: makeBoardGraph(-1, -1, { ansWarn: wrong }),
  rows: [
    {
      label: 'ways',
      cells: mirrorMemo.length ? mirrorMemo.map(m => ({ v: m.ways, text: String(m.ways), cls: wrong && m.isMiddle ? 'warn' : 'active' })) : [{ v: '—', cls: 'placeholder' }],
      pointers: mirrorMemo.map((m, i) => ({ idx: i, label: `col=${m.col}${m.isMiddle ? '中' : ''}`, pos: 'bottom', color: wrong && m.isMiddle ? 'rose' : 'blue' })),
      boxes: []
    },
    {
      label: '返回',
      cells: [{ v: answer, text: `返回 ${answer}`, cls: wrong ? 'warn' : 'answer' }],
      pointers: [], boxes: []
    }
  ],
  line: 46,
  vars: wrong
    ? { 错法answer: answer, 正确答案: correctAns }
    : { 最终answer: answer, 核对参考解: correctAns },
  caption: `totalNQueens(${n}) 返回 ${answer}（正确应为 ${correctAns}） · 答案JSON：` + JSON.stringify(answer),
  title: wrong
    ? `错法返回 ${answer}，比正确答案 ${correctAns} 多算了中间列重复的一份`
    : (buggy ? `本例错法返回 ${answer}（碰巧同正确答案）` : `${n} 皇后共有 ${correctAns} 种不同摆法`),
  text: wrong
    ? `错法把所有首列（包括正中间列）都执行了 answer += 2*ways。比如 n=1 时唯一摆法翻转后还是自己，答案应为 1，错法却算出 2；n=5 时中间列 ways 也会被重复算一次。`
    : (buggy
      ? `这次 n 是偶数（${n}），第一行左半范围 [0, (n+1)/2) 里根本不存在满足 col == n-1-col 的「正中列」，所有首列本来就都需要乘 2 补镜像，所以错法把 if 条件改成恒真也碰巧没算错！试 n=1 或 n=5（奇数）立即多算。`
      : `镜像对称把首行搜索量减少近一半，又对正中间列做了精确的单次计数，最终答案为 ${correctAns}。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "52",
    "title": "力扣 52 N 皇后 II（计数回溯 + 首行镜像减半）",
    "modes": [
        {"key": "main", "label": "与提交版一致（中间列只加 1×ways）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：中间列也乘 2（answer+=2*ways）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选 n：",
    "custom_placeholder": "输入 1~6 的整数 n，如 4 或 5",
    "cases": [
        {"label": "示例1 n=4（偶数碰巧同）", "input": {"n": 4}, "customText": "4"},
        {"label": "错法典型 n=1 报2", "input": {"n": 1}, "customText": "1"},
        {"label": "错法典型 n=5 多算", "input": {"n": 5}, "customText": "5"},
        {"label": "无解 n=3", "input": {"n": 3}, "customText": "3"},
        {"label": "n=2 偶数无解 碰巧同", "input": {"n": 2}, "customText": "2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
