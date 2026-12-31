from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/239.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("candidates.front() < left", "candidates.front() <= left")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "candidates.front() <= left" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前窗口覆盖的下标范围"},
    {"type": "badge", "color": "blue", "text": "蓝徽章 right：刚读入的右端下标"},
    {"type": "fill", "color": "green", "text": "绿底：候选队列的队首（即本窗最大值下标）与已报告最大值"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮比较或处理的下标位置"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前窗口覆盖的下标范围"},
    {"type": "fill", "color": "rose", "text": "红底格：仍在窗口内却被错法 <= 当成过期删掉的候选下标"},
]

GENERATOR_JS = r"""
const nums = input.nums.slice();
const k = input.k;
const n = nums.length;
const buggy = modeKey === 'buggy';
const candidates = [];
const result = [];
const reportedAt = {}; // 窗口左界 left -> result 下标
const frames = [];

// 独立暴力参考解
const brute = [];
for (let l = 0; l + k <= n; l++) {
  let m = nums[l];
  for (let j = l + 1; j < l + k; j++) if (nums[j] > m) m = nums[j];
  brute.push(m);
}

const buildRows = (opt = {}) => {
  const { right, left } = opt;
  const boxes = [];
  if (right !== undefined && left !== undefined && Math.max(0, left) <= right && right < n) {
    boxes.push({ from: Math.max(0, left), to: right, color: 'blue', style: 'dashed' });
  }
  const nCells = nums.map((v, idx) => {
    let cls = '';
    if (opt.expiredIdx !== undefined && idx === opt.expiredIdx) cls = 'warn';
    else if (idx === opt.backIdx) cls = 'compare';
    else if (idx === right) cls = 'compare';
    else if (right !== undefined && left !== undefined && idx >= Math.max(0, left) && idx <= right) cls = '';
    else if (right !== undefined && idx < Math.max(0, left)) cls = 'dim';
    else cls = 'placeholder';
    return { v, cls };
  });
  const cCells = candidates.length
    ? candidates.map((pos, ci) => ({ v: `${pos}:${nums[pos]}`, cls: ci === 0 ? 'answer' : '', hideIndex: true }))
    : [{ v: '空队列', cls: 'placeholder', hideIndex: true }];

  const mCells = nums.map((_, idx) => {
    // 窗口左端 left 对应报告位置：left = idx - (k - 1)
    const l = idx - (k - 1);
    if (l < 0 || reportedAt[l] === undefined) return { v: '·', cls: 'placeholder' };
    return { v: result[reportedAt[l]], cls: opt.justReportLeft === l ? 'answer' : 'answer' };
  });

  const ptrs = [];
  if (right !== undefined && right >= 0 && right < n) ptrs.push({ idx: right, label: 'right', pos: 'top', color: 'blue' });
  return [
    { label: 'nums', cells: nCells, pointers: ptrs, boxes },
    { label: '候选队列', cells: cCells, pointers: [], boxes: [] },
    { label: '窗口最大', cells: mCells, pointers: [], boxes: [] }
  ];
};

const candDesc = () => candidates.map(pos => `${pos}:${nums[pos]}`).join(' ') || '空';

frames.push({
  rows: buildRows({}),
  vars: { k, 队列规则: '存下标；下标递增、对应值递减' },
  line: 8,
  caption: `窗口宽度 k = ${k}，队列里存下标（格内格式「下标:值」），左为队首、右为队尾`,
  title: '准备单调双端队列存候选下标',
  text: `candidates 只保留「以后还可能当最大值」的下标：队首最早过期，也从队首取出本窗最大值；队尾用来淘汰「比新值小或相等、且更早过期」的旧候选。队列里下标从小到大排、对应数值从大到小排。`,
  tone: 'info'
});

for (let right = 0; right < n; right++) {
  const left = right - k + 1;
  const poppedFront = [];
  while (candidates.length > 0 && (buggy ? candidates[0] <= left : candidates[0] < left)) {
    poppedFront.push(candidates.shift());
  }
  if (poppedFront.length) {
    const wrongPop = buggy && poppedFront.some(p => p === left);
    frames.push({
      rows: buildRows({ right, left, expiredIdx: poppedFront[poppedFront.length - 1] }),
      vars: { right, left, 队首删了: poppedFront.join(', '), 删除后队列: candDesc() },
      lines: [12, 13, 14],
      caption: `left = ${right} - ${k} + 1 = ${left}，窗口下标范围 ${Math.max(0, left)}..${right}` + (wrongPop ? '（错法把界内左端删了）' : ''),
      title: wrongPop ? `错法把仍在窗内的下标 ${poppedFront.join(',')} 删掉了！` : `队首过期删除：移除下标 ${poppedFront.join(', ')}`,
      text: wrongPop
        ? `窗口闭区间是 [left, right] = [${left}, ${right}]，下标恰好等于 left 的格子仍在窗口里！错法把 L12 改成 candidates.front() <= left，当队首下标正好等于 left(${left}) 时也把它删掉，本窗就失去了合法最大值候选。正确条件应为严格小于 front() < left。`
        : `窗口左边界 left = ${left}，队首下标 ${poppedFront.join('、')} 严格小于 left，已经落在窗口左边之外，永远不会再属于后续任何窗口，从队首 pop_front 删除（对应 L12-14）。`,
      tone: wrongPop ? 'warn' : 'info'
    });
  }

  while (candidates.length > 0 && nums[candidates[candidates.length - 1]] <= nums[right]) {
    const backPos = candidates[candidates.length - 1];
    candidates.pop();
    const isEqualVal = nums[backPos] === nums[right];
    frames.push({
      rows: buildRows({ right, left, backIdx: backPos }),
      vars: { right, 淘汰队尾: `${backPos}(值${nums[backPos]})`, 当前值: `${right}(值${nums[right]})` },
      lines: [15, 16, 17],
      caption: `队尾 ${backPos} 的值 ${nums[backPos]} ≤ 新值 ${nums[right]}，从队尾淘汰`,
      title: `队尾淘汰：下标 ${backPos}（值 ${nums[backPos]}）输给新值 ${nums[right]}`,
      text: `下标 ${backPos} 比 ${right} 更早离开窗口（先过期），值又${isEqualVal ? '相等（一样大，旧的下标还先过期）' : `更小（${nums[backPos]} < ${nums[right]}）`}。只要它俩同时在窗口里，${backPos} 就绝对不可能成为最大值，所以连它之后继续存在的价值都没有，直接从队尾删掉。`,
      tone: 'info'
    });
  }

  candidates.push(right);
  let reported = false;
  let reportedVal;
  if (left >= 0) {
    const frontPos = candidates[0];
    reportedVal = nums[frontPos];
    reportedAt[left] = result.length;
    result.push(reportedVal);
    reported = true;
  }

  frames.push({
    rows: buildRows({ right, left, justReportLeft: reported ? left : undefined }),
    vars: { right, left, 当前候选: candDesc(), 本窗最大: reported ? reportedVal : '未满窗' },
    lines: reported ? [18, 19] : [18],
    caption: reported
      ? `窗口 [${left}, ${right}] 满 ${k} 格，取队首下标 ${candidates[0]} 的值 ${reportedVal}`
      : `窗口还没满（left = ${left} < 0），只入队不输出`,
    title: reported ? `队首即最大：报告 ${reportedVal}` : `下标 ${right} 入队（窗口未满，暂不报告）`,
    text: reported
      ? `把 ${right} 放入队尾后，队列从队首到队尾保持值递减。队首下标 ${candidates[0]} 没有过期，且被淘汰的旧值都输给过某个保留下来的更大值，所以本窗最大值就是队首下标 ${candidates[0]} 对应的值 ${reportedVal}，push_back 进 result。`
      : `把 ${right} 放进 candidates 后，left = right - k + 1 = ${left} 仍为负数，说明从 0 到 ${right} 还不够 ${k} 个数，L19 的 if (left >= 0) 不成立，只积累候选不写入答案。`,
    tone: reported ? 'success' : 'info'
  });
}

const got = result.slice();
const same = JSON.stringify(got) === JSON.stringify(brute);
frames.push({
  rows: buildRows({}),
  vars: { 输出序列: JSON.stringify(got), 正确序列: JSON.stringify(brute), 共报告: got.length },
  line: 21,
  caption: `共报告 ${got.length} 个窗口最大值（n - k + 1 = ${n} - ${k} + 1）· 答案JSON：${JSON.stringify(got)}`,
  title: same ? `返回 ${JSON.stringify(got)}` : `错法返回 ${JSON.stringify(got)}（正解 ${JSON.stringify(brute)}）`,
  text: same
    ? (buggy
        ? '本例错法删掉的是恰好刚要离开的候选，后面值仍保持最大，碰巧输出一致。试 [4,2,3] k=3 就会看到把最大值 4 误删的后果。'
        : '每个下标只入队一次、最多从头或从尾被删一次，所以总时间 O(n)、队列至多 k 个元素。')
    : `错法把 front() < left 改成 <= left，在 left 恰好等于队首下标时误删了窗内最大值所在位置，导致报告了偏小的值（例如本例出现的偏差）。正确结果应为 ${JSON.stringify(brute)}。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const parts = text.split('|').map(x => x.trim());
if (parts.length !== 2 || !parts[1]) throw new Error('请按 “k | 数字序列” 输入，例如 3 | 4 2 3 1 5');
const k = Number(parts[0]);
if (!Number.isInteger(k)) throw new Error('k 必须是整数');
const arr = parts[1].split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.some(x => !Number.isInteger(x))) throw new Error('数组需为整数序列');
if (arr.length > 14) throw new Error('数组最多 14 项');
if (k < 1 || k > arr.length) throw new Error('k 必须满足 1 <= k <= 数组长度');
if (arr.some(x => x < -10000 || x > 10000)) throw new Error('元素值需在 -10000~10000 之间');
return { k, nums: arr };
"""

SPEC = {
    "id": "239",
    "title": "力扣 239 滑动窗口最大值（双端单调队列存下标）",
    "mode_label": "写法对比：",
    "input_label": "选数组和窗口宽：",
    "custom_placeholder": "自定义如 3 | 4 2 3 1 5（k | 序列，最多 14 项）",
    "modes": [
        {"key": "main", "label": "与提交版一致：队首严格小于 left 才过期", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：队首 <= left 就过期", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 [4,2,3,1,5] k=3（正 [4,3,5] 错 [3,3,5]）", "input": {"nums": [4, 2, 3, 1, 5], "k": 3}, "customText": "3 | 4 2 3 1 5"},
        {"label": "错法反例 [4,2,3] k=3（正 [4] 错 [3]）", "input": {"nums": [4, 2, 3], "k": 3}, "customText": "3 | 4 2 3"},
        {"label": "官方例1（正 [3,3,5,5,6,7]）", "input": {"nums": [1, 3, -1, -3, 5, 3, 6, 7], "k": 3}, "customText": "3 | 1 3 -1 -3 5 3 6 7"},
        {"label": "相等值 [7,7,5] k=2（正 [7,7] 错 [7,5]）", "input": {"nums": [7, 7, 5], "k": 2}, "customText": "2 | 7 7 5"},
        {"label": "全负值 [-1,-8,-2] k=2（正 [-1,-2]）", "input": {"nums": [-1, -8, -2], "k": 2}, "customText": "2 | -1 -8 -2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
