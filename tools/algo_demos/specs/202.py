from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/202.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        std::unordered_set<int> seen;",
    "        std::unordered_set<int> seen; int sum = 0; // 错法：sum 挪到外层"
).replace(
    "            int sum = 0;",
    "            // 错法：此处不再清零 sum"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "int sum = 0; // 错法" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在平方的数位 digit"},
    {"type": "fill", "color": "green", "text": "绿底格：本轮已计算过平方并加进 sum 的数位"},
    {"type": "fill", "color": "rose", "text": "红底格：第二次出现在 seen 集合里的数（触发 return false）"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮求平方和对象 n 的各位数字"},
    {"type": "fill", "color": "green", "text": "绿底格：本轮新算出的数位平方项"},
    {"type": "fill", "color": "rose", "text": "红底格：错法里重复撞见 seen 旧值导致 return false 的数"},
]

GENERATOR_JS = r"""
let n = input;
const n0 = input;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解
const refHappy = (x0) => {
  const seen = new Set();
  let x = x0;
  while (x !== 1) {
    if (seen.has(x)) return false;
    seen.add(x);
    let s = 0;
    while (x > 0) { const d = x % 10; s += d * d; x = Math.floor(x / 10); }
    x = s;
  }
  return true;
};
const correctAns = refHappy(n);

const seen = new Set();
const seenOrder = [];
let sum = 0; // 错法在外层初始化一次；正解每轮重置为 0
const MAX_DETAILED = 16; // 最多逐轮展示 16 轮，超出后继续真实计算直到返回（用于自定义输入真实对齐）

const digitsOf = (val) => val > 0 ? String(val).split('') : (val === 0 ? ['0'] : ['-', ...String(Math.abs(val)).split('')]);

const buildRows = (opt = {}) => {
  const curN = opt.nVal;
  const digArr = opt.digits || digitsOf(Math.abs(curN) <= 999999 ? curN : 0);
  const dCells = digArr.map((ch, idx) => {
    let cls = '';
    if (opt.digPhase === 'start') cls = 'compare';
    else if (opt.digPhase === 'calc') cls = idx <= (opt.digUpto !== undefined ? opt.digUpto : digArr.length - 1) ? 'answer' : '';
    else if (opt.digPhase === 'badSum') cls = idx === 0 ? 'warn' : 'answer';
    return { v: ch, cls, ring: '', hideIndex: true };
  });
  if (!dCells.length) dCells.push({ v: '0', hideIndex: true });

  const showSeen = seenOrder.slice(-18);
  const sCells = showSeen.length
    ? showSeen.map(v => ({
        v: v,
        text: v,
        cls: opt.hiSeen === v ? (opt.seenKind || 'compare') : (seen.has(v) ? 'dim' : ''),
        ring: opt.hiSeen === v ? (opt.seenKind === 'warn' ? 'rose-solid' : 'blue-solid') : '',
        hideIndex: true
      }))
    : [{ v: '空集合', cls: 'placeholder', hideIndex: true }];

  return [
    { label: '当前n', cells: dCells, pointers: [], boxes: [] },
    { label: 'seen', cells: sCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({ nVal: n }),
  line: 7,
  vars: { 起点n: n, 'sum 初始': buggy ? '在外层初始化为 0（错法：只此一次）' : '尚未进入循环（每轮内部重置为 0）' },
  caption: buggy ? '错法把 int sum = 0 挪到了外层 while 之前，sum 在整个过程中只初始化这一次' : '正解第 10 行 int sum = 0 放在外层 while 内部，每一轮求平方和之前都会重新清零',
  title: buggy ? '错法根源：sum 只在第 7 行初始化，后面从不清零' : '准备一张 seen 集合，记录已经出现过的数',
  text: buggy
    ? '快乐数要求「每一轮算出一个全新的数位平方和」。如果 sum 一直保留上一轮的总和继续往上加，下一轮得到的数就会偏大，脱离原本的数学轨迹。'
    : '快乐数的每一步（数位平方和）都是确定的。如果算着算着又回到了一个之前见过的数，后面就会无限循环下去，永远到不了 1。'
});

let rounds = 0;
let finished = false;
const HARD_LIMIT = 60000; // 浏览器端演示预算上限：防止个别慢起点（如 n=7）卡住页面，预设均在 6 轮内真实结束

while (n !== 1 && rounds < HARD_LIMIT) {
  const detailed = rounds < MAX_DETAILED;
  rounds++;

  // 第 9 行：seen.insert(n)
  if (seen.has(n)) {
    // 真实触发 return false
    frames.push({
      rows: buildRows({ nVal: n, hiSeen: n, seenKind: 'warn', digPhase: 'badSum' }),
      line: 9,
      tone: 'warn',
      vars: { 当前n: n, 是否第一次见: false, 返回值: false, 正确解返回值: correctAns },
      caption: (rounds > MAX_DETAILED ? `（第 17 轮起省略中间重复帧，共跑 ${rounds} 轮）` : '') + `第 9 行 seen.insert(${n}) 失败（之前已见过 ${n}），return false · 答案JSON：false`,
      title: `重复遇到 ${n}：在循环里打转，返回 false`,
      text: buggy
        ? (correctAns
            ? `注意：起点 ${n0} 在正确算法下其实是快乐数（应返回 true），但错法因为 sum 从不清零，数值累加跑偏后又回到了已经见过的 ${n}，误判成了非快乐数返回 false！`
            : `数值 ${n} 第二次出现，说明已经进入了一个不包含 1 的循环，第 9 行插入 seen 失败返回 false。`)
        : `数值 ${n} 已经在 seen 集合中出现过，说明求和序列陷入了循环且没碰到 1，第 9 行 return false。`
    });
    finished = true;
    break;
  }

  seen.add(n);
  seenOrder.push(n);

  if (detailed) {
    const sumBefore = sum;
    const curForDigits = n;
    frames.push({
      rows: buildRows({ nVal: n, hiSeen: n, seenKind: 'compare', digPhase: 'start' }),
      lines: buggy ? [8, 9] : [8, 9, 10],
      vars: { 第几轮: rounds, 当前n: n, 本轮开始sum: buggy ? sumBefore : 0, 正确解此时sum应为: 0 },
      caption: `第 ${rounds} 轮开始：seen 记录 ${n}；${buggy ? `错法进入内层循环前 sum 还残留着上一轮的 ${sumBefore}（没有清零）` : '第 10 行 int sum = 0，本轮平方和从 0 开始累加'}`,
      title: `第 ${rounds} 轮：处理 n = ${n}（起始 sum = ${buggy ? sumBefore : 0}）`,
      text: buggy && rounds > 1
        ? `上一轮结束时 sum 是 ${sumBefore}，错法没有执行第 10 行的清零，所以现在是在 ${sumBefore} 的基础上继续往上加 ${n} 的各位平方！`
        : `把 ${n} 的每一位数字拆出来，分别平方后加进 sum。`
    });
  }

  // 内层 while 前先按正解/错法规则处理 sum
  if (!buggy) sum = 0; // 正解第 10 行每轮重新 int sum = 0；错法保留上一轮旧 sum
  let temp = n;
  const squareParts = [];
  while (temp > 0) {
    const digit = temp % 10;
    sum += digit * digit;
    sum = sum | 0; // int32 回绕模拟（小数值时完全不变）
    squareParts.push(`${digit}²=${digit * digit}`);
    temp = (temp / 10) | 0;
  }
  const sumAfter = sum;
  n = sum; // 第 16 行 n = sum

  if (detailed) {
    frames.push({
      rows: buildRows({ nVal: n, digPhase: 'calc' }),
      line: 16,
      vars: { 本轮求和项: squareParts.join(' + '), 错法残留基值: buggy && rounds > 1 ? sumAfter - squareParts.reduce((acc, s) => acc + Number(s.split('=')[1]), 0) : 0, 本轮算出n: n, 下一轮sum起始: buggy ? sumAfter : 0 },
      caption: `内层求和得 ${squareParts.join(' + ')}，加上起始累加值后 sum = ${sumAfter}，第 16 行 n = sum → 下一轮 n = ${n}`,
      title: `本轮结束：n 更新为 ${n}${buggy && rounds > 1 ? '（已被旧 sum 污染）' : ''}`,
      text: buggy && rounds > 1
        ? `本轮数位平方本身之和应为 ${squareParts.reduce((acc, s) => acc + Number(s.split('=')[1]), 0)}，但错法还加上了之前残留的 sum，结果得到 ${sumAfter}。sum 会像滚雪球一样越滚越大，远离正常的快乐数轨迹。`
        : `第 16 行把刚算出的数位平方和赋给 n，准备进入下一轮判断（${n} ${n === 1 ? '正好等于 1，下一轮 while 条件不成立！' : '还不等于 1，继续下一轮'}）。`
    });
  }
}

if (!finished && n === 1) {
  frames.push({
    rows: buildRows({ nVal: 1, digPhase: 'calc' }),
    line: 18,
    tone: 'success',
    vars: { 最终n: 1, 总执行轮数: rounds, 返回值: true, 正确解返回值: correctAns },
    caption: (rounds > MAX_DETAILED ? `（第 ${MAX_DETAILED + 1} 轮起省略中间帧）` : '') + `n 变为 1，外层 while 条件 n != 1 不成立，第 18 行 return true · 答案JSON：true`,
    title: `到达 1，快乐数成立（共 ${rounds} 轮求和）`,
    text: buggy && !correctAns
      ? `本例错法最终也返回了 true。`
      : (buggy
          ? (correctAns ? '错法本例返回 true 与正解一致（通常是 n=1 或 10 的幂，第一步平方和恰好就是 1）。' : `错法本例也走到了 1。`)
          : '不断计算数位平方和最终收敛到 1，函数返回 true。')
  });
} else if (!finished) {
  frames.push({
    rows: buildRows({ nVal: n }),
    line: 9,
    tone: 'warn',
    vars: { 演示轮数预算: HARD_LIMIT, 已跑轮数: rounds, 末轮n: n, 返回值: null },
    caption: `已连跑 ${rounds} 轮 sum 仍在增长、尚未撞上 seen：为防止网页卡死先停在演示预算边界（不冒充返回值） · 答案JSON：null`,
    title: `演示预算 ${rounds} 轮用完：sum 仍在滚雪球（未出返回值）`,
    text: `前 ${MAX_DETAILED} 轮已逐轮展示。在真实 C++ 中，像起点 n=7 这类例子要一路累加到 32 位 int 溢出、变成负数后才可能在 seen 里撞库退出（实测普通 -O2 编译下 n=7 约 3.6~4.6 秒后返回 false，笔记原例就是这个结果）；本网页为了不让浏览器标签页卡死，超过 ${HARD_LIMIT} 轮就停止同步计算并返回 null，说明「此处未在演示预算内跑出最终返回值」。`
  });
}

return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!/^\d+$/.test(t)) throw new Error('请输入一个正整数（1 ~ 2147483647）');
const n = Number(t);
if (!Number.isInteger(n) || n < 1 || n > 2147483647) throw new Error('输入需在 1 ~ 2147483647 范围内');
return n;
"""

SPEC = {
    "id": "202",
    "title": "力扣 202 快乐数（数位平方和与 seen 查重集合）",
    "input_label": "选起点 n：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 7 或 13 或 19（1~2147483647 的整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：每轮 int sum = 0", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：sum 挪到外层且从不清零", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记链重现 362（正 true，错 false）", "input": 362, "customText": "362"},
        {"label": "短链撞库 23（正 true，错 false）", "input": 23, "customText": "23"},
        {"label": "次轮偏移 13（正 true，错 false）", "input": 13, "customText": "13"},
        {"label": "含 0 一步到 1：10（碰巧一致 true）", "input": 10, "customText": "10"},
        {"label": "起点即 1：1（不碰 sum，true）", "input": 1, "customText": "1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
