"""力扣 207 课程表 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/207.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        return completed == numCourses;",
    "        return completed > 0;"
)
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "当前在 ready 队列里、可以先修数为 0 的课"},
    {"type": "fill", "color": "orange", "text": "刚出队、正在完成并通知后续课"},
    {"type": "fill", "color": "green", "text": "已完成（completed 计数内）"},
    {"type": "fill", "color": "dim", "text": "仍在等待先修条件（need > 0）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "warn", "text": "错法：只要 completed > 0（能开始一门课）就返回 true"},
    {"type": "outline", "color": "rose", "text": "剩余没完成的课可能正卡在环里"},
]

CASES = [
    {"label": '2门简单依赖 [1,0]（正 true / 错 true）', "input": {"numCourses": 2, "prerequisites": [[1, 0]]}, "customText": "2 | [1,0]"},
    {"label": '2门互相等待（正 false / 错 false：开局就全卡死）', "input": {"numCourses": 2, "prerequisites": [[1, 0], [0, 1]]}, "customText": "2 | [1,0], [0,1]"},
    {"label": '局部成环：0能学、1与2互等（正 false / 错 true）', "input": {"numCourses": 3, "prerequisites": [[1, 0], [2, 1], [1, 2]]}, "customText": "3 | [1,0], [2,1], [1,2]"},
    {"label": '4门菱形依赖（正 true / 错 true）', "input": {"numCourses": 4, "prerequisites": [[1, 0], [2, 0], [3, 1], [3, 2]]}, "customText": "4 | [1,0], [2,0], [3,1], [3,2]"},
    {"label": '5门先顺后卡：0→1→2，3↔4互等（正 false / 错 true）', "input": {"numCourses": 5, "prerequisites": [[1, 0], [2, 1], [3, 2], [4, 3], [3, 4]]}, "customText": "5 | [1,0], [2,1], [3,2], [4,3], [3,4]"},
]

GENERATOR_JS = r"""
const n = input.numCourses;
const prereq = input.prerequisites.map(p => p.slice());
const buggy = modeKey === 'buggy';
const following = Array.from({ length: n }, () => []);
const needed = new Array(n).fill(0);
for (const [course, first] of prereq) {
  following[first].push(course);
  needed[course]++;
}
const initNeeded = needed.slice();
const ready = [];
for (let i = 0; i < n; i++) if (needed[i] === 0) ready.push(i);
let completed = 0;
const doneSet = new Set();
const frames = [];

const posOf = (i) => {
  // 把课程按编号排成一行或两排（保证有向边清晰）
  const perRow = Math.ceil(n / 2);
  if (n <= 6) {
    const spacing = Math.min(108, 560 / Math.max(n, 1));
    return { x: 340 + (i - (n - 1) / 2) * spacing, y: 130 };
  }
  const col = i % perRow, row = Math.floor(i / perRow);
  const spacing = Math.min(96, 560 / perRow);
  return { x: 340 + (col - (perRow - 1) / 2) * spacing, y: 80 + row * 115 };
};

const buildGraph = (opts = {}) => {
  const nodes = [], edges = [];
  const pos = [];
  for (let i = 0; i < n; i++) pos.push(posOf(i));
  prereq.forEach(([course, first], ei) => {
    const hl = opts.edgeFrom === first && opts.edgeTo === course;
    edges.push({
      from: 'c' + first, to: 'c' + course,
      curve: (pos[course].y === pos[first].y && Math.abs(course - first) > 1) ? -36 : 0,
      color: hl ? 'orange' : (doneSet.has(first) ? 'green' : 'slate'),
      width: hl ? 3 : 1.6,
      label: ''
    });
  });
  for (let i = 0; i < n; i++) {
    let cls = 'dim';
    if (doneSet.has(i)) cls = 'answer';
    else if (opts.cur === i) cls = 'compare';
    else if (ready.includes(i)) cls = 'active';
    const badges = [{ text: 'need=' + needed[i], color: doneSet.has(i) ? 'green' : (needed[i] === 0 ? 'blue' : 'rose'), pos: 'top' }];
    nodes.push({
      id: 'c' + i, x: pos[i].x, y: pos[i].y, shape: 'circle', r: 22,
      label: i, fontSize: 15, cls, badges
    });
  }
  return { width: 680, height: n > 6 ? 235 : 215, nodes, edges };
};

const makeRows = (opts = {}) => {
  return [
    { label: 'needed', cells: needed.map((v, i) => ({
        v, cls: opts.needHl === i ? 'compare' : (doneSet.has(i) ? 'dim' : (v === 0 ? 'active' : ''))
      })), pointers: [], boxes: [] },
    { label: 'ready', cells: ready.length ? ready.map((x, idx) => ({ v: x, cls: idx === 0 && opts.cur === x ? 'compare' : 'active' })) : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] },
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

pushF([7, 8, 9, 10, 11, 12, 13, 14], {}, {}, {
  vars: { 课程总数: n, 先修关系数: prereq.length, 有向图箭头: '先修课 → 后续课' },
  caption: `建图与初始入度：needed[i] 表示上第 i 门课前还差几门先修课（图中 need 徽章与下方 needed 行初始为 ${initNeeded.join(', ')}）`,
  title: 'Kahn 拓扑排序：用「剩余先修条件数」找能立刻开始的课',
  text: '先修对 [a,b] 表示学 a 前必须先学 b，所以画一条 b → a 的箭头，并给 needed[a] 加 1。needed[i] == 0 的课随时可学。节点上的 need 徽章会随消去动态变化。',
  tone: 'info'
});

pushF([15, 16, 17, 18], {}, {}, {
  vars: { 初始ready: '[' + ready.join(', ') + ']', completed: 0 },
  caption: `初始扫描：need 为 0 的课程 [${ready.join(', ')}] 全部进入 ready 队列，completed = 0`,
  title: `初始就绪队列 = [${ready.join(', ')}]`,
  text: ready.length ? '先进先出的队列按「谁先满足先修条件谁先学」的顺序取出课程；完成一门就尝试解锁它的后续课程。' : '注意：开局 ready 就是空的！说明每一门课都至少还要一门别的课先修，直接陷入死锁（存在环或自环）。',
  tone: ready.length ? 'info' : 'warn'
});

while (ready.length) {
  const current = ready.shift();
  doneSet.add(current);
  completed++;
  pushF([20, 21, 22, 23], { cur: current }, { cur: current }, {
    vars: { 出队course: current, completed, 队列剩余: ready.length },
    caption: `ready 队首 ${current} 出队，标记完成：completed 加 1 变为 ${completed}`,
    title: `第 21–23 行：完成课程 ${current}（completed = ${completed}）`,
    text: `接下来遍历 following[${current}]（以 ${current} 为先修课的后续课程列表：[${following[current].join(', ')}]），把它们的剩余先修数各减 1。`,
    tone: 'info'
  });
  for (const next of following[current]) {
    needed[next]--;
    const becameZero = needed[next] === 0;
    pushF([24, 25], { cur: current, edgeFrom: current, edgeTo: next, }, { needHl: next, cur: next }, {
      vars: { 通知后续课: next, 边: `${current} → ${next}`, 减后need: needed[next], 是否入队: becameZero ? `是，ready.push(${next})` : '否，还没归零' },
      caption: `沿边 ${current} → ${next} 消去一个先修条件：needed[${next}] 减到 ${needed[next]}${becameZero ? ' → 归零！入队 ready' : ''}`,
      title: `needed[${next}] = ${needed[next]}${becameZero ? '，触发入队' : '，仍需先修课'}`,
      text: becameZero ? `课程 ${next} 的所有先修条件都已满足，第 26–27 行把它 push 到 ready 队尾。` : `课程 ${next} 还需要 ${needed[next]} 门先修课完成，暂时留在原地等待。`,
      tone: becameZero ? 'success' : 'info'
    });
    if (becameZero) {
      ready.push(next);
      pushF([26, 27], { cur: current }, { cur: next }, {
        vars: { ready入队: next, 当前ready: '[' + ready.join(', ') + ']' },
        caption: `课程 ${next} 已加入 ready 队尾，当前就绪队列 = [${ready.join(', ')}]`,
        title: `ready.push(${next})`,
        text: '它会在前面的就绪课处理完之后被取出。',
        tone: 'info'
      });
    }
  }
}

const ans = completed === n;
const finalByBuggy = completed > 0;
if (buggy) {
  pushF([29], {}, {}, {
    vars: { completed, numCourses: n, 错法条件: 'completed > 0', 错法返回: finalByBuggy },
    caption: `错法第 29 行 return completed > 0：completed = ${completed} > 0 → 直接返回 ${finalByBuggy}，根本没核对是否修完全部 ${n} 门！`,
    title: `错法误报：completed = ${completed}（没完成数 ${n - completed} 门）却返回 true`,
    text: `没完成的课程编号是 [${Array.from({ length: n }, (_, i) => i).filter(i => !doneSet.has(i)).join(', ')}]——它们互相等待构成环，但错法只要「能开始一门课」就放行。`,
    tone: finalByBuggy && !ans ? 'warn' : 'info'
  });
}

pushF([29], {}, {}, {
  vars: { completed, numCourses: n, 判断式: `${completed} == ${n}`, 返回: buggy ? finalByBuggy : ans },
  caption: buggy
    ? `错法最终结果：${finalByBuggy}（实际 completed = ${completed}，numCourses = ${n}） · 答案JSON：${JSON.stringify(finalByBuggy)}`
    : `循环结束：completed = ${completed}，numCourses = ${n}，比较是否相等 → ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: buggy ? `错法返回 ${finalByBuggy}` : (ans ? '可以完成所有课程：completed == numCourses' : `无法完成所有课程：还差 ${n - completed} 门课卡在依赖环里`),
  text: buggy ? '错法把「只要有一门课能开始」当成「全部课程都能完成」。切回提交版对比最后一行的 completed == numCourses。' : (ans ? '所有课程都被顺利出队消去，说明先修关系图是一个无环有向图（DAG）。' : '队列已空但 completed < numCourses，剩下的课每个都至少缺一门先修课（成环），不存在合法学习顺序。'),
  tone: (buggy ? finalByBuggy : ans) === ans && !(buggy && finalByBuggy !== ans) ? 'success' : 'warn'
});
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
  // 支持 [1,0] 或 1,0 混写：先提取所有方括号对，若没有方括号则按空格/分号两两分组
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
  const key = a + ',' + b;
  if (seen.has(key)) throw new Error('先修对重复：[' + key + ']（题目保证互不相同）');
  seen.add(key);
}
return { numCourses: n, prerequisites: pairs };
"""

SPEC = {
    "id": "207",
    "title": "力扣 207 课程表（Kahn 拓扑消去判断能否学完）",
    "input_label": "选课程与先修：",
    "custom_placeholder": "自定义：3 | [1,0], [2,1], [1,2]",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：completed == numCourses 才返回 true", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只要 completed > 0 就返回 true", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
