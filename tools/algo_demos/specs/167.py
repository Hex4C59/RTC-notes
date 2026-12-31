from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/167.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("return {left + 1, right + 1};", "return {left, right};")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "return {left, right};" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前左右端点 numbers[left] 与 numbers[right]"},
    {"type": "badge", "color": "blue", "text": "蓝徽章 left：候选区间最左下标（向里增大）"},
    {"type": "badge", "color": "orange", "text": "橙徽章 right：候选区间最右下标（向里减小）"},
    {"type": "fill", "color": "green", "text": "绿底格：命中目标的那两个位置"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前左右端点 numbers[left] 与 numbers[right]"},
    {"type": "fill", "color": "rose", "text": "红底格：错法直接交出的 0 起始下标（未各加 1）"},
]

GENERATOR_JS = r"""
const a = input.numbers.slice();
const n = a.length;
const target = input.target;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：枚举所有 i < j
const refPair = () => {
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      if (a[i] + a[j] === target) return [i + 1, j + 1];
    }
  }
  return null;
};
const correctAns = refPair();

const buildRows = (opt = {}) => {
  const cells = a.map((v, k) => {
    let cls = '';
    if (opt.hit) cls = (k === left || k === right) ? (buggy ? 'warn' : 'answer') : 'dim';
    else if (k < left || k > right) cls = 'dim';
    else if (k === left || k === right) cls = 'compare';
    return { v, cls };
  });
  const pointers = [];
  if (left >= 0 && left < n) pointers.push({ idx: left, label: 'left', pos: 'top', color: 'blue' });
  if (right >= 0 && right < n) pointers.push({ idx: right, label: 'right', pos: 'bottom', color: 'orange' });
  const boxes = (left >= 0 && right < n && left <= right) ? [{ from: left, to: right, color: 'blue', style: 'dashed' }] : [];
  return [{ label: 'numbers', cells, pointers, boxes }];
};

let left = 0;
let right = n - 1;
frames.push({
  rows: buildRows(),
  lines: [7, 8],
  vars: { left, right, target, 当前范围: `[${left}, ${right}]（C++ 下标）` },
  caption: `left 指最左端下标 ${left}，right 指最右端下标 ${right}，题面编号需各加 1`,
  title: '第 7–8 行：左右指针站在候选区间两端',
  text: `数组已有序。候选位置下标范围是 [0, ${n - 1}]，对应题目 1 起始编号 [1, ${n}]。每次排除端点一格，蓝虚线框内是还没被排除的候选区间。`,
  tone: 'info'
});

let returned = false;
let returnVal = [];
let guard = 0;
while (left < right && guard++ < 100) {
  const sum = a[left] + a[right];
  const oldL = left, oldR = right;
  frames.push({
    rows: buildRows(),
    lines: [9, 10],
    vars: { left, right, 和sum: sum, 目标target: target },
    caption: `第 10 行：numbers[${left}] + numbers[${right}] = ${a[left]} + ${a[right]} = ${sum}，与 target = ${target} 比较`,
    title: `比较两端之和 ${sum} 与目标 ${target}`,
    text: sum === target
      ? `和正好等于目标，进入第 11 行的 return 分支。`
      : (sum < target
          ? `和 ${sum} 太小：右端已经是当前范围内最大的数，连最大右端配 ${a[left]} 都不够，所以左端 ${a[left]} 与范围内任何数配都不够大，左端可以彻底排除。`
          : `和 ${sum} 太大：左端已经是当前范围内最小的数，连最小左端配 ${a[right]} 都超标，所以右端 ${a[right]} 与范围内任何数配都太大，右端可以彻底排除。`),
    tone: 'info'
  });

  if (sum === target) {
    const ans = buggy ? [left, right] : [left + 1, right + 1];
    returnVal = ans;
    returned = true;
    frames.push({
      rows: buildRows({ hit: true }),
      line: 11,
      vars: { left, right, 返回值: JSON.stringify(ans), 正确解返回值: correctAns ? JSON.stringify(correctAns) : '无' },
      caption: buggy
        ? `错法第 11 行交回 {left, right} = [${left}, ${right}]（0 起始下标） · 答案JSON：${JSON.stringify(ans)}`
        : `第 11 行把下标各加 1 转成 1 起始编号，返回 [${ans[0]}, ${ans[1]}] · 答案JSON：${JSON.stringify(ans)}`,
      title: buggy
        ? (correctAns && ans[0] === correctAns[0] && ans[1] === correctAns[1] ? '错法碰巧也答对' : `错法漏了 +1：交出 [${ans}]，正确应为 [${correctAns}]`)
        : `命中目标，返回 1 起始下标 [${ans}]`,
      text: buggy
        ? `位置本身找对了：是下标 ${left}（值 ${a[left]}）和下标 ${right}（值 ${a[right]}）。但题目规定编号从 1 开始，必须返回 {left + 1, right + 1} = [${correctAns}]。错法直接写 {left, right}，交成了 C++ 下标 [${left}, ${right}]。`
        : `values 分别是 ${a[left]} 和 ${a[right]}，相加等于 ${target}。两个位置不同（left < right 保证了这一点），把 C++ 下标各加 1 得到 [${ans}]，与正确解一致。`,
      tone: buggy ? 'warn' : 'success'
    });
    break;
  }

  if (sum < target) {
    left++;
    frames.push({
      rows: buildRows(),
      lines: [12, 13],
      vars: { 原left: oldL, 新left: left, right },
      caption: `sum = ${sum} < ${target} → ++left：排除下标 ${oldL}（值 ${a[oldL]}），候选区间变为 [${left}, ${right}]`,
      title: `和小于目标：左端右移到 ${left}`,
      text: `下标 ${oldL} 上的值 ${a[oldL]} 与剩余任何位置（最大为 ${a[right]}）相加最大也只有 ${a[oldL] + a[right]} < ${target}，所以这一格不可能在答案里，left 加 1 后不再看它。`,
      tone: 'info'
    });
  } else {
    right--;
    frames.push({
      rows: buildRows(),
      lines: [14, 15],
      vars: { left, 原right: oldR, 新right: right },
      caption: `sum = ${sum} > ${target} → --right：排除下标 ${oldR}（值 ${a[oldR]}），候选区间变为 [${left}, ${right}]`,
      title: `和大于目标：右端左移到 ${right}`,
      text: `下标 ${oldR} 上的值 ${a[oldR]} 与剩余任何位置（最小为 ${a[left]}）相加最小也有 ${a[oldR] + a[left]} > ${target}，所以这一格不可能在答案里，right 减 1 后不再看它。`,
      tone: 'info'
    });
  }
}

if (!returned) {
  frames.push({
    rows: buildRows(),
    line: 17,
    vars: { left, right, 返回值: '[]', 正确解返回值: correctAns ? JSON.stringify(correctAns) : '无' },
    caption: `left >= right，循环结束仍未命中，执行第 17 行兜底 return {} · 答案JSON：[]`,
    title: '两指针相遇：执行第 17 行空返回',
    text: correctAns
      ? `本例输入没有找到和为 ${target} 的数对（题面保证有唯一解，但自定义输入可能无解，这里演示第 17 行兜底分支）。`
      : '输入无解时第 17 行返回空数组作为兜底。',
    tone: 'warn'
  });
}

return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
const bar = raw.indexOf('|');
if (bar < 0) throw new Error('请按 “target | 有序数字序列” 格式输入，例如 6 | 1 2 4 8 10');
const tStr = raw.slice(0, bar).trim();
const target = Number(tStr);
if (!/^-?\d+$/.test(tStr) || !Number.isInteger(target) || target < -1000 || target > 1000) throw new Error('target 需为 -1000~1000 的整数');
const rest = raw.slice(bar + 1).trim();
const parts = rest.length ? rest.split(/[\s,，]+/).filter(Boolean) : [];
if (parts.length < 2 || parts.length > 12) throw new Error('有序数组需要 2~12 个数字（方便看清指针移动）');
const numbers = parts.map(s => Number(s));
if (numbers.some((v, i) => !/^-?\d+$/.test(parts[i]) || v < -1000 || v > 1000)) throw new Error('每个数字需为 -1000~1000 的整数');
for (let i = 1; i < numbers.length; i++) {
  if (numbers[i] < numbers[i - 1]) throw new Error('numbers 必须按非递减排列（从小到大，允许相邻相等）');
}
return { numbers, target };
"""

SPEC = {
    "id": "167",
    "title": "力扣 167 两数之和 II - 输入有序数组（两端夹逼与 1 起始编号）",
    "input_label": "选有序数组与目标：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 6 | 1 2 4 8 10（target | 从小到大排列的数字）",
    "modes": [
        {"key": "main", "label": "与提交版一致：返回 {left+1, right+1}", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：直接 return {left, right}", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "官方例1 [2,7,11,15] 目标9（正 [1,2]）", "input": {"numbers": [2, 7, 11, 15], "target": 9}, "customText": "9 | 2 7 11 15"},
        {"label": "笔记手算 [1,2,4,8,10] 目标6（正 [2,3]）", "input": {"numbers": [1, 2, 4, 8, 10], "target": 6}, "customText": "6 | 1 2 4 8 10"},
        {"label": "笔记反例 [3,3] 目标6（正 [1,2] 错 [0,1]）", "input": {"numbers": [3, 3], "target": 6}, "customText": "6 | 3 3"},
        {"label": "负数 [-3,0,2] 目标-1（正 [1,3]）", "input": {"numbers": [-3, 0, 2], "target": -1}, "customText": "-1 | -3 0 2"},
        {"label": "下界 [-1000,0] 目标-1000（正 [1,2]）", "input": {"numbers": [-1000, 0], "target": -1000}, "customText": "-1000 | -1000 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
