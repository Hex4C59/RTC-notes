from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/279.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("root * root <= total;", "root * root < total;")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：正在计算的 total 格"},
    {"type": "fill", "color": "active", "text": "蓝框格：本轮候选来源 previous = total − square"},
    {"type": "fill", "color": "green", "text": "绿底格：已经填完最少平方数个数的格子"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：正在计算的 total 格"},
    {"type": "fill", "color": "active", "text": "蓝框格：本轮候选来源 previous"},
    {"type": "fill", "color": "rose", "text": "错法：漏掉 root*root == total（不能恰好用一个平方数）"},
]

GENERATOR_JS = r"""
const n = input;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立参考解：BFS 按层扩展平方数步长，层数即最少个数
const refBFS = (target) => {
  if (target === 0) return 0;
  const dist = new Array(target + 1).fill(-1);
  dist[0] = 0;
  const q = [0];
  for (let head = 0; head < q.length; head++) {
    const x = q[head];
    if (x === target) return dist[x];
    for (let r = 1; x + r * r <= target; r++) {
      const y = x + r * r;
      if (dist[y] === -1) { dist[y] = dist[x] + 1; q.push(y); }
    }
  }
  return dist[target];
};
const refAns = refBFS(n);

const fewest = new Array(n + 1).fill(n + 1);
fewest[0] = 0;
const INF_STR = (v) => String(v);

const makeRows = (opt = {}) => {
  // n 较大时（如 10000），窗口展示 [max(0, total-14), min(n, total+4)] 并始终带上目标 n 附近
  const total = opt.total !== undefined ? opt.total : -1;
  const lo = n <= 20 ? 0 : Math.max(0, Math.min(total - 12, n - 16));
  const hi = n <= 20 ? n : Math.min(n, lo + 17);
  const cells = [];
  const ptrs = [];
  for (let i = lo; i <= hi; i++) {
    let cls = '';
    if (opt.ansMode) {
      cls = i === n ? 'answer' : (i < n ? 'dim' : '');
    } else {
      if (i === 0) cls = 'answer';
      else if (i < total) cls = 'answer';
      if (opt.sources && opt.sources.includes(i)) cls = 'active';
      if (i === total) cls = opt.badCell ? 'warn' : 'compare';
    }
    cells.push({ v: INF_STR(fewest[i]), cls });
  }
  if (total >= lo && total <= hi) ptrs.push({ idx: total - lo, label: `total=${total}`, pos: 'top', color: 'orange' });
  const rowLabel = n <= 20 ? 'fewest' : `格${lo}~${hi}`;
  return [{ label: rowLabel, cells, pointers: ptrs, boxes: [] }];
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines,
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  total: 0, lines: [7, 8],
  vars: { n, 'fewest 初值': `全部 ${n + 1}（当作无穷大占位），fewest[0] = 0` },
  caption: `第 7–8 行 fewest 开 ${n + 1} 格，初始全为 ${n + 1}（占位大数，表示尚未算出；凑任何 total≤n 最多只需 total 个 1²），fewest[0] = 0`,
  title: '初始化 DP 表：fewest[t] 表示凑出和 t 最少要几个完全平方数',
  text: '要求 n，先把 0 到 n 每个和的最少个数都算出来存进 fewest。某个和 t 若最后拿一个平方数 root² 去凑，剩下的零头就是 t − root²，所以 fewest[t] 的候选是 fewest[t − root²] + 1，取最小。',
});

for (let total = 1; total <= n; total++) {
  const sources = [];
  let bestCand = null, bestRoot = -1, bestSq = -1, bestPrev = -1;
  const maxRoot = Math.floor(Math.sqrt(total));
  for (let root = 1; buggy ? root * root < total : root * root <= total; root++) {
    const square = root * root;
    const previous = total - square;
    sources.push(previous);
    const cand = fewest[previous] + 1;
    if (bestCand === null || cand < bestCand) {
      bestCand = cand; bestRoot = root; bestSq = square; bestPrev = previous;
    }
    fewest[total] = Math.min(fewest[total], cand);
  }

  const skippedExact = buggy && Number.isInteger(Math.sqrt(total));
  const rootListText = sources.map((p, idx) => {
    const r = idx + 1;
    return `${r}²(${fewest[p]}+1=${fewest[p] + 1})`;
  }).join('，');

  if (sources.length === 0) {
    pushF({
      total, sources: [], lines: [10, 13],
      vars: { total, '内层循环': buggy ? `root² < ${total} 无满足条件的 root` : `root² <= ${total}`, ['fewest[' + total + ']']: fewest[total] },
      caption: buggy
        ? `total = ${total}：错法 root² < ${total} 连 1² 都不满足（1 < 1 为假），内层一次不跑，fewest[${total}] 留下初值 ${n + 1}`
        : `total = ${total}：内层无候选`,
      title: buggy ? `错法：total = ${total} 内层循环一次都没跑，格子保留初值 ${n + 1}` : `计算 fewest[${total}]`,
      text: buggy
        ? `错法把 <= 写成 <，当 total = 1 时条件变成 root*root < 1。root 从 1 开始，1 < 1 为假，循环直接结束。于是 fewest[1] 保留了初始占位大数 ${n + 1}。后面算 total=2 时只能拿 previous=1，得到 fewest[1]+1 = ${n + 2}；再往后每格都比初值继续加 1，最后 fewest[n] 会变成 2n。`
        : `当前没有可用的平方数来源。`,
      tone: buggy ? 'warn' : 'info',
    });
  } else {
    const bestStr = `root=${bestRoot}（${bestSq}）→ fewest[${bestPrev}] + 1 = ${fewest[bestPrev]} + 1 = ${bestCand}`;
    pushF({
      total, sources, badCell: buggy && skippedExact,
      lines: [10, 11, 12, 13],
      vars: {
        total, 尝试平方: sources.map((p, idx) => `${idx + 1}²`).join(', '),
        最优来源: bestStr, ['fewest[' + total + ']']: fewest[total],
        ...(buggy ? { '漏掉的恰好平方': skippedExact ? `${total} = ${maxRoot}²` : '无' } : {}),
      },
      caption: `total = ${total}：${buggy ? (total === 1 ? '错法内层没跑，保留占位值' : '错法候选值已受占位大数污染，fewest[total]=' + fewest[total]) : '遍历候选得 fewest[' + total + '] = ' + fewest[total]}`, 
      title: buggy && skippedExact
        ? (total === 1 ? `错法 fewest[1] = ${fewest[1]}：1² < 1 不成立，占位大数没被覆盖` : `错法算 fewest[${total}] = ${fewest[total]}（初值大数被累加，且漏掉恰好平方）`)
        : `计算 fewest[${total}] = ${INF_STR(fewest[total])}`,
      text: (sources.length
        ? `本轮检查的候选来源 previous = total − root² 有：[${sources.join(', ')}]。其中 ${bestStr} 最小，所以 fewest[${total}] 更新为 ${INF_STR(fewest[total])}。注意平方数可以重复使用（例如 8 = 4 + 4）。`
        : '') + (buggy
        ? (skippedExact
          ? `错法条件 root*root < total 把 root² = total 这种恰好一次凑满的情况排除了：${total} 本可以只用一个平方数 ${maxRoot}²，现在只能拆成更多个。`
          : (total > 1 ? `本例 total = ${total} 不是完全平方数，< 与 <= 在这一格候选集合相同；但前面小格子留下的初值或误差仍可能影响结果。` : ''))
        : ''),
      tone: buggy && (skippedExact || total === 1 || fewest[total] === n + 1) ? 'warn' : 'info',
    });
  }
}

const ans = fewest[n];
const wrong = buggy && ans !== refAns;
pushF({
  ansMode: true, total: n,
  lines: [16],
  vars: buggy ? { 错法返回: INF_STR(ans), 正确答案: refAns, 是否一致: wrong ? '否' : '碰巧一致' } : { 返回: ans },
  caption: `第 16 行 return fewest[${n}] = ${INF_STR(ans)} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${INF_STR(ans)}，正确答案是 ${refAns}` : `返回 fewest[${n}] = ${ans}`,
  text: wrong
    ? `因为内层写成了 root*root < total：total=1 时 1<1 不成立，fewest[1] 没被填成 1，而是留下占位大数 ${n + 1}；随后每个 total 都只能用 previous = total−1 去递推，把占位值一路加 1 传下来，于是第 n 格变成 ${n}+${n}，最终返回 2n = ${ans}（而正确答案只有 ${refAns}）。`
    : (buggy
      ? `本例错法结果与正确值碰巧一致。`
      : `动态规划枚举每个和 t 的所有平方数来源 root² ≤ t，最终 fewest[${n}] = ${ans} 就是最少需要的完全平方数个数。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!/^\d+$/.test(t)) throw new Error('n 必须是正整数，例如 12');
const n = Number(t);
if (n < 1 || n > 10000) throw new Error('n 需在 1~10000 之间（题目约束 1 <= n <= 10^4）');
return n;
"""

SPEC = {
    "id": "279",
    "title": "力扣 279 完全平方数（一维完全背包求最少个数）",
    "input_label": "选 n：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~10000 的整数，如 12",
    "modes": [
        {"key": "main", "label": "与提交版一致：root*root <= total", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：root*root < total（漏掉恰好平方）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记自测 n=1（正 1，错 2）", "input": 1, "customText": "1"},
        {"label": "n=4（正 1，错 5）", "input": 4, "customText": "4"},
        {"label": "笔记自测 n=12（正 3，错 13）", "input": 12, "customText": "12"},
        {"label": "n=7（正 4，错 8）", "input": 7, "customText": "7"},
        {"label": "n=2（正 2，错 3）", "input": 2, "customText": "2"},
        {"label": "n=8（正 2，错 9；4+4 可同平方用两次）", "input": 8, "customText": "8"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
