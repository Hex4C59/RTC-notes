from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/118.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("col < row;", "col <= row;")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在计算的 line[col]，或正在读取的来源格"},
    {"type": "fill", "color": "green", "text": "绿底格：已经确定并写入三角形 triangle 的格子"},
    {"type": "badge", "color": "blue", "text": "顶部指针 row / col：外层行号与内层列号（均为 0 起始）"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在计算的 line[col]"},
    {"type": "fill", "color": "rose", "text": "错法：col == row 时读上一行 triangle[row-1][row]，越过行尾越界"},
    {"type": "badge", "color": "blue", "text": "顶部指针 row / col：外层行号与内层列号"},
]

GENERATOR_JS = r"""
const numRows = input;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立参考解：用二项式系数递推 第 row 行第 col 项 = C(row, col)
const refTriangle = (nr) => {
  const out = [];
  for (let r = 0; r < nr; r++) {
    const line = [1];
    let val = 1;
    for (let c = 1; c <= r; c++) {
      val = val * (r - c + 1) / c;
      line.push(val);
    }
    out.push(line);
  }
  return out;
};
const correctTri = refTriangle(numRows);

const triangle = [];
let curRow = -1, curCol = -1, lineNow = null, oobNow = false;

const makeRows = (opt = {}) => {
  const rows = [];
  const maxCols = Math.min(numRows, opt.compact ? 10 : numRows);
  // 左侧放完整已生成的行（最多显示最近 7 行 + 当前行），避免 30 行过高
  const startR = Math.max(0, triangle.length - (opt.allRows ? 8 : 6));
  for (let r = startR; r < triangle.length; r++) {
    const isCur = r === curRow;
    const srcR = isCur ? -1 : (opt.srcRow === r ? r : -1);
    const cells = [];
    for (let c = 0; c < triangle[r].length; c++) {
      let cls = 'answer';
      if (srcR === r && opt.srcCols && opt.srcCols.includes(c)) cls = 'compare';
      if (buggy && oobNow && r === curRow - 1 && c === curCol) cls = 'warn';
      cells.push({ v: triangle[r][c], cls });
    }
    rows.push({ label: `第${r + 1}行`, cells, pointers: [], boxes: [] });
  }
  if (lineNow) {
    const cells = lineNow.map((v, c) => {
      let cls = '';
      if (c === curCol) cls = buggy && oobNow ? 'warn' : 'written';
      else if (v !== null && v !== undefined) cls = 'active';
      else cls = 'placeholder';
      return { v: v === null || v === undefined ? '?' : v, cls, hideIndex: c !== curCol };
    });
    const ptrs = curCol >= 0 ? [{ idx: curCol, label: `col=${curCol}`, pos: 'top', color: buggy && oobNow ? 'rose' : 'orange' }] : [];
    const boxes = [];
    if (opt.srcCols && curRow > 0) {
      for (const sc of opt.srcCols) {
        boxes.push({ from: sc - 1, to: sc - 1, color: 'blue' });
      }
    }
    rows.push({ label: '当前行', cells, pointers: ptrs, boxes: [] });
  }
  if (rows.length === 0) {
    rows.push({ label: '初始化', cells: [{ v: '待生成 ' + numRows + ' 行', cls: 'placeholder' }], pointers: [], boxes: [] });
  }
  return rows;
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines,
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  lines: [6],
  vars: { numRows, triangle: '空（[]）' },
  caption: `第 6 行创建空二维数组 triangle，准备逐行生成共 ${numRows} 行`,
  title: '建立空三角形表：后面的行复用前面行的结果',
  text: '第 r 行（从 0 开始）首尾都是 1，中间第 col 项等于上一行「左邻 col−1」加「正上方 col」。把已生成的行存在 triangle 里，新行直接查表，不用递归重算。',
});

for (let row = 0; row < numRows; row++) {
  curRow = row; curCol = -1; oobNow = false;
  lineNow = new Array(row + 1).fill(1);
  pushF({
    lines: [7, 8],
    vars: { row, 'line 初值': '[' + lineNow.join(', ') + ']' },
    caption: `第 7–8 行 row = ${row}：新建长度 ${row + 1} 的一维数组，全部先填 1`,
    title: `开始第 ${row + 1} 行：先铺满 1，保证首尾边界正确`,
    text: `第 ${row + 1} 行一共有 ${row + 1} 个位置（下标 0 到 ${row}）。首尾两端的 1 不需要计算，只有中间位置（1 ≤ col < row）需要用上一行相邻两数相加。` + (row === 0 ? '第 1 行没有上一行，内层循环自然不执行。' : ''),
  });

  // 与 C++ 严格对齐：正解 col < row；错法 col <= row
  const colEndExclusive = buggy ? row + 1 : row;
  for (let col = 1; col < colEndExclusive; col++) {
    curCol = col;
    oobNow = buggy && col === row;
    if (!oobNow) {
      const a = triangle[row - 1][col - 1];
      const b = triangle[row - 1][col];
      lineNow[col] = (a + b) | 0;
      pushF({
        srcRow: row - 1, srcCols: [col - 1, col],
        lines: [9, 10],
        vars: { row, col, '左邻上一行[col-1]': a, '正上方上一行[col]': b, ['line[' + col + ']']: lineNow[col] },
        caption: `第 10 行 line[${col}] = triangle[${row - 1}][${col - 1}] + triangle[${row - 1}][${col}] = ${a} + ${b} = ${lineNow[col]}`,
        title: `计算 line[${col}] = ${a} + ${b} = ${lineNow[col]}`,
        text: `当前格 col = ${col} 的两个来源都在第 ${row} 行（上一行）：下标 ${col - 1} 的 ${a} 和下标 ${col} 的 ${b}。两数相加写入当前行下标 ${col}。`,
      });
    } else {
      // col == row：越界读上一行下标 row（上一行只有 0..row-1 共 row 个元素）
      // 模拟护栏：真实 C++ 越界读是未定义行为，这里用 0 作为护栏读值让流程可复现
      const guardVal = 777; // 模拟越界读到的脏内存残留值（与 C++ 对拍护栏一致）
      const leftSrc = triangle[row - 1][col - 1];
      lineNow[col] = (leftSrc + guardVal) | 0; // 32 位 int 溢出回绕，与 C++ int 行为一致
      pushF({
        srcRow: row - 1, srcCols: [row - 1],
        lines: [9, 10],
        vars: { row, col, '上一行左邻': leftSrc, '上一行长度': row, '越界下标': `triangle[${row - 1}][${col}]`, 越界模拟脏值: guardVal, 写入结果: lineNow[col] },
        caption: `错法 col <= row：col=${col} 去读 triangle[${row - 1}][${col}]，但上一行只有下标 0..${row - 1}！越界 UB`,
        title: `错法越界：triangle[${row - 1}][${col}] 超出上一行末尾`,
        text: `内层条件写成 col <= row 后，右端列 col = row 也被当成“内部格”计算。可上一行只有 ${row} 个数（下标 0~${row - 1}），下标 ${col} 越界，属于 C++ 未定义行为（真实运行结果不可预测，可能崩溃或读到脏内存）。本动画与 C++ 对拍统一加安全护栏：越界读模拟为脏内存残留值 ${guardVal}，于是右端被改写成 ${leftSrc} + ${guardVal} = ${lineNow[col]}，不再是 1（真实 UB 下读到的值不可预测，也可能直接崩溃）。`,
        tone: 'warn',
      });
    }
  }

  curCol = -1; oobNow = false;
  triangle.push(lineNow.slice());
  pushF({
    lines: [12],
    vars: { row, 已生成行数: triangle.length, 当前行: '[' + lineNow.join(', ') + ']' },
    caption: `第 12 行 triangle.push_back(line)：第 ${row + 1} 行 [${lineNow.join(', ')}] 写入结果表`,
    title: `第 ${row + 1} 行完成并放入 triangle`,
    text: buggy
      ? `这一行是在内层 col <= row 下算出的 [${lineNow.join(', ')}]，后续行还会继续以它为来源累加误差。`
      : `把这一行加入结果。检查两个来源列号：col−1 与 col 都严格小于上一行长度 ${row}，没有越界。`,
    tone: buggy ? 'warn' : 'info',
  });
}

const ans = triangle.map(r => r.slice());
const refFlat = JSON.stringify(correctTri);
const ansFlat = JSON.stringify(ans);
const wrong = buggy && ansFlat !== refFlat;
// 末帧同时展示前几行摘要，避免帧过高
frames.push({
  rows: ans.slice(0, 6).map((r, idx) => ({
    label: `第${idx + 1}行`,
    cells: r.map((v, c) => ({ v, cls: buggy && c > 0 && c < r.length - 1 ? 'warn' : 'answer' })),
    pointers: [],
    boxes: [],
  })),
  lines: [14],
  vars: buggy ? { 错法行数: ans.length, 错法末行: '[' + ans[ans.length - 1].join(', ') + ']', 正确末行: '[' + correctTri[correctTri.length - 1].join(', ') + ']' } : { 行数: ans.length, 末行: '[' + ans[ans.length - 1].join(', ') + ']' },
  caption: `第 14 行返回共 ${ans.length} 行 · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法结果与正确杨辉三角不同` : `返回完整的 ${ans.length} 行杨辉三角`,
  text: wrong
    ? `错法把右端边界 1 也拿去重算，而且读了上一行不存在的列。错法末行是 [${ans[ans.length - 1].join(', ')}]，正确末行应为 [${correctTri[correctTri.length - 1].join(', ')}]。注：C++ 原代码这里是越界未定义行为（UB），真实运行值不可预测或崩溃；本演示与对拍统一用模拟残留值 777 复现越界后果。`
    : (buggy
      ? `numRows = ${numRows} 时内层循环最多 col = 1 < row 只出现在 row ≥ 2；若 numRows = 1 或 2 则内层根本不跑，错法碰巧与正确结果一致。`
      : `每行首尾固定为 1，中间各格只读上一行相邻两数。行和满足每行是上一行的 2 倍（第 ${numRows} 行和为 ${ans[ans.length - 1].reduce((a, b) => a + b, 0)} = 2^${numRows - 1}），可交叉验证。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!/^\d+$/.test(t)) throw new Error('行数 numRows 必须是正整数，例如 5');
const n = Number(t);
if (n < 1 || n > 30) throw new Error('行数 numRows 需在 1~30 之间（题目约束 1 <= numRows <= 30）');
return n;
"""

SPEC = {
    "id": "118",
    "title": "力扣 118 杨辉三角（二维表逐行复用上一行）",
    "input_label": "选行数 numRows：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~30 的整数，如 5",
    "modes": [
        {"key": "main", "label": "与提交版一致：内层 col < row（边界保留 1）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：内层 col <= row（越界读上一行）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记自测 numRows=5（第5行 1 4 6 4 1，错法越界）", "input": 5, "customText": "5"},
        {"label": "numRows=1（只有 [1]，错法碰巧一致）", "input": 1, "customText": "1"},
        {"label": "numRows=2（[1],[1,1]，错法 col=1 越界）", "input": 2, "customText": "2"},
        {"label": "numRows=3（错法第3行右端变 778）", "input": 3, "customText": "3"},
        {"label": "numRows=6（错法右端全被污染）", "input": 6, "customText": "6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
