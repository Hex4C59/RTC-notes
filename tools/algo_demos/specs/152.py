from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/152.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            smallest = std::min({value, extendSmall, extendLarge});",
    "            smallest = largest;"
).replace(
    "            smallest = std::min({value, extendLarge, extendSmall});",
    "            smallest = largest;"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前读到的 nums[i] = value"},
    {"type": "fill", "color": "green", "text": "绿底格：已扫描并更新过状态的元素"},
    {"type": "badge", "color": "purple", "text": "largest / smallest：以当前元素结尾的最大 / 最小乘积"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前读到的 nums[i] = value"},
    {"type": "fill", "color": "rose", "text": "错法：丢掉旧 smallest，smallest 直接照抄 largest，负×负翻正的机会丢失"},
]

GENERATOR_JS = r"""
const nums = input.nums.map(Number);
const buggy = modeKey === 'buggy';
const frames = [];
const n = nums.length;

// 独立参考解：暴力枚举所有 [l, r] 子数组乘积
let refAns = nums[0];
for (let l = 0; l < n; l++) {
  let prod = 1;
  for (let r = l; r < n; r++) {
    prod = Math.imul(prod, nums[r]);
    if (prod > refAns) refAns = prod;
  }
}

let largest = nums[0], smallest = nums[0], best = nums[0];
let curIdx = 0;

const makeRows = (opt = {}) => {
  const cells = nums.map((v, i) => {
    let cls = '';
    if (i < curIdx) cls = 'dim';
    if (i === curIdx) cls = 'compare';
    if (opt.highlightEnd === i && opt.hlRange) cls = 'answer';
    return { v, cls };
  });
  const ptrs = curIdx < n ? [{ idx: curIdx, label: `i=${curIdx}`, pos: 'top', color: 'orange' }] : [];
  return [
    { label: 'nums', cells, pointers: ptrs, boxes: opt.box || [] },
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
  lines: [7, 8, 9],
  vars: { 'nums[0]': nums[0], largest: nums[0], smallest: nums[0], best: nums[0] },
  caption: `第 7–9 行初值：largest = smallest = best = nums[0] = ${nums[0]}`,
  title: '同时维护最大乘积与最小乘积：负数会把大小关系翻转',
  text: '求最大乘积和只求最大和不一样：当前 element 是负数时，乘上一个「之前最小的负数乘积」反而会变成很大的正数（负负得正）。所以必须同时记住以当前位置结尾的最大乘积 largest 和最小乘积 smallest。两个初值都设为第一个元素本身——注意子数组不能为空，所以不允许拿 1 当默认初值。',
});

for (let i = 1; i < n; i++) {
  curIdx = i;
  const value = nums[i];
  const prevLargest = largest, prevSmallest = smallest;
  const extendLarge = Math.imul(prevLargest, value);
  const extendSmall = Math.imul(prevSmallest, value);

  pushF({
    lines: [11, 12, 13],
    vars: { i, value, 旧largest: prevLargest, 旧smallest: prevSmallest, extendLarge, extendSmall },
    caption: `i=${i} value=${value}：extendLarge = ${prevLargest}×${value} = ${extendLarge}，extendSmall = ${prevSmallest}×${value} = ${extendSmall}`,
    title: `计算两个延伸候选：${extendLarge} 与 ${extendSmall}`,
    text: `把 value = ${value} 接在之前的子数组后面：接在最大乘积后是 ${prevLargest} × ${value} = ${extendLarge}；接在最小乘积后是 ${prevSmallest} × ${value} = ${extendSmall}。` + (value < 0 ? '注意 value 是负数，原来的大变小、小变大，两个候选的大小顺序会翻转！' : '') + '另外还可以不延续前面任何段，直接以 value 自己新开一段。',
  });

  if (buggy) {
    largest = Math.max(value, extendLarge);
    smallest = largest;
    pushF({
      lines: [14, 15],
      vars: { largest, smallest: `错法写成 smallest = largest = ${smallest}`, 丢失的旧负最小: prevSmallest },
      caption: `错法：largest = max(${value}, ${extendLarge}) = ${largest}，且 smallest 直接抄成 ${smallest}（丢掉了真实最小候选 ${Math.min(value, extendSmall)}）`,
      title: `错法丢失最小乘积：smallest 变成 ${smallest}`,
      text: `错法只写 largest = std::max(value, largest*value)，并让 smallest 跟着等于 largest（不维护真实最小值）。当前真正的三个候选应该是 value=${value}、extendLarge=${extendLarge}、extendSmall=${extendSmall}，其中最小值是 ${Math.min(value, extendSmall)}，而错法却记成 ${smallest}。当后面再来一个负数时，这个负的 extendSmall 本来能负负得正，错法已经把它弄丢了。`,
      tone: 'warn',
    });
  } else {
    largest = Math.max(value, extendLarge, extendSmall);
    smallest = Math.min(value, extendSmall, extendLarge);
    const choices = [
      { v: value, label: '新起一段 value' },
      { v: extendLarge, label: `extendLarge(${extendLarge})` },
      { v: extendSmall, label: `extendSmall(${extendSmall})` },
    ];
    const bestChoice = choices.find(c => c.v === largest).label;
    const minChoice = choices.find(c => c.v === smallest).label;
    pushF({
      lines: [14, 15],
      vars: { largest, smallest, 最大来源: bestChoice, 最小来源: minChoice },
      caption: `第 14–15 行：largest = max(${value}, ${extendLarge}, ${extendSmall}) = ${largest}，smallest = min(${value}, ${extendSmall}, ${extendLarge}) = ${smallest}`,
      title: `同时更新：largest = ${largest}，smallest = ${smallest}`,
      text: `新 largest 取自「${bestChoice}」，新 smallest 取自「${minChoice}」。注意更新 smallest 时必须用更新前的旧 largest / 旧 smallest 算出的 extendLarge / extendSmall（代码第 12–13 行先存好了），不能用刚改过的 largest。`,
    });
  }

  const oldBest = best;
  best = Math.max(best, largest);
  pushF({
    lines: [16],
    vars: { 原best: oldBest, '当前 largest': largest, 更新后best: best },
    caption: `第 16 行 best = max(${oldBest}, ${largest}) = ${best}`,
    title: `更新全局最好结果 best = ${best}`,
    text: best > oldBest
      ? `以当前位置 i = ${i} 结尾的最大乘积 ${largest} 超过了之前的历史最好 ${oldBest}，全局答案刷新为 ${best}。`
      : `当前位置结尾的最大乘积 ${largest} 没超过历史最好 ${oldBest}，best 保持 ${best} 不变。`,
  });
}

curIdx = n;
const wrong = buggy && best !== refAns;
frames.push({
  rows: makeRows({}),
  lines: [18],
  vars: buggy ? { 错法返回: best, 正确答案: refAns, 是否一致: wrong ? '否' : '碰巧一致' } : { 返回: best },
  caption: `第 18 行 return best = ${best} · 答案JSON：${JSON.stringify(best)}`,
  title: wrong ? `错法返回 ${best}，正确答案是 ${refAns}` : `返回 best = ${best}`,
  text: wrong
    ? `错法中途丢掉了负的最小乘积（smallest 被直接写成 largest，没能保留历史负乘积），后续遇到负数时无法通过「负负得正」把之前丢掉的负最小路径翻成大正数。暴力枚举所有连续子数组可得最大乘积是 ${refAns}，错法只得到 ${best}。`
    : (buggy
      ? `本例 nums = [${nums.join(', ')}] 上错法漏掉的负最小路径没有产生比 ${best} 更大的乘积（例如零切断了负号连乘，或最大值本来就来自单元素/正数段），所以结果与正确值 ${refAns} 碰巧一致。试试 [-2, 3, -4] 或 [0, -2, -3, 0] 看分歧。`
      : `同时保留正最大与负最小，让正负翻转的每一段候选都被考虑到，最终最大子数组乘积为 ${best}。`),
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
  if (v < -10 || v > 10) throw new Error('为避免乘积超出动画可读范围，元素绝对值请取 0~10：' + p);
  return v;
});
return { nums };
"""

SPEC = {
    "id": "152",
    "title": "力扣 152 乘积最大子数组（同时维护最大与最小乘积）",
    "input_label": "选数组 nums：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~14 个 -10~10 的整数，如 -2 3 -4",
    "modes": [
        {"key": "main", "label": "与提交版一致：largest / smallest 同步取极值", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：省掉真实最小值维护，smallest 抄 largest", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 [-2,3,-4]（正 24 错 3）", "input": {"nums": [-2, 3, -4]}, "customText": "-2 3 -4"},
        {"label": "笔记自测 [0,-2,-3,0]（正 6 错 0）", "input": {"nums": [0, -2, -3, 0]}, "customText": "0 -2 -3 0"},
        {"label": "笔记自测 [-2,0,-1]（正 0 错 0 碰巧）", "input": {"nums": [-2, 0, -1]}, "customText": "-2 0 -1"},
        {"label": "笔记自测 [-10]（碰巧一致：正错同 -10）", "input": {"nums": [-10]}, "customText": "-10"},
        {"label": "三个负数 [-2,-3,-4]（正 12 错 6）", "input": {"nums": [-2, -3, -4]}, "customText": "-2 -3 -4"},
        {"label": "正负交替 [2,-3,4,-5]（正 120 错 4）", "input": {"nums": [2, -3, 4, -5]}, "customText": "2 -3 4 -5"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
