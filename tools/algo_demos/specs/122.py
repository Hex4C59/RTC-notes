from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/122.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    """int profit = 0;
        for (std::size_t day = 1; day < prices.size(); ++day) {
            int gain = prices[day] - prices[day - 1];
            if (gain > 0) profit += gain;
        }""",
    """int profit = 0, low = prices.empty() ? 0 : prices[0];
        for (int day = 1; day < static_cast<int>(prices.size()); ++day) {
            if (prices[day] - low > profit) profit = prices[day] - low;
            if (prices[day] < low) low = prices[day];
        }"""
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "int profit = 0, low = prices.empty() ? 0 : prices[0];" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：正在比较的相邻两天 [day-1, day]"},
    {"type": "fill", "color": "orange", "text": "橙底格：今天的价格 prices[day]"},
    {"type": "fill", "color": "green", "text": "绿底格：贡献正收益的上涨日，或正收益差值"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "orange", "text": "橙虚线框：错法固定的最低买入点 low 到今天 day"},
    {"type": "fill", "color": "rose", "text": "红底格：错法漏掉的后续波段正收益（单笔买卖规则下不能叠加）"},
    {"type": "fill", "color": "green", "text": "绿底格：目前单笔买卖利润最高的卖出日"},
]

GENERATOR_JS = r"""
const prices = input.slice();
const n = prices.length;
const buggy = modeKey === 'buggy';
let profit = 0;
const profitHist = Array(n).fill(null);
const diffCells = Array.from({ length: n }, (_, k) => k === 0 ? { v: '—', cls: 'placeholder' } : null);
const frames = [];

// 独立参考解：状态机 DP（每天结束时空手 cash / 持有 stock 的最大收益，允许无限次买卖但同一天买卖等价）
let cash = 0, hold = -1000000007;
for (let i = 0; i < n; i++) {
  const newCash = Math.max(cash, hold + prices[i]);
  const newHold = Math.max(hold, cash - prices[i]);
  cash = newCash; hold = newHold;
}
const brute = cash;

const buildRows = (opt = {}) => {
  const { day, low } = opt;
  const boxes = [];
  if (!buggy && day !== undefined && day >= 1 && day < n) {
    boxes.push({ from: day - 1, to: day, color: 'blue', style: 'dashed' });
  }
  if (buggy && low !== undefined && day !== undefined && low >= 0 && low < n && day >= low) {
    boxes.push({ from: low, to: day, color: 'orange', style: 'dashed', label: '单笔区间' });
  }
  const pCells = prices.map((p, k) => {
    let cls = '';
    if (!buggy) {
      if (k === day) cls = 'compare';
      else if (k < day && prices[k] - prices[k - 1] > 0) cls = 'answer';
    } else {
      if (opt.bestSellIdx !== undefined && k === opt.bestSellIdx) cls = 'answer';
      if (k === day) cls = 'compare';
      if (opt.missedGainIdx !== undefined && k === opt.missedGainIdx) cls = 'warn';
    }
    return { v: p, cls };
  });
  const ptrs = [];
  if (day !== undefined && day < n) ptrs.push({ idx: day, label: buggy ? 'day' : 'day', pos: 'top', color: 'blue' });
  if (!buggy && day >= 1 && day - 1 < n) ptrs.push({ idx: day - 1, label: 'day-1', pos: 'bottom', color: 'green' });
  const dCells = buggy
    ? prices.map((p, k) => {
        if (k === 0) return { v: '—', cls: 'placeholder' };
        const g = prices[k] - prices[k - 1];
        return { v: (g >= 0 ? '+' : '') + g, cls: g > 0 ? 'answer' : '' };
      })
    : diffCells.map(c => c || { v: '?', cls: 'placeholder' });
  const dLabel = '价差';
  return [
    { label: 'prices', cells: pCells, pointers: ptrs, boxes },
    { label: dLabel, cells: dCells, pointers: [], boxes: [] }
  ];
};

if (buggy) {
  let low = n > 0 ? prices[0] : 0;
  let lowIdx = 0, bestSellIdx = undefined;
  let bestPairProfit = -1;
  frames.push({
    rows: buildRows({ low: 0 }),
    vars: { low, profit },
    lines: [6],
    caption: `错法初始化：profit = 0, low = ${low}（把 II 题当成「只允许买卖一笔」来做，记录历史最低价）`,
    title: '错法：只允许一笔买卖的最大单笔利润',
    text: '这是 121 题（只允许一笔交易）的写法：找历史上最低的买入价，尝试在每个后面的日子卖出，只保留最大的一笔价差，收益不叠加。',
    tone: 'warn'
  });

  for (let day = 1; day < n; day++) {
    const gainVsLow = prices[day] - low;
    const newProfit = Math.max(profit, gainVsLow);
    if (gainVsLow === profit && newProfit > 0) { /* ties keep earlier bestSellIdx */ }
    if (newProfit !== profit || bestSellIdx === undefined) {
      if (newProfit >= profit) bestSellIdx = day;
    }
    const improved = newProfit > profit;
    profit = newProfit;
    const changedLow = prices[day] < low;
    const oldLow = low;
    if (changedLow) { low = prices[day]; lowIdx = day; }
    const dayGain = prices[day] - prices[day - 1];

    frames.push({
      rows: buildRows({ day, low: lowIdx, bestSellIdx }),
      vars: { day, 今天价格: prices[day], 最低买入价low: low, 当日差额: gainVsLow, profit },
      lines: improved ? [7, 8, 9, 10] : [7, 8, 9, 10],
      caption: `day=${day}：prices[${day}]-low = ${prices[day]}-${prices[day] - gainVsLow} = ${gainVsLow}，profit 更新为 ${profit}` + (changedLow ? `，同时最低价 low 从 ${oldLow} 更新为 ${low}` : ''),
      title: `单笔最大浮盈 profit = ${profit}`,
      text: `错法只允许一笔买卖，profit 始终等于「从最低买入日到之后某一天卖出」的最大差价（${prices[lowIdx]} → ${prices[bestSellIdx]}，赚 ${profit}）。注意上方相邻价差行里绿色正差虽然有好几段，错法却没有把它们加起来。`,
      tone: 'info'
    });
  }

  // 标注被漏掉的后续正收益段（在最低点之后、非当前单笔区间内的上涨，或所有未被单笔覆盖的正差）
  const same = profit === brute;
  frames.push({
    rows: buildRows({ day: n - 1, low: lowIdx, bestSellIdx, missedGainIdx: undefined }),
    vars: { 返回profit: profit, 正确累计正差: brute },
    lines: [11],
    caption: `错法循环结束返回 profit = ${profit} · 答案JSON：${JSON.stringify(profit)}`,
    title: same ? `错法本例返回 ${profit}（碰巧与正解一致）` : `错法只赚一笔返回 ${profit}（正确应为 ${brute}）`,
    text: same
      ? '本例所有正收益集中在一段（或只有一笔上涨），一笔买卖正好就能拿满全部利润，所以错法碰巧与多次交易结果相同。看 [2,5,3,6,7] 或 [1,5,1,5] 可看到分段上涨时错法少赚。'
      : `本题允许多次买卖，所有相邻正差都可以分别低买高卖获得：正确答案是把每个上涨夜的收益累加起来得到 ${brute}。错法沿用「一笔买卖」的贪心（先找到最低价 low=${prices[lowIdx]}，再只拿一次最大价差 ${profit}），遇到先涨一段、跌下来再涨一段的行情时，第二段涨幅就完全浪费了。`,
    tone: same ? 'success' : 'warn'
  });
  return frames;
}

frames.push({
  rows: buildRows({}),
  vars: { n, profit },
  lines: [6],
  caption: `初始化 profit = 0，准备枚举每个相邻日对 (day-1, day)`,
  title: '把一次跨多天的涨跌拆成相邻日收益',
  text: '假设今天买明天卖都允许，那么「第 a 天买、第 b 天卖」的差价正好等于中间每一天价格差 prices[d] - prices[d-1] 的总和。只要把所有正差留下来、负差丢弃，就是最大收益。',
  tone: 'info'
});

for (let day = 1; day < n; day++) {
  const gain = prices[day] - prices[day - 1];
  const before = profit;
  if (gain > 0) profit += gain;
  profitHist[day] = profit;
  diffCells[day] = { v: (gain >= 0 ? '+' : '') + gain, cls: gain > 0 ? 'answer' : '' };
  frames.push({
    rows: buildRows({ day }),
    vars: { day, 昨天价: prices[day - 1], 今天价: prices[day], gain, profit },
    lines: gain > 0 ? [7, 8, 9, 10] : [7, 8, 9, 10],
    caption: `第 ${day} 天：gain = ${prices[day]} - ${prices[day - 1]} = ${gain} ${gain > 0 ? `> 0，profit 从 ${before} 累加为 ${profit}` : `<= 0，不加，profit 保持 ${profit}`}`,
    title: gain > 0 ? `收下上涨差值 +${gain}，累计利润 ${profit}` : `非正差值 ${gain} 跳过，累计利润保持 ${profit}`,
    text: gain > 0
      ? `相邻两天价格上涨 ${gain}。对应操作就是「昨天买入、今天卖出」赚 ${gain}；如果昨天之前已经持仓，把今天卖出再明天买回的效果也等价于吃下这一段上涨，利润照样是 +${gain}。`
      : `今天不比昨天贵（差值 ${gain}），吃这一段只会亏或不赚，直接跳过（空仓等待），不影响前面已经赚到的利润 ${before}。`,
    tone: gain > 0 ? 'success' : 'info'
  });
}

const same = profit === brute;
frames.push({
  rows: buildRows({}),
  vars: { 返回profit: profit, 状态机DP验证: brute },
  lines: [11],
  caption: `循环结束，返回累计正收益 profit = ${profit} · 答案JSON：${JSON.stringify(profit)}`,
  title: `最大总利润 ${profit}`,
  text: `每晚最多持有一股的限制下，所有相邻正差之和就是收益的理论上界，而「每段上涨分别买卖、跌时空仓」正好能达到这个上界（持仓跨越平价日或直接连接相邻上涨段即可）。独立「空手/持仓」状态机 DP 计算结果也是 ${brute}。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const arr = text.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.some(x => !Number.isInteger(x))) throw new Error('请输入非负整数股价，如 7 1 5 3 6 4');
if (arr.length < 1 || arr.length > 12) throw new Error('天数需在 1~12 之间');
if (arr.some(x => x < 0 || x > 100000)) throw new Error('股价需在 0~100000 之间');
return arr;
"""

SPEC = {
    "id": "122",
    "title": "力扣 122 买卖股票的最佳时机 II（累计所有正差）",
    "mode_label": "写法对比：",
    "input_label": "选每日股价：",
    "custom_placeholder": "自定义如 2 5 3 6 7（1~12 个非负整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：累加所有正价差", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：沿用只能买卖一笔的写法", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 [2,5,3,6,7]（正 7 错 5）", "input": [2, 5, 3, 6, 7], "customText": "2 5 3 6 7"},
        {"label": "笔记错例 [1,5,1,5]（正 8 错 4）", "input": [1, 5, 1, 5], "customText": "1 5 1 5"},
        {"label": "追问二 [1,4,3,6]（正 6 错 5）", "input": [1, 4, 3, 6], "customText": "1 4 3 6"},
        {"label": "持续下跌 [6,5,2]（正 0 错 0）", "input": [6, 5, 2], "customText": "6 5 2"},
        {"label": "只有一天 [0]（正 0 错 0）", "input": [0], "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
