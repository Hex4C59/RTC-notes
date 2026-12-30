from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/53.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "ending = std::max(value, ending + value);",
    "ending = std::max(value, best + value);"
)

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "index（当前读到的位置）"},
    {"type": "fill", "color": "orange", "text": "当前元素 value"},
    {"type": "dashed", "color": "purple", "text": "虚线框 = 当前结尾于 index 的连续段（和为 ending）"},
    {"type": "fill", "color": "green", "text": "历史最大和 best 所在的连续段"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "index"},
    {"type": "fill", "color": "orange", "text": "当前元素 value"},
    {"type": "fill", "color": "rose", "text": "错法把 best 段尾与当前格强行拼接出的偏大值"},
    {"type": "fill", "color": "green", "text": "真正正确的最大子数组段（末帧对照）"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const n = nums.length;
const buggy = modeKey === 'buggy';

const bruteMax = () => {
  let b = nums[0];
  for (let i = 0; i < n; i++) {
    let s = 0;
    for (let j = i; j < n; j++) { s += nums[j]; if (s > b) b = s; }
  }
  return b;
};
const refAns = bruteMax();

let ending = nums[0], best = nums[0], segStart = 0, bestL = 0, bestR = 0;
const frames = [];

frames.push({
  array: nums.map((v, i) => ({ v, cls: i === 0 ? 'compare' : 'dim' })),
  arrayLabel: 'nums',
  pointers: [{ idx: 0, label: 'index=0', pos: 'top', color: 'blue' }],
  lines: [8, 9],
  vars: { ending, best },
  caption: `初始以 nums[0] = ${nums[0]} 结尾的最大和 ending = ${ending}，全局 best 也是 ${best}`,
  title: `初始化：ending = ${ending}，best = ${best}`,
  text: '`ending` 表示“必须以当前这一格作为结尾”的最大子数组和；`best` 表示“前 scan 范围内任意一段”的历史最大和。两者必须分开：全局最好的那一段不一定接着当前位置，硬接起来可能跨过很大的负数。'
});

for (let index = 1; index < n; index++) {
  const value = nums[index];
  const oldEnding = ending;
  const extendSum = oldEnding + value;
  ending = buggy ? Math.max(value, best + value) : Math.max(value, extendSum);
  const choseSingle = buggy ? (value >= best + value) : (value >= extendSum);
  if (choseSingle) segStart = index;
  const oldBest = best;
  if (ending > best) { best = ending; bestL = segStart; bestR = index; }
  const jumped = buggy && !choseSingle && best !== ending && false; // track gap explicitly below
  const usesBestJump = buggy && !choseSingle && segStart !== 0 && false;

  // 若错法用了 best + value 且原 best 段末尾不在 index-1，标出拼接断层
  let brokeContinuity = false;
  if (buggy && !choseSingle && oldBest > oldEnding) brokeContinuity = true;

  const cells = nums.map((v, j) => {
    if (j === index) return { v, cls: brokeContinuity ? 'warn' : 'compare' };
    if (j >= bestL && j <= bestR && best === ending && !brokeContinuity) return { v, cls: 'answer' };
    if (j >= bestL && j <= bestR && j < segStart) return { v, cls: 'answer' };
    if (j >= segStart && j <= index) return { v, cls: brokeContinuity ? 'warn' : '' };
    return { v, cls: 'dim' };
  });

  frames.push({
    array: cells,
    arrayLabel: 'nums',
    pointers: [{ idx: index, label: `index=${index}`, pos: 'top', color: 'blue' }],
    boxes: segStart <= index ? [{ from: segStart, to: index, color: brokeContinuity ? 'rose' : 'purple', style: 'dashed', label: '' }] : [],
    lines: [11, 12, 13],
    vars: { value, 上一格ending: oldEnding, 'ending+value': extendSum, 本轮ending: ending, best },
    caption: buggy
      ? `错法用 best(${oldBest}) 替代旧 ending(${oldEnding})：max(${value}, ${best === ending ? oldBest : oldBest} + ${value}) → ending = ${ending}`
      : `接在前面后面和 = ${oldEnding}+${value} = ${extendSum}，单开一段和 = ${value}，取大得 ending = ${ending}；best = ${best}`,
    title: brokeContinuity
      ? `错法断档拼接：ending = ${ending} 并不是连续子数组的和`
      : (choseSingle ? `舍弃前面包袱：ending = ${value}` : `接着前面走：ending = ${ending}`),
    text: brokeContinuity
      ? `第 12 行错法写成了 \`max(value, best + value)\`：它拿全局最高和 ${oldBest} 去接当前 ${value}，但全局最佳段结束的位置未必是 ${index - 1}（当前连续段实际只有 ${oldEnding}），中间隔着的负数被跳过去了，所以算出的 ${ending} 是一段拼起来的假连续和。`
      : `第 12 行比较「以 ${value} 单独开头」的 ${value} 与「接在前一段后面」的 ${extendSum}，选 ${ending} 作为必须以 ${index} 结尾的最大和（紫框为对应区间）。第 13 行再与历史 best（${oldBest}）比较，更新 best = ${best}。`,
    tone: brokeContinuity ? 'warn' : 'info'
  });
}

const mainBest = best;
const wrong = buggy && mainBest !== refAns;
// 找出正确答案对应的一个连续区间
let refL = 0, refR = 0;
outer:
for (let a = 0; a < n; a++) {
  let s = 0;
  for (let b = a; b < n; b++) {
    s += nums[b];
    if (s === refAns) { refL = a; refR = b; break outer; }
  }
}
const showL = wrong ? refL : bestL, showR = wrong ? refR : bestR;
frames.push({
  array: nums.map((v, j) => ({ v, cls: j >= showL && j <= showR ? 'answer' : 'dim' })),
  arrayLabel: 'nums',
  pointers: [],
  boxes: [{ from: showL, to: showR, color: 'green', style: 'solid', label: '' }],
  line: 15,
  vars: buggy ? { 错法结果: mainBest, 正确答案: refAns } : { best: mainBest },
  caption: `循环结束，返回 best = ${mainBest}`,
  title: wrong ? `错法结果：返回 ${mainBest}，正确答案应为 ${refAns}` : `返回 best = ${mainBest}`,
  text: wrong
    ? `错法把 best 直接拼到当前格后面，得到了 ${mainBest}。但子数组必须是连续的一段，绿框标出的真正最大连续段 [${showL}, ${showR}]（${nums.slice(showL, showR + 1).join(' + ')}）的和是 ${refAns}。`
    : `最大连续子数组和是绿底框出的 [${showL}, ${showR}] 这一段（${nums.slice(showL, showR + 1).join(' + ')} = ${mainBest}）。`,
  tone: wrong ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const nums = text.trim().split(/\s+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 16) throw new Error('数组长度需在 1~16 之间');
if (nums.some(x => !Number.isInteger(x))) throw new Error('数组元素必须是整数');
return { nums: nums };
"""

SPEC = {
    "id": "53",
    "title": "力扣 53 最大子数组和（Kadane 连续段递推）",
    "modes": [
        {"key": "main", "label": "与提交版一致（接 ending）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：接 best", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组：",
    "custom_placeholder": "格式: 整数数组（1~16 个），如 -2 3 -1 4 -5",
    "cases": [
        {"label": "示例1 [-2,1,-3,4,-1,2,1,-5,4]", "input": {"nums": [-2, 1, -3, 4, -1, 2, 1, -5, 4]}, "customText": "-2 1 -3 4 -1 2 1 -5 4"},
        {"label": "示例2 [1]", "input": {"nums": [1]}, "customText": "1"},
        {"label": "示例3 [5,4,-1,7,8]", "input": {"nums": [5, 4, -1, 7, 8]}, "customText": "5 4 -1 7 8"},
        {"label": "手算 [-2,3,-1,4,-5]（错法典型）", "input": {"nums": [-2, 3, -1, 4, -5]}, "customText": "-2 3 -1 4 -5"},
        {"label": "全负数 [-4,-1,-3,-2]", "input": {"nums": [-4, -1, -3, -2]}, "customText": "-4 -1 -3 -2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
