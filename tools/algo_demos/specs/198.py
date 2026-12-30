from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/198.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "twoBack = oneBack;\n            oneBack = current;",
    "oneBack = current; // 错法：先改 oneBack\n            twoBack = oneBack;"
)

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前考虑的房屋下标"},
    {"type": "fill", "color": "orange", "text": "本轮正在决定偷不偷的房屋"},
    {"type": "fill", "color": "purple", "text": "刚算出的当前累计最优金额"},
    {"type": "fill", "color": "green", "text": "最终最高收益"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前房屋下标"},
    {"type": "fill", "color": "orange", "text": "当前房屋金额"},
    {"type": "fill", "color": "rose", "text": "错法把相邻房屋也叠加进去的金额"},
    {"type": "fill", "color": "green", "text": "正确答案（末帧对照，仅作提示）"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const n = nums.length;
const buggy = modeKey === 'buggy';

const bruteRob = (arr) => {
  const m = arr.length;
  let best = 0;
  for (let mask = 0; mask < (1 << m); mask++) {
    let sum = 0, ok = true;
    for (let i = 0; i < m; i++) if (mask & (1 << i)) {
      if (i > 0 && (mask & (1 << (i - 1)))) { ok = false; break; }
      sum += arr[i];
    }
    if (ok && sum > best) best = sum;
  }
  return best;
};
const refAns = bruteRob(nums);

let twoBack = 0, oneBack = 0;
const hist = [];
const frames = [];

frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v })), pointers: [{ idx: 0, label: '0', pos: 'top', color: 'blue' }], boxes: [] },
    { label: '累计最优', cells: [], pointers: [], boxes: [] }
  ],
  lines: [8, 9],
  vars: { twoBack: 0, oneBack: 0 },
  caption: '还没看任何房子：twoBack = 0（前两格之前的最优），oneBack = 0（前一格为止的最优）',
  title: '初始化 twoBack = 0，oneBack = 0',
  text: '小偷不能偷相邻两家，所以对第 i 家只有两种选择：\n1. **偷它**：加上第 i 家金额，但第 i−1 家就不能偷，只能接「到 i−2 家为止的最优金额」twoBack；\n2. **不偷它**：保留「到 i−1 家为止的最优金额」oneBack。\n两者取较大值就是到第 i 家为止的最优收益。下方第二行记录每看完一家后的 oneBack。'
});

for (let i = 0; i < n; i++) {
  const value = nums[i];
  const take = twoBack + value;
  const skip = oneBack;
  frames.push({
    rows: [
      { label: 'nums', cells: nums.map((v, j) => ({ v, cls: j === i ? 'compare' : (j < i ? '' : 'dim') })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
      { label: '累计最优', cells: hist.map((v, j) => ({ v, cls: j === hist.length - 1 ? 'active' : '' })), pointers: [], boxes: [] }
    ],
    lines: [10, 11, 12],
    vars: { value, twoBack, oneBack, take, skip },
    caption: `偷它 take = ${twoBack} + ${value} = ${take}；不偷 skip = ${oneBack}`,
    title: `第 ${i} 家（金额 ${value}）：take=${take}，skip=${skip}`,
    text: `take 用的是 twoBack（上上一格的最优）${twoBack} 加上本家 ${value}，得到 ${take}，保证不会和第 i−1 家相邻连偷；skip 直接沿用上一格的累计最优 oneBack = ${oneBack}。`
  });

  const current = Math.max(take, skip);
  frames.push({
    rows: [
      { label: 'nums', cells: nums.map((v, j) => ({ v, cls: j === i ? 'written' : (j < i ? '' : 'dim') })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
      { label: '累计最优', cells: hist.map(v => ({ v })), pointers: [], boxes: [] }
    ],
    line: 13,
    vars: { take, skip, current },
    caption: `current = max(${take}, ${skip}) = ${current}`,
    title: `选 ${take >= skip ? 'take（偷这家）' : 'skip（不偷这家）'}：current = ${current}`,
    text: `第 13 行取两者最大值得到 ${current}。注意这里只是算“到这一家为止最多能拿多少”，并不马上决定具体偷哪几间，最后用滚动变量保留结果即可。`
  });

  const prevOne = oneBack, prevTwo = twoBack;
  if (buggy) {
    oneBack = current;
    twoBack = oneBack;
  } else {
    twoBack = oneBack;
    oneBack = current;
  }
  hist.push(current);

  frames.push({
    rows: [
      { label: 'nums', cells: nums.map((v, j) => ({ v, cls: j <= i ? '' : 'dim' })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
      { label: '累计最优', cells: hist.map((v, j) => ({ v, cls: j === hist.length - 1 ? 'written' : '' })), pointers: [], boxes: [] }
    ],
    lines: [14, 15],
    vars: { twoBack, oneBack },
    caption: buggy
      ? `错法顺序：oneBack 先变成 ${oneBack}，twoBack 再跟着等于 ${twoBack}`
      : `滚动窗口右移：twoBack = ${twoBack}，oneBack = ${oneBack}`,
    title: buggy && twoBack === prevOne && prevOne !== prevTwo ? '错法更新顺序让 twoBack 追上了 oneBack' : `更新滚动变量（twoBack=${twoBack}, oneBack=${oneBack}）`,
    text: buggy
      ? `错法先写 \`oneBack = ${current}\`，再写 \`twoBack = oneBack\`，结果 twoBack 拿到的不是旧的 oneBack（${prevOne}），而是刚更新的 current（${current}）。这意味着下一步算 take 时会把“紧挨着的上一家最优”也叠进去，相邻两家被同时偷了。`
      : `先把 twoBack 往前挪到旧 oneBack（${prevOne}），再把 oneBack 更新为本轮算好的 current（${current}）。这样下一步 twoBack 就恰好是“到第 i−1 家为止的最优”了。`,
    tone: buggy ? 'warn' : 'info'
  });
}

const wrong = buggy && oneBack !== refAns;
frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v, cls: 'answer' })), pointers: [], boxes: [] },
    { label: '累计最优', cells: hist.map((v, j) => ({ v, cls: j === hist.length - 1 ? (wrong ? 'warn' : 'answer') : '' })), pointers: [], boxes: [] }
  ],
  line: 17,
  vars: buggy ? { 错法结果: oneBack, 正确答案: refAns } : { 结果: oneBack },
  caption: `返回 oneBack = ${oneBack}`,
  title: wrong ? `错法结果：返回 ${oneBack}，正确答案应为 ${refAns}` : `返回 oneBack = ${oneBack}`,
  text: wrong
    ? `错法因为 twoBack 和 oneBack 同步变大，把相邻房屋金额累加在了一起，得到偏大的 ${oneBack}。不允许相邻偷盗时最高收益应为 ${refAns}。`
    : `所有房屋考虑完，最高收益为 ${oneBack}（请核对：选中的房子之间至少隔着一家）。`,
  tone: wrong ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const nums = text.trim().split(/\s+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 14) throw new Error('数组长度需在 1~14 之间（演示单帧清晰）');
if (nums.some(x => !Number.isInteger(x) || x < 0)) throw new Error('房屋金额需是非负整数');
return { nums: nums };
"""

SPEC = {
    "id": "198",
    "title": "力扣 198 打家劫舍（滚动变量 DP：take / skip）",
    "modes": [
        {"key": "main", "label": "与提交版一致（先挪 twoBack）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：先改 oneBack", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组：",
    "custom_placeholder": "格式: 非负整数金额数组（1~14 家），如 4 5 4 1",
    "cases": [
        {"label": "示例1 [1,2,3,1]", "input": {"nums": [1, 2, 3, 1]}, "customText": "1 2 3 1"},
        {"label": "示例2 [2,7,9,3,1]", "input": {"nums": [2, 7, 9, 3, 1]}, "customText": "2 7 9 3 1"},
        {"label": "手算 [4,5,4,1]（错法典型）", "input": {"nums": [4, 5, 4, 1]}, "customText": "4 5 4 1"},
        {"label": "交替值 [2,1,1,2]", "input": {"nums": [2, 1, 1, 2]}, "customText": "2 1 1 2"},
        {"label": "只有一间 [6]", "input": {"nums": [6]}, "customText": "6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
