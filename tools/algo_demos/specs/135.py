from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/135.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("candy[i] = std::max(candy[i], candy[i + 1] + 1);", "candy[i] = candy[i + 1] + 1;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "candy[i] = candy[i + 1] + 1;" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底格：第一遍从左向右刚检查/更新过的位置"},
    {"type": "fill", "color": "green", "text": "绿底格：第二遍从右向左已回扫过的位置"},
    {"type": "badge", "color": "blue", "text": "蓝徽章 i：当前检查的孩子下标（只看它和相邻右侧/左侧比较）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "蓝底格：第一遍从左向右更新过的糖果数"},
    {"type": "fill", "color": "rose", "text": "红底格：回扫时把原本更多的糖直接改少，破坏了左侧更高评分孩子的规则"},
    {"type": "fill", "color": "orange", "text": "橙底格：回扫正在修改的位置"},
]

GENERATOR_JS = r"""
const ratings = input.slice();
const n = ratings.length;
const buggy = modeKey === 'buggy';
const candy = Array(n).fill(1);
const lowered = Array(n).fill(false);
const frames = [];

// 独立参考解：从全 1 开始做约束松弛直到不动点（每次满足所有相邻严格更高规则所需的最小正整数解）
const refCandy = Array(n).fill(1);
let changed = true, guard = 0;
while (changed && guard++ < 1000) {
  changed = false;
  for (let i = 0; i < n - 1; i++) {
    if (ratings[i] < ratings[i + 1] && refCandy[i + 1] <= refCandy[i]) { refCandy[i + 1] = refCandy[i] + 1; changed = true; }
    if (ratings[i + 1] < ratings[i] && refCandy[i] <= refCandy[i + 1]) { refCandy[i] = refCandy[i + 1] + 1; changed = true; }
  }
}
const brute = refCandy.reduce((a, b) => a + b, 0);

const checkViolations = arr => {
  const bad = [];
  for (let k = 0; k < n - 1; k++) {
    if (ratings[k] < ratings[k + 1] && arr[k] >= arr[k + 1]) bad.push(k);
    if (ratings[k + 1] < ratings[k] && arr[k + 1] >= arr[k]) bad.push(k + 1);
  }
  return bad;
};

const buildRows = (opt = {}) => {
  const { i, phase, neighborIdx, warn } = opt;
  const candyCells = candy.map((v, k) => {
    let cls = '';
    if (lowered[k]) cls = 'warn';
    else if (phase === 1 && k >= i && i !== undefined) cls = '';
    else if (phase === 1 && k === i) cls = 'active';
    else if (phase === 1) cls = 'active';
    else if (phase === 2 && k > i) cls = 'answer';
    if (k === neighborIdx && !lowered[k]) cls = 'compare';
    return { v, cls };
  });
  if (phase === 1 && i !== undefined) {
    for (let k = i + 1; k < n; k++) if (!lowered[k]) candyCells[k].cls = '';
  }
  const ptrs = [];
  if (i !== undefined && i >= 0 && i < n) ptrs.push({ idx: i, label: 'i', pos: 'top', color: 'blue' });
  const ratingCells = ratings.map((v, k) => {
    const badRule = opt.badRules && (opt.badRules.includes(k) || opt.badRules.includes(k - 1) || (opt.badRules.includes(k + 1) && k > 0));
    let cls = badRule ? 'warn' : '';
    if (k === i) cls = warn ? 'warn' : 'compare';
    return { v, cls };
  });
  return [
    { label: 'ratings', cells: ratingCells, pointers: ptrs, boxes: [] },
    { label: 'candy', cells: candyCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  vars: { n, 初始每人糖数: 1 },
  lines: [7, 8],
  caption: `初始化：每人先分 1 颗糖，candy 数组为 [${candy.join(', ')}]`,
  title: '先每人一颗，再分两遍分别满足左右两侧规则',
  text: '规则只有两条：如果右边孩子评分严格比自己高，右边拿到的糖必须比自己多；左边严格比自己低则不强制左右相同。相邻同分没有附加要求。',
  tone: 'info'
});

// 第一遍：从左到右
for (let i = 1; i < n; i++) {
  const cond = ratings[i] > ratings[i - 1];
  const before = candy[i];
  if (cond) candy[i] = candy[i - 1] + 1;
  frames.push({
    rows: buildRows({ i, phase: 1, neighborIdx: i - 1 }),
    vars: { i, 左邻评分: ratings[i - 1], 本人评分: ratings[i], 旧糖数: before, 新糖数: candy[i] },
    lines: cond ? [9, 10, 11, 12] : [9, 10],
    caption: `从左向右 i=${i}：ratings[${i}]=${ratings[i]} ${cond ? '>' : '<='} ratings[${i - 1}]=${ratings[i - 1]}，candy[${i}] ${cond ? `改为 ${candy[i - 1]}+1 = ${candy[i]}` : `保持 ${candy[i]}`}`,
    title: cond ? `比左邻评分高：candy[${i}] = ${candy[i]}` : `不比左邻评分高：candy[${i}] 保持 ${candy[i]}`,
    text: cond
      ? `右边孩子评分更高就必须比左边多拿糖：左邻有 ${candy[i - 1]} 颗，所以这里至少给 ${candy[i - 1] + 1} 颗。`
      : `本题只约束「严格更高」，评分相等或更低都不要求比左边多，保留原有的 ${candy[i]} 颗即可。`,
    tone: 'info'
  });
}

const afterLeft = candy.slice();
frames.push({
  rows: buildRows({ phase: 2, i: n - 2 }),
  vars: { 第一遍结果: JSON.stringify(afterLeft) },
  lines: [14],
  caption: `第一遍结束，candy = [${afterLeft.join(', ')}]。此时所有「左低右高」的相邻对都已满足，但还可能有「左高右低」没满足`,
  title: '开始第二遍：从右向左补足右侧要求',
  text: '第一遍只看了左边邻居，不知道右边是否有更高评分的孩子。现在倒着走一遍，检查每个人相对右邻是否也需要加糖。',
  tone: 'info'
});

// 第二遍：从右到左
for (let i = n - 2; i >= 0; i--) {
  const cond = ratings[i] > ratings[i + 1];
  const before = candy[i];
  const rhs = candy[i + 1] + 1;
  if (cond) {
    candy[i] = buggy ? rhs : Math.max(before, rhs);
  }
  const wasLowered = buggy && cond && before > rhs;
  if (wasLowered) lowered[i] = true;
  const badRules = checkViolations(candy);
  frames.push({
    rows: buildRows({ i, phase: 2, neighborIdx: i + 1, badRules: wasLowered ? badRules : [] }),
    vars: { i, 本人评分: ratings[i], 右邻评分: ratings[i + 1], 回扫前糖数: before, 右邻加一: rhs, 回扫后糖数: candy[i] },
    lines: cond ? (buggy ? [14, 15, 16] : [15, 16]) : [14, 15],
    caption: `从右向左 i=${i}：ratings[${i}]=${ratings[i]} ${cond ? '>' : '<='} ratings[${i + 1}]=${ratings[i + 1]}，candy[${i}]: ${before} → ${candy[i]}`,
    title: wasLowered
      ? `错法直接覆盖：把第 ${i} 人的糖从 ${before} 降为 ${candy[i]}！`
      : (cond ? `比右邻评分高：candy[${i}] = ${buggy ? rhs : Math.max(before, rhs)}` : `不比右邻高：candy[${i}] 保持 ${before}`),
    text: wasLowered
      ? `第 ${i} 人原本在第一遍拿到了 ${before} 颗糖（因为左边的邻居评分更低，必须比左边多），但现在右邻只有 ${candy[i + 1]} 颗。正确写法取 max(${before}, ${rhs}) 保住左边要求，错法却直接赋值 ${rhs}，把他降到了 ${candy[i]} 颗——红底格表示这里现在违反规则了！` +
        (badRules.length ? ` 当前违反规则的相邻关系已把相关评分标红（涉及下标 ${badRules.join(', ')}）。` : '')
      : cond
        ? `本人评分高于右邻，需要比右邻多拿一颗（右邻 + 1 = ${rhs}）。同时不能丢掉第一遍已经满足的左侧要求 ${before}，所以取两者较大值 ${candy[i]}。`
        : `本人评分不比右邻高（注意相等也不需要更多糖），右侧要求已经满足，保留现有的 ${candy[i]} 颗不动。`,
    tone: wasLowered ? 'warn' : 'info'
  });
}

const finalSum = candy.reduce((a, b) => a + b, 0);
let total = 0;
for (let i = 0; i < n; i++) total += candy[i];
const same = total === brute;
frames.push({
  rows: buildRows({}),
  vars: { 各人数糖: JSON.stringify(candy), total, 正确最少总数: brute, 独立最优分配: JSON.stringify(refCandy) },
  lines: [19, 20, 21, 22],
  caption: `求和：total = ${total} · 答案JSON：${JSON.stringify(total)}`,
  title: buggy
    ? (same ? `错法本例碰巧总数也是 ${total}` : `错法返回总糖数 ${total}（正确最少需要 ${brute} 颗）`)
    : `返回最少糖果总数 ${total}`,
  text: buggy
    ? (same
        ? `本例没有出现「原值 candy[i] 大于回扫右邻+1」的峰值位置，直接覆盖与取 max 结果一样，所以总数碰巧也是 ${total}。看「不对称峰值」或「笔记错例」可看到峰值被压低的错误。`
        : `错法回扫时把 candy[i] 直接写成 candy[i+1]+1，覆盖了第一遍保住的左侧要求。上方红底格就是「左高右低或左低右高被打破」的孩子：分配结果本身已经不合法（不是每个位置都取两个方向约束的最大值），求出的总糖数 ${total} 自然不等于正确答案 ${brute}。`)
    : `两次扫描得到的 candy[i] 是同时满足左右两个方向约束的最小整数，彼此独立不叠加（不是左右各分一次再加起来），所以总数 ${total} 就是最少糖果数。`,
  tone: buggy && !same ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const arr = text.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.some(x => !Number.isInteger(x))) throw new Error('请输入非负整数评分，如 1 2 4 3 2 2');
if (arr.length < 1 || arr.length > 12) throw new Error('人数需在 1~12 之间');
if (arr.some(x => x < 0 || x > 50)) throw new Error('评分需在 0~50 之间');
return arr;
"""

SPEC = {
    "id": "135",
    "title": "力扣 135 分发糖果（左右两遍取较大值）",
    "mode_label": "写法对比：",
    "input_label": "选评分数组：",
    "custom_placeholder": "自定义如 1 2 4 3 2 2（1~12 个非负整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：回扫取 max 保留旧值", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：回扫直接写 candy[i+1]+1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "不对称峰值 [1,2,3,4,2,1]（正 13 错 12）", "input": [1, 2, 3, 4, 2, 1], "customText": "1 2 3 4 2 1"},
        {"label": "笔记错例 [1,2,3,2]（正 7 错 6）", "input": [1, 2, 3, 2], "customText": "1 2 3 2"},
        {"label": "非对称峰 [1,2,4,3]（正 7 错 6）", "input": [1, 2, 4, 3], "customText": "1 2 4 3"},
        {"label": "笔记手算 [1,2,4,3,2,2]（正 10 错碰巧 10）", "input": [1, 2, 4, 3, 2, 2], "customText": "1 2 4 3 2 2"},
        {"label": "同分无要求 [3,3]（正 2 错 2）", "input": [3, 3], "customText": "3 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
