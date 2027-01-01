from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/62.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "for (int col = 1; col < n; ++col) {",
    "for (int col = n - 1; col >= 1; --col) {",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：正在计算的路径条数位置 ways[col]"},
    {"type": "outline", "color": "blue", "text": "蓝框格：左邻来源 ways[col-1]（正解已更新为本行新值）"},
    {"type": "fill", "color": "green", "text": "绿底格：已写入当前行或已确定的格子"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：正在计算的 ways[col]"},
    {"type": "fill", "color": "rose", "text": "错法从右往左更新：ways[col-1] 还是上一行的旧值，左邻新值没被用上"},
    {"type": "fill", "color": "green", "text": "绿底格：ways 数组当前内容"},
]

GENERATOR_JS = r"""
const m = Number(input.m), n = Number(input.n);
const buggy = modeKey === 'buggy';
const frames = [];

// 独立参考解：组合数 C(m+n-2, m-1)
const fact = (k) => { let r = 1; for (let i = 2; i <= k; i++) r *= i; return r; };
const refAns = fact(m + n - 2) / (fact(m - 1) * fact(n - 1));

// 二维完整表（仅用于可视化对照，算法本身只存 ways）
const grid2d = Array.from({ length: m }, (_, r) => Array.from({ length: n }, (_, c) => (r === 0 || c === 0 ? 1 : null)));
const ways = new Array(n).fill(1);
let gridCurR = -1, gridCurC = -1, wCur = -1, wLeft = -1, badWrite = false;

const makeRows = (opt = {}) => {
  const rows = [];
  for (let r = 0; r < m; r++) {
    const cells = grid2d[r].map((v, c) => {
      let cls = '';
      if (v !== null) cls = 'dim';
      if (r === gridCurR && c === gridCurC) cls = badWrite ? 'warn' : 'compare';
      return { v: v === null ? '·' : v, cls };
    });
    const ptrs = (r === gridCurR && gridCurC >= 0 && gridCurC < n)
      ? [{ idx: gridCurC, label: `col=${gridCurC}`, pos: 'top', color: 'orange' }] : [];
    rows.push({ label: `第${r}行`, cells, pointers: ptrs, boxes: [] });
  }
  const wCells = ways.map((v, i) => {
    let cls = 'answer';
    if (i === wLeft) cls = 'active';
    if (i === wCur) cls = opt.badCell ? 'warn' : 'compare';
    return { v, cls };
  });
  const wPtrs = [];
  if (wCur >= 0 && wCur < n) wPtrs.push({ idx: wCur, label: `col=${wCur}`, pos: 'top', color: 'orange' });
  if (wLeft >= 0 && wLeft < n && wLeft !== wCur) wPtrs.push({ idx: wLeft, label: `左${wLeft}`, pos: 'bottom', color: 'blue' });
  rows.push({ label: 'ways', cells: wCells, pointers: wPtrs, boxes: [] });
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
  lines: [6],
  vars: { m, n, ways: '[' + ways.join(', ') + ']' },
  caption: `第 6 行 ways 初始化为长度 ${n} 的全 1 数组（第 0 行到每格都只有一路向右）`,
  title: '把二维 DP 表压成一行 ways[col]',
  text: `不同路径中，进入 (row, col) 的最后一步只能来自上方 (row-1, col) 或左方 (row, col-1)。若不压缩，第 row 行第 col 列 = 上一行 ways[col] + 本行 ways[col-1]。注意两个来源的时间状态不同：ways[col] 是「上一行留下的旧值」（上方），ways[col-1] 如果已经算过本行，就是「本行的新值」（左方）。`,
});

for (let row = 1; row < m; row++) {
  gridCurR = row; gridCurC = 0; wCur = -1; wLeft = -1; badWrite = false;
  pushF({
    lines: [7, 8],
    vars: { row, 第0列: `ways[0] = ${ways[0]} 保持不变（只能一路向下）` },
    caption: `进入第 row = ${row} 行：第 0 列只能一路向下走来，ways[0] 保持 ${ways[0]}`,
    title: `开始更新第 ${row} 行（首列 ways[0] = ${ways[0]} 不用改）`,
    text: `首列每个格子正上方也只有一条竖直通道，路径条数恒为 1。内层从 col = 1 开始更新其余格子。上方二维表的第 0 行是当前真实网格的走法参考，下方 ways 是代码里唯一真正保存的一维数组。`,
  });

  const cols = [];
  if (buggy) { for (let c = n - 1; c >= 1; c--) cols.push(c); }
  else { for (let c = 1; c < n; c++) cols.push(c); }

  for (const col of cols) {
    gridCurC = col; wCur = col; wLeft = col - 1;
    const aboveOld = ways[col];
    const leftVal = ways[col - 1];
    // 正解中 leftVal 是本行新值（除 col-1=0 本来就是新值外）；错法右往左时 leftVal 是上一行旧值
    ways[col] = aboveOld + leftVal;
    grid2d[row][col] = buggy ? ways[col] : (aboveOld + leftVal);
    const correctGridVal = refCell(m, n, row, col);
    if (buggy && ways[col] !== correctGridVal) badWrite = true;
    else badWrite = false;

    const staleLeft = buggy; // 错法右往左，col-1 本轮尚未更新
    pushF({
      badCell: buggy && ways[col] !== correctGridVal,
      lines: [9],
      vars: {
        row, col,
        'ways[col] 上方旧值': aboveOld,
        ['ways[' + (col - 1) + '] ' + (staleLeft ? '旧左邻(未更新)' : '左邻(本行新值)')]: leftVal,
        写入结果: ways[col],
      },
      caption: buggy
        ? `错法 col=${col}：ways[${col}] += ways[${col - 1}] → ${aboveOld} + ${leftVal} = ${ways[col]}（注意 ways[${col - 1}]=${leftVal} 还是第 ${row - 1} 行的旧值！）`
        : `正解 col=${col}：ways[${col}] += ways[${col - 1}] → ${aboveOld}（上方旧值）+ ${leftVal}（左方本行新值）= ${ways[col]}`,
      title: buggy
        ? `错法右往左：左邻 ways[${col - 1}] 还没更新，读到的是上一行旧值 ${leftVal}`
        : `正解左往右：上方 ${aboveOld} + 左方新值 ${leftVal} = ${ways[col]}`,
      text: buggy
        ? `错法把内层改成 col 从 n−1 递减到 1。在更新 ways[${col}] 时，它左边的 ways[${col - 1}] 本轮还没轮到，数组里存的还是第 ${row - 1} 行的旧结果 ${leftVal}（而不是第 ${row} 行 col−1 格的新路径数）。因此「从左方走来」的那部分路径被漏掉了。对比上方二维参考格：真正的路径数应是 ${correctGridVal}。`
        : `ways[${col}] 旧值 ${aboveOld} 就是上一行同列的结果（上方来源）；ways[${col - 1}] = ${leftVal} 在本轮更早的迭代里已经更新成第 ${row} 行的新值（左方来源）。两者相加 ${aboveOld} + ${leftVal} = ${ways[col]}，恰好等价于二维表的递推式，同时旧 ways[${col}] 已被消费完可以覆盖。`,
      tone: buggy && ways[col] !== correctGridVal ? 'warn' : 'info',
    });
  }
}

function refCell(mm, nn, r, c) {
  const f = (k) => { let x = 1; for (let i = 2; i <= k; i++) x *= i; return x; };
  return f(r + c) / (f(r) * f(c));
}

const ans = ways[n - 1];
const wrong = buggy && ans !== refAns;
gridCurR = m - 1; gridCurC = n - 1; wCur = n - 1; wLeft = -1; badWrite = false;
pushF({
  badCell: wrong, optAns: true,
  lines: [12],
  vars: buggy ? { 错法返回: ans, 正确答案: refAns, 最终ways: '[' + ways.join(', ') + ']' } : { 返回: ans, 最终ways: '[' + ways.join(', ') + ']' },
  caption: `第 12 行 return ways.back() = ways[${n - 1}] = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，正确答案是 ${refAns}` : `返回 ways.back() = ${ans}`,
  text: wrong
    ? `因为内层从右往左更新，每一行都拿不到「左方本行已更新格」的新路径数，只能一直加左邻的旧值。以 m=${m}, n=${n} 为例，最后一格真实路径数应为组合数 C(${m + n - 2}, ${m - 1}) = ${refAns}，而错法只算出 ${ans}。改成从左往右（col 从 1 递增到 n−1）即可让 ways[col−1] 恰好存着左方新值。`
    : (buggy
      ? `本例网格为 ${m}×${n}，错法结果与正确答案 ${refAns} 碰巧一致（例如只有 1 行或 1 列时内层几乎不触发分支差异，或路径数全为 1 时怎么加都一样）。试试 2 行 3 列或 3 行 4 列即可看到分歧。`
      : `从左往右遍历保证了「左边是新值、右边和自己是旧值」，一维数组 ways 就能无损替代整张二维表，O(n) 空间得到正确答案 ${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim().toLowerCase();
const mMatch = t.match(/^(\d+)\s*(?:\s|x|\*|,)\s*(\d+)$/);
if (!mMatch) throw new Error('请按 “行数 列数” 或 “行数x列数” 输入，例如 2 3 或 2x3');
const m = Number(mMatch[1]), n = Number(mMatch[2]);
if (m < 1 || m > 8 || n < 1 || n > 8) throw new Error('行数 m 和列数 n 都需在 1~8 之间，便于二维表逐格展示');
if (m * n > 36) throw new Error('格子总数 m×n 请不超过 36（当前 ' + (m * n) + '），以控制动画帧数');
return { m, n };
"""

SPEC = {
    "id": "62",
    "title": "力扣 62 不同路径（二维 DP 压成一维数组的更新顺序）",
    "input_label": "选网格尺寸 m×n：",
    "mode_label": "写法对比：",
    "custom_placeholder": "行数 列数（1~8 且 m×n≤36），如 2 3",
    "modes": [
        {"key": "main", "label": "与提交版一致：内层 col 从左往右 1 → n−1", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：内层 col 从右往左 n−1 → 1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 2×3（正 3 错 2）", "input": {"m": 2, "n": 3}, "customText": "2 3"},
        {"label": "笔记自测 3×4（正 10 错 4）", "input": {"m": 3, "n": 4}, "customText": "3 4"},
        {"label": "3×3（正 6 错 4）", "input": {"m": 3, "n": 3}, "customText": "3 3"},
        {"label": "4×3（正 10 错 7）", "input": {"m": 4, "n": 3}, "customText": "4 3"},
        {"label": "1×1（碰巧一致：正错同 1）", "input": {"m": 1, "n": 1}, "customText": "1 1"},
        {"label": "6×1 单列（碰巧一致：正错同 1）", "input": {"m": 6, "n": 1}, "customText": "6 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
