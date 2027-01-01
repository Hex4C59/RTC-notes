from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/123.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "int nextHoldTwo = std::max(holdTwo, cashOne - price);",
    "int nextHoldTwo = std::max(holdTwo, cashTwo - price);",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当天股票价格"},
    {"type": "fill", "color": "green", "text": "绿底格：当前记录的最大现金状态"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当天股票价格"},
    {"type": "fill", "color": "rose", "text": "错法：第二次买入改从 cashTwo 出钱（已经做完 2 笔又开第 3 笔）"},
    {"type": "fill", "color": "green", "text": "绿底格：四个状态变量当前值"},
]

GENERATOR_JS = r"""
const prices = input.prices.map(Number);
const buggy = modeKey === 'buggy';
const n = prices.length;
const frames = [];

// 独立参考解：暴力枚举不超过 2 笔非重叠交易（至多选 4 个递增时点 b1<s1<=b2<s2）
let refBest = 0;
for (let b1 = 0; b1 < n; b1++) {
  for (let s1 = b1 + 1; s1 < n; s1++) {
    refBest = Math.max(refBest, prices[s1] - prices[b1]);
    for (let b2 = s1; b2 < n; b2++) {
      for (let s2 = b2 + 1; s2 < n; s2++) {
        refBest = Math.max(refBest, (prices[s1] - prices[b1]) + (prices[s2] - prices[b2]));
      }
    }
  }
}

let holdOne = -prices[0], cashOne = 0, holdTwo = -prices[0], cashTwo = 0;
let curDay = 0;

const makeRows = (opt = {}) => {
  const pCells = prices.map((p, d) => ({
    v: p,
    cls: d === curDay ? 'compare' : (d < curDay ? 'dim' : ''),
    hideIndex: false,
  }));
  const pPtrs = curDay >= 0 && curDay < n ? [{ idx: curDay, label: `第${curDay + 1}天`, pos: 'top', color: 'orange' }] : [];
  const st = [
    { name: 'hold1 持1股', v: holdOne },
    { name: 'cash1 做完1笔', v: cashOne },
    { name: 'hold2 持2笔股', v: holdTwo },
    { name: 'cash2 做完2笔', v: cashTwo },
  ];
  const sCells = st.map((x, i) => ({
    v: x.v,
    cls: opt.badIdx === i ? 'warn' : (opt.hiIdx !== undefined && opt.hiIdx.includes(i) ? 'written' : 'answer'),
    hideIndex: true,
  }));
  return [
    { label: '股价', cells: pCells, pointers: pPtrs, boxes: [] },
    { label: '状态值', cells: sCells, pointers: [], boxes: [
      { from: 0, to: 1, label: '第 1 笔交易', color: 'blue' },
      { from: 2, to: 3, label: '第 2 笔交易', color: 'purple' },
    ] },
  ];
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  lines: [7, 8, 9, 10],
  vars: { holdOne, cashOne, holdTwo, cashTwo },
  caption: `第 7–10 行初始化：holdOne=holdTwo=−${prices[0]}，cashOne=cashTwo=0`,
  title: '按「最多用过几次买入名额 × 当前是否持股」建 4 个状态变量',
  text: '最多只能做两笔完整买卖（低买高卖算一笔，且同一时间最多持有一股）。用四个状态精确描述昨天收盘时的处境：holdOne = 用过 1 次买入、手里还拿着 1 股时的最大现金（刚花掉买入价，所以是负数或较小值）；cashOne = 已完成第 1 次卖出、现在空手、最多还能再做 1 笔时的最大现金；holdTwo = 手里还拿着「第 2 次买入的股票」时的最大现金（注意：它只能从昨天的 cashOne 买入得到，保证买入前已经完成过第 1 笔卖出）；cashTwo = 已完成第 2 次卖出、现在空手时的最大现金。答案一定是 cashTwo，因为结束时必须空手才算落袋为安。',
});

for (let day = 1; day < n; day++) {
  curDay = day;
  const price = prices[day];
  const prevH1 = holdOne, prevC1 = cashOne, prevH2 = holdTwo, prevC2 = cashTwo;
  const nextHoldOne = Math.max(prevH1, -price);
  const nextCashOne = Math.max(prevC1, prevH1 + price);
  const nextHoldTwo = buggy ? Math.max(prevH2, prevC2 - price) : Math.max(prevH2, prevC1 - price);
  const nextCashTwo = Math.max(prevC2, prevH2 + price);

  pushF({
    lines: [12, 13, 14, 15, 16],
    vars: {
      day, price,
      'nextHoldOne (1笔持股)': nextHoldOne,
      'nextCashOne (1笔空手)': nextCashOne,
      'nextHoldTwo (2笔名额持股)': nextHoldTwo,
      'nextCashTwo (2笔空手)': nextCashTwo,
    },
    caption: buggy
      ? `第 ${day} 天(价 ${price})：错法 nextHoldTwo = max(${prevH2}, cashTwo−价=${prevC2}-${price}=${prevC2 - price}) = ${nextHoldTwo}（本应从 cashOne=${prevC1} 买！）`
      : `第 ${day} 天(价 ${price})：h1=${nextHoldOne}, c1=${nextCashOne}, h2=${nextHoldTwo}, c2=${nextCashTwo}`,
    title: buggy
      ? (nextHoldTwo !== Math.max(prevH2, prevC1 - price)
        ? `错法用现金充裕的 cashTwo(${prevC2}) 去开新买入：nextHoldTwo=${nextHoldTwo} 偷走了第 3 笔交易！`
        : `错法写法虽错，但当天 cashTwo−price(${prevC2 - price}) 尚未超过原 holdTwo(${prevH2})`)
      : `第 ${day} 天先用「昨天快照」算 4 个 next 值，避免同一天连环买卖`,
    text: '四个状态的转移都来自「昨天」的值（正解先把昨天的 4 个值读完存进 next，第 17–20 行才统一覆盖，所以同一天内新算出的现金不会被立刻又拿去买下一次）：\n' +
      `• nextHoldOne = max(昨天 holdOne=${prevH1}, 今天买入 −${price}) = ${nextHoldOne}；\n` +
      `• nextCashOne = max(昨天 cashOne=${prevC1}, 昨天 holdOne+price = ${prevH1}+${price}=${prevH1 + price}) = ${nextCashOne}；\n` +
      (buggy
        ? `• 【错法】nextHoldTwo = max(${prevH2}, cashTwo−price = ${prevC2}−${price} = ${prevC2 - price}) = ${nextHoldTwo}。问题在于 cashTwo 代表「已经做完两笔交易后的空手现金」！允许用 cashTwo 再买一次，等于把交易次数上限从 2 笔放宽到了无数笔，最后 cashTwo 可以无限滚动利滚利。\n`
        : `• nextHoldTwo = max(昨天 holdTwo=${prevH2}, 用第 1 笔赚来的现金再买 cashOne−price = ${prevC1}−${price} = ${prevC1 - price}) = ${nextHoldTwo}。这里用 cashOne（第 1 笔已卖出后的收益）而不是 cashTwo 来买第二次，严格保证这是「第 2 笔」买入，绝不会越界到第 3 笔。\n`) +
      `• nextCashTwo = max(昨天 cashTwo=${prevC2}, 昨天 holdTwo+price = ${prevH2}+${price}=${prevH2 + price}) = ${nextCashTwo}。`,
    tone: buggy && nextHoldTwo !== Math.max(prevH2, prevC1 - price) ? 'warn' : 'info',
  });

  holdOne = nextHoldOne;
  cashOne = nextCashOne;
  holdTwo = nextHoldTwo;
  cashTwo = nextCashTwo;

  pushF({
    lines: [17, 18, 19, 20],
    vars: { holdOne, cashOne, holdTwo, cashTwo, '当日正确应为 cashTwo 参考': refBest },
    caption: `第 17–20 行统一覆盖状态：holdOne=${holdOne}, cashOne=${cashOne}, holdTwo=${holdTwo}, cashTwo=${cashTwo}`,
    title: `第 ${day} 天收盘四个状态落定：当前 cashTwo = ${cashTwo}`,
    text: `当天结束：手里拿第一笔股的最大现金 ${holdOne}，完成一笔后的现金 ${cashOne}，拿第二笔股的现金 ${holdTwo}，完成两笔后的现金 ${cashTwo}。` +
      (buggy && cashTwo > refBestSoFar(day) ? ` 注意：此时错法的 cashTwo = ${cashTwo} 已经超过了「最多两笔交易」允许的上限！` : ''),
    tone: 'info',
  });
}

function refBestSoFar(dayEnd) {
  let best = 0;
  for (let b1 = 0; b1 <= dayEnd; b1++) for (let s1 = b1 + 1; s1 <= dayEnd; s1++) {
    best = Math.max(best, prices[s1] - prices[b1]);
    for (let b2 = s1; b2 <= dayEnd; b2++) for (let s2 = b2 + 1; s2 <= dayEnd; s2++) {
      best = Math.max(best, prices[s1] - prices[b1] + prices[s2] - prices[b2]);
    }
  }
  return best;
}

const ans = cashTwo;
const wrong = buggy && ans !== refBest;
pushF({
  lines: [22],
  vars: buggy ? { 错法返回: ans, 正确答案: refBest } : { 返回: ans, 最大利润: ans },
  caption: `第 22 行 return cashTwo = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，两笔交易上限下正确最大利润是 ${refBest}` : `返回 cashTwo = ${ans}`,
  text: wrong
    ? `错法把第二次买入的资金来源写成了 cashTwo−price。每当一波新低价出现，它就能动用「前两笔赚到的钱」再去买一次、再赚一笔，相当于最多交易 2 次的限制形同虚设。本例价格序列里存在三波低买高卖机会，正确只能赚其中最好的两笔共 ${refBest}，错法多做了第三笔得到 ${ans}。改回从 cashOne−price 买入即可严格限制在最多 2 笔。`
    : (buggy
      ? `虽然错法在买入名额上写错了（允许动用 cashTwo），但本例价格序列里做第 3 笔交易并赚不到额外钱（例如价格一路下跌或只有一波上涨），所以最终返回 ${ans} 与两笔限制下的正确答案碰巧一致。试试 0 2 0 2 0 2 看分歧。`
      : `只用昨天的四个状态算今天的四个 next，并规定第二次买入只能从 cashOne 出钱，严格保证了「最多两笔、同一时刻最多一股、结束时空手」，得到最大利润 ${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 1 || parts.length > 14) throw new Error('请输入 1~14 个股价（空格分隔），例如 0 2 0 2 0 2');
const prices = parts.map(x => {
  if (!/^\d+$/.test(x)) throw new Error('股价必须是非负整数：' + x);
  const v = Number(x);
  if (v > 100000) throw new Error('单股价格请不超过 100000：' + v);
  return v;
});
return { prices };
"""

SPEC = {
    "id": "123",
    "title": "力扣 123 买卖股票的最佳时机 III（四状态接力，第二次买入只能从 cashOne 出钱）",
    "input_label": "选价格序列：",
    "mode_label": "写法对比：",
    "custom_placeholder": "空格分隔 1~14 个非负整数，如 0 2 0 2 0 2",
    "modes": [
        {"key": "main", "label": "与提交版一致：第二次买入用 cashOne - price", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：第二次买入写 cashTwo - price", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 0 2 0 2 0 2（正 4 错 6）", "input": {"prices": [0, 2, 0, 2, 0, 2]}, "customText": "0 2 0 2 0 2"},
        {"label": "三波上涨 1 3 1 4 1 5（正 7 错 9）", "input": {"prices": [1, 3, 1, 4, 1, 5]}, "customText": "1 3 1 4 1 5"},
        {"label": "四波上涨 0 1 0 2 0 3 0 4（正 7 错 10）", "input": {"prices": [0, 1, 0, 2, 0, 3, 0, 4]}, "customText": "0 1 0 2 0 3 0 4"},
        {"label": "3 7 2 6（碰巧一致：正错同 8）", "input": {"prices": [3, 7, 2, 6]}, "customText": "3 7 2 6"},
        {"label": "1 2 3 4（碰巧一致：正错同 3）", "input": {"prices": [1, 2, 3, 4]}, "customText": "1 2 3 4"},
        {"label": "9 8 6 下跌（碰巧一致：正错同 0）", "input": {"prices": [9, 8, 6]}, "customText": "9 8 6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
