from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/36.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "if (rows[row][digit] || cols[col][digit] || boxes[box][digit]) {",
    "if (rows[row][digit] || cols[col][digit]) {"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "rows[row][digit] || cols[col][digit]) {" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前扫描到的非点号数字；虚线淡底格为点号（跳过）"},
    {"type": "fill", "color": "blue", "text": "蓝底外框：当前数字所在的 3×3 宫；下方三行分别显示当前行、当前列、当前宫的数字 1~9 占用表（1 表示已出现）"},
    {"type": "fill", "color": "rose", "text": "红底格：与当前数字冲突的已出现格子（行重 / 列重 / 宫重），命中任意一项即返回 false"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前扫描到的数字；蓝底外框：当前 3×3 宫（错法代码里其实没查它）"},
    {"type": "fill", "color": "rose", "text": "红底格：已发生冲突的格子；下方「宫表」红格表示宫表已记录该数字、但错法漏查放过"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const s = input;
const frames = [];
const R = 9, C = 9;
const cell = 38, gap = 4, extra = 8, blockStep = 3;
const x0 = 42, y0 = 58;

const colX = c => x0 + c * (cell + gap) + Math.floor(c / blockStep) * extra + cell / 2;
const rowY = r => y0 + r * (cell + gap) + Math.floor(r / blockStep) * extra + cell / 2;
const gridW = C * cell + (C - 1) * gap + 2 * extra;
const gridH = R * cell + (R - 1) * gap + 2 * extra;

const seenRows = Array.from({ length: 9 }, () => Array(9).fill(false));
const seenCols = Array.from({ length: 9 }, () => Array(9).fill(false));
const seenBoxes = Array.from({ length: 9 }, () => Array(9).fill(false));
const posOfDigit = { row: {}, col: {}, box: {} }; // `${unitIdx}_${digit}` -> [r, c]

// 独立暴力参考解：直接检查所有行、列、宫的字符集合
const bruteValid = (() => {
  const checkGroup = arr => {
    const vals = arr.filter(ch => ch !== '.');
    return new Set(vals).size === vals.length;
  };
  for (let r = 0; r < 9; r++) {
    const rowArr = [];
    for (let c = 0; c < 9; c++) rowArr.push(s[r * 9 + c]);
    if (!checkGroup(rowArr)) return false;
  }
  for (let c = 0; c < 9; c++) {
    const colArr = [];
    for (let r = 0; r < 9; r++) colArr.push(s[r * 9 + c]);
    if (!checkGroup(colArr)) return false;
  }
  for (let br = 0; br < 3; br++) {
    for (let bc = 0; bc < 3; bc++) {
      const boxArr = [];
      for (let r = br * 3; r < br * 3 + 3; r++) for (let c = bc * 3; c < bc * 3 + 3; c++) boxArr.push(s[r * 9 + c]);
      if (!checkGroup(boxArr)) return false;
    }
  }
  return true;
})();

const buildRowsBitmaps = (row, col, box, digit, hitRow, hitCol, hitBox) => {
  const mk = (tbl, unit, isHit, warnMissed) => {
    const cells = [];
    for (let d = 0; d < 9; d++) {
      let cls = tbl[unit][d] ? 'answer' : 'placeholder';
      if (d === digit) cls = isHit ? 'warn' : (warnMissed ? 'warn' : 'compare');
      cells.push({ v: tbl[unit][d] ? 1 : 0, cls, hideIndex: true });
    }
    return cells;
  };
  return [
    { label: '行表', cells: mk(seenRows, row, hitRow, false), pointers: [], boxes: digit >= 0 ? [{ from: digit, to: digit, color: hitRow ? 'rose' : 'orange', style: 'dashed' }] : [] },
    { label: '列表', cells: mk(seenCols, col, hitCol, false), pointers: [], boxes: digit >= 0 ? [{ from: digit, to: digit, color: hitCol ? 'rose' : 'orange', style: 'dashed' }] : [] },
    { label: '宫表', cells: mk(seenBoxes, box, hitBox, buggy && hitBox && !hitRow && !hitCol), pointers: [], boxes: digit >= 0 ? [{ from: digit, to: digit, color: hitBox ? 'rose' : (buggy ? 'slate' : 'orange'), style: buggy ? 'dashed' : 'solid' }] : [] }
  ];
};

const buildGraph = (opt = {}) => {
  const { row = -1, col = -1, conflictCells = [], badTypes = [], doneAll = false, stopEarly = false } = opt;
  const nodes = [];
  // 9 个宫底托（先画底托，后画格子，格子会叠在底托上方）
  for (let br = 0; br < 3; br++) {
    for (let bc = 0; bc < 3; bc++) {
      const xStart = colX(bc * 3) - cell / 2;
      const yStart = rowY(br * 3) - cell / 2;
      const span = 3 * cell + 2 * gap;
      const isCurBox = row >= 0 && Math.floor(row / 3) === br && Math.floor(col / 3) === bc;
      nodes.push({
        id: `tray_${br}_${bc}`,
        x: xStart + span / 2,
        y: yStart + span / 2,
        w: span + 10,
        h: span + 10,
        rx: 8,
        cls: isCurBox ? 'active' : '',
        label: '',
        fontSize: 12
      });
    }
  }
  // 行列坐标小标签
  for (let c = 0; c < 9; c++) {
    nodes.push({ id: `colh_${c}`, x: colX(c), y: rowY(0) - cell / 2 - 14, w: 20, h: 16, rx: 4, cls: 'dim', label: String(c), fontSize: 10.5 });
  }
  for (let r = 0; r < 9; r++) {
    nodes.push({ id: `rowh_${r}`, x: x0 - 12, y: rowY(r), w: 20, h: 16, rx: 4, cls: 'dim', label: String(r), fontSize: 10.5 });
  }
  const conflictSet = new Set(conflictCells.map(([r, c]) => r + '_' + c));
  for (let r = 0; r < R; r++) {
    for (let c = 0; c < C; c++) {
      const ch = s[r * 9 + c];
      const isCur = r === row && c === col;
      let cls = ch === '.' ? 'placeholder' : '';
      if (isCur) cls = conflictSet.size ? 'warn' : 'compare';
      else if (conflictSet.has(r + '_' + c)) cls = 'warn';
      nodes.push({
        id: `cell_${r}_${c}`,
        x: colX(c),
        y: rowY(r),
        w: cell,
        h: cell,
        rx: 6,
        cls,
        label: ch === '.' ? '·' : ch,
        fontSize: 16,
        sub: isCur ? `d=${ch === '.' ? '-' : (ch.charCodeAt(0) - 49)}` : (conflictSet.has(r + '_' + c) ? '已出现' : '')
      });
    }
  }
  const width = Math.ceil(x0 + gridW + 26);
  const height = Math.ceil(y0 + gridH + 56);
  return { width, height, nodes, edges: [] };
};

frames.push({
  graph: buildGraph({}),
  rows: [
    { label: '行表', cells: Array(9).fill(0).map(() => ({ v: 0, cls: 'placeholder', hideIndex: true })), pointers: [], boxes: [] },
    { label: '列表', cells: Array(9).fill(0).map(() => ({ v: 0, cls: 'placeholder', hideIndex: true })), pointers: [], boxes: [] },
    { label: '宫表', cells: Array(9).fill(0).map(() => ({ v: 0, cls: 'placeholder', hideIndex: true })), pointers: [], boxes: [] }
  ],
  vars: { rows: 0, col: 0, digit: '-', box: '-' },
  lines: [8, 9, 10],
  caption: '初始化三张 9×9 布尔表：rows[行][数字]、cols[列][数字]、boxes[宫][数字] 全为 false',
  title: '三张占用表分别记录行、列、宫出现过的数字',
  text: '按从上到下、从左到右的顺序扫描 81 格。遇到点号 . 直接跳过；遇到数字 ch 时计算 digit = ch - \'1\'（0~8）和宫号 box = (row / 3) * 3 + col / 3（0~8）。下方行表/列表/宫表每行 9 格从左到右对应数字 1~9（1 表示该数字已出现）。',
  tone: 'info'
});

let ans = true;
let lastRow = -1, lastCol = -1, lastDigit = -1, lastBox = -1;
let lastConflictCells = [], lastBadTypes = [];
let lastFlags = { hitRow: false, hitCol: false, hitBox: false };
let stopped = false;

outer:
for (let row = 0; row < 9; row++) {
  for (let col = 0; col < 9; col++) {
    const symbol = s[row * 9 + col];
    if (symbol === '.') continue;
    const digit = symbol.charCodeAt(0) - 49; // '1' 的编码是 49
    const box = Math.floor(row / 3) * 3 + Math.floor(col / 3);
    const hitRow = seenRows[row][digit];
    const hitCol = seenCols[col][digit];
    const hitBox = seenBoxes[box][digit];
    const hit = hitRow || hitCol || (!buggy && hitBox);

    const conflictCells = [];
    const badTypes = [];
    if (hitRow) {
      badTypes.push('同行');
      for (const [pr, pc] of (posOfDigit.row[`${row}_${digit}`] || [])) conflictCells.push([pr, pc]);
    }
    if (hitCol) {
      badTypes.push('同列');
      for (const [pr, pc] of (posOfDigit.col[`${col}_${digit}`] || [])) conflictCells.push([pr, pc]);
    }
    if (hitBox && (!buggy || !hitRow && !hitCol)) {
      if (hitBox) {
        if (!buggy) badTypes.push('同宫');
        for (const [pr, pc] of (posOfDigit.box[`${box}_${digit}`] || [])) conflictCells.push([pr, pc]);
      }
    }

    frames.push({
      graph: buildGraph({ row, col, conflictCells, badTypes }),
      rows: buildRowsBitmaps(row, col, box, digit, hitRow, hitCol, hitBox),
      vars: { row, col, 字符: symbol, digit, box, 行占用: hitRow, 列占用: hitCol, 宫占用: hitBox },
      lines: hit ? [16, 17, 18] : [14, 15, 16, 17, 20, 21, 22],
      caption: hit
        ? `(${row}, ${col}) = ${symbol}：检查命中冲突（行=${hitRow}，列=${hitCol}，宫=${hitBox}）→ 返回 false`
        : `(${row}, ${col}) = ${symbol}：行=${hitRow}、列=${hitCol}` + (buggy ? `（错法未查宫，宫表实际=${hitBox}）` : `、宫=${hitBox}`) + ' 均未冲突，登记为已出现',
      title: hit
        ? `(${row},${col}) 的 ${symbol} 触发${badTypes.join(' + ')}重复，判定数独无效`
        : (buggy && hitBox ? `错法漏查宫表：(${row},${col}) 与宫内已有 ${symbol} 重复却放行` : `(${row},${col}) 填入/检查 ${symbol}，三张表对应位都是 0`),
      text: hit
        ? (badTypes.length
            ? `当前数字 ${symbol} 的 digit = ${digit}。下方橙虚线框圈出的位置 ${digit + 1} 在对应占用表里已经是 1，说明前面已在${badTypes.join('、')}方向出现过 ${symbol}（红底格即已出现位置）。三个 || 条件有一个为真，第 18 行立即 return false。`
            : '')
        : (buggy && hitBox
            ? `注意看「宫表」第 ${digit + 1} 格（数字 ${digit + 1}）明明是 1——当前宫号 box=${box} 之前已经见过 ${symbol}，但红格所在的先前位置与当前格不在同一行也不在同一列。错法第 17 行删掉了 boxes[box][digit]，所以 || 结果全为 false，错误地继续执行。`
            : `点号 . 不占位也不检查。这个数字通过${buggy ? '行、列两张表' : '行、列、宫三张表'}检查后，把 rows[${row}][${digit}]、cols[${col}][${digit}]${buggy ? '设为 true（boxes 没查但也顺手登记）' : '、boxes[' + box + '][' + digit + '] 都设为 true'}，供后面的格子查询。`),
      tone: hit ? 'warn' : (buggy && hitBox ? 'warn' : 'info')
    });

    lastRow = row; lastCol = col; lastDigit = digit; lastBox = box;
    lastConflictCells = conflictCells; lastBadTypes = badTypes;
    lastFlags = { hitRow, hitCol, hitBox };

    if (hit) {
      ans = false;
      stopped = true;
      break outer;
    }
    // 与 C++ 一致：登记三张表
    seenRows[row][digit] = true;
    seenCols[col][digit] = true;
    seenBoxes[box][digit] = true;
    if (!posOfDigit.row[`${row}_${digit}`]) posOfDigit.row[`${row}_${digit}`] = [];
    posOfDigit.row[`${row}_${digit}`].push([row, col]);
    if (!posOfDigit.col[`${col}_${digit}`]) posOfDigit.col[`${col}_${digit}`] = [];
    posOfDigit.col[`${col}_${digit}`].push([row, col]);
    if (!posOfDigit.box[`${box}_${digit}`]) posOfDigit.box[`${box}_${digit}`] = [];
    posOfDigit.box[`${box}_${digit}`].push([row, col]);
  }
}

const same = ans === bruteValid;
frames.push({
  graph: buildGraph({
    row: lastRow, col: lastCol, conflictCells: lastConflictCells, doneAll: ans, stopEarly: !ans
  }),
  rows: lastDigit >= 0
    ? buildRowsBitmaps(lastRow, lastCol, lastBox, lastDigit, lastFlags.hitRow, lastFlags.hitCol, lastFlags.hitBox)
    : buildRowsBitmaps(0, 0, 0, -1, false, false, false),
  vars: { 返回结果: String(ans), 正确答案: String(bruteValid), 是否一致: same ? '一致' : '不一致' },
  lines: ans ? [25] : [18],
  caption: `${ans ? '扫描完全部 81 格未发现重复，返回 true' : '第 18 行提前返回 false'} · 答案JSON：${JSON.stringify(ans)}`,
  title: buggy
    ? (ans ? (ans === bruteValid ? `错法返回 true（本例恰好与正确结果 ${bruteValid} 相同）` : `错法漏查宫表，错误返回 true（正确应为 false）`) : `错法也检查出${lastBadTypes.join('、')}冲突，返回 false（与正确结果一致）`)
    : (ans ? '行、列、宫三张占用表全程无冲突，数独有效（true）' : '发现重复数字，数独无效（false）'),
  text: buggy
    ? (ans === bruteValid
        ? `本例错法返回 ${ans}，与暴力按行/列/宫集合判重的结果 ${bruteValid} 碰巧一致${ans ? '：因为本题只要求判断给定格是否冲突，即使漏查了宫表，本例恰好没有“只同宫不同行列”的重复数字' : '：冲突在同行或同列就已经被抓住了'}。切到「同宫斜角双 5」或「笔记手算」预设可看到错法漏放同宫重复。`
        : `错法只检查了 rows[row][digit] 和 cols[col][digit]，漏掉 boxes[box][digit]。本例的重复 ${s[lastRow * 9 + lastCol]} 分别位于 (${lastConflictCells[0] ? lastConflictCells[0][0] : '?'}, ${lastConflictCells[0] ? lastConflictCells[0][1] : '?'}) 与 (${lastRow}, ${lastCol})，它们同处宫 ${lastBox} 却不同行不同列，因此错法返回 true，而正确答案应为 false。`)
    : `暴力参考（按行/列/宫分别收集非点号字符并比较集合大小）结果同样是 ${bruteValid}。行、列、宫三种约束缺一不可：只查其中两种无法识别斜对角方向上的同宫重复。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入 9 行（用 / 分隔）或直接输入连续 81 个字符（. 或 1~9）');
let compact = '';
if (raw.includes('/') || raw.includes(';') || raw.includes('\n')) {
  const rows = raw.split(/[\/;\n]+/).map(s => s.replace(/[\s,，]+/g, '')).filter(s => s.length > 0);
  if (rows.length !== 9) throw new Error(`需要正好 9 行，当前解析出 ${rows.length} 行`);
  for (const r of rows) {
    if (r.length !== 9 || !/^[.1-9]+$/.test(r)) throw new Error(`每行需为 9 个 . 或 1~9 的字符，检查行：${r}`);
  }
  compact = rows.join('');
} else {
  compact = raw.replace(/[\s,，]+/g, '');
}
if (compact.length !== 81 || !/^[.1-9]{81}$/.test(compact)) {
  throw new Error(`数独盘面必须恰好包含 81 个字符（. 或 1~9），当前为 ${compact.length} 个`);
}
return compact;
"""

_note_s1 = "5..7....." + "..5......" + "." * 63
_box_diag = "5........" + "........." + "..5......" + "." * 54
_leet_valid = (
    "53..7...." "6..195..." ".98....6."
    "8...6...3" "4..8.3..1" "7...2...6"
    ".6....28." "...419..5" "....8..79"
)
_row_9 = "9.......9" + "." * 72

SPEC = {
    "id": "36",
    "title": "力扣 36 有效的数独（行、列、宫三张占用表）",
    "mode_label": "写法对比：",
    "input_label": "选数独盘面：",
    "custom_placeholder": "自定义：9 行用 / 分隔（如 53..7.... / 6..195... / …），或直接 81 个字符（. 表示空）",
    "modes": [
        {"key": "main", "label": "与提交版一致：行 + 列 + 宫三张表都查", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只查行和列、漏查宫表", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算：同宫不同行列双 5（正 false 错 true）", "input": _note_s1, "customText": "5..7..... / ..5...... / ......... / ......... / ......... / ......... / ......... / ......... / ........."},
        {"label": "同宫斜角双 5 (0,0)/(2,2)（正 false 错 true）", "input": _box_diag, "customText": "5........ / ......... / ..5...... / ......... / ......... / ......... / ......... / ......... / ........."},
        {"label": "力扣官方有效盘面（正 true 错 true）", "input": _leet_valid, "customText": "53..7.... / 6..195... / .98....6. / 8...6...3 / 4..8.3..1 / 7...2...6 / .6....28. / ...419..5 / ....8..79"},
        {"label": "同行两端双 9（正 false 错 false）", "input": _row_9, "customText": "9.......9 / ......... / ......... / ......... / ......... / ......... / ......... / ......... / ........."},
        {"label": "全部点号空盘（正 true 错 true）", "input": "." * 81, "customText": " / ".join(["........."] * 9)},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
