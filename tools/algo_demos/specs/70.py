from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/70.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("ways[0] = 1;", "ways[0] = 0;")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "step（当前正在计算的台阶）"},
    {"type": "fill", "color": "blue", "text": "ways[step-1] 与 ways[step-2]（两个来源）"},
    {"type": "fill", "color": "purple", "text": "刚写入的 ways[step]"},
    {"type": "fill", "color": "green", "text": "楼顶 ways[n]（最终答案）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "step"},
    {"type": "fill", "color": "blue", "text": "递推来源格"},
    {"type": "fill", "color": "purple", "text": "刚写入的 ways[step]"},
    {"type": "fill", "color": "rose", "text": "错法 ways[0]=0 导致算错的值"},
]

GENERATOR_JS = r"""
const n = input;
const buggy = modeKey === 'buggy';

let refFib = [1, 1];
for (let i = 2; i <= n; i++) refFib.push(refFib[i - 1] + refFib[i - 2]);
const refAns = refFib[n];

const ways = new Array(n + 1).fill(0);
const frames = [];

const view = (opts = {}) => ways.map((v, i) => {
  if (opts.answerMode) return { v, cls: i === n ? 'answer' : 'dim' };
  if (opts.errorMode) return { v, cls: i <= n ? 'warn' : '' };
  if (i === opts.target) return { v, cls: 'written' };
  if (opts.sources && opts.sources.includes(i)) return { v, cls: 'active' };
  if (opts.doneBefore !== undefined && i < opts.doneBefore) return { v, cls: 'answer' };
  return { v, cls: i <= 1 && i <= n ? '' : '' };
});

frames.push({
  array: view(), arrayLabel: 'ways',
  pointers: n <= 1 ? [] : [{ idx: 1, label: 'ways[1]', pos: 'top', color: 'blue' }],
  lines: [7],
  vars: { n, 数组长度: n + 1 },
  caption: `ways 开 ${n + 1} 格（下标 0~${n}），ways[i] 表示“刚好站到第 i 阶”的方法数`,
  title: '建立大小为 n+1 的 DP 表',
  text: `要站到第 n 阶，最后一步只有两种来法：从第 n−1 阶跨 1 步上来，或从第 n−2 阶跨 2 步上来。所以 ways 数组把每个台阶的答案存下来复用。这里用格子下标直接对应台阶编号（0 号格代表平地）。`
});

ways[0] = buggy ? 0 : 1;
frames.push({
  array: ways.map((v, i) => ({ v, cls: i === 0 ? (buggy ? 'warn' : 'answer') : '' })), arrayLabel: 'ways',
  pointers: [{ idx: 0, label: 'ways[0]', pos: 'top', color: 'orange' }],
  line: 8,
  vars: { 'ways[0]': ways[0] },
  caption: buggy ? '错法第 8 行 ways[0] = 0：平地格被错写成 0' : '第 8 行 ways[0] = 1：站在平地（第 0 阶）算一种“已经在起点”的方案',
  title: buggy ? '错法：ways[0] 被设成了 0' : '设置初值 ways[0] = 1',
  text: '`ways[0] = 1` 不是“爬了 0 级楼梯有 1 条路”，而是递推需要的基准值：比如算 ways[2] = ways[1] + ways[0] 时，那“直接一步跨 2 级上来”这条路正是由 ways[0] 贡献的 1。' + (buggy ? '错法把 ways[0] 设成了 0，少算了每一种“最后一步跨 2 级”的来源。' : ''),
  tone: buggy ? 'warn' : 'info'
});

ways[1] = 1;
frames.push({
  array: view({ doneBefore: 2 }), arrayLabel: 'ways',
  pointers: [{ idx: 1, label: 'ways[1]=1', pos: 'top', color: 'blue' }],
  line: 9,
  vars: { 'ways[0]': ways[0], 'ways[1]': 1 },
  caption: '第 9 行 ways[1] = 1：到第 1 阶只有“从平地跨 1 级”这 1 种方法',
  title: '设置初值 ways[1] = 1',
  text: '到第 1 阶只能走一次 1 级台阶，所以固定为 1。接下来从 step = 2 开始按公式填表。'
});

for (let step = 2; step <= n; step++) {
  const a = ways[step - 1], b = ways[step - 2];
  ways[step] = a + b;
  frames.push({
    array: view({ target: step, sources: [step - 1, step - 2], doneBefore: step }), arrayLabel: 'ways',
    pointers: [{ idx: step, label: `step=${step}`, pos: 'top', color: 'orange' }],
    lines: [10, 11],
    vars: { step, 'ways[step-1]': a, 'ways[step-2]': b, ['ways[' + step + ']']: ways[step] },
    caption: `ways[${step}] = ways[${step - 1}] + ways[${step - 2}] = ${a} + ${b} = ${ways[step]}`,
    title: `递推 ways[${step}] = ${ways[step]}`,
    text: `到第 ${step} 阶的路线可以按最后一步分成两类：最后跨 1 级的有 ways[${step - 1}] = ${a} 种，最后跨 2 级的有 ways[${step - 2}] = ${b} 种。两类互不重叠，相加得到 ${ways[step]} 种（蓝框两格是来源，黄底格是刚写入的结果）。`,
    tone: buggy ? 'warn' : 'info'
  });
}

const ans = ways[n];
const wrong = buggy && ans !== refAns;
frames.push({
  array: view({ answerMode: true, errorMode: wrong }), arrayLabel: 'ways',
  pointers: [],
  line: 13,
  vars: buggy ? { 错法结果: ans, 正确答案: refAns } : { 结果: ans },
  caption: `循环结束，返回 ways[${n}] = ${ans}`,
  title: wrong ? `错法结果：返回 ${ans}，正确答案应为 ${refAns}` : `返回 ways[${n}] = ${ans}`,
  text: wrong
    ? `ways[0] 被设成 0 后，整条数列少算了所有“从第 0 级直接起跳”的来源，变成 ${ways.slice(0, Math.min(n + 1, 7)).join(', ')}，整体往前错开了一位。n = ${n} 的正确答案是 ${refAns}。`
    : `ways[0] = 1、ways[1] = 1 起递推，n = ${n} 时共有 ${ans} 种不同走法。`,
  tone: wrong ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const v = Number(String(text).trim());
if (!Number.isInteger(v) || v < 1 || v > 15) throw new Error('n 请输入 1~15 的整数');
return v;
"""

SPEC = {
    "id": "70",
    "title": "力扣 70 爬楼梯（一维动态规划）",
    "modes": [
        {"key": "main", "label": "与提交版一致（ways[0]=1）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：ways[0]=0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选 n：",
    "custom_placeholder": "格式: 1~15 的整数，如 4",
    "cases": [
        {"label": "示例1 n=2", "input": 2, "customText": "2"},
        {"label": "示例2 n=3", "input": 3, "customText": "3"},
        {"label": "手算 n=4（错法典型）", "input": 4, "customText": "4"},
        {"label": "只有一阶 n=1", "input": 1, "customText": "1"},
        {"label": "递推多项 n=6", "input": 6, "customText": "6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
