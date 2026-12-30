from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/322.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "std::vector<int> fewest(amount + 1, impossible);",
    "std::vector<int> fewest(amount + 1, 0);"
)

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "当前正在凑的金额 total"},
    {"type": "dashed", "color": "green", "text": "绿虚线框 = 最优来源 fewest[total - coin]"},
    {"type": "fill", "color": "purple", "text": "刚更新的 fewest[total]"},
    {"type": "outline", "color": "slate", "text": "∞ 虚线格 = 暂时凑不出（初始为 amount+1）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "当前金额 total"},
    {"type": "fill", "color": "rose", "text": "错法把未初始化误当 0 后永远卡在 0"},
    {"type": "fill", "color": "green", "text": "正确答案不为 0 时的对照（末帧）"},
]

GENERATOR_JS = r"""
const coins = input.coins;
const amount = input.amount;
const n = coins.length;
const buggy = modeKey === 'buggy';

const refCoinChange = () => {
  const INF = amount + 1;
  const dp = new Array(amount + 1).fill(INF);
  dp[0] = 0;
  for (let t = 1; t <= amount; t++) {
    for (const c of coins) if (c <= t && dp[t - c] !== INF) dp[t] = Math.min(dp[t], dp[t - c] + 1);
  }
  return dp[amount] === INF ? -1 : dp[amount];
};
const refAns = refCoinChange();

const impossible = amount + 1;
const fewest = new Array(amount + 1).fill(buggy ? 0 : impossible);
const initFlag = new Array(amount + 1).fill(buggy);
fewest[0] = 0;
initFlag[0] = true;

const dpRow = (opts = {}) => ({
  label: 'fewest',
  cells: fewest.map((v, i) => {
    if (opts.finalMode) {
      if (i === amount) return { text: v === impossible ? '-1' : v, cls: opts.wrong ? 'warn' : 'answer' };
      return { text: v === impossible && !buggy ? '∞' : v, cls: 'dim' };
    }
    if (i === opts.curTotal) {
      return { text: !initFlag[i] && !buggy ? '∞' : v, cls: 'compare' };
    }
    if (opts.sourceIdx !== undefined && i === opts.sourceIdx) {
      return { text: !initFlag[i] && !buggy ? '∞' : v, cls: 'active', ring: 'green-dashed' };
    }
    return { text: !initFlag[i] && !buggy ? '∞' : v, cls: initFlag[i] && !buggy ? 'answer' : 'placeholder' };
  }),
  pointers: opts.curTotal !== undefined ? [{ idx: opts.curTotal, label: `t=${opts.curTotal}`, pos: 'top', color: 'orange' }] : [],
  boxes: []
});

const coinRow = (hiIdx, doneAmount) => ({
  label: 'coins',
  cells: coins.map((c, i) => ({ v: c, cls: i === hiIdx ? 'compare' : '' })),
  pointers: [],
  boxes: []
});

const frames = [];
frames.push({
  rows: [coinRow(-1), dpRow()],
  lines: [8, 9, 10],
  vars: { amount, impossible, 'fewest[0]': 0 },
  caption: `impossible = amount+1 = ${impossible}（相当于 ∞），只有 fewest[0] = 0，其余全是 ∞`,
  title: `初始化 fewest 数组：fewest[0]=0，其余 = ${impossible}（显示为 ∞）`,
  text: '凑 0 元不需要硬币，所以 fewest[0] = 0。其他格子先用一个比任何真实答案都大的数（amount+1）占位，在图里显示成 `∞`，表示“目前还不知道怎么凑出来”。这样用 min 取最小值时，还没算出来的占位格不会把正确答案拉小。'
});

for (let total = 1; total <= amount; total++) {
  const details = [];
  let bestCandidate = Infinity, bestCoinIdx = -1, bestPrev = -1, bestVal = Infinity;

  for (let ci = 0; ci < n; ci++) {
    const coin = coins[ci];
    if (coin > total) { details.push(`面额 ${coin} 超过 ${total}，跳过`); continue; }
    const prev = total - coin;
    const prevVal = fewest[prev];
    if (!buggy && prevVal === impossible) { details.push(`fewest[${prev}] 还是 ∞，凑不出`); continue; }
    const cand = prevVal + 1;
    details.push(`拿 1 枚 ${coin}：${prev} 元要 ${prevVal} 枚 → 共 ${cand} 枚`);
    if (cand < bestCandidate) { bestCandidate = cand; bestCoinIdx = ci; bestPrev = prev; bestVal = prevVal; }
  }

  if (bestCoinIdx >= 0) {
    fewest[total] = buggy ? Math.min(fewest[total], bestCandidate) : Math.min(fewest[total], bestCandidate);
    initFlag[total] = true;
  }

  const resultVal = fewest[total];
  const stuckAtZero = buggy && resultVal === 0;
  frames.push({
    rows: [coinRow(bestCoinIdx), dpRow({ curTotal: total, sourceIdx: bestPrev >= 0 ? bestPrev : undefined })],
    lines: [11, 12, 13, 14, 15, 16, 17],
    vars: { total, 当前值: resultVal, 最少候选: bestCandidate === Infinity ? '无' : bestCandidate },
    caption: stuckAtZero
      ? `fewest[${total}] 被 min(0, 候选) 永远压成 0`
      : `凑 ${total} 元的最优候选是 ${bestCandidate === Infinity ? '凑不出（保持 ∞）' : bestCandidate + ' 枚'}`,
    title: stuckAtZero
      ? `错法：fewest[${total}] 仍是 0，没算出真实硬币数`
      : (bestCoinIdx >= 0 ? `更新 fewest[${total}] = ${resultVal}` : `fewest[${total}] 无法由硬币凑出，保持 ∞`),
    text: details.join('；') + '。\n' + (stuckAtZero
      ? `错法把表全初始化成 0，于是 \`fewest[total] = min(0, ${bestCandidate})\` 永远是 0，第二行的 0 和“还没填”的 0 完全分不清。`
      : (bestCoinIdx >= 0 ? `选绿虚线框来源 fewest[${bestPrev}] = ${bestVal}，加一枚面额 ${coins[bestCoinIdx]} 后只要 ${bestCandidate} 枚，和原值取 min 得 ${resultVal}。` : `所有面额要么大于 ${total}，要么剩余金额还是 ∞，所以无法凑出 ${total} 元。`)),
    tone: stuckAtZero ? 'warn' : 'info'
  });
}

const buggyRaw = fewest[amount];
const mainAns = buggy ? buggyRaw : (buggyRaw === impossible ? -1 : buggyRaw);
const correctReturn = refAns;
const wrong = buggy && mainAns !== correctReturn;
const mainWrong = !buggy && mainAns !== refAns;

frames.push({
  rows: [coinRow(-1), dpRow({ finalMode: true, wrong: wrong || mainWrong })],
  lines: mainAns === -1 ? [20] : [21],
  vars: buggy ? { 错法结果: mainAns, 正确答案: refAns } : { 结果: mainAns },
  caption: mainAns === -1 ? `fewest[${amount}] 仍是 impossible，第 20 行返回 -1` : `返回 fewest[${amount}] = ${mainAns}`,
  title: wrong
    ? `错法结果：返回 ${mainAns}，正确答案应为 ${refAns}`
    : (buggy ? `本例返回 ${mainAns}（碰巧与正确答案一致）` : (mainAns === -1 ? `凑不出 ${amount} 元：返回 -1` : `返回最少硬币数 ${mainAns}`)),
  text: wrong
    ? `初始化全为 0 让 ` + '`min(fewest[total], candidate)`' + ` 永远保持 0，最终返回 0。但凑 ${amount} 元的正确答案应为 ${refAns === -1 ? '凑不出（-1）' : refAns + ' 枚'}。`
    : (buggy ? `本例目标金额是 ${amount}，正确答案恰好也是 ${refAns}，错法碰巧蒙对。切换到「错法典型 [3,5] t=6」或「手算 [1,3,4] t=6」就能看到错法返回 0。` : (mainAns === -1
      ? `第 20 行判断 ` + '`fewest[amount] == impossible`' + ` 成立，说明没有任何组合能凑出 ${amount} 元，按题意返回 -1（而不是把占位值 ${impossible} 返回出去）。`
      : `最后一格绿底显示最少需要 ${mainAns} 枚硬币（面额可从上方 coins 里无限次选用）。`)),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const parts = text.split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔硬币面额和金额，例如 1 3 4 | 6');
const coins = parts[0].trim().split(/\s+/).filter(Boolean).map(Number);
const amount = Number(parts[1].trim());
if (!coins.length || coins.length > 10) throw new Error('硬币种类需在 1~10 种之间');
if (coins.some(c => !Number.isInteger(c) || c <= 0)) throw new Error('硬币面额必须是正整数');
if (!Number.isInteger(amount) || amount < 0 || amount > 15) throw new Error('amount 请输入 0~15 的整数（演示格子宽度有限）');
return { coins: coins, amount: amount };
"""

SPEC = {
    "id": "322",
    "title": "力扣 322 零钱兑换（金额维度一维 DP）",
    "modes": [
        {"key": "main", "label": "与提交版一致（∞ 占位）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：初始化全为 0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选 coins | amount：",
    "custom_placeholder": "格式: 面额列表 | 金额(0~15)，如 1 3 4 | 6",
    "cases": [
        {"label": "手算 [1,3,4] t=6", "input": {"coins": [1, 3, 4], "amount": 6}, "customText": "1 3 4 | 6"},
        {"label": "示例1 [1,2,5] t=11", "input": {"coins": [1, 2, 5], "amount": 11}, "customText": "1 2 5 | 11"},
        {"label": "错法典型 [3,5] t=6", "input": {"coins": [3, 5], "amount": 6}, "customText": "3 5 | 6"},
        {"label": "示例2 [2] t=3 凑不出", "input": {"coins": [2], "amount": 3}, "customText": "2 | 3"},
        {"label": "示例3 [1] t=0 边界", "input": {"coins": [1], "amount": 0}, "customText": "1 | 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
