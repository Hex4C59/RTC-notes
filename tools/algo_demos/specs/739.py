from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/739.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "temperatures[waiting.back()] < temperatures[today]",
    "temperatures[waiting.back()] <= temperatures[today]"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "temperatures[waiting.back()] <= temperatures[today]" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "蓝徽章 today：正在读的今天下标"},
    {"type": "fill", "color": "orange", "text": "橙底格：栈顶等待日或今天（正在比较）"},
    {"type": "fill", "color": "green", "text": "绿底格：已填好等待天数的日子"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "蓝徽章 today：正在读的今天下标"},
    {"type": "fill", "color": "rose", "text": "红底格：被错法 <= 条件误判为升温的相同温度（本来应等 0）"},
    {"type": "fill", "color": "green", "text": "绿底格：已填写的等待天数（可能已被错法填错）"},
]

GENERATOR_JS = r"""
const temps = input.slice();
const n = temps.length;
const buggy = modeKey === 'buggy';
const answer = Array(n).fill(0);
const filled = Array(n).fill(false);
const waiting = [];
const frames = [];

// 独立暴力参考解：逐日向后再找第一个严格更热的日子
const brute = [];
for (let i = 0; i < n; i++) {
  let w = 0;
  for (let j = i + 1; j < n; j++) if (temps[j] > temps[i]) { w = j - i; break; }
  brute.push(w);
}

const buildRows = (opt = {}) => {
  const tCells = temps.map((v, k) => {
    let cls = '';
    if (opt.wrongDay !== undefined && k === opt.wrongDay) cls = 'warn';
    else if (opt.topIdx !== undefined && k === opt.topIdx) cls = 'compare';
    else if (k === opt.today) cls = 'compare';
    else if (filled[k]) cls = 'answer';
    else if (opt.today !== undefined && k > opt.today) cls = 'placeholder';
    return { v, cls };
  });
  const aCells = answer.map((v, k) => ({
    v: filled[k] || opt.allDone ? String(v) : '0',
    cls: opt.wrongDay !== undefined && k === opt.wrongDay ? 'warn' : (filled[k] ? 'answer' : 'placeholder')
  }));
  const stackCells = waiting.length
    ? waiting.map((day, pos) => ({
        v: `${day}:${temps[day]}`,
        cls: pos === waiting.length - 1 && opt.markTop !== false ? 'compare' : '',
        hideIndex: true
      }))
    : [{ v: '空栈', cls: 'placeholder', hideIndex: true }];

  const ptrs = [];
  if (opt.today !== undefined && opt.today >= 0 && opt.today < n) ptrs.push({ idx: opt.today, label: 'today', pos: 'top', color: 'blue' });
  return [
    { label: '气温', cells: tCells, pointers: ptrs, boxes: [] },
    { label: 'answer', cells: aCells, pointers: [], boxes: [] },
    { label: '等待栈', cells: stackCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  vars: { waiting: '[]（空栈）', answer: JSON.stringify(answer) },
  line: 7,
  caption: 'answer 初始全为 0；等待栈按从底到顶（左到右）保存「下标:温度」，温度不升',
  title: '准备答案数组和单调栈',
  text: 'waiting 栈里存的是「还没等到更高温度的旧日期下标」，不直接存温度。栈内日期越靠上越新，对应的温度从底到顶不升高，这样今天一来就能从栈顶开始连续回答一批人。',
  tone: 'info'
});

for (let today = 0; today < n; today++) {
  while (waiting.length > 0) {
    const top = waiting[waiting.length - 1];
    const cond = buggy ? temps[top] <= temps[today] : temps[top] < temps[today];
    if (!cond) break;

    waiting.pop();
    answer[top] = today - top;
    filled[top] = true;
    const equalTemp = temps[top] === temps[today];
    frames.push({
      rows: buildRows({ today, wrongDay: buggy && equalTemp ? top : undefined }),
      vars: { today, 弹出day: top, 等待天数: `${today} - ${top} = ${today - top}`, 栈顶温度: temps[top] },
      lines: [9, 10, 11, 12, 13],
      caption: `第 ${top} 天（${temps[top]}°）在 ${today - top} 天后遇到今天（${temps[today]}°）` + (equalTemp ? '——注意两天同温' : ''),
      title: buggy && equalTemp ? `错法把同温当成升温：给第 ${top} 天填了 1` : `第 ${top} 天等到升温：answer[${top}] = ${today - top}`,
      text: (buggy && equalTemp
        ? `错法把第 9 行改成 <=，栈顶第 ${top} 天温度 ${temps[top]} 与今天温度 ${temps[today]} 明明相等、并没有升温，却被弹出并填上等待天数 ${today - top}。题目要求「更热」，同温不算升温，正确应保持等待。`
        : `栈顶第 ${top} 天的温度 ${temps[top]} 严格低于今天第 ${today} 天的温度 ${temps[today]}，且第 ${top} 天之后到今天之前没有更热的日子（否则它早被弹出了），所以今天就是它第一次升温。取 today - day = ${today} - ${top} = ${today - top}（不加 1，不相邻时不含今天本身），写进 answer[${top}]。`),
      tone: buggy && equalTemp ? 'warn' : 'info'
    });
  }

  const topNow = waiting.length ? waiting[waiting.length - 1] : -1;
  waiting.push(today);
  frames.push({
    rows: buildRows({ today, topIdx: topNow, markTop: false }),
    vars: { today, 栈内容: '[' + waiting.map(d => `${d}:${temps[d]}`).join(', ') + ']', answer已填: answer.filter((_, i) => filled[i]).length },
    lines: topNow >= 0 ? [9, 14] : [14],
    caption: `今天（下标 ${today}）压入等待栈顶；栈内温度从底到顶依次为 ${waiting.map(d => temps[d]).join(' ≤ ')}`,
    title: `第 ${today} 天入栈等待`,
    text: (topNow >= 0
      ? `栈顶第 ${topNow} 天的温度 ${temps[topNow]} ${buggy ? '小于' : '不小于'}今天温度 ${temps[today]}，while 条件不满足而停止弹出（${waiting.length > 1 ? '栈内仍保持温度不升序' : '栈内次序保持单调'}）。`
      : '栈已空（或本来就是空的），没有更早的待答日子可回答。') + ` 接着第 14 行把今天自己的下标 ${today} 压栈，它也要等未来的某天来解答。`,
    tone: 'info'
  });
}

// 收尾：留在栈里的日子 answer 本来就是 0
const got = answer.slice();
const same = JSON.stringify(got) === JSON.stringify(brute);
frames.push({
  rows: buildRows({ allDone: true }),
  vars: { 未出栈日子: waiting.length ? waiting.join(', ') : '无', 返回结果: JSON.stringify(got), 正确答案: JSON.stringify(brute) },
  line: 16,
  caption: `留在栈里的 ${waiting.length} 天之后再无更高温，保持初值 0 · 答案JSON：${JSON.stringify(got)}`,
  title: same ? `返回结果 ${JSON.stringify(got)}` : `错法结果与正确答案不同`,
  text: same
    ? (buggy
        ? '本例没有出现会触发 <= 误判的同温对（或同温相等时答案碰巧不受影响），错法返回值与正解一致。'
        : '每个日期最多进栈一次、出栈一次，合计 O(n)。凡是被弹出的日子都在第一次遇到更高温时被填上准确天数；扫描结束仍在栈里的日子后面不会再有更高温，保留初始的 0。')
    : `错法因 <= 把同温日子提前当作升温处理，改变了答案，正确结果应为 ${JSON.stringify(brute)}。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const arr = text.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.some(x => !Number.isInteger(x))) throw new Error('请输入空格分隔的整数温度');
if (arr.length > 12) throw new Error('温度个数最多 12 个');
if (arr.some(x => x < 30 || x > 100)) throw new Error('温度需在 30~100 之间（与题面范围一致）');
return arr;
"""

SPEC = {
    "id": "739",
    "title": "力扣 739 每日温度（单调栈存等待下标）",
    "mode_label": "写法对比：",
    "input_label": "选每日气温：",
    "custom_placeholder": "自定义如 72 70 70 73 71（1~12 个 30~100 整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：严格更热才弹出", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：栈顶 <= 今天也弹出", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算（正 [3,2,1,0,0] 错 [3,1,1,0,0]）", "input": [72, 70, 70, 73, 71], "customText": "72 70 70 73 71"},
        {"label": "同温反例 [100,100]（正 [0,0] 错 [1,0]）", "input": [100, 100], "customText": "100 100"},
        {"label": "先冷后平 [31,30,31]（正 [0,1,0] 错 [2,1,0]）", "input": [31, 30, 31], "customText": "31 30 31"},
        {"label": "官方例1（正 [1,1,4,2,1,1,0,0] 错碰巧同）", "input": [73, 74, 75, 71, 69, 72, 76, 73], "customText": "73 74 75 71 69 72 76 73"},
        {"label": "持续升温 [30,40,50,60]（正 [1,1,1,0]）", "input": [30, 40, 50, 60], "customText": "30 40 50 60"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
