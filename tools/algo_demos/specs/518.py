from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/518.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "已更新的凑法种数 ways[sum]"},
    {"type": "fill", "color": "orange", "text": "本轮累加的 sum 与来源 sum-coin"},
    {"type": "badge", "color": "blue", "text": "sum（当前金额）"},
]

GENERATOR_JS = r"""
const amount = input.amount, coins = input.coins;
const ways = new Array(amount + 1).fill(0);
ways[0] = 1;
const frames = [];

frames.push({
  array: ways.map((v, i) => ({ v, cls: i === 0 ? 'answer' : '' })),
  arrayLabel: 'ways',
  line: 9,
  vars: { amount, coins: `[${coins.join(',')}]`, 'ways[0]': 1 },
  caption: '外层遍历硬币、内层正序金额 → 求“组合数”（不重复计顺序）',
  title: `初始化完全背包：amount=${amount}`,
  text: '为什么**硬币在外、金额在内**？这样每枚硬币只会按固定顺序被使用，不会把 `1+2` 和 `2+1` 当成两种不同方案。'
});

for (const coin of coins) {
  for (let sum = coin; sum <= amount; sum++) {
    const prev = ways[sum];
    const from = ways[sum - coin];
    ways[sum] = prev + from;
    frames.push({
      array: ways.map((v, i) => ({ v, cls: (i === sum || i === sum - coin) ? 'compare' : (v > 0 ? 'answer' : '') })),
      arrayLabel: 'ways',
      pointers: [
        { idx: sum, label: `sum=${sum}`, pos: 'top', color: 'blue' },
        { idx: sum - coin, label: `来源`, pos: 'bottom', color: 'orange' }
      ],
      line: 12,
      vars: { coin, sum, prev, 'ways[sum-coin]': from, 'ways[sum]': ways[sum] },
      caption: `coin=${coin}：ways[${sum}] = ${prev} + ways[${sum - coin}](${from}) = ${ways[sum]}`,
      title: `硬币 ${coin} 更新金额 ${sum}`,
      text: `正序遍历允许同一枚硬币 \`${coin}\` 被重复选用（完全背包组合数）。`
    });
  }
}

frames.push({
  array: ways.map((v, i) => ({ v, cls: i === amount ? 'answer' : 'dim' })),
  arrayLabel: 'ways',
  line: 15,
  vars: { amount, answer: ways[amount] },
  caption: `返回 ways[${amount}] = ${ways[amount]}`,
  title: `结束：凑出 ${amount} 共 ${ways[amount]} 种组合`,
  text: `时间 O(amount × |coins|)，空间 O(amount)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：amount | 硬币列表，如：5 | 1 2 5');
const amount = Number(parts[0].trim());
const coins = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!Number.isInteger(amount) || amount < 0 || amount > 8) throw new Error('amount 需为 0~8 的整数');
if (!coins.length || coins.length > 4 || coins.some(c => !Number.isInteger(c) || c < 1)) {
  throw new Error('硬币需 1~4 个正整数');
}
return { amount, coins };
"""

SPEC = {
    "id": "518",
    "title": "力扣 518 零钱兑换 II（完全背包组合数）",
    "code": CODE,
    "input_label": "选金额：",
    "custom_placeholder": "amount | 硬币，如：5 | 1 2 5",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 5 | [1,2,5] → 4", "input": {"amount": 5, "coins": [1, 2, 5]}, "customText": "5 | 1 2 5"},
        {"label": "无解 3 | [2] → 0", "input": {"amount": 3, "coins": [2]}, "customText": "3 | 2"},
        {"label": "凑 4 | [1,2] → 3", "input": {"amount": 4, "coins": [1, 2]}, "customText": "4 | 1 2"},
        {"label": "边界 amount=0 → 1", "input": {"amount": 0, "coins": [1, 2]}, "customText": "0 | 1 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
