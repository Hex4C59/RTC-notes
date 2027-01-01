"""力扣 130 被围绕的区域 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/130.hpp").read_text(encoding="utf-8").strip()
# 错法模型：只标边缘、不从边缘 BFS 扩散 → 内部 O 全变 X（对应笔记错法「把每个不在边缘的 O 直接改成 X」）
CODE_BUGGY = CODE_MAIN.replace("while (!pending.empty()) {", "while (false && !pending.empty()) {")
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "已标 # 的安全格（能连到边缘的 O）"},
    {"type": "fill", "color": "blue", "text": "刚从队列取出的安全格"},
    {"type": "outline", "color": "orange", "text": "橙圈 = 本次正在检查的邻居"},
    {"type": "fill", "color": "rose", "text": "仍是 O 的格子（待判定，未被保护）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "只标了边缘上的 O（内部扩散被跳过）"},
    {"type": "fill", "color": "rose", "text": "内部 O 没有任何保护，最后全变 X"},
]

CASES = [
    {"label": '官方例1（正 O 保留 2 个 / 错同：全图 O 都靠底边左列通道）', "input": {"board": ["XXXX", "XOOX", "XXOX", "XOXX"]}, "customText": "XXXX ; XOOX ; XXOX ; XOXX"},
    {"label": '3×3 孤立中心 O（正 X / 错 X：不碰边本来就不保留）', "input": {"board": ["XXX", "XOX", "XXX"]}, "customText": "XXX ; XOX ; XXX"},
    {"label": '单行 XOOX（正不变 / 错不变：O 本身就在边缘）', "input": {"board": ["XOOX"]}, "customText": "XOOX"},
    {"label": '斜向对角 O 链（正保留 (1,1)(2,2) / 错误杀成 X）', "input": {"board": ["XXXX", "XOXX", "XXOX", "XXOX"]}, "customText": "XXXX ; XOXX ; XXOX ; XXOX"},
    {"label": '多条通边弯通道（正保留大片连通 O / 错只留边缘格）', "input": {"board": ["XXOXX", "XOXOX", "XOOXX", "XXXOX", "XXOXX"]}, "customText": "XXOXX ; XOXOX ; XOOXX ; XXXOX ; XXOXX"},
]

GENERATOR_JS = r"""
const init = input.board.map(s => s.split(''));
const b = input.board.map(s => s.split(''));
const R = b.length, C = b[0].length;
const buggy = modeKey === 'buggy';
const pending = [];
const frames = [];
const skipBfs = buggy;

const makeRows = (opts = {}) => {
  const rows = [];
  for (let r = 0; r < R; r++) {
    const cells = [];
    const ptrs = [];
    for (let c = 0; c < C; c++) {
      const k = r + ',' + c;
      const ch = b[r][c];
      let cls = ch === 'X' ? 'dim' : (ch === '#' ? 'answer' : 'compare');
      if (opts.final) cls = ch === 'O' ? 'answer' : 'dim';
      if (opts.pop && opts.pop[0] === r && opts.pop[1] === c) cls = 'active';
      const ring = (opts.rings && opts.rings[k]) || '';
      cells.push({ v: ch, cls, ring });
    }
    if (opts.pop && opts.pop[0] === r) ptrs.push({ idx: opts.pop[1], label: '出队', pos: 'top', color: 'orange' });
    rows.push({ label: '第' + r + '行', cells, pointers: ptrs, boxes: [] });
  }
  if (!skipBfs) {
    const qCells = pending.length
      ? pending.map(p => ({ v: p[0] + ',' + p[1], cls: 'placeholder', hideIndex: true }))
      : [{ v: '空', cls: 'placeholder', hideIndex: true }];
    rows.push({ label: '队列', cells: qCells, pointers: [], boxes: [] });
  }
  return rows;
};

const pushF = (lines, opts, extra) => {
  frames.push({
    rows: makeRows(opts),
    lines,
    vars: extra.vars || {},
    caption: extra.caption,
    title: extra.title,
    text: extra.text,
    tone: extra.tone || 'info'
  });
};

pushF([8, 9, 10], {}, {
  vars: { rows: R, cols: C, 模式: buggy ? '错法：不扩散' : '提交版：边缘BFS' },
  caption: `棋盘 ${R} 行 ${C} 列：X 是墙（灰底），橙底 O 是尚未确认去留的 O。边缘 O 一定能保留，其他 O 只有能四向走到边缘才保留`,
  title: '反向思路：不从每个内部 O 往外找出口，而是从所有边缘 O 一起向内 BFS',
  text: '程序先用 keep 把边缘的 O 临时改成 # 并入队。' + (buggy ? '错法把第 25 行 while 改成永假，BFS 完全不执行，内部 O 一个都没标 #。' : '接着从队列里取出 # 格把四邻的 O 也标成 #。'),
  tone: buggy ? 'warn' : 'info'
});

const keep = (r, c, ln) => {
  if (r < 0 || r >= R || c < 0 || c >= C) return;
  if (b[r][c] !== 'O') return;
  b[r][c] = '#';
  pending.push([r, c]);
  pushF([ln, 11, 12, 13, 14, 15, 16], { rings: { [r + ',' + c]: 'green-solid' } }, {
    vars: { 标记安全: `(${r},${c})`, 标成: '#', 队列长度: pending.length },
    caption: `keep(${r},${c})：是边缘 O，标成 # 并入 pending 队尾`,
    title: `第 11–16 行：keep 标 # 防重复并排队`,
    text: '变成 # 后，后续第 13 行 board[r][c] != O 会把它挡在重复入队之外。',
    tone: 'info'
  });
};

for (let r = 0; r < R; r++) {
  keep(r, 0, 18);
  keep(r, C - 1, 19);
}
for (let c = 0; c < C; c++) {
  keep(0, c, 22);
  keep(R - 1, c, 23);
}

pushF([17, 18, 19, 20, 21, 22, 23, 24, 25], {}, {
  vars: { 边缘安全种子: pending.length, 未标内部O: b.flat().filter(x => x === 'O').length },
  caption: `四边扫描完成：${pending.length} 个边缘 O 已标 #（绿底），还有 ${b.flat().filter(x => x === 'O').length} 个 O 未标 #` + (skipBfs ? '。错法直接跳过 while 循环！' : '，开始队列 BFS。'),
  title: skipBfs ? '错法：while 条件写死为 false，队列里的安全种子根本不扩散' : '种子入队完毕，开始沿四方向扩散安全记号 #',
  text: skipBfs ? '只有边缘 O 被改成了 #，内部所有 O（哪怕和边缘 O 上下左右连在一起）都没被标到，马上就会在最后一步被全部改成 X。' : '接下来每次从 pending 队首弹出一个格子，用 keep 检查它的上、下、左、右四个方向。',
  tone: skipBfs ? 'warn' : 'info'
});

if (!skipBfs) {
  const dirs = [[-1, 0, '上', 28], [1, 0, '下', 29], [0, -1, '左', 30], [0, 1, '右', 31]];
  let skipShown = 0, oobShown = 0;
  while (pending.length) {
    const [r, c] = pending.shift();
    pushF([25, 26, 27], { pop: [r, c] }, {
      vars: { 出队: `(${r},${c})`, 剩余队列: pending.length },
      caption: `从 pending 取出 (${r},${c}) 并 pop，依次检查它的上、下、左、右四个方向`,
      title: `处理安全格 (${r},${c})`,
      text: '用 keep(r-1,c)、keep(r+1,c)、keep(r,c-1)、keep(r,c+1) 尝试把相邻的新鲜 O 标成安全格 #。',
      tone: 'info'
    });
    for (const [dr, dc, name, ln] of dirs) {
      const nr = r + dr, nc = c + dc;
      if (nr < 0 || nr >= R || nc < 0 || nc >= C) {
        if (oobShown < 4) {
          oobShown++;
          pushF([ln, 12], { pop: [r, c] }, {
            vars: { 方向: name, 邻居: `(${nr},${nc})`, 结果: '越界直接 return' },
            caption: `keep(${nr},${nc})：往${name}出界，第 12 行越界判断先拦下`,
            title: `越界保护：先查下标范围再读 board[r][c]`,
            text: '为什么不能把 board[r][c] != O 写在最前面？因为 r 可能是 -1 或 rows，越界读内存是未定义行为。',
            tone: 'info'
          });
        }
        continue;
      }
      if (b[nr][nc] !== 'O') {
        if (skipShown < 10) {
          skipShown++;
          pushF([ln, 13], { pop: [r, c], rings: { [nr + ',' + nc]: 'blue-solid' } }, {
            vars: { 方向: name, 邻居: `(${nr},${nc})`, 当前值: b[nr][nc], 结果: '跳过' },
            caption: `往${name}邻居 (${nr},${nc}) 是 '${b[nr][nc]}'（墙或已标 #），第 13 行 return 跳过`,
            title: `邻居不是未标记的 O：保持原样`,
            text: b[nr][nc] === '#' ? '该格已经标 # 且在队列里或已处理过，不会重复入队。' : 'X 是墙，安全区域无法穿过它。',
            tone: 'info'
          });
        }
        continue;
      }
      b[nr][nc] = '#';
      pending.push([nr, nc]);
      pushF([ln, 14, 15, 16], { pop: [r, c], rings: { [nr + ',' + nc]: 'green-solid' } }, {
        vars: { 新保护: `(${nr},${nc})`, 队列长度: pending.length },
        caption: `往${name}到达 (${nr},${nc}) 是 O：它顺着这条路能通到边缘！标 # 并入队`,
        title: `标记新安全格 (${nr},${nc}) → #`,
        text: '一个格子一旦被标 #，说明从它出发有一条只经过 O 的路连到棋盘边缘，因此绝不应被捕获。',
        tone: 'info'
      });
    }
  }
  pushF([25, 33], {}, {
    vars: { 队列: '空（BFS 结束）', 剩余O数量: b.flat().filter(x => x === 'O').length },
    caption: `队列已空：扩散结束。棋盘上还剩 ${b.flat().filter(x => x === 'O').length} 个没被标 # 的 O，它们全部到不了边缘`,
    title: '扩散结束，剩下的 O 就是被四面包围的区域',
    text: '因为棋盘是有限大小，队列不会无限增长；没走到过的内部 O 区域四周只能是边界墙 X 或从未连通的孤立块。',
    tone: 'info'
  });
}

for (let r = 0; r < R; r++) {
  for (let c = 0; c < C; c++) {
    const old = b[r][c];
    if (old === 'O') b[r][c] = 'X';
    else if (old === '#') b[r][c] = 'O';
  }
}
const result = b.map(row => row.join(''));
const diff = [];
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
  if (init[r][c] !== b[r][c]) diff.push(`(${r},${c}):${init[r][c]}→${b[r][c]}`);
}

frames.push({
  rows: makeRows({ final: true }),
  lines: [33, 34, 35, 36, 37, 38, 39, 40],
  vars: { 返回类型: 'void（原地改）', 最终O格数: b.flat().filter(x => x === 'O').length, 改动格数: diff.length },
  caption: `转换完毕（绿底 O 保留、灰底 X）：${JSON.stringify(result)}（变化：${diff.join('、') || '无'}） · 答案JSON：${JSON.stringify(result)}`,
  title: buggy ? `错法最终棋盘：${JSON.stringify(result)}` : `完成：保住的 O 与被捕获的区域一目了然`,
  text: buggy ? '所有内部 O 都被改成了 X，哪怕它其实和边缘 O 连在一起。切回提交版可以看到 BFS 如何把整条通道上的 O 提前标成 # 保住。' : '最后遍历一遍：# 恢复成 O（安全），剩下的 O 改为 X（被围死）。时间 O(R×C)，每格最多入队一次。',
  tone: buggy ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('请输入棋盘，如 XXXX ; XOOX ; XXOX ; XOXX（分号分行）');
const rawRows = s.includes(';') ? s.split(';') : s.split(/\n+/);
const board = [];
for (const part of rawRows) {
  const t = part.trim().replace(/^\[/, '').replace(/\]$/, '').replace(/['"]/g, '');
  if (!t) continue;
  let row;
  if (/^[XO]+$/.test(t.replace(/[\s,，]/g, ''))) {
    row = t.replace(/[\s,，]/g, '').split('');
  } else {
    const toks = t.split(/[\s,，]+/).filter(Boolean);
    row = toks.map(x => {
      const ch = x.toUpperCase();
      if (ch !== 'X' && ch !== 'O') throw new Error('格子只能是 X 或 O，收到 ' + x);
      return ch;
    });
  }
  if (row.length) board.push(row);
}
if (!board.length) throw new Error('棋盘不能为空');
const cols = board[0].length;
for (let i = 0; i < board.length; i++) if (board[i].length !== cols) throw new Error('每行列数必须一致');
if (board.length > 8 || cols > 10) throw new Error('自定义棋盘最多 8 行、10 列（便于一屏看清）');
return { board: board.map(r => r.join('')) };
"""

SPEC = {
    "id": "130",
    "title": "力扣 130 被围绕的区域（从边缘反向 BFS 保护安全 O）",
    "input_label": "选棋盘：",
    "custom_placeholder": "自定义：分号隔行，如 XXXX ; XOOX ; XXOX ; XOXX",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：边缘 O 标 # 扩散保护，最后转换", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只标边缘不扩散，内部 O 全变 X", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
