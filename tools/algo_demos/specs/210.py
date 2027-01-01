"""力扣 210 课程表 II —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/210.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            following[first].push_back(course);\n            ++needed[course];",
    "            following[course].push_back(first);\n            ++needed[first];"
)
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "当前在 ready 队列中的就绪课程"},
    {"type": "fill", "color": "orange", "text": "刚出队并追加到 order 的课"},
    {"type": "fill", "color": "green", "text": "已写进 order 的课程"},
    {"type": "outline", "color": "rose", "text": "箭头 = 建图方向（提交版：先修课 → 后续课）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "warn", "text": "错法把箭头反过来建：following[course] 指向 first，needed[first] 加一"},
    {"type": "outline", "color": "rose", "text": "下方 order 里的顺序会与真实先修要求相反"},
]

CASES = [
    {"label": '官方例1 [1,0]（正 [0,1] / 错 [1,0] 完全颠倒）', "input": {"numCourses": 2, "prerequisites": [[1, 0]]}, "customText": "2 | [1,0]"},
    {"label": '官方例2 4门（正 [0,1,2,3] / 错 [3,1,2,0]）', "input": {"numCourses": 4, "prerequisites": [[1, 0], [2, 0], [3, 1], [3, 2]]}, "customText": "4 | [1,0], [2,0], [3,1], [3,2]"},
    {"label": '1门无条件（正 [0] / 错 [0] 碰巧同）', "input": {"numCourses": 1, "prerequisites": []}, "customText": "1 | []"},
    {"label": '1与2互等、0独立（正 [] / 错 []：不能交半截顺序）', "input": {"numCourses": 3, "prerequisites": [[2, 1], [1, 2]]}, "customText": "3 | [2,1], [1,2]"},
    {"label": '6门长链 1先修→0（正 [0,1,2,3,4,5] / 错 [5,4,3,2,1,0]）', "input": {"numCourses": 6, "prerequisites": [[5, 4], [4, 3], [3, 2], [2, 1], [1, 0]]}, "customText": "6 | [5,4], [4,3], [3,2], [2,1], [1,0]"},
]

GENERATOR_JS = r"""
const n = input.numCourses;
const prereq = input.prerequisites.map(p => p.slice());
const buggy = modeKey === 'buggy';
const following = Array.from({ length: n }, () => []);
const needed = new Array(n).fill(0);
for (const [course, first] of prereq) {
  if (!buggy) {
    following[first].push(course);
    needed[course]++;
  } else {
    following[course].push(first);
    needed[first]++;
  }
}
const ready = [];
for (let i = 0; i < n; i++) if (needed[i] === 0) ready.push(i);
const order = [];
const inOrder = new Set();
const frames = [];

const buildGraph = (opts = {}) => {
  const nodes = [], edges = [];
  const pos = [];
  const perRow = n <= 6 ? n : Math.ceil(n / 2);
  const spacing = Math.min(102, 560 / Math.max(perRow, 1));
  for (let i = 0; i < n; i++) {
    if (n <= 6) pos.push({ x: 340 + (i - (n - 1) / 2) * spacing, y: 135 });
    else pos.push({ x: 340 + ((i % perRow) - (perRow - 1) / 2) * spacing, y: 80 + Math.floor(i / perRow) * 115 });
  }
  // 画出程序内部 following 的真实箭头（错法模式下画的就是画反的箭头，方便对照）
  for (let from = 0; from < n; from++) {
    following[from].forEach(to => {
      const hl = opts.cur === from && opts.edgeTo === to;
      const inOrd = inOrder.has(from) && inOrder.has(to);
      edges.push({
        from: 'c' + from, to: 'c' + to,
        curve: Math.abs(from - to) > 1 ? -26 : 0,
        color: hl ? 'orange' : (buggy ? 'rose' : 'slate'),
        width: hl ? 3 : 1.6,
        label: ''
      });
    });
  }
  for (let i = 0; i < n; i++) {
    let cls = 'dim';
    if (inOrder.has(i)) cls = 'answer';
    else if (opts.cur === i) cls = 'compare';
    else if (ready.includes(i)) cls = 'active';
    const badges = [{ text: 'need=' + needed[i], color: inOrder.has(i) ? 'green' : (needed[i] === 0 ? 'blue' : 'rose'), pos: 'top' }];
    nodes.push({ id: 'c' + i, x: pos[i].x, y: pos[i].y, shape: 'circle', r: 22, label: i, fontSize: 15, cls, badges });
  }
  return { width: 680, height: n <= 6 ? 215 : 240, nodes, edges };
};

const makeRows = (opts = {}) => [
  { label: 'needed', cells: needed.map((v, i) => ({ v, cls: opts.needHl === i ? 'compare' : (inOrder.has(i) ? 'dim' : (v === 0 ? 'active' : '')) })), pointers: [], boxes: [] },
  { label: 'ready', cells: ready.length ? ready.map(x => ({ v: x, cls: 'active' })) : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] },
  { label: 'order', cells: order.length ? order.map((x, i) => ({ v: x, cls: opts.orderLast && i === order.length - 1 ? 'compare' : 'answer' })) : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] },
];

const pushF = (lines, gopts, ropts, extra) => {
  frames.push(Object.assign({
    graph: buildGraph(gopts),
    rows: makeRows(ropts),
    lines,
    vars: extra.vars || {},
    caption: extra.caption,
    title: extra.title,
    text: extra.text,
    tone: extra.tone || 'info'
  }, {}));
};

pushF([8, 9, 10, 11, 12, 13, 14, 15], {}, {}, {
  vars: { 课程数: n, 先修对数: prereq.length, 建边方向: buggy ? '错：后续课 course → 先修课 first' : '对：先修课 first → 后续课 course' },
  caption: buggy
    ? `错法建边：following[course].push_back(first) 且 needed[first]++，把「先修→后续」画成了「后续→先修」，当前 need = [${needed.join(', ')}]`
    : `正确建边：following[first].push_back(course) 且 needed[course]++，need = [${needed.join(', ')}] 表示每门课还差几门先修`,
  title: buggy ? '错法根因：把 [1,0]（学 1 前要先学 0）建成了 1 → 0 的依赖方向' : '建图方向：from = 先修课 first，to = 后续课 course',
  text: buggy ? '这样算出来的「先修条件数」变成了「有几门课把我当先修」，而 following 里存的也是反方向的课，最后输出的顺序恰好与要求相反。' : '下方 needed 行显示各课剩余先修条件数；节点上的 need 徽章同步更新。图中箭头画的是程序 following 表里的实际指向。',
  tone: buggy ? 'warn' : 'info'
});

pushF([16, 17, 18, 19, 20], {}, {}, {
  vars: { 初始ready: '[' + ready.join(', ') + ']', order: '[]' },
  caption: `把 needed == 0 的课程放入 ready：初始 ready = [${ready.join(', ')}]`,
  title: `初始就绪队列 ready = [${ready.join(', ')}]`,
  text: buggy ? '在反图里 need=0 的是「没有任何后续课依赖它」的终点课，从它开始学就完全本末倒置了。' : '队列从 0 到 n-1 顺序扫描加入，保证同层就绪课按编号从小到大依次出队（演示确定性）。',
  tone: 'info'
});

while (ready.length) {
  const current = ready.shift();
  order.push(current);
  inOrder.add(current);
  pushF([21, 22, 23, 24], { cur: current }, { orderLast: true }, {
    vars: { 出队: current, 追加到order: current, 当前order: '[' + order.join(', ') + ']', 剩余ready: ready.length },
    caption: `ready 弹出 ${current} 并追加进 order → order = [${order.join(', ')}]`,
    title: `第 23–24 行：课程 ${current} 记入学习顺序`,
    text: `下面消去所有从 ${current} 出发的 following 边，给对应课程的 needed 减 1。`,
    tone: 'info'
  });
  for (const next of following[current]) {
    needed[next]--;
    pushF([25, 26], { cur: current, edgeTo: next }, { needHl: next }, {
      vars: { 遍历边: `${current} → ${next}`, next: next, 减后needed: needed[next] },
      caption: `处理 following[${current}] 里的 ${next}：needed[${next}] 减到 ${needed[next]}${needed[next] === 0 ? '，归零准备入队' : ''}`,
      title: `needed[${next}] 减 1 → ${needed[next]}`,
      text: needed[next] === 0 ? `第 27 行触发 ready.push(${next})。` : `还不等于 0，继续等其他前置项。`,
      tone: needed[next] === 0 ? 'success' : 'info'
    });
    if (needed[next] === 0) {
      ready.push(next);
      pushF([27], { cur: current }, {}, {
        vars: { 入队: next, 当前ready: '[' + ready.join(', ') + ']' },
        caption: `needed[${next}] 归零，push 进 ready 队尾 → ready = [${ready.join(', ')}]`,
        title: `ready.push(${next})`,
        text: '它将在本轮队列后续位置被取出并加入 order。',
        tone: 'info'
      });
    }
  }
}

pushF([30], {}, {}, {
  vars: { order长度: order.length, numCourses: n, 是否相等: order.length === n },
  caption: `队列已空，检查第 30 行：order.size() = ${order.length}，numCourses = ${n}`,
  title: order.length === n ? 'order 收齐了所有课程，不需要返回空数组' : `order 长度 ${order.length} < ${n}：图里有环，第 30 行返回 {}`,
  text: order.length === n ? '顺序中排在后面的课程，其所有先修课都已经在它之前被 pop 并加入 order。' : '没进 order 的课程都在互相等待的环里，不能交一个「只学了部分课」的顺序糊弄过去。',
  tone: order.length === n ? 'success' : 'warn'
});

if (order.length !== n) {
  pushF([30], {}, {}, {
    vars: { 返回: '[]（空数组）' },
    caption: `返回空数组 {} · 答案JSON：${JSON.stringify([])}`,
    title: '无解：返回 []',
    text: '因为 order.size() != numCourses，第 30 行直接 return {}，不会执行第 31 行的 return order。',
    tone: 'warn'
  });
} else {
  // 检查 order 是否满足原始先修约束（用来给错法标注是否违反先修）
  let violated = [];
  for (const [course, first] of prereq) {
    if (order.indexOf(first) > order.indexOf(course)) violated.push(`[${course},${first}]`);
  }
  pushF([31], {}, {}, {
    vars: { 返回order: '[' + order.join(', ') + ']', 是否违反先修约束: violated.length ? '违反 ' + violated.join(' ') : '满足全部先修要求' },
    caption: buggy
      ? `错法返回 order = [${order.join(', ')}]${violated.length ? '，违反先修对 ' + violated.join(' ') + '（先修关系要求先学 ' + prereq.filter(p => violated.includes('[' + p[0] + ',' + p[1] + ']')).map(p => p[1])[0] + ' 再学 ' + prereq.filter(p => violated.includes('[' + p[0] + ',' + p[1] + ']')).map(p => p[0])[0] + '，这里排反了）' : '（碰巧满足）'} · 答案JSON：${JSON.stringify(order)}`
      : `order 长度 ${order.length} == numCourses，第 31 行返回 [${order.join(', ')}] · 答案JSON：${JSON.stringify(order)}`,
    title: buggy ? `错法交出的学习顺序 [${order.join(', ')}]` + (violated.length ? ' 不符合先修关系！' : ' 碰巧合规') : `合法学习顺序：[${order.join(', ')}]`,
    text: buggy ? '注意拓扑排序的箭头方向一旦建反，交出的顺序会把所有先修关系整体颠倒。210 题不能只看「返回非空」，必须逐个检查先修对先后位置。' : '每门课被放入 order 时，它的所有先修课都已经在 order 的前面，所以这是一个合法的拓扑序。',
    tone: buggy && violated.length ? 'warn' : 'success'
  });
}
return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
const parts = s.split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔「课程数」和「先修对」，如 4 | [1,0], [2,0], [3,1]');
const n = Number(parts[0].trim());
if (!Number.isInteger(n) || n < 1 || n > 12) throw new Error('课程数需为 1~12 的整数（便于画图），收到 ' + parts[0]);
const rest = parts[1].trim();
const pairs = [];
if (rest && rest !== '[]' && rest.toLowerCase() !== '无') {
  const bracketRe = /\[([^\]]*)\]/g;
  let m;
  while ((m = bracketRe.exec(rest)) !== null) {
    const toks = m[1].split(/[\s,，]+/).filter(Boolean);
    if (toks.length !== 2) throw new Error('每个先修对需恰好 2 个数：[a,b]');
    pairs.push(toks.map(Number));
  }
  if (!pairs.length) {
    const toks = rest.split(/[\s,，;；]+/).filter(Boolean);
    if (toks.length % 2 !== 0) throw new Error('不写方括号时需成对给出数字，如 1,0 2,0');
    for (let i = 0; i < toks.length; i += 2) pairs.push([Number(toks[i]), Number(toks[i + 1])]);
  }
}
const seen = new Set();
for (const [a, b] of pairs) {
  if (!Number.isInteger(a) || !Number.isInteger(b) || a < 0 || a >= n || b < 0 || b >= n) {
    throw new Error(`先修对 [${a},${b}] 超出课程编号 0..${n - 1}`);
  }
  if (a === b) throw new Error(`先修对 [${a},${a}] 课程不能以自己为先修（210 题保证 ai != bi）`);
  const key = a + ',' + b;
  if (seen.has(key)) throw new Error('先修对重复：[' + key + ']');
  seen.add(key);
}
return { numCourses: n, prerequisites: pairs };
"""

SPEC = {
    "id": "210",
    "title": "力扣 210 课程表 II（BFS 拓扑排序输出学习顺序）",
    "input_label": "选课程与先修：",
    "custom_placeholder": "自定义：4 | [1,0], [2,0], [3,1], [3,2]",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：following[first]→course、needed[course]++", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：箭头画反 following[course]→first", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
