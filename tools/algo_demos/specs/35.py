from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/35.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("left = middle + 1;", "left = middle;")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "middle（本轮取出的中点）"},
    {"type": "badge", "color": "blue", "text": "left（未判断区间左端）"},
    {"type": "badge", "color": "green", "text": "right（未判断区间右开边界，可到 n）"},
    {"type": "fill", "color": "orange", "text": "本轮正在比较的中点格"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "middle"},
    {"type": "badge", "color": "blue", "text": "left（错法停在原地不动）"},
    {"type": "badge", "color": "green", "text": "right"},
    {"type": "fill", "color": "orange", "text": "区间不再缩小的中点"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const target = input.target;
const n = nums.length;
const buggy = modeKey === 'buggy';

const isCorrectAns = (() => {
  // 正确参考值：第一个 >= target 的下标
  let r = 0;
  while (r < n && nums[r] < target) r++;
  return r;
})();

let left = 0, right = n;
const frames = [];

const view = (opts = {}) => {
  const cells = nums.map((v, i) => {
    let cls = '';
    if (i < left || i >= right) cls = 'dim';
    if (opts.mid !== undefined && i === opts.mid) cls = 'compare';
    if (opts.finalIdx !== undefined && i === opts.finalIdx) cls = 'answer';
    return { v: v, cls: cls };
  });
  const ptrs = [];
  if (opts.mid !== undefined) ptrs.push({ idx: opts.mid, label: `mid=${opts.mid}`, pos: 'top', color: 'orange' });
  ptrs.push({ idx: left, label: `left=${left}`, pos: 'bottom', color: 'blue' });
  if (right !== left || opts.showRightAtEnd) {
    ptrs.push({ idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' });
  } else {
    ptrs.push({ idx: right, label: `right=${right}`, pos: 'top', color: 'green' });
  }
  const boxes = left < right
    ? [{ from: left, to: right - 1, color: opts.stuck ? 'rose' : 'blue', style: opts.stuck ? 'solid' : 'dashed', label: opts.stuck ? '区间不再缩小！' : '' }]
    : [];
  return { array: cells, arrayLabel: 'nums', pointers: ptrs, boxes: boxes };
};

frames.push(Object.assign(view(), {
  lines: [7, 8],
  vars: { left: left, right: right, target: target, 区间长度: right - left },
  caption: `未判断区间是左闭右开 [left, right) = [0, ${n})，共 ${n} 格；right 是边界位置，不能直接读 nums[right]`,
  title: '初始 left = 0，right = n',
  text: `把问题统一成「找第一个不小于 target = ${target} 的位置」。左边 left 以左的格子都已确定太小（已排除），[left, right) 里的格子还没判断，right 本身及其右边已确定够大或越界。`
}));

let iter = 0, stuck = false;
while (left < right && iter < 30) {
  iter++;
  const middle = left + Math.floor((right - left) / 2);
  const val = nums[middle];
  const tooSmall = val < target;

  frames.push(Object.assign(view({ mid: middle }), {
    line: 10,
    vars: { left: left, right: right, middle: middle, target: target, 'nums[middle]': val },
    caption: `middle = ${left} + (${right} − ${left}) ÷ 2 = ${middle}（整数除法向下取整），nums[${middle}] = ${val}`,
    title: `第 ${iter} 轮：取中点 middle = ${middle}`,
    text: `当前未判断区间是 [${left}, ${right})，包含下标 ${left} 到 ${right - 1} 共 ${right - left} 格。用 left + (right − left)/2 算中点，避免下标相加溢出。中点是 nums[${middle}] = ${val}。`
  }));

  const oldL = left, oldR = right;
  let updateText = '', updateTitle = '';
  if (tooSmall) {
    if (!buggy) left = middle + 1;
    const lenBefore = oldR - oldL;
    const lenAfter = right - left;
    updateTitle = buggy ? `错法写 left = middle：left 仍是 ${left}` : `nums[${middle}] = ${val} < ${target}：left 移到 middle + 1`;
    updateText = buggy
      ? `当前中点 ${val} 确实太小，应该连它一起排除（left 至少走到 ${middle + 1}）。但错法写了 left = middle，left 还停在 ${left}，未判断区间长度从 ${lenBefore} 变成 ${lenAfter}。`
      : `nums[middle] = ${val} 小于 target = ${target}，有序数组里它左边的数只会更小，所以连 middle 这一格本身也可以排除。left 移到 middle + 1 = ${left}，未判断区间变成 [${left}, ${right})。`;
  } else {
    right = middle;
    updateTitle = `nums[${middle}] = ${val} ≥ ${target}：right 移到 middle`;
    updateText = `中点值 ${val} 不小于 target，它可能就是答案位置，所以必须保留 middle 作为候选！只把右开边界 right 收到 middle（不是 middle − 1）。未判断区间变成 [${left}, ${right})。`;
  }

  const lenAfterNow = right - left;
  const noShrink = lenAfterNow >= (oldR - oldL);

  frames.push(Object.assign(view({ stuck: buggy && noShrink }), {
    line: tooSmall ? 12 : 14,
    vars: { left: left, right: right, 未判断格数: lenAfterNow },
    caption: `边界更新后：left=${left}，right=${right}，未判断区间 [${left}, ${right}) 还有 ${lenAfterNow} 格（原 ${oldR - oldL} 格）`,
    title: updateTitle,
    text: updateText,
    tone: noShrink && buggy ? 'warn' : 'info'
  }));

  if (noShrink) {
    stuck = true;
    break;
  }
}

if (stuck) {
  frames.push({
    array: nums.map(v => ({ v: v, cls: 'compare' })),
    arrayLabel: 'nums',
    pointers: [{ idx: left, label: `卡死在 left=${left}`, pos: 'top', color: 'rose' }],
    boxes: [{ from: left, to: Math.min(right - 1, n - 1), color: 'rose', style: 'solid' }],
    line: 12,
    vars: { left: left, right: right, middle: left + Math.floor((right - left) / 2) },
    caption: `left 与 right 永远合不拢：真实程序在这里 while 死循环，动画主动截断`,
    title: '错法死循环（动画已停止继续模拟）',
    text: `继续跑下去，[left, right) = [${left}, ${right}) 不会再变化，每次 middle 算出来还是 ${left + Math.floor((right - left) / 2)}，left 永远不变。本题正确答案应为 ${isCorrectAns}。把 left = middle 改成 left = middle + 1 才能保证区间严格缩小。`,
    tone: 'warn'
  });
} else {
  // left == right
  const correct = left === isCorrectAns;
  const ptrs = [{ idx: left, label: `答案 left=${left}`, pos: 'top', color: 'blue' }];
  if (right !== left) ptrs.push({ idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' });
  const finalCells = nums.map((v, i) => ({ v: v, cls: i < left ? 'dim' : '' }));
  if (left - 1 >= 0) finalCells[left - 1] = { v: nums[left - 1], cls: 'answer' };
  if (left < n) finalCells[left] = { v: nums[left], cls: 'compare' };

  frames.push({
    array: finalCells,
    arrayLabel: 'nums',
    pointers: ptrs,
    boxes: left > 0 ? [{ from: 0, to: left - 1, color: 'green', style: 'dashed', label: '左边都比 target 小' }] : [],
    line: 17,
    vars: { left: left, right: right, 返回值: left },
    caption: left < n
      ? `left 停在 ${left}：左边 [0, ${left}) 的数都比 ${target} 小，nums[${left}] = ${nums[left]} ≥ ${target}`
      : `left 停在 ${left}（等于数组长度 n = ${n}）：所有元素都比 target 小，应插到末尾`,
    title: correct ? `循环结束：返回 left = ${left}，位置正确` : `错法结果：left = ${left}，正确答案应为 ${isCorrectAns}`,
    text: left < n
      ? `此时 left == right == ${left}，while (left < right) 条件不成立退出循环。下标 ${left} 左边有 ${left} 个数且都比 ${target} 小，所以目标值要么就在下标 ${left}，要么插入到下标 ${left} 就能保持升序。`
      : `此时 left == right == ${left} == n，说明数组里所有 ${n} 个数都小于 ${target}，插入位置就是末尾下标 ${left}。注意这只是一次边界位置返回，不会去读 nums[${left}]（越界）。`,
    tone: correct ? 'success' : 'warn'
  });
}
return frames;
"""

PARSE_JS = r"""
const segs = text.split('|');
if (segs.length !== 2) throw new Error('格式请写成：升序数组 | target，例如 1 3 5 6 | 2');
const parts = segs[0].split(/[\s,，、]+/).filter(Boolean);
if (!parts.length) throw new Error('数组至少要有 1 个整数');
if (parts.length > 12) throw new Error('数组最多 12 个数');
const nums = parts.map(s => {
  if (!/^-?\d+$/.test(s)) throw new Error(`“${s}” 不是整数`);
  return Number(s);
});
for (let i = 1; i < nums.length; i++) {
  if (nums[i] <= nums[i - 1]) throw new Error('按原题限制，数组必须严格升序且没有重复数字');
}
const tp = segs[1].trim();
if (!/^-?\d+$/.test(tp)) throw new Error('竖线右侧请写一个整数 target');
return { nums: nums, target: Number(tp) };
"""

SPEC = {
    "id": "35",
    "title": "力扣 35 搜索插入位置（左闭右开二分）",
    "input_label": "选示例：",
    "mode_label": "写法对比：",
    "custom_placeholder": "格式: 升序数组 | target，如 1 3 5 6 | 2",
    "modes": [
        {"key": "main", "label": "与提交版一致（left = middle + 1）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：left = middle（死循环）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "示例1 [1,3,5,6] t=5", "input": {"nums": [1, 3, 5, 6], "target": 5}, "customText": "1 3 5 6 | 5"},
        {"label": "示例2 [1,3,5,6] t=2", "input": {"nums": [1, 3, 5, 6], "target": 2}, "customText": "1 3 5 6 | 2"},
        {"label": "示例3 [1,3,5,6] t=7", "input": {"nums": [1, 3, 5, 6], "target": 7}, "customText": "1 3 5 6 | 7"},
        {"label": "笔记手算 [1,3,5,8] t=4", "input": {"nums": [1, 3, 5, 8], "target": 4}, "customText": "1 3 5 8 | 4"},
        {"label": "错法死循环典型 [2] t=3", "input": {"nums": [2], "target": 3}, "customText": "2 | 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
