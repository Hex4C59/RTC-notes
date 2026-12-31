from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/289.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "neighbors += board[r][c] & 1;",
    "neighbors += board[r][c];",
    1
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "neighbors += board[r][c];" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "purple", "text": "紫底数字 2 或 3：已写好下一轮状态的临时值（低位仍是旧值：2=暗→亮，3=亮→亮）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：当前中心格周围被检查的 8 邻域格子；绿底（答案绿）为存活格，普通白底为暗格"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前处理的中心格（下轮不亮或刚置 0/1）；绿框为下轮存活；下方「邻域」行显示读到的原始数值，绿格为计入邻居的亮格"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "purple", "text": "紫底 2 / 3：已写入的临时值，本来用 & 1 只取最低位就不会影响邻居计数"},
    {"type": "fill", "color": "rose", "text": "红底格：值 ≥2 的邻居（2 或 3）被错法不加 & 1 直接相加，多贡献了邻居数（下方「邻域」行红格同理）"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前中心格；若错法因此得出错误的存活/死亡结论，中心格标红，正确邻居数写在右侧说明里"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const R = input.length, C = input[0].length;
const origBoard = input.map(r => r.slice());
let board = input.map(r => r.slice());
const visited = new Set();
const frames = [];

// 独立暴力参考解：基于最初快照 origBoard 同步计算下一轮每个格子的状态
const trueNext = Array.from({ length: R }, (_, r) => Array.from({ length: C }, (_, c) => {
  let nb = 0;
  for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
    const rr = r + dr, cc = c + dc;
    if (rr < 0 || rr >= R || cc < 0 || cc >= C || (dr === 0 && dc === 0)) continue;
    nb += origBoard[rr][cc];
  }
  const alive = origBoard[r][c] === 1;
  return (nb === 3 || (alive && nb === 2)) ? 1 : 0;
}));
const bruteFinal = trueNext.map(r => r.slice());

const cell = 52, gap = 8, x0 = 44, y0 = 56;
const colX = c => x0 + c * (cell + gap) + cell / 2;
const rowY = r => y0 + r * (cell + gap) + cell / 2;
const gridW = C * cell + (C - 1) * gap;
const gridH = R * cell + (R - 1) * gap;

const buildGraph = (opt = {}) => {
  const { center = null, nbMap = {}, nbBadSet = new Set(), centerCls = '', donePass2 = false } = opt;
  const nodes = [];
  for (let r = 0; r < R; r++) {
    for (let c = 0; c < C; c++) {
      const k = r + '_' + c;
      const v = board[r][c];
      let cls = v === 1 ? 'answer' : (v >= 2 ? 'written' : '');
      if (nbMap[k] === 1) cls = 'active';
      if (nbBadSet.has(k)) cls = 'warn';
      if (center && center[0] === r && center[1] === c) cls = centerCls;
      const isVisitedTemp = !donePass2 && visited.has(k);
      nodes.push({
        id: `b_${r}_${c}`,
        x: colX(c), y: rowY(r),
        w: cell, h: 54, rx: 8,
        cls,
        label: String(v),
        fontSize: 17,
        sub: isVisitedTemp ? (v >= 2 ? '次态亮' : '次态暗') : ''
      });
    }
  }
  return { width: Math.ceil(x0 * 2 + gridW + 10), height: Math.ceil(y0 + gridH + 34), nodes, edges: [] };
};

const buildNbRow = (row, col, nbInfo) => {
  // 3×3 顺序：左上→右下共 9 格
  const cells = [];
  let idx = 0;
  for (let r = row - 1; r <= row + 1; r++) {
    for (let c = col - 1; c <= col + 1; c++) {
      if (r === row && c === col) {
        cells.push({ v: '中', cls: 'compare' });
      } else if (r < 0 || r >= R || c < 0 || c >= C) {
        cells.push({ v: '×', cls: 'dim' });
      } else {
        const info = nbInfo.find(n => n.r === r && n.c === c);
        const val = info ? info.val : 0;
        let cls = 'placeholder';
        if (buggy && val >= 2) cls = 'warn';
        else if (val & 1) cls = 'answer';
        cells.push({ v: val, cls, hideIndex: true });
      }
      if (cells[cells.length - 1]) cells[cells.length - 1].hideIndex = true;
      idx++;
    }
  }
  return [{ label: '邻域', cells, pointers: [], boxes: [] }];
};

frames.push({
  graph: buildGraph({ donePass2: false }),
  rows: [{ label: '邻域', cells: Array.from({ length: 9 }, (_, i) => ({ v: i === 4 ? '中' : '·', cls: i === 4 ? 'compare' : 'placeholder', hideIndex: true })), pointers: [], boxes: [] }],
  vars: { rows: R, cols: C, 编码说明: '0暗→暗 1亮→暗 2暗→亮 3亮→亮' },
  lines: [7, 8],
  caption: '初始棋盘每格为 0 或 1。第一趟只在「第二位」暂存下一轮状态，最低位保持旧值不动',
  title: '用一个整数的两个二进制位同时存旧值和新值',
  text: '格子里原来只存 0 或 1。若要标记「下一轮要亮」，就执行 |= 2（加上 2），于是旧值 0 变 2（二进制 10）、旧值 1 变 3（二进制 11）。之后读邻居时用 & 1 只取最低位，就能把临时高位 2 完全忽略掉，等所有格子都算完再统一 >>= 1。',
  tone: 'info'
});

for (let row = 0; row < R; row++) {
  for (let col = 0; col < C; col++) {
    const nbInfo = [];
    let neighbors = 0;
    let trueNeighbors = 0;
    for (let r = row - 1; r <= row + 1; r++) {
      for (let c = col - 1; c <= col + 1; c++) {
        if (r < 0 || r >= R || c < 0 || c >= C) continue;
        if (r === row && c === col) continue;
        const val = board[r][c];
        const add = buggy ? val : (val & 1);
        neighbors += add;
        trueNeighbors += origBoard[r][c];
        nbInfo.push({ r, c, val, add });
      }
    }
    const alive = board[row][col] === 1;
    const willLive = neighbors === 3 || (alive && neighbors === 2);
    const trueWillLive = trueNext[row][col] === 1;
    if (willLive) board[row][col] |= 2;
    visited.add(row + '_' + col);

    const nbMap = {}, nbBadSet = new Set();
    for (const n of nbInfo) {
      nbMap[n.r + '_' + n.c] = 1;
      if (buggy && n.val >= 2) nbBadSet.add(n.r + '_' + n.c);
    }
    const wrongDecision = willLive !== trueWillLive || neighbors !== trueNeighbors;
    const centerCls = wrongDecision && buggy ? 'warn' : (willLive ? 'answer' : 'compare');
    const badNb = nbInfo.filter(n => n.val >= 2);

    frames.push({
      graph: buildGraph({ center: [row, col], nbMap, nbBadSet, centerCls, donePass2: false }),
      rows: buildNbRow(row, col, nbInfo),
      vars: { row, col, neighbors, 正确邻居数: trueNeighbors, alive, 当前临时值: board[row][col] },
      lines: willLive ? [11, 16, 19, 20, 21] : [11, 14, 15, 16, 19, 20],
      caption: `中心 (${row},${col}) 原值=${alive ? 1 : 0}，数得 neighbors = ${neighbors}${buggy && neighbors !== trueNeighbors ? `（正确旧邻居应为 ${trueNeighbors}）` : ''} → ${willLive ? '|= 2（下一轮亮，格子暂存为 ' + board[row][col] + '）' : '不写第二位（下一轮暗，格子保持 ' + board[row][col] + '）'}`,
      title: wrongDecision && buggy
        ? `中心 (${row},${col}) 被临时值带偏：错数出 ${neighbors} 个邻居（实际旧邻居 ${trueNeighbors} 个）`
        : `处理 (${row},${col})：旧值 ${alive ? 1 : 0}、旧亮邻居 ${neighbors} 个 → ${willLive ? '下一轮亮' : '下一轮暗'}`,
      text: badNb.length
        ? (buggy
            ? `注意标红的邻居格：它们当前的数值是 ${badNb.map(n => `(${n.r},${n.c})=${n.val}`).join('、')}——这些 2 或 3 是左上角先算好的格子刚写入的「下一轮新状态」，原本代表旧图是暗（2）或亮（3）。正解用 board[r][c] & 1 会把 2 算成 0、把 3 算成 1；错法直接相加却给 2 加了 2、给 3 加了 3，于是多算了 ${nbInfo.reduce((s, n) => s + (n.val >= 2 ? n.val - (n.val & 1) : 0), 0)} 个虚假邻居！`
            : `周围已经有格子写成了临时值 ${badNb.map(n => `${n.val}`).join('、')}（紫底），但下方「邻域」行里只有 ${nbInfo.filter(n => n.val & 1).length} 个格子按最低位 & 1 被算作亮邻居（绿格），其余临时高位完全被忽略，neighbors = ${neighbors} 依然准确。`)
        : `当前中心周围的 8 邻域都还没写过临时高位（或本来就都是 0/1），所以错法在这一格碰巧也数对了邻居数 ${neighbors}。「邻域」行里「中」是中心自身（跳过）、「×」是越界位置（跳过）。`,
      tone: wrongDecision && buggy ? 'warn' : 'info'
    });
  }
}

// 第二趟：统一右移一位
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) board[r][c] >>= 1;

frames.push({
  graph: buildGraph({ donePass2: true }),
  rows: [{ label: '下一轮', cells: board.flat().map(v => ({ v, cls: v === 1 ? 'answer' : '' })), pointers: [], boxes: [] }],
  vars: { 操作: '全部格子统一 cell >>= 1' },
  lines: [25, 26, 27],
  caption: `两趟完成：所有临时值统一右移一位 >> 1，高位落到最低位，临时棋盘变成 ${board.map(r => r.join('')).join(' / ')}`,
  title: '统一右移 >>= 1：把暂存在第二位的下一轮状态搬回最低位',
  text: '必须等第一趟全部算完才能右移！右移后：0→0、1→0、2→1、3→1，旧的低位 1 被移出丢掉，只留下之前存好的下一轮状态。下方一行把矩阵按行展开显示新值。',
  tone: 'info'
});

const same = JSON.stringify(board) === JSON.stringify(bruteFinal);
frames.push({
  graph: buildGraph({ donePass2: true }),
  rows: [{ label: '结果', cells: (() => { const bf = bruteFinal.flat(); return board.flat().map((v, i) => ({ v, cls: (buggy && v !== bf[i]) ? 'warn' : (v === 1 ? 'answer' : '') })); })(), pointers: [], boxes: [] }],
  vars: { 正解矩阵: bruteFinal.map(r => r.join('')).join(' / '), 当前矩阵: board.map(r => r.join('')).join(' / ') },
  lines: [29],
  caption: `生命游戏下一轮结果：${board.map(r => r.join(' ')).join(' / ')} · 答案JSON：${JSON.stringify(board)}`,
  title: buggy
    ? (same ? `错法本例碰巧得到正确结果 ${board.map(r => r.join('')).join(' / ')}` : `错法下一轮与正解不同：错得 ${board.map(r => r.join('')).join(' / ')}，正解 ${bruteFinal.map(r => r.join('')).join(' / ')}`)
    : `同步更新完成：${board.map(r => r.join('')).join(' / ')}`,
  text: buggy
    ? (same
        ? '本例所有中心在读取邻居时，周围尚未出现干扰其计数的临时高位（或数值碰巧等价），因此错法结果与正解一致。切到「000/111/000 横条」或「11/11 方块」看典型偏差。'
        : '错法把 neighbors += board[r][c] & 1 改成了不加掩码的直接相加。先处理的格子写入的临时值 2 和 3 被后面的格子当成 2 个和 3 个亮邻居读进去，破坏了「所有格子同时基于同一张旧棋盘演化」的规则。独立暴力参考解按原棋盘逐格重数 8 邻居得到正解。')
    : '每个格子只在自己的第二位写一次下一轮状态，读邻居始终用 & 1 取原值，因此空间复杂度 O(1)、时间 O(mn)，与另开一张新棋盘暴力同步计算的结果完全相同。',
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const parts = String(text || '').split(/[\/;\n]+/).map(s => s.trim()).filter(s => s.length > 0);
if (!parts.length) throw new Error('请输入棋盘，行用 / 分隔，例如 000 / 111 / 000 或 0 0 0 / 1 1 1 / 0 0 0');
if (parts.length > 4) throw new Error('行数请控制在 1~4 行，便于逐格演示');
const board = parts.map(p => {
  const compact = p.replace(/\s+/g, '');
  let arr;
  if (/^[01]{1,5}$/.test(compact)) {
    arr = compact.split('').map(Number);
  } else {
    const nums = p.split(/[\s,，]+/).filter(Boolean).map(Number);
    if (!nums.length || nums.some(x => x !== 0 && x !== 1)) throw new Error(`每格只能是 0 或 1：检查「${p}」`);
    arr = nums;
  }
  return arr;
});
const C = board[0].length;
if (C < 1 || C > 5) throw new Error('列数请控制在 1~5 列');
for (const r of board) if (r.length !== C) throw new Error('每一行列数必须相同');
return board;
"""

SPEC = {
    "id": "289",
    "title": "力扣 289 生命游戏（原位两位编码 & 1 / |= 2 / >>= 1）",
    "mode_label": "写法对比：",
    "input_label": "选棋盘：",
    "custom_placeholder": "自定义：1 或 0，行用 / 分隔（如 000 / 111 / 000，1~4 行、1~5 列）",
    "modes": [
        {"key": "main", "label": "与提交版一致：neighbors += board[r][c] & 1", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：neighbors += board[r][c]（不取最低位）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "横条 000/111/000（正 010/010/010 错 010/101/000）", "input": [[0, 0, 0], [1, 1, 1], [0, 0, 0]], "customText": "000 / 111 / 000"},
        {"label": "方块 11/11（正 11/11 错 10/00）", "input": [[1, 1], [1, 1]], "customText": "11 / 11"},
        {"label": "单行 111（正 010 错 011）", "input": [[1, 1, 1]], "customText": "111"},
        {"label": "滑翔机前奏（正错结果不同）", "input": [[0, 1, 0], [0, 0, 1], [1, 1, 1]], "customText": "010 / 001 / 111"},
        {"label": "孤立点 1（正 0 错碰巧 0）", "input": [[1]], "customText": "1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
