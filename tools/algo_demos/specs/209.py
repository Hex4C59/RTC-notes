from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/209.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("while (sum >= target) {", "if (sum >= target) {")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "right（右边界，扩大窗口）"},
    {"type": "badge", "color": "orange", "text": "left（左边界，达标后收缩）"},
    {"type": "dashed", "color": "purple", "text": "虚线框 = 当前窗口 [left, right]"},
    {"type": "fill", "color": "green", "text": "满足条件的最短子数组"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "right"},
    {"type": "badge", "color": "orange", "text": "left（if 每轮只缩一次）"},
    {"type": "fill", "color": "rose", "text": "收缩后 sum 仍 >= target 却漏缩的窗口"},
    {"type": "fill", "color": "green", "text": "真正正确的最短子数组"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const target = input.target;
const n = nums.length;
const buggy = modeKey === 'buggy';

const bruteMin = () => {
  let best = 0;
  for (let a = 0; a < n; a++) {
    let s = 0;
    for (let b = a; b < n; b++) {
      s += nums[b];
      if (s >= target) { best = best === 0 ? b - a + 1 : Math.min(best, b - a + 1); break; }
    }
  }
  return best;
};
const refBest = bruteMin();

let left = 0, best = n + 1, sum = 0, bestL = -1, bestR = -1;
const frames = [];

frames.push({
  array: nums.slice(), arrayLabel: 'nums',
  pointers: [{ idx: 0, label: 'left=0', pos: 'bottom', color: 'orange' }, { idx: 0, label: 'right=0', pos: 'top', color: 'blue' }],
  lines: [8, 9, 10, 11],
  vars: { target, left: 0, sum: 0, best: `n+1=${n + 1}` },
  caption: `target = ${target}，窗口和 sum = 0，best 先用 n+1 = ${n + 1} 当“还没找到”的标记`,
  title: `初始化：sum = 0，best = n+1 = ${n + 1}`,
  text: '因为数组里全是正整数，窗口和随右端扩大只增不减。`best` 先放 `n+1`（任何真实长度都 ≤ n，所以初值不会挡住合法答案），最后若仍是 `n+1` 就说明不存在达标子数组。'
});

for (let right = 0; right < n; right++) {
  sum += nums[right];
  const box = l => [{ from: l, to: right, color: 'purple', style: 'dashed', label: '' }];
  const cellView = (l, mode) => nums.map((v, j) => {
    if (j < l || j > right) return { v, cls: 'dim' };
    if (j === right) return { v, cls: 'compare' };
    return { v, cls: mode === 'leftOut' && j < l ? 'dim' : '' };
  });

  frames.push({
    array: nums.map((v, j) => ({ v, cls: j >= left && j <= right ? (j === right ? 'compare' : '') : 'dim' })),
    arrayLabel: 'nums',
    pointers: [{ idx: left, label: `left=${left}`, pos: 'bottom', color: 'orange' }, { idx: right, label: `right=${right}`, pos: 'top', color: 'blue' }],
    boxes: box(left),
    lines: [12, 13],
    vars: { right, left, sum, target },
    caption: `right 扩到 ${right}，把 nums[${right}] = ${nums[right]} 加进窗口，sum = ${sum}`,
    title: `扩大窗口：sum = ${sum}`,
    text: `第 12–13 行把 ` + '`nums[right]`' + ` 加进 sum。现在窗口是 [${left}, ${right}]，长度 ${right - left + 1}，窗口和 ${sum}。`
  });

  const canLoop = buggy ? (sum >= target) : true;
  let looped = false;
  if (buggy) {
    if (sum >= target) {
      const oldLeft = left;
      const len = right - oldLeft + 1;
      if (len < best) { best = len; bestL = oldLeft; bestR = right; }
      sum -= nums[oldLeft];
      left = oldLeft + 1;
      looped = true;
      frames.push({
        array: nums.map((v, j) => {
          const inWin = j >= left && j <= right;
          const leftover = j === oldLeft && sum >= target - (nums[oldLeft] || 0); // placeholder, overwritten below
          return { v, cls: inWin ? '' : 'dim' };
        }).map((c, j) => (j === oldLeft ? { v: nums[j], cls: 'dim' } : c)),
        arrayLabel: 'nums',
        pointers: [{ idx: left, label: `left=${left}`, pos: 'bottom', color: 'orange' }, { idx: right, label: `right=${right}`, pos: 'top', color: 'blue' }],
        boxes: left <= right ? box(left) : [],
        lines: [14, 15, 16, 17],
        vars: { sum, left, target, 仍达标: String(sum >= target), best },
        caption: `if 只收缩一次：去掉 nums[${oldLeft}] 后 left=${left}，sum=${sum}${sum >= target ? '，仍 >= target 但不再缩了！' : ''}`,
        title: sum >= target ? '错法：sum 仍 >= target，if 却直接退出' : 'if 收缩了一次左端（本轮条件已不满足）',
        text: `错法把第 14 行写成了 \`if\`，所以只执行一次收缩：去掉 ${nums[oldLeft]} 后 sum 变为 ${sum}，left 移到 ${left}` + (sum >= target ? `。可此时 sum = ${sum} 依然 ≥ ${target}，本可以继续向右缩窗口找更短长度，if 却已经结束了！` : '。'),
        tone: sum >= target ? 'warn' : 'info'
      });
    }
  } else {
    while (sum >= target) {
      const oldLeft = left;
      const len = right - oldLeft + 1;
      const bestBefore = best;
      if (len < best) { best = len; bestL = oldLeft; bestR = right; }
      sum -= nums[oldLeft];
      left = oldLeft + 1;
      frames.push({
        array: nums.map((v, j) => ({ v, cls: j >= left && j <= right ? '' : 'dim' })),
        arrayLabel: 'nums',
        pointers: left <= n ? [{ idx: left, label: `left=${left}`, pos: 'bottom', color: 'orange' }, { idx: right, label: `right=${right}`, pos: 'top', color: 'blue' }] : [{ idx: right, label: `right=${right}`, pos: 'top', color: 'blue' }],
        boxes: left <= right ? box(left) : [],
        lines: [14, 15, 16, 17],
        vars: { sum, left, target, 本轮长度: len, best },
        caption: `sum >= target：记录长度 ${len}（best=${best}），减去 nums[${oldLeft}]=${nums[oldLeft]}，sum → ${sum}，left → ${left}`,
        title: `收缩左端：长度 ${len}，新 sum = ${sum}`,
        text: `第 15 行用当前窗口长度 ${len} 更新 best（原来是 ${bestBefore}，现在是 ${best}）。第 16–17 行去掉左端元素 ${nums[oldLeft]} 并左移 left，看剩下的窗口和 ${sum} 是否还 ≥ ${target}${sum >= target ? '——仍然达标，继续 while 收缩！' : '——已小于 target，停止收缩。'}`,
        tone: 'info'
      });
    }
  }
}

const mainAns = best === n + 1 ? 0 : best;
const wrong = buggy && mainAns !== refBest;
const finalL = wrong ? (function() {
  for (let a = 0; a < n; a++) {
    let s = 0;
    for (let b = a; b < n; b++) { s += nums[b]; if (s >= target) { if (b - a + 1 === refBest) return [a, b]; break; } }
  }
  return [-1, -1];
})() : [bestL, bestR];
const showL = wrong ? finalL[0] : (mainAns > 0 ? finalL[0] : -1);
const showR = wrong ? finalL[1] : (mainAns > 0 ? finalL[1] : -1);

frames.push({
  array: nums.map((v, j) => ({ v, cls: (showL >= 0 && j >= showL && j <= showR) ? 'answer' : 'dim' })),
  arrayLabel: 'nums',
  pointers: [],
  boxes: showL >= 0 ? [{ from: showL, to: showR, color: 'green', style: 'solid', label: wrong ? '正确最短窗口' : '答案窗口' }] : [],
  lines: mainAns === 0 ? [20] : [21],
  vars: buggy ? { 错法结果: mainAns, 正确答案: refBest } : { best: mainAns, 结果: mainAns },
  caption: mainAns === 0 ? `best 仍是初值 ${n + 1}，第 20 行转成 0` : `循环结束，返回 best = ${mainAns}`,
  title: wrong ? `错法结果：返回 ${mainAns}，正确答案应为 ${refBest}` : (buggy ? `本例返回 ${mainAns}（碰巧与正确答案一致）` : `返回 ${mainAns}`),
  text: wrong
    ? `错法因为每轮只用 if 缩一次左端，漏掉了连续收缩能得到的更短窗口。正确答案是绿底框出的 [${showL}, ${showR}] 这一段，长度应为 ${refBest}。`
    : (buggy
      ? `本例数组总和达不到 target，正确与错法最终都返回 0（无解），结果碰巧一致。点「示例1」「手算」或「错法典型」就能看到错法算出的长度偏大。`
      : (mainAns === 0
        ? `整段数组加起来也没达到 target，best 仍是 ${n + 1}，第 20 行把 n+1 转成约定的返回值 0。`
        : `绿底框出的区间 [${showL}, ${showR}] 和 ≥ ${target} 且长度最短，返回 best = ${mainAns}。`)),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const parts = text.split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔 target 和数组，例如 7 | 2 3 1 2 4 3');
const target = Number(parts[0].trim());
const nums = parts[1].trim().split(/\s+/).filter(Boolean).map(Number);
if (!Number.isInteger(target) || target <= 0) throw new Error('target 必须是正整数');
if (!nums.length || nums.length > 20) throw new Error('数组长度需在 1~20 之间');
if (nums.some(x => !Number.isInteger(x) || x <= 0)) throw new Error('本题要求数组元素都是正整数');
return { nums: nums, target: target };
"""

SPEC = {
    "id": "209",
    "title": "力扣 209 长度最小的子数组（滑动窗口收缩）",
    "modes": [
        {"key": "main", "label": "与提交版一致（while 连续收缩）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：while 改成 if", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选 target | 数组：",
    "custom_placeholder": "格式: target | 正整数数组，如 7 | 2 3 1 2 4 3",
    "cases": [
        {"label": "示例1 t=7 [2,3,1,2,4,3]", "input": {"nums": [2, 3, 1, 2, 4, 3], "target": 7}, "customText": "7 | 2 3 1 2 4 3"},
        {"label": "示例2 t=4 [1,4,4]", "input": {"nums": [1, 4, 4], "target": 4}, "customText": "4 | 1 4 4"},
        {"label": "手算 t=7 [2,1,4,3]", "input": {"nums": [2, 1, 4, 3], "target": 7}, "customText": "7 | 2 1 4 3"},
        {"label": "错法典型 t=6 [1,1,5]", "input": {"nums": [1, 1, 5], "target": 6}, "customText": "6 | 1 1 5"},
        {"label": "无解 t=11 [1,1,1]", "input": {"nums": [1, 1, 1], "target": 11}, "customText": "11 | 1 1 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
