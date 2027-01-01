from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/300.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (tails[middle] < value)", "if (tails[middle] <= value)")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前读到的元素 value（原数组下标 i）"},
    {"type": "fill", "color": "active", "text": "蓝框格：二分查找 tails 时的中间下标 middle"},
    {"type": "fill", "color": "green", "text": "绿底格：tails 数组（各长度递增子序列的最小结尾值）"},
    {"type": "badge", "color": "blue", "text": "蓝字指针 left：本轮二分结束后 tails 写入 / 替换的位置"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前读到的元素 value"},
    {"type": "fill", "color": "warn", "text": "红底格：错法 tails[middle] <= value 导致相等的值也被当作更小"},
    {"type": "fill", "color": "green", "text": "绿底格：tails 数组（错法可能含相等值，失去严格递增含义）"},
]

GENERATOR_JS = r"""
const nums = input.nums.map(Number);
const buggy = modeKey === 'buggy';
const frames = [];
const n = nums.length;

// 独立参考解：暴力枚举所有非空子序列（n ≤ 14），检查严格递增取最大长度
let refAns = 0;
const refRec = (idx, prevVal, len) => {
  if (idx === n) { if (len > refAns) refAns = len; return; }
  refRec(idx + 1, prevVal, len);
  if (len === 0 || nums[idx] > prevVal) refRec(idx + 1, nums[idx], len + 1);
};
refRec(0, 0, 0);

const tails = [];
let curIdx = -1, curValue = null, midCur = -1, leftCur = -1, rightCur = -1, badCmp = false;

const makeRows = (opt = {}) => {
  const numsCells = nums.map((v, i) => {
    let cls = '';
    if (i < curIdx) cls = 'dim';
    if (i === curIdx) cls = 'compare';
    return { v, cls };
  });
  const tCells = tails.map((v, i) => {
    let cls = 'answer';
    if (i === midCur) cls = badCmp ? 'warn' : 'active';
    if (opt.writeIdx === i) cls = opt.writeCls || 'written';
    return { v, cls };
  });
  const ptrs = [];
  if (leftCur >= 0) ptrs.push({ idx: leftCur, label: `left=${leftCur}`, pos: 'top', color: 'blue' });
  if (opt.rightShow && rightCur >= 0) ptrs.push({ idx: rightCur, label: `right=${rightCur}`, pos: 'bottom', color: 'purple' });
  return [
    { label: 'nums', cells: numsCells, pointers: [], boxes: [] },
    { label: 'tails', cells: tCells.length ? tCells : [{ v: '空', cls: 'placeholder' }], pointers: tCells.length ? ptrs : [], boxes: [] },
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
  lines: [19, 20],
  vars: { nums: '[' + nums.join(', ') + ']', tails: '空数组 []', 参考答案: refAns },
  caption: `tails 初始为空。接下来依次读入每个 value，在 tails 中二分第一个 ≥ value 的位置并替换（或追加）`,
  title: '贪心 + 二分：tails 不保存真实子序列，只保存“最小结尾”',
  text: 'tails[k] 表示「长度为 k+1 的递增子序列里，结尾元素最小能是多少」。结尾越小，后面越容易接上更大的数。所以维护一个严格递增的 tails 数组：遇到新值 value，找第一个 ≥ value 的位置替换掉；若比所有结尾都大，就追加一格使长度 +1。注意 tails 本身不一定是原数组的一条真实子序列，但它的长度等于 LIS 长度。',
});

for (let i = 0; i < n; i++) {
  const value = nums[i];
  curIdx = i; curValue = value; midCur = -1; badCmp = false;
  leftCur = 0; rightCur = tails.length;
  pushF({
    lines: [20, 21, 22],
    vars: { i, value, left: leftCur, right: rightCur, tails: '[' + tails.join(', ') + ']' },
    caption: `读入 value = ${value}（i=${i}），二分区间 left = 0, right = ${tails.length}（在 [0, ${tails.length}) 内找插入点）`,
    title: `处理第 ${i + 1} 个元素 value = ${value}`,
    text: `当前 tails = [${tails.join(', ') || '空'}]，长度 ${tails.length}。我们要找第一个满足 tails 元素 ≥ ${value} 的下标：若找到就原位替换，让同长度的递增序列结尾更小；找不到说明它最大，追加到末尾。`,
  });

  while (leftCur < rightCur) {
    const middle = Math.floor(leftCur + (rightCur - leftCur) / 2);
    midCur = middle;
    const cmp = buggy ? tails[middle] <= value : tails[middle] < value;
    badCmp = buggy && tails[middle] === value && cmp;
    const oldL = leftCur, oldR = rightCur;
    if (cmp) leftCur = middle + 1;
    else rightCur = middle;
    pushF({
      writeIdx: cmp ? -1 : middle, rightShow: true,
      lines: cmp ? [24, 25, 26] : [24, 25, 27, 28],
      vars: { value, middle, ['tails[' + middle + ']']: tails[middle], 比较: `tails[${middle}]=${tails[middle]} ${buggy ? '<=' : '<'} ${value} 为 ${cmp}`, left: leftCur, right: rightCur },
      caption: `middle = ${middle}，tails[${middle}] = ${tails[middle]}：${tails[middle]} ${buggy ? '≤' : '<'} ${value} ${cmp ? '成立' : '不成立'} → ${cmp ? `left = ${leftCur}` : `right = ${rightCur}`}`,
      title: badCmp
        ? `错法：tails[${middle}] = ${tails[middle]} 与 value 相等，却被 <= 判为“继续往右找”`
        : `二分 middle = ${middle}：${cmp ? '右移左边界' : '左缩右边界'}`,
      text: badCmp
        ? `tails[${middle}] = ${tails[middle]} 正好等于 value = ${value}。对于「严格递增」子序列，相等的两个数不能同时选进同一条子序列！提交版写 tails[middle] < value 时，相等会走 else 分支把 right 收到 middle（即把第一个相等位置留给它覆盖）；错法改成 <= 后会继续右移 left，最后把相等的 value 当成新尾部追加进去，导致 LIS 长度虚高。`
        : `二分区间 [${oldL}, ${oldR}) 的中点 middle = ${middle}，tails[middle] = ${tails[middle]}。${cmp ? `因为 ${tails[middle]} 比 ${value} 小，比它短的序列都可以接在 ${value} 后面，左边界移到 ${leftCur}。` : `因为 ${tails[middle]} 不小于 ${value}（即 ≥ ${value}），middle 本身可能是第一个 ≥ value 的位置，右边界收到 ${rightCur}。`}`,
      tone: badCmp ? 'warn' : 'info',
    });
  }

  midCur = -1; badCmp = false;
  const insertPos = leftCur;
  if (leftCur === tails.length) {
    tails.push(value);
    pushF({
      writeIdx: insertPos, writeCls: 'answer',
      lines: [30, 31],
      vars: { value, left: leftCur, tails长度: tails.length, tails: '[' + tails.join(', ') + ']' },
      caption: `left = ${leftCur} == tails.size()：value = ${value} 比所有当前最小结尾都大，push_back 追加 → tails 长度变为 ${tails.length}`,
      title: `追加 value = ${value} 到 tails 末尾，长度 +1 → ${tails.length}`,
      text: `没找到任何 tails[middle] ≥ ${value}，说明存在一个长度为 ${tails.length} 的递增子序列，最小结尾是 ${tails[tails.length - 2] !== undefined ? tails[tails.length - 2] : '（无）'}，现在后面能接上更大的 ${value}，于是可以形成长度为 ${tails.length} 的更长递增子序列。`,
    });
  } else {
    const old = tails[leftCur];
    tails[leftCur] = value;
    pushF({
      writeIdx: insertPos, writeCls: 'written',
      lines: [32, 33],
      vars: { value, left: leftCur, 被替换旧值: old, tails: '[' + tails.join(', ') + ']' },
      caption: `left = ${leftCur} < ${tails.length}：tails[${leftCur}] 由 ${old} 替换为更小的 ${value}（长度不变）`,
      title: `原位替换 tails[${leftCur}]：${old} → ${value}`,
      text: `长度为 ${leftCur + 1} 的递增子序列现在有了一个更小的结尾 ${value}（原来是 ${old}），后面接后续元素会更容易。tails 长度保持 ${tails.length} 不变——这也说明 tails 里存的并不一定是原数组中真实存在的一条子序列。`,
    });
  }
}

const ans = tails.length;
const wrong = buggy && ans !== refAns;
pushF({
  lines: [35], writeCls: wrong ? 'warn' : 'answer',
  vars: buggy ? { 错法长度: ans, 正确LIS长度: refAns, 最终tails: '[' + tails.join(', ') + ']' } : { LIS长度: ans, tails: '[' + tails.join(', ') + ']' },
  caption: `第 35 行 return tails.size() = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回长度 ${ans}，真实 LIS 长度是 ${refAns}` : `返回 tails.size() = ${ans}`,
  text: wrong
    ? `错法把严格递增比较 < 改成了 <=，相等的数也被允许“接”在彼此后面，使 tails 里出现重复值并虚增长度。正确结果是 ${refAns}（例如输入 [2, 2] 时严格递增子序列只能选一个 2，长度只能是 1）。`
    : (buggy
      ? `虽然二分条件写成了 <=，但本组输入中相等元素没有被它利用来多增长度（或重复值替换过程恰好没超过真实 LIS 长度 ${refAns}），所以长度碰巧一致。试试 [2, 2] 或 [1, 1, 1] 即可看到分歧。`
      : `整个过程中 tails 始终保持严格递增（同长度取最小结尾），最终长度 ${ans} 就是原数组的最长严格递增子序列长度。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 1 || parts.length > 14) throw new Error('请输入 1~14 个整数（空格分隔），便于动画逐格展示');
const nums = parts.map(p => {
  if (!/^-?\d+$/.test(p)) throw new Error('每个元素必须是整数：' + p);
  const v = Number(p);
  if (v < -10000 || v > 10000) throw new Error('元素值需在 -10000 ~ 10000 之间：' + p);
  return v;
});
return { nums };
"""

SPEC = {
    "id": "300",
    "title": "力扣 300 最长递增子序列（贪心 tails + 二分替换）",
    "input_label": "选数组 nums：",
    "mode_label": "写法对比：",
    "custom_placeholder": "空格分隔整数，1~14 个，如 10 9 2 5 3 7 101 18",
    "modes": [
        {"key": "main", "label": "与提交版一致：tails[middle] < value（严格递增）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：tails[middle] <= value（相等也往右走）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 2 2（正 1 错 2）", "input": {"nums": [2, 2]}, "customText": "2 2"},
        {"label": "重复序列 1 1 1 1（正 1 错 4）", "input": {"nums": [1, 1, 1, 1]}, "customText": "1 1 1 1"},
        {"label": "官方示例 10 9 2 5 3 7 101 18（碰巧一致：正错同 4）", "input": {"nums": [10, 9, 2, 5, 3, 7, 101, 18]}, "customText": "10 9 2 5 3 7 101 18"},
        {"label": "3 5 2 4 6 1（正 3，错法碰巧 3）", "input": {"nums": [3, 5, 2, 4, 6, 1]}, "customText": "3 5 2 4 6 1"},
        {"label": "严格递减 4 3 2 1（正 1 错 1 碰巧）", "input": {"nums": [4, 3, 2, 1]}, "customText": "4 3 2 1"},
        {"label": "含相等 -2 0 0 2（正 3 错 4）", "input": {"nums": [-2, 0, 0, 2]}, "customText": "-2 0 0 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
