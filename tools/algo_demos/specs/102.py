from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/102.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        for (int i = 0; i < count; ++i) {",
    "        for (int i = 0; i < static_cast<int>(pending.size()); ++i) {"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "本轮刚出队的节点"},
    {"type": "outline", "color": "blue", "text": "蓝框 = 本轮开始时固定下来的 count 项范围"},
    {"type": "fill", "color": "green", "text": "已经收进 levels 的一整行"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "本轮出队的节点（错法可能混入下一层）"},
    {"type": "fill", "color": "rose", "text": "超出本轮初始 count、被错法多取的下一层节点"},
    {"type": "fill", "color": "green", "text": "已 push 进 levels 的行"},
]

PARSE_JS = r"""
const t = String(text).trim();
if (!t || t === '[]') return { arr: [] };
const raw = t.replace(/[\[\]]/g, '').split(/[\s,，]+/).filter(Boolean);
if (raw.length > 21) throw new Error('最多演示 21 个层序位置（含 null）');
const arr = raw.map(s => {
  if (s === 'null' || s === 'NULL' || s === '#' || s === '空') return null;
  const v = Number(s);
  if (!Number.isInteger(v) || v < -999 || v > 999) throw new Error(`「${s}」不是整数，空位请写 null`);
  return v;
});
if (arr.length && arr[0] === null) throw new Error('根节点位置不能为 null，空树请填 []');
return { arr };
"""

GENERATOR_JS = r"""
const arr = input.arr;
const buggy = modeKey === 'buggy';
const nodes = [];
if (arr.length && arr[0] !== null) {
  nodes.push({ val: arr[0], left: null, right: null });
  const q = [0];
  let i = 1;
  while (q.length && i < arr.length) {
    const p = q.shift();
    if (i < arr.length && arr[i] !== null && arr[i] !== undefined) {
      const li = nodes.length;
      nodes.push({ val: arr[i], left: null, right: null });
      nodes[p].left = li; q.push(li);
    }
    i++;
    if (i < arr.length && arr[i] !== null && arr[i] !== undefined) {
      const ri = nodes.length;
      nodes.push({ val: arr[i], left: null, right: null });
      nodes[p].right = ri; q.push(ri);
    }
    i++;
  }
}
const m = nodes.length;
let rankCount = 0, maxLv = 0;
const pos = {};
const assign = (u, lv) => {
  if (u === null) return;
  assign(nodes[u].left, lv + 1);
  const r = rankCount++;
  pos[u] = { x: 62 + r * 80, y: 88 + lv * 78 };
  maxLv = Math.max(maxLv, lv);
  assign(nodes[u].right, lv + 1);
};
if (m) assign(0, 0);

const refLevels = (() => {
  const out = [], q = m ? [0] : [];
  while (q.length) {
    const c = q.length, row = [];
    for (let k = 0; k < c; k++) {
      const u = q.shift();
      row.push(nodes[u].val);
      if (nodes[u].left !== null) q.push(nodes[u].left);
      if (nodes[u].right !== null) q.push(nodes[u].right);
    }
    out.push(row);
  }
  return out;
})();

let pending = m ? [0] : [];
const levels = [];
let row = [];

const buildGraph = (opts = {}) => {
  const W = Math.max(560, 124 + (rankCount || 1) * 80);
  const H = Math.max(196, 132 + maxLv * 78);
  const gn = m ? nodes.map((nd, u) => {
    let cls = '';
    if (opts.curNode === u) cls = opts.curCls || 'compare';
    else if (opts.inRowNodes && opts.inRowNodes.includes(u)) cls = 'answer';
    const badges = [];
    if (opts.curNode === u) badges.push({ text: 'node', color: opts.curCls === 'warn' ? 'orange' : 'blue' });
    return { id: 't' + u, x: pos[u].x, y: pos[u].y, w: 58, h: 50, label: String(nd.val), sub: 'n' + u, cls, badges };
  }) : [{ id: 'nil', x: W / 2, y: 96, shape: 'circle', r: 20, label: '∅', sub: '空树', cls: 'placeholder' }];
  const edges = [];
  nodes.forEach((nd, u) => {
    if (nd.left !== null) edges.push({ from: 't' + u, to: 't' + nd.left, fromPort: 'bottom', toPort: 'top' });
    if (nd.right !== null) edges.push({ from: 't' + u, to: 't' + nd.right, fromPort: 'bottom', toPort: 'top' });
  });
  return { width: W, height: H, nodes: gn, edges };
};

const makeRows = (opts = {}) => {
  const qCells = pending.length ? pending.map((u, i) => ({
    v: nodes[u].val,
    cls: i < (opts.remCurrent || 0) ? 'active' : (opts.hlQueueIdx === i ? 'compare' : '')
  })) : [{ v: '空', cls: 'placeholder' }];
  const qBoxes = (opts.remCurrent && opts.remCurrent > 0 && opts.remCurrent <= pending.length)
    ? [{ from: 0, to: opts.remCurrent - 1, color: opts.boxColor || 'blue', style: 'dashed', label: opts.boxLabel || ('本轮剩余 ' + opts.remCurrent + ' 项') }]
    : [];
  const rowCells = row.length ? row.map((v, i) => ({ v, cls: opts.rowWrong && i >= opts.countAtStart ? 'warn' : (i === row.length - 1 && opts.hlLast ? 'written' : 'compare') })) : [{ v: '空', cls: 'placeholder' }];
  const doneCells = levels.length ? levels.map(r => ({ v: '[' + r.join(',') + ']', cls: opts.lastDoneCls || 'answer' })) : [{ v: '空', cls: 'placeholder' }];
  return [
    { label: '队列 pending', cells: qCells, pointers: [], boxes: qBoxes },
    { label: '本层', cells: rowCells, pointers: [], boxes: [] },
    { label: '已入 levels', cells: doneCells, pointers: [], boxes: [] }
  ];
};

const frames = [];
if (!m) {
  frames.push({
    rows: makeRows(), graph: buildGraph(), lines: [8, 9],
    vars: { root: 'nullptr' }, caption: 'root == nullptr 成立，准备返回 levels',
    title: '空树：第 9 行判断成立',
    text: '根节点为空，第 9 行直接 return 当前的空 levels（注意返回的是空列表 []，不是 [[]]）。',
    tone: 'info'
  });
  frames.push({
    rows: makeRows(), graph: buildGraph(), line: 9,
    vars: { levels: '[]' }, caption: '返回空二维数组 · 答案JSON：[]',
    title: '层序遍历结果：[]',
    text: '空树没有任何层，返回空二维数组。错法第 15 行虽然不同，但根本没进 while，本例两者一致。',
    tone: 'success'
  });
  return frames;
}

frames.push({
  rows: makeRows({ remCurrent: 1 }), graph: buildGraph(), lines: [10, 11],
  vars: { pending: '含根节点 n0' }, caption: 'pending.push(root)：队列先放入根节点',
  title: '初始化队列 pending = [根节点]',
  text: '把根节点 n0 放入队列，随后进入 while。每轮开始先用 `int count = pending.size()` 把这一轮要处理的节点个数固定下来——队列里排在后面的新节点都是下一层的。',
  tone: 'info'
});

while (pending.length) {
  const count = pending.length;
  const countLine = buggy ? 13 : 13;
  frames.push({
    rows: makeRows({ remCurrent: count, boxColor: 'blue', boxLabel: `count=${count}` }), graph: buildGraph(),
    line: countLine, vars: { count, 'pending.size()': pending.length },
    caption: `本轮开始：count = ${count}（本轮计划处理 ${count} 个节点）`,
    title: `第 13 行：固定本轮个数 count = ${count}`,
    text: buggy
      ? `错法第 13 行也算出了 count = ${count}，但第 15 行根本没用它，而是写 ` + '`i < static_cast<int>(pending.size())`' + `，每次循环都重新读队列当前长度！`
      : `第 13 行把当前队列长度存进局部变量 count = ${count}。之后队列里再 push 多少下一层孩子，count 都不会变，本轮 for 循环就只会跑 ${count} 次。`,
    tone: buggy ? 'warn' : 'info'
  });

  row = [];
  let i = 0;
  const countAtStart = count;
  while (buggy ? i < pending.length : i < count) {
    const extraPull = buggy && i >= countAtStart;
    if (extraPull) {
      frames.push({
        rows: makeRows({ remCurrent: 0, rowWrong: true, countAtStart }), graph: buildGraph(),
        line: 15, vars: { i, count: countAtStart, 'pending.size()': pending.length },
        caption: `错法第 15 行：i = ${i} 已不小于初始 count = ${countAtStart}，但 pending.size() = ${pending.length} 仍在增大条件`,
        title: `错法多跑一轮：i = ${i} 超过了初始 count = ${countAtStart}`,
        text: `正确循环现在应该结束了（i = ${i} 已等于本轮固定个数 ${countAtStart}）。但错法比较的是当前的 \`pending.size() = ${pending.length}\`：刚才处理上一层/前几个节点时 push 进来的新孩子把队列长度又撑大了，于是错法继续从队首取节点，把下一层的内容混进本层。`,
        tone: 'warn'
      });
    }

    const u = pending.shift();
    row.push(nodes[u].val);
    if (nodes[u].left !== null) pending.push(nodes[u].left);
    if (nodes[u].right !== null) pending.push(nodes[u].right);
    const nextI = i + 1;
    const remCurrent = Math.max(0, countAtStart - nextI);

    frames.push({
      rows: makeRows({
        remCurrent: buggy ? Math.min(remCurrent, pending.length) : remCurrent,
        rowWrong: buggy && i >= countAtStart - 1 && false, countAtStart,
        boxColor: 'blue', boxLabel: `本轮还剩 ${remCurrent} 项`
      }),
      graph: buildGraph({ curNode: u, curCls: buggy && (i >= countAtStart || row.length > countAtStart) ? 'warn' : 'compare' }),
      lines: [15, 16, 17, 18, 19, 20],
      vars: { i, count: countAtStart, 'pending.size()': pending.length },
      caption: `第 ${i + 1} 次循环取出节点 n${u}(值 ${nodes[u].val}) 放进 row，并 push 它的左右孩子；row = [${row.join(',')}]`,
      title: `出队节点 n${u}(${nodes[u].val}) → 本层 row 加入 ${nodes[u].val}` + (row.length > countAtStart ? '（越界混入！）' : ''),
      text: `第 16–18 行把队首 n${u}(值 ${nodes[u].val}) 取出并 ` + '`row.push_back`' + `；第 19–20 行若它有左/右孩子则依次 push 到队尾。现在 row 里已有 ${row.length} 个数 [${row.join(', ')}]` +
        (row.length > countAtStart ? `，超过了本轮初始应有的 ${countAtStart} 个数，说明把下一层的值混进来了！` : `（计划共 ${countAtStart} 个）。`) +
        (buggy ? ` 错法下一轮会重新判断 \`i < pending.size()\`，此刻 pending.size() = ${pending.length}。` : ''),
      tone: row.length > countAtStart ? 'warn' : 'info'
    });

    i = nextI;
    if (!buggy && i >= count) break;
  }

  levels.push(row.slice());
  const rowSnap = row.slice();
  frames.push({
    rows: [
      makeRows({ remCurrent: 0 })[0],
      { label: '本层已收尾', cells: rowSnap.map(v => ({ v, cls: 'answer' })), pointers: [], boxes: [] },
      makeRows({ lastDoneCls: 'answer' })[2]
    ],
    graph: buildGraph({}),
    line: 22, vars: { 本层个数: rowSnap.length, 已收层数: levels.length },
    caption: `levels.push_back(row)：第 ${levels.length} 层 = [${rowSnap.join(',')}] 收进结果`,
    title: `第 22 行：本层 [${rowSnap.join(',')}] 写入 levels` + (buggy && rowSnap.length !== row.length ? '' : ''),
    text: `for 循环结束，把这一层的 row = [${rowSnap.join(',')}] 整体放进 levels。现在已有 ${levels.length} 层：${JSON.stringify(levels)}。`,
    tone: 'info'
  });
}

const wrong = buggy && JSON.stringify(levels) !== JSON.stringify(refLevels);
frames.push({
  rows: [
    { label: '错法 levels', cells: levels.map(r => ({ v: '[' + r.join(',') + ']', cls: wrong ? 'warn' : 'answer' })), pointers: [], boxes: [] },
    { label: '正确 levels', cells: refLevels.map(r => ({ v: '[' + r.join(',') + ']', cls: wrong ? 'answer' : 'dim' })), pointers: [], boxes: [] }
  ],
  graph: buildGraph(),
  line: 24,
  vars: wrong ? { 错法结果: JSON.stringify(levels), 正确答案: JSON.stringify(refLevels) } : { 结果: JSON.stringify(levels) },
  caption: `return levels = ${JSON.stringify(levels)} · 答案JSON：` + JSON.stringify(levels),
  title: wrong ? `错法层序遍历分层错了` : (buggy ? `本例结果碰巧与正确一致` : `层序遍历完成：共 ${levels.length} 层`),
  text: wrong
    ? `错法得到 ${JSON.stringify(levels)}，而正确分层应为 ${JSON.stringify(refLevels)}。因为循环条件每轮重读 \`pending.size()\`，本轮 push 的孩子让条件一直成立，下一层节点被提前塞进当前层的 row 里。`
    : (buggy
      ? `本例每轮 push 完孩子后队列长度恰好让循环停在正确的个数上（比如每层只有 1 个节点时，push 一个孩子后 size 不变），错法碰巧得到正确结果 ${JSON.stringify(levels)}。点「错法典型 [1,null,3,2,4]」或「示例1」看下一层混入。`
      : `每层开始时固定 count，出队 count 个节点并收集它们的非空孩子供下一轮处理，最终得到 ${JSON.stringify(levels)}。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "102",
    "title": "力扣 102 二叉树的层序遍历（队列每轮固定 count 项）",
    "modes": [
        {"key": "main", "label": "与提交版一致（i < 固定 count）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：i < pending.size() 动态读长度", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选二叉树：",
    "custom_placeholder": "层序序列（空位写 null），如 3 9 20 null null 15 7",
    "cases": [
        {"label": "示例1 [3,9,20,null,null,15,7]", "input": {"arr": [3, 9, 20, None, None, 15, 7]}, "customText": "3 9 20 null null 15 7"},
        {"label": "示例2 [1]", "input": {"arr": [1]}, "customText": "1"},
        {"label": "空树 []", "input": {"arr": []}, "customText": "[]"},
        {"label": "手算 [6,4,9,8]", "input": {"arr": [6, 4, 9, 8]}, "customText": "6 4 9 8"},
        {"label": "错法典型 [1,null,3,2,4]", "input": {"arr": [1, None, 3, 2, 4]}, "customText": "1 null 3 2 4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
