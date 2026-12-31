from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/502.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "while (next < n && projects[next].first <= w)",
    "if (next < n && projects[next].first <= w)",
    1,
)
assert CODE_BUGGY != CODE_MAIN and len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底格 + next 徽章：按门槛升序排好的项目指针位置（格内文字为 门槛/利润）"},
    {"type": "fill", "color": "green", "text": "绿底格：当前已经能做、已放进利润最大堆的项目利润（左端为堆顶最高利润）"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮刚选中执行并赚到手的项目利润"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底格：本轮明明满足门槛 capital ≤ w 却因错法用 if 没被拉进利润堆的项目（错过立即解锁的机会）"},
    {"type": "fill", "color": "green", "text": "绿底格：本轮真正放进利润堆的项目（最多只放一个，左端为堆顶）"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮执行的项目的利润"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const k = input.k;
let w = input.w;
const profits = input.p.slice();
const capital = input.c.slice();
const n = profits.length;

// 项目按 (capital, profit) 排序，与提交版 std::pair 默认字典序一致
const projects = profits.map((p, i) => ({ c: capital[i], p, origIdx: i })).sort((x, y) => (x.c !== y.c ? x.c - y.c : x.p - y.p));
let next = 0;
const available = []; // 最大堆，左端显示最高利润
const chosenProfits = [];
const frames = [];
let skippedAffordable = new Set(); // 记录错法曾「够得着却没拉进来」的项目排序下标

const sortedAvail = () => available.slice().sort((a, b) => b - a);

const buildRows = (pushedIdxSet, chosenIdx) => {
  const cells0 = projects.map((pr, idx) => {
    let cls = '';
    if (idx >= next) cls = 'placeholder';
    if (pushedIdxSet && pushedIdxSet.has(idx)) cls = 'active';
    else if (skippedAffordable.has(idx)) cls = 'warn';
    else if (idx < next) cls = 'dim';
    return { v: `${pr.c}/${pr.p}`, cls, hideIndex: true, title: `原下标${pr.origIdx} 门槛${pr.c} 利润${pr.p}` };
  });
  const av = sortedAvail();
  const cells1 = av.map((p, idx) => ({ v: p, cls: idx === 0 ? 'compare' : '', hideIndex: true }));
  return [
    { label: '项目', cells: cells0, pointers: next < projects.length ? [{ idx: next, label: 'next', color: 'blue' }] : [], boxes: [] },
    {
      label: '利润堆',
      cells: cells1,
      pointers: av.length ? [{ idx: 0, label: '堆顶', color: 'blue' }] : [],
      boxes: [],
    },
    {
      label: '已做',
      cells: chosenProfits.map((p, idx) => ({ v: p, cls: idx === chosenIdx ? 'active' : 'answer' })),
      pointers: [],
      boxes: [],
    },
  ];
};

frames.push({
  rows: buildRows(null, -1),
  lines: [9, 10, 11, 12, 13, 14, 15, 16],
  vars: { 初始资金w: w, 最多次数k: k, 项目数n: n },
  caption: `k=${k}，初始资金 w=${w}：项目按「门槛/利润」排好序（${projects.map(p => p.c + '/' + p.p).join('，')}），准备逐轮解锁`,
  title: 'IPO：低门槛排序扫指针 + 高利润最大堆',
  text: '把项目按启动门槛 capital 从小到大排序。用指针 next 指向第一个尚未检查的项目；每轮把「当前资金 w 够得着」的所有项目利润一次性推进最大堆，再从堆里挑最高利润的那个项目做。',
  tone: 'info',
});

for (let round = 0; round < k; round++) {
  const pushedSet = new Set();
  if (!buggy) {
    while (next < n && projects[next].c <= w) {
      available.push(projects[next].p);
      pushedSet.add(next);
      frames.push({
        rows: buildRows(pushedSet, -1),
        lines: [19, 20, 21, 22],
        vars: { 轮次: round + 1, 当前资金w: w, 拉入利润: projects[next].p, 该项目门槛: projects[next].c, 剩余next位置: next + 1 },
        caption: `while 条件 projects[next].c=${projects[next].c} ≤ w=${w} 成立：把利润 ${projects[next].p} 推进利润堆，next 前进到 ${next + 1}`,
        title: `持续解锁：门槛 ${projects[next].c} 不超过当前资金 ${w}`,
        text: '第 19 行是 while 循环：只要下一个项目的门槛 still ≤ w，就把它收入利润堆并继续看后一个。本轮不做完资金就不会变，因此本轮内「能不能启动」对所有新项目都一样。',
        tone: 'info',
      });
      next++;
    }
    frames.push({
      rows: buildRows(pushedSet, -1),
      lines: [19],
      vars: { 轮次: round + 1, 当前资金w: w, 停止原因: next >= n ? 'next 已到末尾（所有项目都检查完）' : `下一门槛 ${projects[next].c} > w=${w}`, 本轮新入堆数: pushedSet.size },
      caption: `解锁扫描结束：共把 ${pushedSet.size} 个可做的项目放进利润堆`,
      title: `本轮可启动项目已全部入堆（共 ${pushedSet.size} 个）`,
      text: `此时利润堆里装着所有当前资金做得起的未做项目，下一步直接从堆里拿最高利润。`,
      tone: 'info',
    });
  } else {
    // 错法 if：只检查一次 next，把恰好门槛 <= w 的第一个项目推进去，后面的同门槛项目全部漏掉
    const missedNow = [];
    let peek = next;
    while (peek < n && projects[peek].c <= w) { missedNow.push(projects[peek].c + '/' + projects[peek].p); peek++; }
    if (next < n && projects[next].c <= w) {
      available.push(projects[next].p);
      pushedSet.add(next);
      // 把其余「也够门槛却本轮没进堆」的位置标记为红格警示
      for (let j = next + 1; j < peek; j++) skippedAffordable.add(j);
      const pulledProfit = projects[next].p;
      next++;
      frames.push({
        rows: buildRows(pushedSet, -1),
        lines: [19, 20, 21],
        vars: {
          轮次: round + 1,
          当前资金w: w,
          只拉入利润: pulledProfit,
          本轮漏掉的利润: missedNow.length > 1
            ? '[' + Array.from({ length: peek - next }, (_, k) => projects[next + k].p).join(', ') + ']'
            : '无',
          执行后next: next,
        },
        caption: `错法 if 只拉了一个项目（利润 ${pulledProfit}）就停下，next 走到 ${next}！本来还有 ${Math.max(0, missedNow.length - 1)} 个够条件的项目被留在原地`,
        title: `错法把 while 写成 if：只解锁了 1 个项目就停`,
        text: missedNow.length > 1
          ? `当前资金 w=${w} 明明同时够启动 ${missedNow.length} 个项目（门槛/利润分别为 ${missedNow.join('、')}），错法却只把第一个塞进利润堆，剩下的项目（红底格）本轮被排除在选择之外。`
          : `当前资金 w=${w} 只够启动这 1 个项目（门槛/利润为 ${missedNow.join('')}），if 与 while 这一步结果相同。`,
        tone: missedNow.length > 1 ? 'warn' : 'info',
      });
    } else {
      frames.push({
        rows: buildRows(pushedSet, -1),
        lines: [19],
        vars: { 轮次: round + 1, 当前资金w: w, 结果: 'if 条件不成立，本轮没有新项目入堆' },
        caption: `if 条件不成立：next 位置门槛不满足（或 next 已到末尾）`,
        title: '本轮没有新项目满足门槛',
        text: '没有新解锁的项目，看看利润堆里是否还有之前剩下没做的。',
        tone: 'info',
      });
    }
  }

  if (!available.length) {
    frames.push({
      rows: buildRows(pushedSet, -1),
      lines: [23],
      vars: { 轮次: round + 1, 最终资金w: w, 结束原因: '利润堆为空（没有能做的项目了）' },
      caption: `第 23 行 available 为空，break 提前结束循环，返回资金 w = ${w}`,
      title: `没有可做的项目，提前结束（剩余轮次不再增加资金）`,
      text: '剩余可用轮次虽然还没用完，但再怎么做也不会有新项目能启动，直接 break 返回当前 w。',
      tone: 'info',
    });
    break;
  }

  const bestProfit = Math.max(...available);
  const removeIdx = available.indexOf(bestProfit);
  available.splice(removeIdx, 1);
  w += bestProfit;
  chosenProfits.push(bestProfit);
  frames.push({
    rows: buildRows(pushedSet, chosenProfits.length - 1),
    lines: [24, 25],
    vars: { 选中最高利润: bestProfit, 新资金w: w, 剩余可选项目: available.length },
    caption: `第 24~25 行：从利润堆取出最高利润 ${bestProfit}，资金 w 变为 ${w}`,
    title: `执行最高利润项目：资金 ${w - bestProfit} + ${bestProfit} = ${w}`,
    text: `做完这个项目赚到的利润永久加进本金 w，下一轮就能解锁更多高门槛的项目。`,
    tone: 'info',
  });
}

frames.push({
  rows: buildRows(null, chosenProfits.length - 1),
  lines: [27],
  vars: { 最终资金w: w, 依次赚取利润: '[' + chosenProfits.join(', ') + ']' },
  caption: `答案JSON：${w}`,
  title: `最终资金 w = ${w}`,
  text: `按顺序赚取的利润依次为 [${chosenProfits.join(', ')}]，加上初始本金后最终资本为 ${w}。`,
  tone: 'info',
});

return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('输入不能为空：格式为 k | 初始w | 利润列表 | 门槛列表，如 2 | 1 | 1 4 2 6 | 0 3 0 5');
const parts = s.split('|');
if (parts.length !== 4) throw new Error('请用竖线 | 分成四段：k | 初始w | 利润列表 | 门槛列表');
const parseIntStrict = (t, name) => {
  const x = String(t).trim();
  if (!/^\d+$/.test(x)) throw new Error(`${name} "${x}" 必须是非负整数`);
  const v = Number(x);
  if (v > 1000000) throw new Error(`${name} 不能大于 1000000`);
  return v;
};
const k = parseIntStrict(parts[0], 'k');
if (k < 1 || k > 20) throw new Error('k 需在 1~20 之间');
const w = parseIntStrict(parts[1], '初始w');
const parseArr = (txt, name) => {
  const toks = txt.trim().split(/[\s,，]+/).filter(Boolean);
  if (toks.length < 1 || toks.length > 12) throw new Error(`${name} 长度需在 1~12 之间`);
  return toks.map(t => parseIntStrict(t, name));
};
const p = parseArr(parts[2], '利润列表');
const c = parseArr(parts[3], '门槛列表');
if (p.length !== c.length) throw new Error(`利润列表长度(${p.length})与门槛列表长度(${c.length})必须相等`);
return { k, w, p, c };
"""

SPEC = {
    "id": "502",
    "title": "力扣 502 IPO（按门槛解锁 + 最大利润堆）",
    "modes": [
        {"key": "main", "label": "与提交版一致：while 把所有够门槛的项目入堆", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：把解锁 while 写成只执行一次的 if", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选示例：",
    "custom_placeholder": "自定义：k | 初始w | 利润列表 | 门槛列表，如 2 | 1 | 1 4 2 6 | 0 3 0 5",
    "cases": [
        {"label": "笔记错法例 k=2 w=1（正 7 错 4）", "input": {"k": 2, "w": 1, "p": [1, 4, 2, 6], "c": [0, 3, 0, 5]}, "customText": "2 | 1 | 1 4 2 6 | 0 3 0 5"},
        {"label": "笔记自测 2|0|1,2,3|0,1,1（正 4 错 3）", "input": {"k": 2, "w": 0, "p": [1, 2, 3], "c": [0, 1, 1]}, "customText": "2 | 0 | 1 2 3 | 0 1 1"},
        {"label": "不够门槛 1|0|3|1（正 0 错碰巧 0）", "input": {"k": 1, "w": 0, "p": [3], "c": [1]}, "customText": "1 | 0 | 3 | 1"},
        {"label": "不能重复选 5|0|1|0（正 1 错碰巧 1）", "input": {"k": 5, "w": 0, "p": [1], "c": [0]}, "customText": "5 | 0 | 1 | 0"},
        {"label": "利润为 0 项目 2|1|0,4|1,2（正 1 错碰巧 1）", "input": {"k": 2, "w": 1, "p": [0, 4], "c": [1, 2]}, "customText": "2 | 1 | 0 4 | 1 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
