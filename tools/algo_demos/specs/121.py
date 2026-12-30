from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/121.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = """#include <vector>
#include <algorithm>

class Solution {
public:
    int maxProfit(std::vector<int>& prices) {
        int minPrice = *std::min_element(prices.begin(), prices.end());
        int maxPrice = *std::max_element(prices.begin(), prices.end());
        return maxPrice - minPrice; // 错法：不管哪天先出现，直接最大减最小
    }
};"""

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "day（今天：假想的卖出日）"},
    {"type": "badge", "color": "purple", "text": "min（此前最低买价所在的位置）"},
    {"type": "fill", "color": "orange", "text": "今天卖出的价格格"},
    {"type": "fill", "color": "green", "text": "最佳买卖区间（买在前、卖在后）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "purple", "text": "min（全排最低价的下标）"},
    {"type": "badge", "color": "orange", "text": "max（全排最高价的位置）"},
    {"type": "fill", "color": "orange", "text": "错法直接相减的最大、最小格"},
    {"type": "fill", "color": "green", "text": "正确答案对应的合法买卖区间（对照）"},
]

GENERATOR_JS = r"""
const prices = Array.isArray(input) ? input : input.prices;
const n = prices.length;
const buggy = modeKey === 'buggy';

// 正确参考解（返回最佳收益和对应的买、卖下标，仅用于末帧展示与对错核对）
const solveRef = () => {
  let minP = prices[0], minIdx = 0, best = 0, bIdx = 0, sIdx = 0;
  for (let d = 1; d < n; d++) {
    const pf = prices[d] - minP;
    if (pf > best) { best = pf; bIdx = minIdx; sIdx = d; }
    if (prices[d] < minP) { minP = prices[d]; minIdx = d; }
  }
  return { best: best, buy: bIdx, sell: sIdx };
};
const ref = solveRef();

const frames = [];

if (!buggy) {
  let cheapest = prices[0], best = 0, minIdx = 0, bestBuy = 0, bestSell = 0;

  frames.push({
    array: prices.map((v, i) => ({ v: v, cls: i === 0 ? 'answer' : '' })),
    arrayLabel: 'prices',
    pointers: [{ idx: 0, label: `min=${cheapest}`, pos: 'bottom', color: 'purple' }],
    line: 8,
    vars: { cheapest: cheapest, best: 0 },
    caption: '第 0 天只能先当买价记下来：最低价 cheapest = prices[0]，最佳收益 best = 0',
    title: '初始化：最低价取首格价格，最大收益先设 0',
    text: 'prices[0] 是第 0 天（下标 0）的股价。今天之前没有更便宜的可买日，所以 `cheapest = prices[0]`。`best = 0` 代表「允许不交易」，后面只有正收益才会更新它。'
  });

  for (let day = 1; day < n; day++) {
    const price = prices[day];
    const profit = price - cheapest;
    const oldBest = best, oldCheapest = cheapest, oldMinIdx = minIdx;

    // 帧 1：计算今天卖的 profit
    frames.push({
      array: prices.map((v, i) => {
        if (i === day) return { v: v, cls: 'compare' };
        if (i === minIdx) return { v: v, cls: 'answer', ring: 'green-dashed' };
        return { v: v, cls: i < day ? 'dim' : '' };
      }),
      arrayLabel: 'prices',
      pointers: [
        { idx: day, label: `day=${day}`, pos: 'top', color: 'blue' },
        { idx: minIdx, label: `min=${cheapest}`, pos: 'bottom', color: 'purple' }
      ],
      boxes: minIdx < day ? [{ from: minIdx, to: day, color: 'purple', style: 'dashed', label: `买 ${minIdx} → 卖 ${day}` }] : [],
      line: 11,
      vars: { day: day, cheapest: cheapest, profit: profit, best: best },
      caption: `profit = 今天卖价 ${price} − 过去最低价 ${cheapest} = ${profit}（买在下标 ${minIdx}，卖在下标 ${day}，买日严格早于卖日）`,
      title: `第 ${day} 天（价格 ${price}）：今天卖能赚 ${profit}`,
      text: `今天把股票卖掉，能选的买入日必须在今天之前（下标 < ${day}），而过去所有买价里最低的是 ${cheapest}（在下标 ${minIdx}）。所以最大可能差价就是 ${price} − ${cheapest} = ${profit}` + (profit <= 0 ? '。差价 ≤ 0，今天不值得卖，不更新 best。' : '。')
    });

    // 帧 2：更新 best 与 cheapest
    best = Math.max(best, profit);
    cheapest = Math.min(cheapest, price);
    if (price < oldCheapest) minIdx = day;
    if (profit > oldBest) { bestBuy = oldMinIdx; bestSell = day; }

    const updBestText = best !== oldBest
      ? `best = max(${oldBest}, ${profit}) = ${best}（刷新了历史最佳！）`
      : `best = max(${oldBest}, ${profit}) = ${oldBest}（历史最佳不变）`;
    const updCheapestText = cheapest !== oldCheapest
      ? `cheapest = min(${oldCheapest}, ${price}) = ${cheapest}（出现了更低的买价，紫色 min 徽章移到第 ${day} 天）`
      : `cheapest = min(${oldCheapest}, ${price}) = ${cheapest}（最低买价仍是 ${cheapest}）`;

    frames.push({
      array: prices.map((v, i) => {
        if (i === minIdx) return { v: v, cls: 'answer', ring: 'green-dashed' };
        if (i === day) return { v: v, cls: cheapest === price ? 'written' : 'compare' };
        return { v: v, cls: i < day ? 'dim' : '' };
      }),
      arrayLabel: 'prices',
      pointers: [{ idx: minIdx, label: `min=${cheapest}`, pos: 'bottom', color: 'purple' }],
      lines: [12, 13],
      vars: { best: best, cheapest: cheapest, profit: profit },
      caption: `${updBestText}；${updCheapestText}`,
      title: `更新两个记录：best = ${best}，cheapest = ${cheapest}`,
      text: `先用今天刚算的 profit 尝试更新历史最好收益（保住过去已经找到的好买卖），再把今天的价格纳入以后可选的买入日。注意顺序：先算 profit 再更新 cheapest，保证 minIdx 不会等于 day 造成「同一天买又同一天卖」。`
    });
  }

  const finalArr = prices.map((v, i) => {
    if (best > 0 && (i === bestBuy || i === bestSell)) return { v: v, cls: 'answer' };
    return { v: v, cls: 'dim' };
  });
  frames.push({
    array: finalArr,
    arrayLabel: 'prices',
    pointers: best > 0 ? [
      { idx: bestBuy, label: `买:${prices[bestBuy]}`, pos: 'bottom', color: 'green' },
      { idx: bestSell, label: `卖:${prices[bestSell]}`, pos: 'top', color: 'green' }
    ] : [],
    boxes: best > 0 ? [{ from: bestBuy, to: bestSell, color: 'green', style: 'solid' }] : [],
    line: 15,
    vars: { 最大利润: best },
    caption: best > 0 ? `最大利润是 ${best}：在下标 ${bestBuy} 以 ${prices[bestBuy]} 买入，在下标 ${bestSell} 以 ${prices[bestSell]} 卖出` : '所有合法买卖差价都 ≤ 0，不交易，返回 0',
    title: `结束：返回 best = ${best}`,
    text: best > 0
      ? `循环结束时 best = ${best}，对应的买、卖下标为 ${bestBuy} 和 ${bestSell}（${bestBuy} < ${bestSell}，先买后卖合法）。注意不能返回最后一天的 profit，必须返回全程最好的 best。`
      : '整段价格一路不升或持平，任何先买后卖的差价都 ≤ 0，而题目允许不交易，所以最大收益是 0。',
    tone: 'success'
  });
} else {
  let minP = prices[0], maxP = prices[0], minIdx = 0, maxIdx = 0;
  for (let i = 1; i < n; i++) {
    if (prices[i] < minP) { minP = prices[i]; minIdx = i; }
    if (prices[i] > maxP) { maxP = prices[i]; maxIdx = i; }
  }
  frames.push({
    array: prices.map((v, i) => ({ v: v, cls: (i === minIdx || i === maxIdx) ? 'compare' : '' })),
    arrayLabel: 'prices',
    pointers: [
      { idx: minIdx, label: `min=${minP}`, pos: 'bottom', color: 'purple' },
      { idx: maxIdx, label: `max=${maxP}`, pos: 'top', color: 'orange' }
    ],
    lines: [7, 8],
    vars: { minPrice: minP, maxPrice: maxP },
    caption: `错法先扫全排找出最小值 ${minP}（下标 ${minIdx}）和最大值 ${maxP}（下标 ${maxIdx}），不管它们谁在前谁在后`,
    title: '错法：直接找全排最低与最高价',
    text: '错法没有沿着时间顺序推进，而是把整段价格的最低价和最高价分别挑出来。但题目要求先买后卖——如果最低点出现在最高点之后，这笔「低价买、高价卖」根本没法发生。'
  });

  const badAns = maxP - minP;
  const wrongOrder = maxIdx < minIdx && minP !== maxP;
  const isWrong = badAns !== ref.best;
  frames.push({
    array: prices.map((v, i) => {
      if (i === minIdx || i === maxIdx) return { v: v, cls: isWrong ? 'warn' : 'compare' };
      if (isWrong && ref.best > 0 && (i === ref.buy || i === ref.sell)) return { v: v, cls: 'answer' };
      return { v: v };
    }),
    arrayLabel: 'prices',
    pointers: [
      { idx: minIdx, label: `min下标=${minIdx}`, pos: 'bottom', color: 'purple' },
      { idx: maxIdx, label: `max下标=${maxIdx}`, pos: 'top', color: 'orange' }
    ],
    boxes: (ref.best > 0 && isWrong) ? [{ from: ref.buy, to: ref.sell, color: 'green', style: 'solid', label: '合法最优买卖' }] : [],
    line: 9,
    vars: { 'max − min': badAns, 正确答案: ref.best },
    caption: isWrong
      ? `maxPrice − minPrice = ${maxP} − ${minP} = ${badAns}，但正确答案应为 ${ref.best}${wrongOrder ? `（下标 ${maxIdx} 的最高价早于下标 ${minIdx} 的最低价，不能先卖后买）` : ''}`
      : `这组输入里 maxIdx(${maxIdx}) > minIdx(${minIdx}) 或差价为 0，错法碰巧答对`,
    title: isWrong ? `错法结果：返回 ${badAns}，正确答案应为 ${ref.best}` : `本例返回 ${badAns}（碰巧正确）`,
    text: isWrong
      ? (wrongOrder
          ? `全排最高价 ${maxP} 在下标 ${maxIdx}，最低价 ${minP} 在下标 ${minIdx}，最高价出现得更早。题目规定「先买入再卖出」，这两格不能配成一笔交易。错法忽略下标先后直接相减得到 ${badAns}，真实最大收益应是 ${ref.best}。`
          : `虽然算出了 ${badAns}，但逐日枚举先买后卖的真实最大收益是 ${ref.best}（错法把全局极值直接配对，忽略了中间可能更优的局部配对或顺序限制）。`)
      : `本例全排最低价下标 ${minIdx} 不在最高价下标 ${maxIdx} 之后（或最高最低价相等、差价为 0），错法直接相减得到的 ${badAns} 恰好也是正确答案。切到「错法典型 [5,1]」或官方示例 2 就能看到它算错。`,
    tone: isWrong ? 'warn' : 'info'
  });
}
return frames;
"""

PARSE_JS = r"""
const parts = text.split(/[\s,，、]+/).filter(Boolean);
if (!parts.length) throw new Error('请输入至少 1 天的价格');
if (parts.length > 12) throw new Error('最多演示 12 天的价格');
const nums = parts.map(s => {
  if (!/^\d+$/.test(s)) throw new Error(`“${s}” 不是非负整数（股价不能为负）`);
  return Number(s);
});
return nums;
"""

SPEC = {
    "id": "121",
    "title": "力扣 121 买卖股票的最佳时机（一次遍历）",
    "input_label": "选价格：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义股价序列，如 7 1 5 3 6 4",
    "modes": [
        {"key": "main", "label": "与提交版一致（cheapest / best）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：全排最大减最小", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "示例1 [7,1,5,3,6,4]", "input": [7, 1, 5, 3, 6, 4], "customText": "7 1 5 3 6 4"},
        {"label": "示例2 [7,6,4,3,1]", "input": [7, 6, 4, 3, 1], "customText": "7 6 4 3 1"},
        {"label": "笔记手算 [7,2,5,1,4]", "input": [7, 2, 5, 1, 4], "customText": "7 2 5 1 4"},
        {"label": "只有一天 [8]", "input": [8], "customText": "8"},
        {"label": "错法典型 [5,1]", "input": [5, 1], "customText": "5 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
