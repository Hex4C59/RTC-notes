"""力扣 994 腐烂的橘子 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/994.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "int count = static_cast<int>(active.size());",
    "int count = 0; (void)count;"
).replace(
    "for (int i = 0; i < count; ++i) {",
    "while (!active.empty()) { int i = 0; (void)i;"
)
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "rose", "text": "值 2：已腐烂（深色）"},
    {"type": "fill", "color": "green", "text": "值 1：仍新鲜"},
    {"type": "fill", "color": "orange", "text": "刚被本批感染的格子（下一分钟才向外传）"},
    {"type": "outline", "color": "blue", "text": "蓝圈 = 当前正在检查的邻居"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "值 2：已腐烂"},
    {"type": "fill", "color": "green", "text": "值 1：仍新鲜"},
    {"type": "fill", "color": "orange", "text": "刚变坏就立刻被继续传下去的格子"},
    {"type": "outline", "color": "rose", "text": "红框队列 = 未固定批次长度，边传边处理新入队项"},
]


def make_case(label, grid, custom=None):
    custom = custom if custom is not None else " ; ".join(",".join(str(v) for v in row) for row in grid)
    return {"label": label, "input": {"grid": grid}, "customText": custom}


CASES = [
    make_case('官方例1 3×3（正 4 / 错 1：1 分钟连锁烂到底）', [[2, 1, 1], [1, 1, 0], [0, 1, 1]]),
    make_case('左下被 0 隔断到不了（正 -1 / 错 -1）', [[2, 1, 1], [0, 1, 1], [1, 0, 1]]),
    make_case('没有新鲜橘子（正 0 / 错 0）', [[0, 2]]),
    make_case('一排 [2,1,1]（正 2 / 错 1，复盘典型错法）', [[2, 1, 1]]),
    make_case('两端腐烂 [2,1,1,1,2]（正 2 / 错 1）', [[2, 1, 1, 1, 2]]),
]

GENERATOR_JS = r"""
const grid = input.grid.map(r => r.slice());
const R = grid.length, C = grid[0].length;
const buggy = modeKey === 'buggy';
const dr = [-1, 1, 0, 0], dc = [0, 0, -1, 1];
const dirName = ['上', '下', '左', '右'];
let fresh = 0;
const active = [];
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
  if (grid[r][c] === 1) fresh++;
  if (grid[r][c] === 2) active.push([r, c]);
}
const initialRotten = new Set(active.map(p => p[0] + ',' + p[1]));
const justRot = new Set();
const frames = [];

const makeRows = (opts = {}) => {
  const rows = [];
  for (let r = 0; r < R; r++) {
    const cells = [];
    const ptrs = [];
    for (let c = 0; c < C; c++) {
      const k = r + ',' + c;
      let cls = grid[r][c] === 2 ? 'warn' : (grid[r][c] === 1 ? 'answer' : 'dim');
      if (justRot.has(k)) cls = 'compare';
      if (opts.pop && opts.pop[0] === r && opts.pop[1] === c) cls = 'active';
      let ring = (opts.rings && opts.rings[k]) || '';
      cells.push({ v: grid[r][c], cls, ring });
    }
    if (opts.pop && opts.pop[0] === r) ptrs.push({ idx: opts.pop[1], label: '出队', pos: 'top', color: 'orange' });
    rows.push({ label: '第' + r + '行', cells, pointers: ptrs, boxes: [] });
  }
  const qCells = active.length
    ? active.map((p, i) => ({ v: p[0] + ',' + p[1], cls: (opts.qBatch && i < opts.qBatch) ? 'active' : 'placeholder', hideIndex: true }))
    : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  rows.push({ label: 'active', cells: qCells, pointers: [], boxes: [] });
  return rows;
};

const pushF = (lines, opts, extra) => {
  const ans = extra.ans;
  frames.push(Object.assign({
    rows: makeRows(opts),
    lines,
    vars: extra.vars || {},
    caption: extra.caption,
    title: extra.title,
    text: extra.text,
    tone: extra.tone || 'info'
  }, extra.keepAns ? {} : { _ans: ans }));
};

pushF([8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20], {}, {
  ans: null,
  vars: { rows: R, cols: C, fresh, 初始腐烂源: initialRotten.size, minutes: 0 },
  caption: `扫描网格：共 ${fresh} 个新鲜橘子（1），${initialRotten.size} 个起始腐烂橘子（2）全部入队 active，初始 minutes = 0`,
  title: `起点入队：${initialRotten.size} 个源同时出发，fresh = ${fresh}`,
  text: `行、列从 0 开始编号。格子里的数字就是当前 grid 值：0 空位、1 新鲜、2 腐烂。初始所有的 2 都在第 0 分钟同时开始向外扩散，队列 active 里先放它们。` + (buggy ? ' 注意当前为错法模式：内层循环改成 while (!active.empty())，直到把队列彻底清空才结束这一分钟。' : ''),
  tone: 'info'
});

let minutes = 0, chainShown = false, outOfBoundsShown = 0, nonFreshShown = 0;
while (fresh > 0 && active.length > 0) {
  const count = active.length;
  const nIter = buggy ? 1000 : count;
  pushF([21, 22], { qBatch: buggy ? 0 : count }, {
    ans: null,
    vars: { minutes, 本批count: buggy ? '未固定（边传边读队列长度）' : count, 队列长度: active.length, fresh },
    caption: buggy ? `第 ${minutes + 1} 轮开始：错法不固定本批人数，只要队列不空就继续取` : `第 ${minutes + 1} 分钟开始：固定本批个数 count = ${count}（队列里前 ${count} 个属于这一批）`,
    title: buggy ? '错法未锁定 count：同一分钟会连传好几格' : `第 22 行 count = active.size() = ${count}，锁定这一分钟的工作量`,
    text: buggy ? '内层循环写成 while (!active.empty())：不锁定本轮个数，刚污染入队的橘子立刻被当成同一批取出，腐烂像流水一样一分钟传遍整片。' : '只有这一批开始之前就已在队列里的 count 个橘子负责这一分钟的传播；循环中途新入队的橘子留给下一分钟。',
    tone: buggy ? 'warn' : 'info'
  });
  let i = 0;
  while ((buggy ? active.length > 0 : i < count) && active.length > 0 && i < nIter) {
    const [r, c] = active.shift();
    const batchTag = justRot.size ? '（错法边传边取）' : '';
    pushF([24, 25], { pop: [r, c] }, {
      ans: null,
      vars: { minutes: minutes + 1, i, 出队: `(${r},${c})`, 队列剩余: active.length, fresh },
      caption: `第 ${minutes + 1} 轮取出 (${r},${c}) 并 pop，接下来按 上/下/左/右 检查它的 4 个邻居 ${batchTag}`,
      title: `取出队首 (${r},${c})：遍历方向 dir = 0..3`,
      text: `方向数组 dr = [-1,1,0,0]、dc = [0,0,-1,1] 依次给出上、下、左、右四个邻居。每次先算 (nextRow, nextCol)，再判越界。`,
      tone: 'info'
    });
    for (let dir = 0; dir < 4; dir++) {
      const nr = r + dr[dir], nc = c + dc[dir];
      if (nr < 0 || nr >= R || nc < 0 || nc >= C) {
        outOfBoundsShown++;
        if (outOfBoundsShown <= 6) {
          pushF([26, 27, 28, 29, 30], { pop: [r, c] }, {
            ans: null,
            vars: { dir: dirName[dir], nextRow: nr, nextCol: nc, 结果: '越界跳过' },
            caption: `从 (${r},${c}) 往${dirName[dir]}到 (${nr},${nc})：下标越界，continue`,
            title: `邻居 (${nr},${nc}) 超出 0..${R - 1} × 0..${C - 1} 边界`,
            text: '第 29–30 行先检查行列范围，越界直接 continue，不会去读 grid 避免越界访问。',
            tone: 'info'
          });
        }
        continue;
      }
      const rings = { [nr + ',' + nc]: 'blue-solid' };
      if (grid[nr][nc] !== 1) {
        nonFreshShown++;
        pushF([31], { pop: [r, c], rings }, {
          ans: null,
          vars: { dir: dirName[dir], 邻居: `(${nr},${nc})`, 格值: grid[nr][nc], 结果: '非新鲜跳过' },
          caption: `邻居 (${nr},${nc}) 的值是 ${grid[nr][nc]}（${grid[nr][nc] === 0 ? '空位' : '已腐烂'}），不是 1，跳过`,
          title: `grid[${nr}][${nc}] = ${grid[nr][nc]} ≠ 1：不重复感染`,
          text: grid[nr][nc] === 2 ? '它已经是腐烂橘子，不能重复扣 fresh，否则 fresh 会被扣成负数或提前归零。' : '空位不能传播腐烂。',
          tone: 'info'
        });
        continue;
      }
      grid[nr][nc] = 2;
      fresh--;
      active.push([nr, nc]);
      const k = nr + ',' + nc;
      justRot.add(k);
      const willChain = buggy;
      pushF([32, 33, 34], { pop: [r, c], rings, qBatch: buggy ? 0 : count }, {
        ans: null,
        vars: { 新腐烂: `(${nr},${nc})`, fresh, 新入队: `(${nr},${nc})`, 队列长度: active.length, 何时处理它: buggy ? '本轮内继续处理（错）' : '下一分钟才处理' },
        caption: `(${nr},${nc}) 由 1 变 2，fresh 减到 ${fresh}，坐标入队尾` + (willChain ? '（橙底格本轮就可能继续外传！）' : '（橙底格下一轮才处理）'),
        title: `发现新鲜邻居 (${nr},${nc})：立即标 2 防重复，再加入队尾`,
        text: willChain ? '在错法下，这个新入队的橘子不会被本轮挡住，等下马上从队首弹出来继续传下一格——腐烂速度被严重高估。' : '发现时就改成 2，保证另一个方向再遇到它时看到已经不是 1；同时它在队列尾部，只有等下一批才会被取出。',
        tone: willChain ? 'warn' : 'info'
      });
      if (fresh === 0 && !buggy) break;
    }
    i++;
  }
  justRot.clear();
  minutes++;
  pushF([37], { qBatch: buggy ? 0 : count }, {
    ans: null,
    vars: { minutes, fresh, 剩余队列: active.length },
    caption: `第 ${minutes} 分钟结束：minutes 加 1 变为 ${minutes}，当前剩余新鲜橘子 fresh = ${fresh}`,
    title: `整批走完：++minutes → ${minutes}，fresh = ${fresh}`,
    text: fresh === 0 ? '所有新鲜橘子都已被感染，下一轮 while (fresh > 0 && !active.empty()) 条件不再成立，准备返回 minutes。' : (active.length ? '队列里还有下一批腐烂橘子，继续下一分钟。' : '队列已空但仍有新鲜橘子（fresh > 0），返回 -1。'),
    tone: fresh === 0 ? 'success' : 'info'
  });
}

const ans = (fresh === 0) ? minutes : -1;
frames.push({
  rows: makeRows(),
  lines: [39],
  vars: { fresh, minutes, 最终返回: ans },
  caption: fresh === 0
    ? `fresh 归零：返回 minutes = ${ans} 分钟 · 答案JSON：${JSON.stringify(ans)}`
    : `循环结束仍有 ${fresh} 个新鲜橘子无法被感染：返回 -1 · 答案JSON：${JSON.stringify(ans)}`,
  title: fresh === 0 ? `最小分钟数 = ${ans}` : '存在无法到达的新鲜橘子，返回 -1',
  text: buggy ? '错法结果如上方所示；可以切回提交版或换成一排 [2,1,1] 对比 2 分钟与 1 分钟的差别。' : 'BFS 按层扩展保证第一次感染所有格子的时刻就是最短分钟数；每个橘子最多入队出队一次，复杂度 O(R×C)。',
  tone: fresh === 0 ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('请输入网格，例如 2,1,1 或 2 1 1 ; 1 0 1（分号分隔行）');
const rawRows = s.includes(';') ? s.split(';') : s.split(/\n+/);
const grid = [];
for (const part of rawRows) {
  const t = part.trim().replace(/^\[/, '').replace(/\]$/, '');
  if (!t) continue;
  const toks = t.split(/[\s,，]+/).filter(Boolean);
  const row = toks.map(tok => {
    if (!/^[012]$/.test(tok)) throw new Error('每个格子只能是 0、1、2（0空位、1新鲜、2腐烂），收到 ' + tok);
    return Number(tok);
  });
  if (row.length) grid.push(row);
}
if (!grid.length) throw new Error('网格不能为空');
const cols = grid[0].length;
for (let i = 0; i < grid.length; i++) if (grid[i].length !== cols) throw new Error('每一行的列数必须一致');
if (grid.length > 8 || cols > 8) throw new Error('为保证动画可读，自定义网格最多 8 行 8 列');
return { grid };
"""

SPEC = {
    "id": "994",
    "title": "力扣 994 腐烂的橘子（多源 BFS 按批计分钟）",
    "input_label": "选网格：",
    "custom_placeholder": "自定义：分号隔行，如 2,1,1 ; 1,0,1",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：固定本批 count 后按批加分钟", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：内层不固定批次、边传边读到清空", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
