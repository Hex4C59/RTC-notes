from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/188.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "hold[trades] = std::max(hold[trades], cash[trades - 1] - price);",
    "hold[trades] = std::max(hold[trades], cash[trades] - price);",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前交易档位 trades"},
    {"type": "fill", "color": "green", "text": "绿底格：cash / hold 数组当前最大现金"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前交易档位 trades"},
    {"type": "fill", "color": "rose", "text": "错法：用同档 cash[trades] 更新 hold[trades]，卖完第 j 笔立刻在同一档买第 j+1 笔"},
    {"type": "fill", "color": "green", "text": "绿底格：cash / hold 当前内容"},
]

GENERATOR_JS = r"""
const k = Number(input.k);
const prices = input.prices.map(Number);
const buggy = modeKey === 'buggy';
const n = prices.length;
const frames = [];

// 独立参考解：完整二维 DP（j 表示已用买入次数；j=0 时不可能持股，用 -Infinity 表示不可达）
const NEG = -1e9;
const dpHold = Array.from({ length: n }, () => new Array(k + 1).fill(NEG));
const dpCash = Array.from({ length: n }, () => new Array(k + 1).fill(0));
for (let j = 1; j <= k; j++) dpHold[0][j] = -prices[0];
for (let d = 1; d < n; d++) {
  for (let j = 1; j <= k; j++) {
    dpCash[d][j] = Math.max(dpCash[d - 1][j], dpHold[d - 1][j] + prices[d]);
    dpHold[d][j] = Math.max(dpHold[d - 1][j], dpCash[d - 1][j - 1] - prices[d]);
  }
}
const refAns = dpCash[n - 1][k];

const cash = new Array(k + 1).fill(0);
const hold = new Array(k + 1).fill(-prices[0]);
let curTr = -1, dNow = 0, badArr = -1;

const makeRows = (opt = {}) => {
  const pCells = prices.map((p, d) => ({ v: p, cls: d === dNow ? 'compare' : (d < dNow ? 'dim' : ''), hideIndex: false }));
  const pPtrs = [{ idx: dNow, label: `day=${dNow}`, pos: 'top', color: 'orange' }];
  const cCells = cash.map((v, i) => ({ v, cls: i === curTr ? (opt.badCash ? 'warn' : 'compare') : 'answer' }));
  const hCells = hold.map((v, i) => ({ v, cls: i === curTr ? (badArr === 1 ? 'warn' : 'compare') : 'answer' }));
  return [
    { label: '价格', cells: pCells, pointers: pPtrs, boxes: [] },
    { label: 'cash', cells: cCells, pointers: [], boxes: [] },
    { label: 'hold', cells: hCells, pointers: curTr >= 0 && curTr <= k ? [{ idx: curTr, label: `tr=${curTr}`, pos: 'bottom', color: 'orange' }] : [], boxes: [] },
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
  lines: [7, 8],
  vars: { k, 'cash 数组': '[' + cash.join(', ') + ']', 'hold 数组': '[' + hold.join(', ') + ']' },
  caption: `初始化 cash[0..${k}] 全 0，hold[0..${k}] 全 −${prices[0]}；档位下标 j 表示「已经用掉的买入次数」`,
  title: `k = ${k} 笔交易上限：cash[j] 与 hold[j] 两个长度为 k+1 的数组`,
  text: `cash[trades] 表示「最多使用了 trades 个买入名额、且收盘时空手」的最大现金；hold[trades] 表示「最多使用了 trades 个买入名额、且收盘时手里还握着 1 股（这 1 股消耗了第 trades 个买入名额）」的最大现金。买入动作会把名额从 j−1 推到 j：所以正解更新 hold[trades] 时用的是低一档的 cash[trades−1] − price，并配合内层 trades 从 k 倒序走到 1，保证 cash[trades−1] 还是昨天（上一天）的值。`,
});

for (let day = 1; day < n; day++) {
  dNow = day;
  const price = prices[day];
  for (let trades = k; trades >= 1; trades--) {
    curTr = trades; badArr = -1;
    const oldCash = cash[trades], oldHold = hold[trades];
    cash[trades] = Math.max(oldCash, oldHold + price);
    const beforeHold = hold[trades];
    hold[trades] = buggy ? Math.max(beforeHold, cash[trades] - price) : Math.max(beforeHold, cash[trades - 1] - price);
    const srcCash = buggy ? cash[trades] : cash[trades - 1];
    const refC = dpCash[day][trades], refH = dpHold[day][trades];
    badArr = buggy && (cash[trades] !== refC || hold[trades] !== refH) ? 1 : -1;

    pushF({
      lines: [11, 12, 13],
      vars: {
        day, trades, price,
        ['cash[' + trades + ']']: `${oldCash} → ${cash[trades]}`,
        '卖出候选 hold旧+价': oldHold + price,
        ['买入资金来源 ' + (buggy ? `cash[${trades}] 新值` : `cash[${trades - 1}] 昨日旧值`)]: srcCash,
        ['hold[' + trades + ']']: `${beforeHold} → ${hold[trades]}`,
        ...(badArr >= 0 ? { '二维参考应为(c,h)': `(${refC}, ${refH})` } : {}),
      },
      caption: buggy
        ? `错法 tr=${trades}(价 ${price})：cash[${trades}] 刚更新成 ${cash[trades]}，立刻用它买 hold[${trades}] = max(${beforeHold}, ${cash[trades]}−${price}=${cash[trades] - price}) = ${hold[trades]}`
        : `正解 tr=${trades}(价 ${price})：cash[${trades}] = max(${oldCash}, ${oldHold}+${price}) = ${cash[trades]}；hold[${trades}] 用昨日 cash[${trades - 1}]=${srcCash} − ${price}`,
      title: badArr >= 0
        ? `错法「同档先卖后买」：cash[${trades}] 刚卖完（${cash[trades]}），同一轮又被拿来买第 ${trades} 档的股，名额悄悄多用了一次！`
        : `更新第 ${trades} 档：先卖（更新 cash）后买（更新 hold），买入用低一档 cash[${trades - 1}]`,
      text: (buggy
        ? `错法把第 13 行的 cash[trades−1] 写成了 cash[trades]，而且第 12 行刚更新过 cash[${trades}] = ${cash[trades]}（里面可能已经包含了「今天刚把第 ${trades} 笔股票卖掉」赚到的钱）。接着第 13 行立刻用这笔刚到手的钱去更新 hold[${trades}] = max(${beforeHold}, ${cash[trades]}−${price}=${cash[trades] - price}) = ${hold[trades]}，相当于同一档位既完成了第 ${trades} 笔卖出、又马上重新买入，合起来已经动了第 ${trades + 1} 笔的买入名额！`
        : `先更新 cash[${trades}]：max(旧值 ${oldCash}, 卖出旧持股 ${oldHold}+${price}=${oldHold + price}) = ${cash[trades]}。再更新 hold[${trades}]：因为内层 trades 是倒序（k → 1），低一档的 cash[${trades - 1}]=${srcCash} 本轮还没被修改，仍是昨天的旧值。用它减去今日价格 ${price} 得到 ${srcCash - price}，与原 hold[${trades}]=${beforeHold} 取大得 ${hold[trades]}。`) +
        (badArr >= 0 ? ` 当前二维 DP 真值本应是 cash=${refC}、hold=${refH}，错法已偏离。` : ''),
      tone: badArr >= 0 ? 'warn' : 'info',
    });
  }
}

const ans = cash[k];
const wrong = buggy && ans !== refBest();
function refBest() { return refAns; }
curTr = k; badArr = -1;
pushF({
  lines: [16],
  vars: buggy ? { 错法返回: ans, 正确答案: refAns } : { 返回: ans },
  caption: `第 16 行 return cash[k] = cash[${k}] = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，k=${k} 笔上限下正确利润是 ${refAns}` : `返回 cash[k] = ${ans}`,
  text: wrong
    ? `错法在 hold[trades] 的更新里用了同档的 cash[trades] 而不是低一档的 cash[trades−1]，打破了「一笔买入名额只能推进一档」的约束。结果就是：用第 1 档赚到的钱可以反复在同一档里买进卖出，实际上做了远超 k=${k} 笔的交易。以 k=1、价格 [4,1,6,2,8] 为例，只能做一笔时最多在 1 买 6 卖得 5 或在 1 买 8 卖得 7（即 7）；错法却在 6 卖掉后又在同档拿这 5 元去买 2，再卖到 8，多做出第二笔拿到 11。`
    : (buggy
      ? `虽然错法允许同档 cash 复用买入，但本例在 k=${k} 的预算内本来就花不完所有潜在收益机会（或额外多出来的买卖并不产生更高净收益），最终 cash[${k}]=${ans} 与正确答案碰巧一致。试试 k=1、价格 4 1 6 2 8 看分歧。`
      : `cash 与 hold 双数组按档位存储，内层从 k 倒序到 1，且 hold 严格从 cash[trades−1] 买入，保证每个买入名额至多推进一档，最终返回 cash[k]=${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const m = String(text).trim().match(/^(\d+)\s*[:：]?\s+(.+)$/);
if (!m) throw new Error('请按 “k 价格序列” 输入，k 和价格之间用空格分开，例如 1 4 1 6 2 8');
const k = Number(m[1]);
if (k < 1 || k > 6) throw new Error('为便于逐格观察，k 请取 1~6（当前 ' + k + '）');
const parts = m[2].trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 1 || parts.length > 12) throw new Error('价格序列请包含 1~12 个非负整数');
const prices = parts.map(x => {
  if (!/^\d+$/.test(x)) throw new Error('股价必须是非负整数：' + x);
  const v = Number(x);
  if (v > 100000) throw new Error('单股价格请不超过 100000');
  return v;
});
return { k, prices };
"""

SPEC = {
    "id": "188",
    "title": "力扣 188 买卖股票的最佳时机 IV（cash/hold 数组按交易档位推进）",
    "input_label": "选 k 和价格序列：",
    "mode_label": "写法对比：",
    "custom_placeholder": "格式 k 价格...，如 1 4 1 6 2 8",
    "modes": [
        {"key": "main", "label": "与提交版一致：hold 从低一档 cash[trades-1] 买入", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：hold 用同档 cash[trades] 买入", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 k=1 [4,1,6,2,8]（正 7 错 11）", "input": {"k": 1, "prices": [4, 1, 6, 2, 8]}, "customText": "1 4 1 6 2 8"},
        {"label": "k=2 交替 0 2 0 2 0 2（正 4 错 6）", "input": {"k": 2, "prices": [0, 2, 0, 2, 0, 2]}, "customText": "2 0 2 0 2 0 2"},
        {"label": "k=2 三波涨 1 3 1 4 1 5（正 7 错 9）", "input": {"k": 2, "prices": [1, 3, 1, 4, 1, 5]}, "customText": "2 1 3 1 4 1 5"},
        {"label": "k=2 [4,1,6,2,8]（碰巧一致：正错同 11）", "input": {"k": 2, "prices": [4, 1, 6, 2, 8]}, "customText": "2 4 1 6 2 8"},
        {"label": "k=5 限制不到（碰巧一致：正错同 7）", "input": {"k": 5, "prices": [0, 7]}, "customText": "5 0 7"},
        {"label": "k=1 单天 2（碰巧一致：正错同 0）", "input": {"k": 1, "prices": [2]}, "customText": "1 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
