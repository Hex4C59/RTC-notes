from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/34.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "                if (nums[mid] < target || (skipEqual && nums[mid] == target)) {",
    "                if (!skipEqual && nums[mid] == target) return mid; else if (nums[mid] < target || (skipEqual && nums[mid] == target)) {",
    1,
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝虚线框：[left, right) 左闭右开候选区间；L / R 指针标出两端，末尾 · 槽承接 right = n 的 R 指针"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮检查的中点 nums[mid]；灰底格：已被排除在 [left, right) 之外的格子"},
    {"type": "fill", "color": "green", "text": "绿底格：下方「结果」行中与独立线性扫描正确区间一致的结果分量"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "蓝虚线框：[left, right) 候选区间；下方「结果」行两格分别为 first 与 after - 1"},
    {"type": "fill", "color": "rose", "text": "红底格：被错法提前 return mid 跳过的更左相同值，或与正确区间不一致的结果分量"},
    {"type": "fill", "color": "green", "text": "绿底格：与独立线性扫描正确区间一致的结果分量"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const nums = input.nums.slice();
const n = nums.length;
const target = input.target;
const frames = [];

// 独立暴力参考解：线性扫描所有等于 target 的下标
const hitIdx = [];
for (let i = 0; i < n; i++) if (nums[i] === target) hitIdx.push(i);
const brute = hitIdx.length ? [hitIdx[0], hitIdx[hitIdx.length - 1]] : [-1, -1];

const baseCells = (left, right, mid, warnSet) => {
  const cells = nums.map((v, i) => {
    let cls = (i < left || i >= right) ? 'dim' : '';
    if (mid !== null && i === mid) cls = 'compare';
    if (warnSet && warnSet.has(i)) cls = 'warn';
    return { v, cls };
  });
  cells.push({ v: '·', cls: 'dim', hideIndex: true });
  return cells;
};
const basePtrs = (left, right, mid) => {
  const ps = [
    { idx: left, label: 'L', color: 'blue' },
    { idx: right, label: 'R', color: 'orange' },
  ];
  if (mid !== null) ps.push({ idx: mid, label: 'mid', color: 'purple' });
  return ps;
};
const baseBoxes = (left, right, color) => left < right ? [{ from: left, to: right - 1, color, style: 'dashed' }] : [];

const pushF = (opt) => {
  const left = opt.left ?? 0, right = opt.right ?? n, mid = opt.mid ?? null;
  const rows = [{ label: 'nums', cells: baseCells(left, right, mid, opt.warnSet || null), pointers: basePtrs(left, right, mid), boxes: baseBoxes(left, right, opt.boxColor || 'blue') }];
  if (opt.res) {
    rows.push({
      label: '结果',
      cells: [
        { v: opt.res[0], cls: opt.res[0] === brute[0] ? 'answer' : 'warn' },
        { v: opt.res[1], cls: opt.res[1] === brute[1] ? 'answer' : 'warn' },
      ],
      pointers: [{ idx: 0, label: '首', color: 'blue' }, { idx: 1, label: '末', color: 'purple' }],
      boxes: [],
    });
  }
  frames.push({
    rows,
    vars: { 阶段: opt.stage || '初始化', 目标: target, first: opt.first !== undefined ? opt.first : '-', after: opt.after !== undefined ? opt.after : '-' },
    lines: opt.lines || [11],
    caption: opt.caption,
    title: opt.title,
    text: opt.text || '',
    tone: opt.tone || 'info',
  });
};

pushF({
  left: 0, right: n, lines: [7, 8, 21],
  caption: `数组长度 n = ${n}，target = ${target}。两次调用同一个 boundary(skipEqual)：第一次 skipEqual=false，第二次 skipEqual=true`,
  title: '两次二分分别找「≥ target 的第一格」和「> target 的第一格」',
  text: 'left、right 组成左闭右开区间 [left, right)，候选位置包含 left、不包含 right。L 指在 left，R 指在 right（R 落在末尾 · 边界槽表示 right=n）。第一次结束后先确认目标存在，再做第二次。',
});

const runBoundary = (skipEqual) => {
  let left = 0, right = n;
  const boxColor = skipEqual ? 'purple' : 'blue';
  const st = skipEqual ? '第二次：首个 > target' : '第一次：首个 ≥ target';
  while (left < right) {
    const mid = left + Math.floor((right - left) / 2);
    if (buggy && !skipEqual && nums[mid] === target) {
      pushF({
        left, right, mid, boxColor, lines: [13], stage: st, tone: 'warn',
        caption: `错法第一次二分读到 nums[${mid}] = ${target} == target，第 13 行直接 return mid（得到下标 ${mid}），不再向左找更早出现的 ${target}`,
        title: `错法在第一次二分遇到相等就提前返回（停在 ${mid}）`,
        text: brute[0] >= 0 && brute[0] < mid
          ? `下标 ${brute[0]}~${mid - 1} 同样是 ${target}，但第一次二分已经返回，这些更左的位置再也不看了。`
          : '本次提前返回的位置恰好也是最左相同值；换「[1,3,3,3,8] 找 3」就能看到它漏掉左边的 3。',
      });
      left = mid;
      return left;
    }
    const cond = nums[mid] < target || (skipEqual && nums[mid] === target);
    const nextLeft = cond ? mid + 1 : left;
    const nextRight = cond ? right : mid;
    pushF({
      left: nextLeft, right: nextRight, mid, boxColor, lines: cond ? [13, 14] : [15, 16], stage: st,
      caption: `mid = ${mid}，nums[mid] = ${nums[mid]}${cond ? ` → 满足略过条件，left 移到 mid+1 = ${nextLeft}（排除中点 ${mid}）` : ` → 不满足略过条件，right 改为 mid = ${nextRight}（保留中点 ${mid}）`}，新区间 [${nextLeft}, ${nextRight})`,
      title: cond ? `略过中点 ${mid}，区间左端右移` : `保留中点 ${mid} 在候选内，区间右端收到 mid`,
      text: skipEqual
        ? 'skipEqual=true 时「等于 target」也被略过（往右找），所以 boundary(true) 返回的是第一个严格大于 target 的位置。'
        : 'skipEqual=false 时「等于 target」保留在右侧（往左找），所以 boundary(false) 返回第一个大于等于 target 的位置。',
    });
    left = nextLeft; right = nextRight;
  }
  pushF({
    left, right, boxColor, lines: [19], stage: st,
    caption: `区间收敛为空（left = right = ${left}，left < right 不成立），boundary(${skipEqual}) 返回 left = ${left}`,
    title: `boundary(${skipEqual}) 收敛于下标 ${left}`,
    text: `返回的是「第一个满足右边界条件的位置」，即分界线下标 ${left}。`,
  });
  return left;
};

const first = runBoundary(false);
if (first === n || nums[first] !== target) {
  const res = [-1, -1];
  const same = brute[0] === -1;
  pushF({
    left: Math.min(first, n), right: Math.min(first, n), first, res, lines: [22], tone: same ? 'success' : 'warn',
    caption: `first = ${first}${first === n ? ' == n（右侧无 ≥ target 的格子）' : ` 且 nums[${first}] = ${nums[first]} != target`} → 目标不存在，返回 [-1, -1] · 答案JSON：${JSON.stringify(res)}`,
    title: same ? '目标确实不在数组中（返回 [-1, -1]）' : `错法漏掉了存在的 target（正确应为 ${JSON.stringify(brute)}）`,
    text: same ? 'first 越界或指向的值不等于 target，先验证存在性再查右边界，避免把「分界位置」误当目标下标。' : '错法过早返回或缩错区间导致此处判定失败。',
  });
  return frames;
}

const after = runBoundary(true);
const res = [first, after - 1];
const same = res[0] === brute[0] && res[1] === brute[1];
const warnSet = new Set();
if (res[0] !== brute[0]) for (let i = brute[0]; i < res[0]; i++) warnSet.add(i);
const lastCells = baseCells(0, n, null, warnSet);
if (first >= 0 && first < n && res[0] !== brute[0]) lastCells[first].cls = 'compare';

frames.push({
  rows: [
    { label: 'nums', cells: lastCells, pointers: [{ idx: res[0], label: '首', color: res[0] === brute[0] ? 'blue' : 'rose' }, { idx: res[1], label: '末', color: res[1] === brute[1] ? 'purple' : 'rose' }], boxes: res[0] <= res[1] ? [{ from: res[0], to: res[1], color: same ? 'green' : 'rose', style: 'solid' }] : [] },
    { label: '结果', cells: [
      { v: res[0], cls: res[0] === brute[0] ? 'answer' : 'warn' },
      { v: res[1], cls: res[1] === brute[1] ? 'answer' : 'warn' },
    ], pointers: [{ idx: 0, label: '首', color: 'blue' }, { idx: 1, label: '末', color: 'purple' }], boxes: [] },
  ],
  vars: { 起点下标: first, 末位后一格: after, 正确区间: JSON.stringify(brute), 结论: same ? '正错一致' : '错法区间偏窄' },
  lines: [24],
  caption: `返回 [first, after - 1] = [${res[0]}, ${res[1]}] · 答案JSON：${JSON.stringify(res)}`,
  title: same ? `命中完整区间 [${brute[0]}, ${brute[1]}]` : `结果区间有误：正确应为 [${brute[0]}, ${brute[1]}]`,
  text: same
    ? `first = ${first} 是首个 ≥ target 的下标，after = ${after} 是首个 > target 的下标，末位置 = after - 1 = ${res[1]}。`
    : `错法第一次二分在中间值下标 ${first} 提前返回，左边界比真实起点 ${brute[0]} 向右多缩了 ${res[0] - brute[0]} 格（上方红格就是被漏掉的 ${target}），于是末位置虽对、起点却偏右。`,
  tone: same ? 'success' : 'warn',
});

return frames;
"""

PARSE_JS = r"""
const raw = text.trim();
if (!raw) throw new Error('请输入「数组 | 目标」，如 1 3 3 3 8 | 3；空数组可写 | 0');
const parts = raw.split('|');
if (parts.length !== 2) throw new Error('用竖线 | 分隔数组与目标，如 1 3 3 3 8 | 3');
const leftRaw = parts[0].trim();
const tRaw = parts[1].trim();
if (!/^[+-]?\d+$/.test(tRaw)) throw new Error('目标需为 -1000~1000 的整数');
const target = Number(tRaw);
if (!Number.isInteger(target) || target < -1000 || target > 1000) throw new Error('目标需为 -1000~1000 的整数');
let nums = [];
if (leftRaw && leftRaw !== '空' && leftRaw !== '[]') {
  const inner = leftRaw.replace(/^\[|\]$/g, '').trim();
  if (inner) {
    const toks = inner.split(/[\s,，]+/).filter(Boolean);
    if (toks.some(s => !/^[+-]?\d+$/.test(s))) throw new Error('数组元素需为整数');
    nums = toks.map(Number);
  }
}
if (nums.length > 9) throw new Error('数组最多 9 个元素，便于在图上排布');
if (nums.some(x => !Number.isInteger(x) || x < -1000 || x > 1000)) throw new Error('数组元素需为 -1000~1000 的整数');
for (let i = 1; i < nums.length; i++) {
  if (nums[i] < nums[i - 1]) throw new Error('第 34 题要求数组非递减排序，请按从小到大排列输入');
}
return { nums, target };
"""

SPEC = {
    "id": "34",
    "title": "力扣 34 在排序数组中查找元素的第一个和最后一个位置（两次边界二分）",
    "mode_label": "写法对比：",
    "input_label": "选数组与目标：",
    "custom_placeholder": "自定义：数组元素用空格分隔，| 后写目标（如 1 3 3 3 8 | 3，空数组写 | 0）",
    "modes": [
        {"key": "main", "label": "与提交版一致：两次左闭右开边界二分", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：第一次二分遇到相等就 return mid", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 [1,3,3,3,8] 找 3（正 [1,3] 错 [2,3]）", "input": {"nums": [1, 3, 3, 3, 8], "target": 3}, "customText": "1 3 3 3 8 | 3"},
        {"label": "多个 1 [1,1,1,2,3] 找 1（正 [0,2] 错 [2,2]）", "input": {"nums": [1, 1, 1, 2, 3], "target": 1}, "customText": "1 1 1 2 3 | 1"},
        {"label": "全同值 5 个 2 找 2（正 [0,4] 错 [2,4]）", "input": {"nums": [2, 2, 2, 2, 2], "target": 2}, "customText": "2 2 2 2 2 | 2"},
        {"label": "两项 [3,3] 找 3（正 [0,1] 错 [1,1]）", "input": {"nums": [3, 3], "target": 3}, "customText": "3 3 | 3"},
        {"label": "空数组找 0（正 [-1,-1] 错 [-1,-1]）", "input": {"nums": [], "target": 0}, "customText": "| 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
