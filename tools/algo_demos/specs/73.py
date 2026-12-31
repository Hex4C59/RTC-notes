from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/73.hpp").read_text(encoding="utf-8").strip()

OLD73 = """        bool firstRow = false;
        bool firstCol = false;
        for (int col = 0; col < cols; ++col) {
            if (matrix[0][col] == 0) firstRow = true;
        }
        for (int row = 0; row < rows; ++row) {
            if (matrix[row][0] == 0) firstCol = true;
        }
        for (int row = 1; row < rows; ++row) {
            for (int col = 1; col < cols; ++col) {
                if (matrix[row][col] == 0) {
                    matrix[row][0] = 0;
                    matrix[0][col] = 0;
                }
            }
        }"""

NEW73 = """        bool firstRow = false;
        bool firstCol = false;
        for (int row = 0; row < rows; ++row) {
            if (matrix[row][0] == 0) firstCol = true;
        }
        for (int row = 1; row < rows; ++row) {
            for (int col = 1; col < cols; ++col) {
                if (matrix[row][col] == 0) {
                    matrix[row][0] = 0;
                    matrix[0][col] = 0;
                }
            }
        }
        for (int col = 0; col < cols; ++col) {
            if (matrix[0][col] == 0) firstRow = true;
        }"""

CODE_BUGGY = CODE_MAIN.replace(OLD73, NEW73)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
# 确认错法中首行扫描位于登记写标记之后
assert CODE_BUGGY.index("if (matrix[0][col] == 0) firstRow = true;") > CODE_BUGGY.index("matrix[0][col] = 0;")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在扫描或触发标记的格子；紫底格：第一行 / 第一列上记录行、列清零命令的 0 标记"},
    {"type": "fill", "color": "purple", "text": "紫底格（首行/首列）：标记 0——表示这一行或这一列内部含有原始 0、待会儿要整行/列清零（首行本身另有 firstRow 布尔量）"},
    {"type": "fill", "color": "green", "text": "绿底格：第二趟或收尾阶段刚被写成 0 的格子；下方「首行 / 首列」两行实时显示两条标记边"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "purple", "text": "紫底格：登记阶段写到首行的 0 标记（错法本应在登记前存好 firstRow，却推迟到最后才扫首行）"},
    {"type": "fill", "color": "rose", "text": "红底格：错法把标记 0 误当成「首行原本有 0」，导致首行或内部被多清的格子（与暴力正确答案不一致的格子全程标红）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const R = input.length, C = input[0].length;
let mat = input.map(r => r.slice());
const orig = input.map(r => r.slice());
const origZero = new Set();
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) if (orig[r][c] === 0) origZero.add(r + '_' + c);
const frames = [];

// 独立暴力参考解：先收集所有原始 0 所在的行集合与列集合，再统一置 0（与标记法完全独立）
const zeroRows = new Set(), zeroCols = new Set();
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
  if (orig[r][c] === 0) { zeroRows.add(r); zeroCols.add(c); }
}
const brute = orig.map((row, r) => row.map((v, c) => (zeroRows.has(r) || zeroCols.has(c)) ? 0 : v));

const cell = C <= 4 ? 56 : 48;
const gap = 8, x0 = 46, y0 = 44;
const colX = c => x0 + c * (cell + gap) + cell / 2;
const rowY = r => y0 + r * (cell + gap) + cell / 2;
const gridW = C * cell + (C - 1) * gap;
const gridH = R * cell + (R - 1) * gap;

const rowsHeader = (hlRow0 = [], hlCol0 = [], badRow0 = []) => {
  const hr = new Set(hlRow0), hc = new Set(hlCol0), br = new Set(badRow0);
  return [
    {
      label: '首行',
      cells: mat[0].map((v, c) => ({ v, cls: br.has(c) ? 'warn' : (hr.has(c) ? 'compare' : (v === 0 ? 'written' : '')) })),
      pointers: [], boxes: []
    },
    {
      label: '首列',
      cells: mat.map((r, ri) => ({ v: r[0], cls: hc.has(ri) ? 'compare' : (r[0] === 0 ? 'written' : '') })),
      pointers: [], boxes: []
    }
  ];
};

const buildGraph = (opt = {}) => {
  const { hl = {}, wrongMode = false, clearRow = -1, clearCol = -1 } = opt;
  const nodes = [];
  for (let r = 0; r < R; r++) {
    for (let c = 0; c < C; c++) {
      const k = r + '_' + c;
      let cls = '';
      if (wrongMode && mat[r][c] !== brute[r][c]) cls = 'warn';
      else if (clearRow === r || clearCol === c) cls = 'answer';
      else if (hl[k]) cls = hl[k];
      else if ((r === 0 || c === 0) && mat[r][c] === 0 && opt.showMarkers) cls = 'written';
      nodes.push({
        id: `m_${r}_${c}`,
        x: colX(c), y: rowY(r),
        w: cell, h: cell, rx: 8,
        cls,
        label: String(mat[r][c]),
        fontSize: 17
      });
    }
  }
  return { width: Math.ceil(x0 * 2 + gridW + 10), height: Math.ceil(y0 + gridH + 32), nodes, edges: [] };
};

const colsArr = () => Array.from({ length: C }, (_, c) => c);
const rowsArr = () => Array.from({ length: R }, (_, r) => r);

let firstRow = false, firstCol = false;

frames.push({
  graph: buildGraph({}),
  rows: rowsHeader(),
  vars: { firstRow, firstCol, rows: R, cols: C },
  lines: [7, 8, 9, 10],
  caption: `初始化 firstRow = false，firstCol = false。矩阵大小 ${R} 行 × ${C} 列，借用第 0 行和第 0 列当标记板`,
  title: '借用首行首列当标记，先存两条边的布尔标志',
  text: '内部格子 (row, col)（row≥1 且 col≥1）若遇到 0，就把 matrix[row][0] 和 matrix[0][col] 写成 0 当标记，表示第 row 行、第 col 列要清空。但第一行和第一列在左上角 (0,0) 重叠，必须先用两个布尔变量记住它们原本是否含 0，最后再处理这两条边。',
  tone: 'info'
});

// 第一步：预扫首行（正解有，错法推迟到登记后）
if (!buggy) {
  const hl = {};
  for (let c = 0; c < C; c++) hl['0_' + c] = mat[0][c] === 0 ? 'compare' : 'active';
  for (let c = 0; c < C; c++) if (mat[0][c] === 0) firstRow = true;
  frames.push({
    graph: buildGraph({ hl }),
    rows: rowsHeader(colsArr(), []),
    vars: { firstRow, firstCol, 扫描位置: 'matrix[0][0..cols-1]' },
    lines: [11, 12, 13],
    caption: `登记前预扫第一行：发现原始 0 的位置 ${mat[0].map((v, i) => v === 0 ? i : null).filter(v => v !== null).join(', ') || '无'} → firstRow = ${firstRow}`,
    title: `在改任何数之前，先记下首行是否要清空：firstRow = ${firstRow}`,
    text: firstRow
      ? '第一行原本就有 0，所以整张第一行最后一定要全变 0。这个结论被锁进布尔变量 firstRow，之后首行上再出现什么 0 标记都不会改变它。'
      : '第一行原本没有 0，firstRow 保持 false。注意后面登记阶段会往 matrix[0][col] 写入标记 0，但那些是「别的行要清零」的标记，不代表第一行自己要清零。',
    tone: 'info'
  });
}

// 第二步：预扫首列
{
  const hl = {};
  for (let r = 0; r < R; r++) hl[r + '_0'] = mat[r][0] === 0 ? 'compare' : 'active';
  for (let r = 0; r < R; r++) if (mat[r][0] === 0) firstCol = true;
  frames.push({
    graph: buildGraph({ hl }),
    rows: rowsHeader([], rowsArr()),
    vars: { firstRow, firstCol },
    lines: buggy ? [11, 12, 13] : [14, 15, 16],
    caption: `登记前扫描第一列：matrix[0..${R - 1}][0] → firstCol = ${firstCol}` + (buggy ? '（错法推迟首行扫描，但首列仍在登记前扫描）' : ''),
    title: `扫描第一列，记录 firstCol = ${firstCol}`,
    text: '第一列上的 0 同样会被登记阶段当作行标记改写，所以它的原始状态也要在登记前读出来。区别是：正解首行也提前读，而错法没有提前读首行，准备登记完再回头看首行。' + (buggy ? '' : '首行、首列原始标志都已存好，下面可以安心写标记了。'),
    tone: 'info'
  });
}

// 第三步：登记内部 0 到首行/首列
for (let row = 1; row < R; row++) {
  const hl = {};
  const foundCols = [];
  const markedBefore = [];
  for (let col = 1; col < C; col++) {
    if (mat[row][col] === 0) {
      hl[row + '_' + col] = 'compare';
      markedBefore.push('0_' + col);
      hl['0_' + col] = 'written';
      hl[row + '_0'] = 'written';
      mat[row][0] = 0;
      mat[0][col] = 0;
      foundCols.push(col);
    } else {
      hl[row + '_' + col] = '';
    }
  }
  frames.push({
    graph: buildGraph({ hl, showMarkers: true }),
    rows: rowsHeader(colsArr(), rowsArr()),
    vars: { row, 触发列: foundCols.join(', ') || '无', firstRow, firstCol },
    lines: buggy ? [14, 15, 16, 17, 18] : [17, 18, 19, 20, 21],
    caption: `检查第 ${row} 行内部格子：遇到 0 的列 [${foundCols.join(', ') || '无'}] → 把 matrix[${row}][0] 和 matrix[0][col] 写成 0 标记`,
    title: foundCols.length ? `第 ${row} 行发现 ${foundCols.length} 个 0，在行首和对应列顶写下标记 0` : `第 ${row} 行内部没有 0，首行和首列不受影响`,
    text: foundCols.length
      ? `第 ${row} 行第 ${foundCols.join('、')} 列是原始 0（橙格）。程序把 matrix[${row}][0] 写成 0（行标记）、matrix[0][col] 写成 0（列标记，紫格）。注意：写入位置只在第 0 行和第 0 列，所以尚未读到的内部格子不会被改坏。${buggy && firstRow === false && orig[0].every(v => v !== 0) && mat[0].some(v => v === 0) ? '此刻第一行已经出现了刚写入的标记 0，而错法还没存 firstRow！' : ''}`
      : `这一行第 1 列及以后都没有 0，不写入新标记。已有的标记保持不变。`,
    tone: 'info'
  });
}

// 错法专属：登记完才扫首行（L22~L24）
let fakeZeroCols = [];
if (buggy) {
  firstRow = false;
  for (let c = 0; c < C; c++) {
    if (mat[0][c] === 0) firstRow = true;
    if (mat[0][c] === 0 && orig[0][c] !== 0) fakeZeroCols.push(c);
  }
  const hl = {};
  for (let c = 0; c < C; c++) hl['0_' + c] = mat[0][c] === 0 ? (fakeZeroCols.includes(c) ? 'warn' : 'compare') : 'dim';
  frames.push({
    graph: buildGraph({ hl }),
    rows: rowsHeader(colsArr(), [], fakeZeroCols),
    vars: { firstRow, 假标记列: fakeZeroCols.join(', ') || '无', 首行原本有零: orig[0].some(v => v === 0) ? '是' : '否' },
    lines: [22, 23, 24],
    caption: `错法在登记之后才扫第一行：if (matrix[0][col] == 0) firstRow = true → 扫得 firstRow = ${firstRow}`,
    title: fakeZeroCols.length
      ? `错法把首行上的 ${fakeZeroCols.length} 个「标记 0」误当成首行原有的 0！`
      : `错法补扫首行得到 firstRow = ${firstRow}（本例首行恰好没有刚写的标记 0）`,
    text: fakeZeroCols.length
      ? `红格位置（列 ${fakeZeroCols.join('、')}）在第一行原本是 ${fakeZeroCols.map(c => orig[0][c]).join('、')}，是刚才登记内部 0 时写进去的列标记！错法没有提前保存 firstRow，现在看到 matrix[0][col] == 0 就以为第一行本来含 0，得出 firstRow = true，马上会把左上角原本非 0 的格子也一并清掉。`
      : `这次登记过程恰好没有在第一行留下新的 0（或首行本来就是 0），所以补扫出来的 firstRow 碰巧还是对的。切到「3×3 中心 0」或「2×2 右下 0」可看到误判。`,
    tone: fakeZeroCols.length ? 'warn' : 'warn'
  });
}

// 第四步：根据首行/首列标记清理内部 (row>=1, col>=1)
for (let row = 1; row < R; row++) {
  const changed = [];
  const hl = {};
  for (let col = 1; col < C; col++) {
    const willZero = mat[row][0] === 0 || mat[0][col] === 0;
    if (willZero) {
      if (mat[row][col] !== 0) changed.push(`(${row},${col}) ${mat[row][col]}→0`);
      mat[row][col] = 0;
      hl[row + '_' + col] = (buggy && mat[row][col] !== brute[row][col]) ? 'warn' : 'answer';
    } else {
      hl[row + '_' + col] = '';
    }
  }
  frames.push({
    graph: buildGraph({ hl, showMarkers: true, wrongMode: buggy }),
    rows: rowsHeader([], rowsArr()),
    vars: { row, 本行新清零: changed.join(' ') || '无', firstRow, firstCol },
    lines: [25, 26, 27],
    caption: `按标记清理第 ${row} 行内部：行首 matrix[${row}][0]=${mat[row][0]}，本行改写 ${changed.length} 格`,
    title: `第二趟：读行首和列顶标记，把内部该清的格子写 0`,
    text: '只看第 1 行第 1 列之后的内部格子：只要行首 matrix[row][0] == 0 或列顶 matrix[0][col] == 0 任意一个成立，就把 matrix[row][col] 设为 0。所有标记在写内部时保持不变。' + (buggy && changed.length ? '' : ''),
    tone: 'info'
  });
}

// 第五步：按布尔量处理首行和首列
if (firstRow) {
  for (let c = 0; c < C; c++) mat[0][c] = 0;
  const hl = {};
  for (let c = 0; c < C; c++) hl['0_' + c] = (buggy && mat[0][c] !== brute[0][c]) ? 'warn' : 'answer';
  frames.push({
    graph: buildGraph({ hl, wrongMode: buggy, clearRow: 0 }),
    rows: rowsHeader(colsArr(), []),
    vars: { firstRow, 处理: '整行清空 matrix[0][*] = 0' },
    lines: [30, 31, 32],
    caption: `if (firstRow) 成立（${firstRow}），把第一行全部置为 0`,
    title: `收尾首行：firstRow = true，把第 0 行整行清 0`,
    text: buggy
      ? `错法这里用的是登记后才算出来的 firstRow = true。${fakeZeroCols.length ? '由于首行本来没有原始 0（首行原本为 [' + orig[0].join(', ') + ']），这次整行清零是误清！' : '本例这次碰巧没有扩大影响。'}`
      : `正解的 firstRow 是改动矩阵之前就存好的原始状态。这里统一把第 0 行所有格子置 0，之前写在第 0 行上的列标记也已经完成了使命。`,
    tone: buggy && mat[0].some((v, c) => v !== brute[0][c]) ? 'warn' : 'info'
  });
}
if (firstCol) {
  for (let r = 0; r < R; r++) mat[r][0] = 0;
  const hl = {};
  for (let r = 0; r < R; r++) hl[r + '_0'] = (buggy && mat[r][0] !== brute[r][0]) ? 'warn' : 'answer';
  frames.push({
    graph: buildGraph({ hl, wrongMode: buggy, clearCol: 0 }),
    rows: rowsHeader([], rowsArr()),
    vars: { firstCol, 处理: '整列清空 matrix[*][0] = 0' },
    lines: [34, 35, 36],
    caption: `if (firstCol) 成立（${firstCol}），把第一列全部置为 0`,
    title: `收尾首列：firstCol = true，把第 0 列整列清 0`,
    text: '第一列在登记前就已确认含原始 0，现在把第 0 列全部写成 0。至此内部、首行、首列都处理完毕。',
    tone: 'info'
  });
}

const same = JSON.stringify(mat) === JSON.stringify(brute);
frames.push({
  graph: buildGraph({ wrongMode: true }),
  rows: rowsHeader(),
  vars: { 结果正确: same ? '正确' : '有误（红格为误清位置）', 正解首行布尔: orig[0].some(v => v === 0), 错法首行布尔: firstRow },
  lines: [38],
  caption: `原地置零完成，matrix = ${JSON.stringify(mat)} · 答案JSON：${JSON.stringify(mat)}`,
  title: buggy
    ? (same ? '错法本例结果碰巧与正确答案完全一致' : `错法多清了不该清的格子（${mat.map((r, i) => r.filter((v, j) => v !== brute[i][j]).length).reduce((a, b) => a + b, 0)} 处红格与正解不符）`)
    : '矩阵置零完成，与暴力「先收集所有原始 0 的行列再统一清零」结果一致',
  text: buggy
    ? (same
        ? `本例正解结果为 ${JSON.stringify(brute)}，错法也得到了相同结果。只有当「第一行原本不含 0、但登记阶段被写入了首行 0 标记」时，迟到的首行扫描才会误判。切到「3×3 中心 0」或「2×2 右下 0」可看典型误清。`
        : `正确结果应为 ${JSON.stringify(brute)}，错法得到 ${JSON.stringify(mat)}。红底标出的正是被错法多清的格子：它们所在的首行原本并没有 0，只是首行被用来当过标记板，晚一步再扫就把标记误认成了首行自己的命令。`)
    : `核心思想是「先读原始状态、再写命令标记、最后执行标记」。首行和首列因为同时充当标记板，所以用两个独立布尔变量提前存好原始标志，彻底避免了命令和现场混淆。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const parts = String(text || '').split(/[\/;\n]+/).map(s => s.trim()).filter(s => s.length > 0);
if (!parts.length) throw new Error('请输入矩阵，行用 / 分隔，例如 1 2 3 / 4 0 6 / 7 8 9');
if (parts.length > 5) throw new Error('行数请控制在 1~5 行');
const mat = parts.map(p => {
  const nums = p.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (!nums.length || nums.some(x => !Number.isInteger(x) || x < 0 || x > 99)) {
    throw new Error(`每行需为 0~99 的非负整数：检查「${p}」`);
  }
  return nums;
});
const C = mat[0].length;
if (C > 6) throw new Error('列数请控制在 1~6 列');
for (const r of mat) if (r.length !== C) throw new Error('每一行列数必须一致');
return mat;
"""

SPEC = {
    "id": "73",
    "title": "力扣 73 矩阵置零（借首行首列做 O(1) 标记）",
    "mode_label": "写法对比：",
    "input_label": "选矩阵：",
    "custom_placeholder": "自定义：行用 / 分隔（如 1 2 3 / 4 0 6 / 7 8 9，1~5 行、1~6 列，0~99）",
    "modes": [
        {"key": "main", "label": "与提交版一致：登记前先存 firstRow 和 firstCol", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：登记完才回头扫首行求 firstRow", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "3×3 中心 0（正首行 1 0 3 错首行 0 0 0）", "input": [[1, 2, 3], [4, 0, 6], [7, 8, 9]], "customText": "1 2 3 / 4 0 6 / 7 8 9"},
        {"label": "2×2 右下 0（正 1 0/0 0 错 0 0/0 0）", "input": [[1, 2], [3, 0]], "customText": "1 2 / 3 0"},
        {"label": "右下外 0 末位 [[1,2,3],[4,5,6],[7,8,0]]", "input": [[1, 2, 3], [4, 5, 6], [7, 8, 0]], "customText": "1 2 3 / 4 5 6 / 7 8 0"},
        {"label": "首行原有 0：0 2 / 3 4（正错碰巧同）", "input": [[0, 2], [3, 4]], "customText": "0 2 / 3 4"},
        {"label": "第一列原有 0：1 2 / 0 3（正错碰巧同）", "input": [[1, 2], [0, 3]], "customText": "1 2 / 0 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
