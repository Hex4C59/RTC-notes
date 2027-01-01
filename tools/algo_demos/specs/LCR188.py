from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR188.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "day（当前假设买入日）"},
    {"type": "badge", "color": "orange", "text": "highestLater（右侧最高卖价）"},
    {"type": "fill", "color": "green", "text": "目前为止的最佳买卖组合"},
]

GENERATOR_JS = r"""
const prices = input.prices.slice();
const n = prices.length;
const frames = [];

if (n < 2) {
  frames.push({
    array: prices.map(v => ({ v, cls: 'dim' })),
    arrayLabel: 'prices',
    line: 7,
    vars: { n, '返回': 0 },
    caption: `天数 ${n} < 2，无法完成“买入再卖出”，直接返回 0`,
    title: '初始化：天数不足 2 天',
    text: '题目要求在不同的日子先买后卖，少于 2 天时利润只能是 `0`。'
  });
  frames.push({
    array: prices.map(v => ({ v, cls: 'answer' })),
    arrayLabel: 'prices',
    line: 7,
    vars: { '返回': 0 },
    caption: '返回 0',
    title: '结束：最大利润为 0',
    text: '没有合法的交易对，返回 `0`。',
    tone: 'success'
  });
  return frames;
}

let highestLater = prices[n - 1];
let sellIdx = n - 1;
let best = 0;
let bestBuy = -1, bestSell = -1;

frames.push({
  array: prices.map((v, i) => ({ v, cls: i === n - 1 ? 'compare' : '' })),
  arrayLabel: 'prices',
  pointers: [{ idx: sellIdx, label: `max=${highestLater}`, pos: 'bottom', color: 'orange' }],
  lines: [8, 9],
  vars: { highestLater, best: 0 },
  caption: `从右往左扫：先把最后一天 prices[${n - 1}] = ${highestLater} 记作右侧最高价`,
  title: `初始化 highestLater = ${highestLater}`,
  text: '固定买入日 `day` 时，卖价一定是 `day` 严格右边所有价格里的最大值 `highestLater`。'
});

for (let day = n - 2; day >= 0; day--) {
  const profit = highestLater - prices[day];
  const improved = profit > best;
  const oldBest = best;
  if (improved) {
    best = profit;
    bestBuy = day;
    bestSell = sellIdx;
  }
  const updateMax = prices[day] > highestLater;
  frames.push({
    array: prices.map((v, i) => ({
      v,
      cls: i === day ? 'active' : (i === sellIdx ? 'compare' : (improved && i === bestBuy ? 'answer' : (i > day ? 'dim' : '')))
    })),
    arrayLabel: 'prices',
    pointers: [
      { idx: day, label: `day=${day}`, pos: 'top', color: 'blue' },
      { idx: sellIdx, label: `max=${highestLater}`, pos: 'bottom', color: 'orange' }
    ],
    lines: [11, 12, 13],
    vars: { day, buy: prices[day], highestLater, profit, best: improved ? `${oldBest}→${best}` : best },
    caption: `profit = ${highestLater} - ${prices[day]} = ${profit}${improved ? '（刷新 best!）' : ''}${updateMax ? `；随后最高价更新为 ${prices[day]}` : ''}`,
    title: `检查 day=${day}（买价 ${prices[day]}）→ 利润 ${profit}`,
    text: `先用严格右侧的最高价 \`${highestLater}\` 减去当天买价 \`${prices[day]}\` 得 \`${profit}\`；再把 \`${prices[day]}\` 纳入 \`highestLater\` 供更早的日子使用。`,
    tone: improved ? 'success' : 'info'
  });
  if (updateMax) {
    highestLater = prices[day];
    sellIdx = day;
  }
}

frames.push({
  array: prices.map((v, i) => ({ v, cls: (best > 0 && (i === bestBuy || i === bestSell)) ? 'answer' : 'dim' })),
  arrayLabel: 'prices',
  pointers: best > 0 ? [
    { idx: bestBuy, label: '买入', pos: 'top', color: 'green' },
    { idx: bestSell, label: '卖出', pos: 'bottom', color: 'green' }
  ] : [],
  line: 15,
  vars: { best, '交易': best > 0 ? `买@${bestBuy}(${prices[bestBuy]}) 卖@${bestSell}(${prices[bestSell]})` : '不交易' },
  caption: best > 0 ? `最佳方案：第 ${bestBuy} 天买(${prices[bestBuy]})、第 ${bestSell} 天卖(${prices[bestSell]})，利润 ${best}` : '全程无赚钱机会，返回 0',
  title: `结束：最大利润为 ${best}`,
  text: '时间 O(n)，额外空间 O(1)。从右往左确保买入日严格早于卖出日。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 12 || nums.some(x => !Number.isInteger(x) || x < 0)) {
  throw new Error('请输入 1~12 个非负整数，如：3 6 2 9 8 5');
}
return { prices: nums };
"""

SPEC = {
    "id": "LCR188",
    "title": "LCR 188 买卖芯片的最佳时机（倒序维护右侧最高价）",
    "code": CODE,
    "input_label": "选价格：",
    "custom_placeholder": "非负整数数组，如：3 6 2 9 8 5",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 [3,6,2,9,8,5]", "input": {"prices": [3, 6, 2, 9, 8, 5]}, "customText": "3 6 2 9 8 5"},
        {"label": "示例 2 [8,12,15,7,3,10]", "input": {"prices": [8, 12, 15, 7, 3, 10]}, "customText": "8 12 15 7 3 10"},
        {"label": "手算例 [8,2,5,1,6]", "input": {"prices": [8, 2, 5, 1, 6]}, "customText": "8 2 5 1 6"},
        {"label": "边界 全下跌 [9,7,4,1]", "input": {"prices": [9, 7, 4, 1]}, "customText": "9 7 4 1"},
        {"label": "边界 单天 [5]", "input": {"prices": [5]}, "customText": "5"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
