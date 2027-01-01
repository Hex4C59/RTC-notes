"""力扣 399 除法求值 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/399.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            if (graph.count(start) == 0 || graph.count(goal) == 0) {\n"
    "                answers.push_back(-1.0);\n"
    "                continue;\n"
    "            }",
    "            if (start == goal) {\n"
    "                answers.push_back(1.0);\n"
    "                continue;\n"
    "            }"
)
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "outline", "color": "green", "text": "已确定比值 ratio 的变量节点"},
    {"type": "fill", "color": "blue", "text": "本次查询的起点分子"},
    {"type": "fill", "color": "orange", "text": "当前出队 / 正在通过它推算邻居"},
    {"type": "outline", "color": "rose", "text": "查询目标分母 goal"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "warn", "text": "错法特征：不问变量是否存在，只要 start==goal 就直接答 1"},
    {"type": "outline", "color": "green", "text": "已登记进图的变量"},
]

CASES = [
    {
        "label": '官方例1（正 [6,0.5,-1,1,-1] / 错 [6,0.5,-1,1,1]）',
        "input": {
            "equations": [["a", "b"], ["b", "c"]],
            "values": [2.0, 3.0],
            "queries": [["a", "c"], ["b", "a"], ["a", "e"], ["a", "a"], ["x", "x"]],
        },
        "customText": "a/b=2, b/c=3 | a/c, b/a, a/e, a/a, x/x",
    },
    {
        "label": '复盘例 m/n=4,n/p=2（正 [8,0.125,1,-1] / 错末项1）',
        "input": {
            "equations": [["m", "n"], ["n", "p"]],
            "values": [4.0, 2.0],
            "queries": [["m", "p"], ["p", "m"], ["p", "p"], ["x", "x"]],
        },
        "customText": "m/n=4, n/p=2 | m/p, p/m, p/p, x/x",
    },
    {
        "label": '两个不相通分量（正 [-1,-1,-1] / 错 [-1,-1,1]）',
        "input": {
            "equations": [["a", "b"], ["c", "d"]],
            "values": [2.0, 5.0],
            "queries": [["a", "d"], ["b", "c"], ["x", "x"]],
        },
        "customText": "a/b=2, c/d=5 | a/d, b/c, x/x",
    },
    {
        "label": '多字母变量名与小数比值（正 [2,-1,0.5] / 错同）',
        "input": {
            "equations": [["aa", "b"], ["cc", "d"]],
            "values": [0.5, 2.0],
            "queries": [["b", "aa"], ["cc", "aa"], ["d", "cc"]],
        },
        "customText": "aa/b=0.5, cc/d=2 | b/aa, cc/aa, d/cc",
    },
    {
        "label": '多条推导路径一致 a/b=2,a/c=4,b/c=2（正 [0.25,2] / 错同）',
        "input": {
            "equations": [["a", "b"], ["a", "c"], ["b", "c"]],
            "values": [2.0, 4.0, 2.0],
            "queries": [["c", "a"], ["b", "c"]],
        },
        "customText": "a/b=2, a/c=4, b/c=2 | c/a, b/c",
    },
]

GENERATOR_JS = r"""
const eqs = input.equations.map(e => e.slice());
const vals = input.values.slice();
const queries = input.queries.map(q => q.slice());
const buggy = modeKey === 'buggy';

const graph = {};
const addEdge = (u, v, w) => { if (!graph[u]) graph[u] = []; graph[u].push({ to: v, w }); };
for (let i = 0; i < eqs.length; i++) {
  const a = eqs[i][0], b = eqs[i][1], v = vals[i];
  addEdge(a, b, v);
  addEdge(b, a, 1.0 / v);
}

const nodesSet = new Set();
eqs.forEach(([a, b]) => { nodesSet.add(a); nodesSet.add(b); });
const names = Array.from(nodesSet).sort();
const frames = [];

const fmt = (x) => {
  if (x === -1) return '-1';
  const r = Math.round(x * 1e9) / 1e9;
  return String(Number(r.toPrecision(10)));
};

const buildGraph = (opts = {}) => {
  const nodes = [], edges = [];
  const pos = {};
  const cx = 340, cy = 175, R = Math.min(128, 68 + names.length * 6);
  names.forEach((name, i) => {
    const ang = names.length === 1 ? -Math.PI / 2 : (-Math.PI / 2 + 2 * Math.PI * i / names.length);
    pos[name] = { x: cx + (names.length > 1 ? R * 1.55 * Math.cos(ang) : 0), y: cy + (names.length > 1 ? R * 0.78 * Math.sin(ang) : 0) };
  });
  const pairSeen = new Set();
  for (let i = 0; i < eqs.length; i++) {
    const a = eqs[i][0], b = eqs[i][1];
    const key = [a, b].sort().join('|');
    if (pairSeen.has(key)) continue;
    pairSeen.add(key);
    const hl = opts.hlPair && opts.hlPair.includes(a) && opts.hlPair.includes(b);
    edges.push({
      from: a, to: b, curve: 0, both: true,
      color: hl ? 'orange' : 'slate', width: hl ? 2.8 : 1.5,
      label: ''
    });
  }
  names.forEach(name => {
    let cls = '';
    if (opts.ratioMap && Object.prototype.hasOwnProperty.call(opts.ratioMap, name)) cls = 'answer';
    if (opts.visitedNodes && opts.visitedNodes.includes(name)) cls = opts.goal === name ? 'answer' : 'active';
    if (opts.cur === name) cls = 'compare';
    const isStart = opts.start === name, isGoal = opts.goal === name;
    const badges = [];
    if (isStart) badges.push({ text: '起点', color: 'blue', pos: 'top' });
    if (isGoal) badges.push({ text: '目标', color: 'rose', pos: 'bottom' });
    if (opts.ratioMap && Object.prototype.hasOwnProperty.call(opts.ratioMap, name) && name !== opts.start) {
      badges.push({ text: name + '/' + (opts.start || '') + '=' + fmt(opts.ratioMap[name]), color: 'green', pos: 'top' });
    }
    nodes.push({
      id: name, x: pos[name].x, y: pos[name].y, w: 64, h: 38, rx: 10,
      label: name, fontSize: name.length > 2 ? 12 : 15,
      cls, badges
    });
  });
  return { width: 680, height: 345, nodes, edges };
};

const makeRows = (opts = {}) => {
  const q = opts.queue || [];
  const rmap = opts.ratioMap || {};
  const keys = Object.keys(rmap);
  return [
    { label: '队列', cells: q.length ? q.map(k => ({ v: k, cls: 'placeholder', hideIndex: true })) : [{ v: '空', cls: 'placeholder', hideIndex: true }], pointers: [], boxes: [] },
    { label: '比值', cells: keys.length ? keys.map(k => ({ v: `${k}:${fmt(rmap[k])}`, text: `${k}:${fmt(rmap[k])}`, cls: opts.goal && k === opts.goal ? 'active' : 'answer', hideIndex: true })) : [{ v: '空', cls: 'placeholder', hideIndex: true }], pointers: [], boxes: [] },
  ];
};

const pushF = (lines, gopts, ropts, extra) => {
  frames.push({
    graph: buildGraph(gopts),
    rows: makeRows(ropts),
    lines,
    vars: extra.vars || {},
    caption: extra.caption,
    title: extra.title,
    text: extra.text,
    tone: extra.tone || 'info'
  });
};

pushF([13, 14, 15, 16, 17, 18, 19], {}, {}, {
  vars: { 等式数: eqs.length, 图节点数: names.length, 有向边数: names.length ? eqs.length * 2 : 0 },
  caption: `先建带权有向图：每条 ${eqs.map((e, i) => `${e[0]}/${e[1]}=${vals[i]}`).join('、')} 都拆成正向权 ${vals[0]} 与反向倒数两条边（共 ${eqs.length * 2} 条有向边）`,
  title: '建图思想：把除法关系转成路径乘积，中间变量像分式约分一样消掉',
  text: `例如 a/b = 2 建 a→b（权 2）和 b→a（权 1/2）。求 a/c 时，只要找一条从 a 到 c 的路把沿途边权连乘：a/b × b/c = (a/b)×(b/c) = a/c，b 正好约掉。注意双向箭头上方标的是正向关系，反方向走要乘它的倒数（详情看变量 chips 与讲解）。`,
  tone: 'info'
});
// 修正第 0 帧 caption 里写死 vals[0] 的问题（下面单独推一条准确的初始帧覆盖）——直接在前一帧生成后改最后一项 caption
frames[0].caption = `先建带权有向图：${eqs.map((e, i) => `${e[0]}/${e[1]}=${vals[i]}`).join('，')}；每条关系建正反两条边（正向权 = 值，反向权 = 1/值），共 ${eqs.length * 2} 条有向边`;

const answers = [];
const answersRaw = [];

for (let qi = 0; qi < queries.length; qi++) {
  const start = queries[qi][0], goal = queries[qi][1];
  const startIn = Object.prototype.hasOwnProperty.call(graph, start);
  const goalIn = Object.prototype.hasOwnProperty.call(graph, goal);

  pushF([21, 22, 23], { start, goal, hlPair: [start, goal] }, {}, {
    vars: { 当前查询: `${start} / ${goal}`, 起点在图中: startIn ? '是' : '否', 终点在图中: goalIn ? '是' : '否' },
    caption: `第 ${qi + 1} 个查询 ${start} / ${goal}：先检查 ${start} 与 ${goal} 是否都在已知图里`,
    title: `处理查询 [${start}, ${goal}]`,
    text: `题意规定：只要查询里出现没在任何等式里出现过的变量名，答案一律是 -1.0（哪怕是 x/x 也一样）。`,
    tone: 'info'
  });

  if (!buggy) {
    if (!startIn || !goalIn) {
      answers.push(-1.0); answersRaw.push(-1.0);
      pushF([24, 25, 26, 27], { start, goal }, {}, {
        vars: { start存在: startIn, goal存在: goalIn, 本次答案: -1.0 },
        caption: `${start} 存在=${startIn}、${goal} 存在=${goalIn}：存在未定义变量，直接 push_back(-1.0) 并 continue`,
        title: `返回 -1.0：${!startIn ? start : goal} 不在已知条件中`,
        text: '第 24–27 行的存在性检查必须先于任何「同名等于 1」的 shortcut。即使 start 和 goal 是同一个未知名 x/x，也返回 -1。',
        tone: 'warn'
      });
      continue;
    }
  } else {
    if (start === goal) {
      answers.push(1.0); answersRaw.push(1.0);
      pushF([24, 25, 26, 27], { start, goal }, {}, {
        vars: { start: start, goal: goal, 错法判断: 'start == goal 成立', 本次答案: '1.0（未查存在性！）' },
        caption: `错法第 24 行只判断 start == goal：${start} == ${goal} 成立，根本没查它在不在图里就 push 1.0！`,
        title: `错法中招：未知变量 ${start}/${start} 被错答成 1.0（正确答案应为 -1.0）`,
        text: '「任何东西除以它自己等于 1」的前提是它是一个有定义的量。如果 x 从未在任何等式里出现过，x/x 按题目规定返回 -1.0。',
        tone: 'warn'
      });
      continue;
    }
    pushF([24], { start, goal }, {}, {
      vars: { start: start, goal: goal, 相等: '否', 存在性检查: '错法未做（若起点不在图里 C++ graph.at 会抛异常）' },
      caption: `错法只检查了 start != goal，没查变量是否存在，直接进入 BFS`,
      title: '错法跳过了 graph.count 存在性检查',
      text: '本组演示若起点在图内则 BFS 结果与正确版相同，只有 start==goal 的未定义变量会被错答。',
      tone: 'info'
    });
  }

  const ratio = { [start]: 1.0 };
  const queue = [start];
  pushF([28, 29, 30, 31], { start, goal, cur: start, ratioMap: ratio }, { queue, ratioMap: ratio, goal }, {
    vars: { 入队: start, 初始ratio: `${start}:1.0`, 目标: goal },
    caption: `初始化 BFS：队列放入 ${start}，记 ratio[${start}] = 1.0（表示 ${start}/${start} = 1）`,
    title: `查询 ${start}/${goal}：从比值 1.0 出发寻找通往 ${goal} 的路径`,
    text: `ratio[x] 记录的是当前起点 ${start} 除以 x 的比值（${start}/x）。当 x = goal 时，ratio[goal] 就是所求的 ${start}/${goal}。`,
    tone: 'info'
  });

  while (queue.length > 0 && !Object.prototype.hasOwnProperty.call(ratio, goal)) {
    const current = queue.shift();
    const adjList = graph[current] || [];
    pushF([32, 33, 34], { start, goal, cur: current, ratioMap: ratio }, { queue, ratioMap: ratio, goal }, {
      vars: { 出队current: current, 当前比值: `${start}/${current} = ${fmt(ratio[current])}`, 邻居数: adjList.length, 队列剩余: queue.length },
      caption: `出队 current = ${current}（已知 ${start}/${current} = ${fmt(ratio[current])}），开始检查它的 ${adjList.length} 条出边`,
      title: `第 33–35 行：从 ${current} 向外连乘推算相邻变量`,
      text: `因为 ${start}/${current} = ${fmt(ratio[current])}，只要知道边权 ${current}/邻居 = weight，就有 ${start}/邻居 = ratio[${current}] × weight。`,
      tone: 'info'
    });
    for (let k = 0; k < adjList.length; k++) {
      const { to: next, w } = adjList[k];
      if (Object.prototype.hasOwnProperty.call(ratio, next)) {
        pushF([36], { start, goal, cur: current, hlPair: [current, next], ratioMap: ratio }, { queue, ratioMap: ratio, goal }, {
          vars: { 边: `${current}→${next}`, 边权: fmt(w), 邻居next: next, 结果: 'ratio 已有该键，continue' },
          caption: `邻居 ${next} 已在 ratio 表里（比值 = ${fmt(ratio[next])}），跳过不重复入队`,
          title: `第 36 行防环去重：${next} 已经访问过`,
          text: '图的边可能形成环，已经登记过比值的变量不会再走第二条路——因为输入保证条件无矛盾，任意一条路径算出的值都一样。',
          tone: 'info'
        });
        continue;
      }
      ratio[next] = ratio[current] * w;
      queue.push(next);
      pushF([35, 36, 37, 38, 39], { start, goal, cur: current, hlPair: [current, next], ratioMap: ratio }, { queue, ratioMap: ratio, goal }, {
        vars: { 经过边: `${current}→${next}（权 ${fmt(w)}）`, 乘法算式: `${fmt(ratio[current])} × ${fmt(w)} = ${fmt(ratio[next])}`, 新节点: next, 是否为目标: next === goal ? '是！' : '否' },
        caption: `新节点 ${next}：ratio[${next}] = ratio[${current}] × weight = ${fmt(ratio[current] / w * w)} × ${fmt(w)} → 化简为 ${fmt(ratio[next])}，并入队`,
        title: `第 37 行：${start}/${next} = ${fmt(ratio[next])}（推导出 ${start}/${next}）`,
        text: `更精确地说，走的是边 ${current}→${next}（${current}/${next} = ${fmt(w)}），所以 ${start}/${next} = (${start}/${current}) × (${current}/${next}) = ${fmt(ratio[current] / w)} × ${fmt(w)} = ${fmt(ratio[next])}。` + (next === goal ? ' 这正是目标分母 goal！' : ' 继续把它放进队列等后续扩展。'),
        tone: next === goal ? 'success' : 'info'
      });
    }
  }

  const found = Object.prototype.hasOwnProperty.call(ratio, goal);
  if (found) {
    const rounded = ratio[goal];
    answers.push(rounded); answersRaw.push(rounded);
    pushF([41, 42], { start, goal, ratioMap: ratio }, { queue, ratioMap: ratio, goal }, {
      vars: { 查询: `${start}/${goal}`, 返回比值: fmt(ratio[goal]), 加入answers: rounded },
      caption: `ratio 表里有 ${goal}：answers.push_back(ratio[${goal}]) → 答案 ${fmt(ratio[goal])}`,
      title: `查询 ${start}/${goal} 的答案 = ${fmt(ratio[goal])}`,
      text: '第一次到达 goal 时 BFS 已走通一条最短边数路径，乘积就是精确的除法结果（末帧 JSON 对浮点尾差做 10 位有效数字规整）。',
      tone: 'success'
    });
  } else {
    answers.push(-1.0); answersRaw.push(-1.0);
    pushF([43, 44], { start, goal, ratioMap: ratio }, { queue, ratioMap: ratio, goal }, {
      vars: { 队列状态: '已空', ratio键: '[' + Object.keys(ratio).join(', ') + ']', 本次答案: -1.0 },
      caption: `队列已空也没找到 ${goal}（它能到达的变量只有 ${Object.keys(ratio).join(', ')}）：push_back(-1.0)`,
      title: `${start} 与 ${goal} 不在同一个连通分量中，返回 -1.0`,
      text: '两边名字虽然都在等式里出现过，但它们属于互不相通的两组等式，没有任何路径能把它们约到一起。',
      tone: 'warn'
    });
  }
}

const normAns = answersRaw.slice();
frames.push({
  graph: buildGraph(),
  rows: makeRows(),
  lines: [46],
  vars: { 返回数组: '[' + normAns.map(fmt).join(', ') + ']', 查询数: queries.length },
  caption: `全部 ${queries.length} 个查询处理完毕，返回 [${normAns.map(fmt).join(', ')}] · 答案JSON：${JSON.stringify(normAns)}`,
  title: `最终结果：[${normAns.map(fmt).join(', ')}]`,
  text: buggy ? '对比切回提交版：看看未定义变量的 x/x 在提交版里如何被第 24 行存在性检查挡下并返回 -1。' : '每个查询独立做一次 BFS，单次查询时间 O(V+E)（V≤40 个小变量），空间 O(V)。',
  tone: buggy && JSON.stringify(normAns).includes('-1') && queries.some(q => q[0] === q[1] && !nodesSet.has(q[0])) ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
const parts = s.split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔「等式」与「查询」，如 a/b=2, b/c=3 | a/c, b/a, x/x');
const nameRe = /^[a-zA-Z0-9]{1,5}$/;
const eqToks = parts[0].split(/[,，;；\n]+/).map(x => x.trim()).filter(Boolean);
if (!eqToks.length || eqToks.length > 10) throw new Error('等式数量需 1~10 条');
const equations = [], values = [];
for (const t of eqToks) {
  const m = t.match(/^([a-zA-Z0-9]+)\s*\/\s*([a-zA-Z0-9]+)\s*=\s*([0-9]*\.?[0-9]+)$/);
  if (!m) throw new Error('等式格式错误「' + t + '」，应为 a/b=2');
  if (!nameRe.test(m[1]) || !nameRe.test(m[2])) throw new Error('变量名需 1~5 位字母或数字：' + m[1] + ', ' + m[2]);
  const v = Number(m[3]);
  if (!(v > 0) || v > 1000000) throw new Error('比值需为 0~1000000 之间的正数（不能为 0）：' + t);
  equations.push([m[1], m[2]]);
  values.push(v);
}
const qToks = parts[1].split(/[,，;；\n]+/).map(x => x.trim()).filter(Boolean);
if (!qToks.length || qToks.length > 12) throw new Error('查询数量需 1~12 个');
const queries = [];
for (const t of qToks) {
  const m = t.match(/^([a-zA-Z0-9]+)\s*\/\s*([a-zA-Z0-9]+)$/);
  if (!m) throw new Error('查询格式错误「' + t + '」，应为 a/c');
  if (!nameRe.test(m[1]) || !nameRe.test(m[2])) throw new Error('变量名需 1~5 位字母或数字：' + t);
  queries.push([m[1], m[2]]);
}
return { equations, values, queries };
"""

SPEC = {
    "id": "399",
    "title": "力扣 399 除法求值（带权图 BFS 路径连乘）",
    "input_label": "选等式与查询：",
    "custom_placeholder": "自定义：a/b=2, b/c=3 | a/c, b/a, x/x",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：先查变量是否存在再 BFS 连乘", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：开头见 start==goal 就直接答 1.0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
