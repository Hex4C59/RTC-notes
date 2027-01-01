"""力扣 909 蛇梯棋 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/909.hpp").read_text(encoding="utf-8").strip()
# 错法：反复读取跳转目的地直到普通格（加 guard < goal 防互跳死循环，同行数替换）
CODE_BUGGY = CODE_MAIN.replace(
    "            int next = (jump == -1) ? land : jump;",
    "            int next = land; for (int g = 0; g < goal && board[n - 1 - (next - 1) / n][(((next - 1) / n) % 2 == 0) ? ((next - 1) % n) : (n - 1 - (next - 1) % n)] != -1; ++g) next = board[n - 1 - (next - 1) / n][(((next - 1) / n) % 2 == 0) ? ((next - 1) % n) : (n - 1 - (next - 1) % n)];"
)
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "绿底格：梯子起点（绿弧线指向爬上的编号）"},
    {"type": "fill", "color": "rose", "text": "红底格：蛇头起点（红弧线指向滑到的编号）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：当前出队 current 所在编号格"},
    {"type": "fill", "color": "orange", "text": "橙底格：本次试走的落点 / 停留点 next"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "warn", "text": "错法：一次掷骰内连跳多次蛇/梯，把多段跳跃压成 1 回合"},
    {"type": "outline", "color": "orange", "text": "橙圈 = 当前试走的落脚点"},
]

# 官方/仓库测试里的经典棋盘：1 掷1落2跳8；若连跳会再落9算1回合，正确是2回合
B1 = [[1, 9, -1], [1, 1, 1], [-1, 8, 1]]

CASES = [
    {"label": '复盘典型 2→8、8→9（正 2 / 错 1：一回合并连跳两梯）', "input": {"board": B1}, "customText": "1,9,-1 ; 1,1,1 ; -1,8,1"},
    {"label": '2×2 全空（正 1 / 错 1）', "input": {"board": [[-1, -1], [-1, -1]]}, "customText": "-1,-1 ; -1,-1"},
    {"label": '3×3 仅 4 号直达 9（正 1 / 错 1，奇数层反向编号）', "input": {"board": [[-1, -1, -1], [-1, -1, 9], [-1, -1, -1]]}, "customText": "-1,-1,-1 ; -1,-1,9 ; -1,-1,-1"},
    {"label": '3×3 的 2..7 号全回 1（正 -1 / 错 -1）', "input": {"board": [[1, -1, -1], [1, 1, 1], [-1, 1, 1]]}, "customText": "1,-1,-1 ; 1,1,1 ; -1,1,1"},
    {"label": '4×4 多跳板棋盘（正 2 / 错 1）', "input": {'board': [[-1, -1, 7, -1], [-1, 16, 12, 13], [-1, 10, 11, 10], [-1, -1, 5, -1]]}, "customText": '-1,-1,7,-1 ; -1,16,12,13 ; -1,10,11,10 ; -1,-1,5,-1'},
]

GENERATOR_JS = r"""
const board = input.board.map(r => r.slice());
const n = board.length, goal = n * n;
const buggy = modeKey === 'buggy';
const moves = new Array(goal + 1).fill(-1);
moves[1] = 0;
const pending = [1];
const frames = [];

// 编号 1..n² 对应矩阵下标 (r,c)（转行交替：1 在左下角）
const squareRC = (sq) => {
  const layer = Math.floor((sq - 1) / n);
  const offset = (sq - 1) % n;
  const r = n - 1 - layer;
  const c = (layer % 2 === 0) ? offset : n - 1 - offset;
  return [r, c];
};
// 矩阵格子 (r,c) 的编号（用于把棋盘画成格子行，每行按编号从小到大排，附 r,c 坐标说明）
const cellOfSquare = (sq, opts) => {
  const [r, c] = squareRC(sq);
  const jump = board[r][c];
  let cls = '';
  if (sq === goal) cls = 'answer';
  else if (moves[sq] !== -1) cls = 'answer';
  if (opts.cur === sq) cls = 'active';
  if (opts.next === sq) cls = 'compare';
  if (opts.land === sq) cls = opts.next && opts.next !== sq ? 'active' : 'compare';
  const ring = opts.rings && opts.rings[sq] ? opts.rings[sq] : '';
  let labelText = String(sq);
  // 格子主文本：显示编号；若该格有蛇/梯，用小字提示会显示不开，把跳转标进指针或徽章/caption
  return { v: labelText, cls, ring, hideIndex: true };
};

// 画两张辅助视图：蛇梯图用 graph 画跳转弧线（按转行位置排），rows 画 moves[] 表
const buildGraph = (opts = {}) => {
  const nodes = [], edges = [];
  // 按棋盘真实行列位置画 n×n 方格（左下角是 1），绿弧箭头=梯子、红弧箭头=蛇
  const cw = 68, ch = 68;
  const ox = 340 - (n * cw) / 2 + cw / 2, oy = 44 + ch / 2;
  const pos = {};
  for (let sq = 1; sq <= goal; sq++) {
    const [r, c] = squareRC(sq);
    pos[sq] = { x: ox + c * cw, y: oy + r * ch, r, c };
  }
  for (let sq = 1; sq <= goal; sq++) {
    const jump = board[pos[sq].r][pos[sq].c];
    if (jump !== -1 && sq !== 1 && sq !== goal) {
      const kind = jump > sq;
      const hl = opts.hlJump && opts.hlJump[0] === sq && opts.hlJump[1] === jump;
      edges.push({
        from: 'sq' + sq, to: 'sq' + jump,
        curve: ((sq * 7) % 3 - 1) * 34 || 26,
        color: hl ? 'orange' : (kind ? 'green' : 'rose'),
        width: hl ? 3.2 : 1.6, dashed: false,
        label: ''
      });
    }
  }
  for (let sq = 1; sq <= goal; sq++) {
    const p = pos[sq];
    const jump = board[p.r][p.c];
    let cls = jump !== -1 ? (jump > sq ? 'answer' : 'warn') : 'placeholder';
    if (moves[sq] !== -1) cls = 'answer';
    if (opts.cur === sq) cls = 'active';
    if (opts.next === sq) cls = 'compare';
    if (opts.land === sq && opts.next !== sq) cls = 'active';
    nodes.push({
      id: 'sq' + sq, x: p.x, y: p.y, w: 50, h: 36, rx: 9,
      label: sq, fontSize: n > 6 ? 12 : 14,
      cls, badges: []
    });
  }
  return { width: Math.max(680, n * cw + 90), height: n * ch + 100, nodes, edges };
};

const movesRow = (opts = {}) => {
  const cells = [];
  for (let sq = 1; sq <= goal; sq++) {
    cells.push({ v: moves[sq] === -1 ? '·' : moves[sq], cls: moves[sq] === -1 ? 'placeholder' : (opts.hl && opts.hl.includes(sq) ? 'compare' : 'answer'), hideIndex: true });
  }
  return { label: 'moves', cells, pointers: [], boxes: [] };
};
const queueRow = () => ({
  label: '队列', cells: pending.length ? pending.map(v => ({ v, cls: 'placeholder', hideIndex: true })) : [{ v: '空', cls: 'placeholder', hideIndex: true }], pointers: [], boxes: []
});

const pushF = (lines, gopts, extra) => {
  frames.push({
    graph: buildGraph(gopts),
    rows: [movesRow(gopts), queueRow()],
    lines,
    vars: extra.vars || {},
    caption: extra.caption,
    title: extra.title,
    text: extra.text,
    tone: extra.tone || 'info'
  });
};

pushF([7, 8, 9, 10, 11, 12], {}, {
  vars: { n, 终点goal: goal, 格子1位置: `(第 ${n - 1} 行, 第 0 列)`, 初始moves1: 0 },
  caption: `棋盘 ${n}×${n}：左下角 board[${n - 1}][0] 是编号 1，沿转行方向蛇形递增到右上角（或最右格）编号 ${goal}。绿/红弧箭头表示梯/蛇跳跃`,
  title: `起点是编号 1（不是 board[0][0]！），moves[1] = 0 并入队`,
  text: '下方 moves 行按下标编号 1..n² 依次排列（对应上方第 1..n² 格），值为 · 表示 moves[i] = -1（还没走到过）。绿箭头指向更大编号的是梯子，红箭头指向小编号的是蛇。',
  tone: 'info'
});

let returnedEarly = false;
let iterCount = 0;
while (pending.length) {
  if (++iterCount > 4000) throw new Error('BFS 超出保护步数');
  const current = pending.shift();
  pushF([13, 14, 15], { cur: current }, {
    vars: { 出队current: current, 当前回合数: moves[current], 队列剩余: pending.length },
    caption: `队首 current = ${current} 出队（从 1 到这里已花 ${moves[current]} 回合），先检查是否已到终点 ${goal}`,
    title: `取出 current = ${current}（moves[${current}] = ${moves[current]}）`,
    text: `BFS 按回合数一层层扩展，第一次把某个编号 next 放进队列时的 moves[next] 就是到达它的最少回合数。`,
    tone: 'info'
  });
  if (current === goal) {
    returnedEarly = true;
    pushF([16], { cur: current }, {
      vars: { current, goal, 返回: moves[current] },
      caption: `current == goal（${goal}）：第 16 行立即 return moves[current] = ${moves[current]}`,
      title: `到达终点 ${goal}！最少需要 ${moves[current]} 回合`,
      text: '因为 BFS 按层扩展，终点第一次被弹出队列时对应的回合数就是全局最小值。',
      tone: 'success'
    });
    frames.push({
      graph: buildGraph({ cur: goal }),
      rows: [movesRow({ hl: [goal] }), queueRow()],
      lines: [16],
      vars: { 最终返回: moves[goal], 最小回合数: moves[goal] },
      caption: `第 16 行返回 moves[${goal}] = ${moves[goal]} 回合${buggy ? '（错法单次回合内连跳多次）' : ''} · 答案JSON：${JSON.stringify(moves[goal])}`,
      title: `最终答案：${moves[goal]} 回合`,
      text: buggy ? '错法把一次掷骰后的「落点→蛇梯终点→下一个蛇梯起点→…」全压缩在同一个回合里，所以回合数可能偏小。切回提交版对比单次跳跃规则。' : '注意每条出边都等价于「掷一次骰子 + 最多爬一次蛇/梯」，正好花费 1 回合。',
      tone: buggy && moves[goal] !== correctRef() ? 'warn' : 'success'
    });
    return frames;
  }

  for (let step = 1; step <= 6 && current + step <= goal; step++) {
    const land = current + step;
    const layer = Math.floor((land - 1) / n);
    const offset = (land - 1) % n;
    const row = n - 1 - layer;
    const col = (layer % 2 === 0) ? offset : n - 1 - offset;
    const jump = board[row][col];

    if (!buggy) {
      const next = (jump === -1) ? land : jump;
      pushF([17, 18, 19, 20, 21, 22, 23, 24], { cur: current, land, next, hlJump: jump !== -1 ? [land, jump] : null }, {
        vars: { 骰子step: step, 落点land: land, 矩阵坐标: `(${row},${col})`, 格上值jump: jump, 最终停留next: next },
        caption: jump === -1
          ? `掷出 ${step}：从 ${current} 走到 land = ${land}（转行坐标 (${row},${col})），该格 jump = -1 无蛇梯，停留在 next = ${land}`
          : `掷出 ${step}：走到 land = ${land}（坐标 (${row},${col})），这里有${jump > land ? '梯子' : '蛇'} → 跳到 jump = ${jump}，只跳这一次，停留 next = ${jump}`,
        title: jump === -1 ? `落点 ${land} 没有蛇或梯子` : `落点 ${land} → 单次跳跃到 ${jump}（不再连跳）`,
        text: `棋盘矩阵是转行书写的：land=${land} 位于 layer=${layer}（从下往上第 ${layer + 1} 层），row = n-1-layer = ${row}；${layer % 2 === 0 ? '偶数层从左往右' : '奇数层从右往左'}，col = ${col}。停留编号是 next = ${next}。`,
        tone: jump !== -1 ? 'info' : 'info'
      });
      if (moves[next] !== -1) {
        pushF([25], { cur: current, land, next }, {
          vars: { next, 已有回合数: moves[next], 结果: 'continue（不重复入队）' },
          caption: `next = ${next} 已经到达过（moves[${next}] = ${moves[next]} 回合，不晚于本轮能给的 ${moves[current] + 1}），跳过`,
          title: `第 25 行去重：moves[${next}] != -1`,
          text: '更早的 BFS 轮次已经用更少或相等的回合数到过 next，晚到的路径不可能更优。',
          tone: 'info'
        });
      } else {
        moves[next] = moves[current] + 1;
        pending.push(next);
        pushF([26, 27, 28], { cur: current, next, hl: [next] }, {
          vars: { 新到编号: next, 新回合数: moves[next], 入队: next, 队列长度: pending.length },
          caption: `next = ${next} 首次到达：moves[${next}] = ${moves[current] + 1}，push 进 pending 队尾`,
          title: `标记 next = ${next} 的最少回合数为 ${moves[next]}`,
          text: '发现时立即写 moves 表（相当于 visited 标记 + 距离表二合一），防止其他分支重复把它塞进队列。',
          tone: next === goal ? 'success' : 'info'
        });
      }
    } else {
      // 错法：从 land 开始循环查 jump，直到普通格（guard < goal）
      let next = land;
      const chain = [land];
      let g = 0;
      while (g < goal) {
        const lr = n - 1 - Math.floor((next - 1) / n);
        const lo = (next - 1) % n;
        const lc = (Math.floor((next - 1) / n) % 2 === 0) ? lo : n - 1 - lo;
        const j = board[lr][lc];
        if (j === -1) break;
        next = j;
        chain.push(next);
        g++;
      }
      const chainText = chain.join(' → ');
      pushF([17, 18, 19, 20, 21, 22, 23, 24], { cur: current, land, next, hlJump: chain.length > 1 ? [chain[0], chain[1]] : null }, {
        vars: { 骰子step: step, 初始落点: land, 连跳轨迹: chainText, 错法停留next: next, 跳了几次: chain.length - 1 },
        caption: `错法掷出 ${step} 落到 ${land}：反复读跳转目的地不罢休，轨迹 ${chainText}（一次回合跳了 ${chain.length - 1} 次！）`,
        title: `错法在一个回合里连跳了 ${chain.length - 1} 次`,
        text: `题目明确规定「每次掷骰的前进过程中最多只能爬过蛇或梯子一次」，哪怕落点 8 本身又是另一个梯子起点，也不能接着跳。错法轨迹为 ${chainText}，错误地把最终停留点当成 ${next}。`,
        tone: chain.length > 1 ? 'warn' : 'info'
      });
      if (moves[next] !== -1) {
        pushF([25], { cur: current, land, next }, {
          vars: { next, 已有回合数: moves[next] },
          caption: `next = ${next} 已有 moves 记录（${moves[next]}），跳过入队`,
          title: `跳过已访问格 ${next}`,
          text: '去重逻辑本身还在，但进入 next 的回合成本已经被算少了。',
          tone: 'info'
        });
      } else {
        moves[next] = moves[current] + 1;
        pending.push(next);
        pushF([26, 27], { cur: current, next, hl: [next] }, {
          vars: { 新到编号: next, 错法回合数: moves[next] },
          caption: `next = ${next} 入队并记 moves[${next}] = ${moves[next]}（若中间跳过某个中间点未登记，后续还能重复到它）`,
          title: `标记 next = ${next} 花费 ${moves[next]} 回合`,
          text: '连跳不仅少算了回合，还可能把中间跳板格（比如 8）的首次访问记录漏掉或推后。',
          tone: 'warn'
        });
      }
    }
  }
}

function correctRef() {
  // 独立正确 BFS 参考，用于标注错法末帧差异
  const m = new Array(goal + 1).fill(-1); m[1] = 0;
  const q = [1];
  while (q.length) {
    const c = q.shift();
    if (c === goal) return m[c];
    for (let s = 1; s <= 6 && c + s <= goal; s++) {
      const land = c + s, [r, cc] = squareRC(land);
      const nx = board[r][cc] === -1 ? land : board[r][cc];
      if (m[nx] === -1) { m[nx] = m[c] + 1; q.push(nx); }
    }
  }
  return -1;
}
const refAns = correctRef();
const ans = pending.length === 0 ? -1 : -1;
pushF([30], {}, {
  vars: { 返回: -1, 正确答案应为: refAns },
  caption: `队列已空仍没到达 ${goal}：返回 -1（永远无法到达终点） · 答案JSON：${JSON.stringify(-1)}`,
  title: '棋盘无解：返回 -1',
  text: '所有能到达的格子都已经展开完，终点不在可达集合内。',
  tone: 'warn'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('请输入方阵，例如 -1,9,-1 ; 1,1,1 ; -1,8,1（分号分行）');
const rawRows = s.includes(';') ? s.split(';') : s.split(/\n+/);
const board = [];
for (const part of rawRows) {
  const t = part.trim().replace(/^\[/, '').replace(/\]$/, '');
  if (!t) continue;
  const toks = t.split(/[\s,，]+/).filter(Boolean);
  const row = toks.map(tok => {
    if (!/^-?\d+$/.test(tok)) throw new Error('格子只能是 -1 或正整数编号，收到 ' + tok);
    return Number(tok);
  });
  if (row.length) board.push(row);
}
if (!board.length) throw new Error('棋盘不能为空');
const n = board.length;
if (n < 2 || n > 8) throw new Error('为便于动画展示，方阵边长 n 需为 2~8（当前 ' + n + '）');
for (let i = 0; i < n; i++) if (board[i].length !== n) throw new Error(`第 ${i} 行列数 ${board[i].length} 不等于 ${n}（必须是 n×n 方阵）`);
// 定位 1 号格（左下角）与 n² 号格
const sqToRC = (sq) => {
  const layer = Math.floor((sq - 1) / n), off = (sq - 1) % n;
  return [n - 1 - layer, layer % 2 === 0 ? off : n - 1 - off];
};
for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
  const v = board[i][j];
  if (v !== -1 && (v < 1 || v > n * n)) throw new Error(`(${i},${j}) 的值 ${v} 不在 [-1, ${n * n}] 范围内`);
}
const [r1, c1] = sqToRC(1), [rg, cg] = sqToRC(n * n);
if (board[r1][c1] !== -1 && board[r1][c1] !== 1) throw new Error('编号 1 所在格不能有蛇或梯子');
if (board[rg][cg] !== -1) throw new Error('终点 n² 所在格不能有蛇或梯子');
return { board };
"""

SPEC = {
    "id": "909",
    "title": "力扣 909 蛇梯棋（编号转换 + 单次跳跃 BFS 求最少回合）",
    "input_label": "选棋盘：",
    "custom_placeholder": "自定义：分号隔行，如 -1,9,-1 ; 1,1,1 ; -1,8,1",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：一次掷骰最多跳一次蛇或梯", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：反复跳转直到普通格才结束回合", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
