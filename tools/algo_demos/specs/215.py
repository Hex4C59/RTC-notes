from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/215.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (k <= copies) return value;", "if (k < copies) return value;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "正在统计 / 正在检查的数"},
    {"type": "fill", "color": "purple", "text": "已统计进 frequency 的元素"},
    {"type": "outline", "color": "green", "text": "绿框 = 当前这个值占据的名次区间（1-based）"},
    {"type": "fill", "color": "green", "text": "命中并返回的值"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "正在检查的桶"},
    {"type": "outline", "color": "blue", "text": "蓝框 = 名次指针 k 指向的位置"},
    {"type": "fill", "color": "rose", "text": "错法 k < copies 漏过边界后多扣成 0、取错的值"},
]

GENERATOR_JS = r"""
const nums = input.nums.slice();
const n = nums.length;
const k0 = input.k;
const buggy = modeKey === 'buggy';
const minimum = -10000, maximum = 10000;

const freq = {};
const frames = [];
let counted = 0;

const nonzeroDesc = () => Object.keys(freq).map(Number).filter(v => freq[v] > 0).sort((a, b) => b - a);
const sortedDesc = nums.slice().sort((a, b) => b - a);

const makeRows = (opts = {}) => {
  const numCells = nums.map((v, i) => {
    let cls = i < counted ? 'dim' : '';
    if (opts.scanIdx === i) cls = 'compare';
    return { v, cls };
  });
  const vals = nonzeroDesc();
  const bCells = vals.length ? vals.map(v => {
    let cls = '';
    if (opts.bucketCls && opts.bucketCls[v]) cls = opts.bucketCls[v];
    else if (opts.curVal === v) cls = 'compare';
    return { v: `${v}×${freq[v]}`, cls };
  }) : [{ v: '空', cls: 'placeholder' }];
  const bPtrs = [];
  if (opts.curVal !== undefined && vals.includes(opts.curVal)) {
    bPtrs.push({ idx: vals.indexOf(opts.curVal), label: `val=${opts.curVal}`, pos: 'top', color: 'blue' });
  }

  const sCells = sortedDesc.map((v, i) => ({ v, cls: opts.segFrom !== undefined && i >= opts.segFrom && i <= opts.segTo ? (opts.segCls || 'active') : '' }));
  const sBoxes = (opts.segFrom !== undefined && opts.segFrom >= 0 && opts.segTo >= opts.segFrom)
    ? [{ from: opts.segFrom, to: opts.segTo, color: opts.boxColor || 'green', style: 'solid', label: opts.boxLabel || `名次 ${opts.segFrom + 1}~${opts.segTo + 1}` }]
    : [];
  const sPtrs = [];
  if (k0 >= 1 && k0 <= n) {
    sPtrs.push({ idx: k0 - 1, label: `第${k0}大`, pos: 'bottom', color: 'orange' });
  }
  return [
    { label: 'nums 原数组', cells: numCells, pointers: [], boxes: [] },
    { label: '非零计数桶', cells: bCells, pointers: bPtrs, boxes: [] },
    { label: '降序名次', cells: sCells, pointers: sPtrs, boxes: sBoxes }
  ];
};

frames.push({
  rows: makeRows(),
  lines: [7, 8, 9],
  vars: { minimum, maximum, k: k0 },
  caption: `frequency 表初始化为 20001 个 0（下标 = 值 - (-10000)）；画面只画非零桶`,
  title: '计数排序思路：开一张值域计数表，再从大到小倒查',
  text: `提交版开的是长度 20001 的 \`frequency\` 表（下标 0 对应值 -10000，下标 20000 对应值 10000）。20001 格全画出来看不清，下面「非零计数桶」一行只画出现过的值，格子里写 \`值×次数\`（例如 \`4×2\` 表示值 4 出现了 2 次）。第三行「降序名次」把原数组从大到小排好，方便核对第 k 大到底是谁。`,
  tone: 'info'
});

nums.forEach((value, idx) => {
  freq[value] = (freq[value] || 0) + 1;
  counted = idx + 1;
  frames.push({
    rows: makeRows({ scanIdx: idx }),
    lines: [10, 11],
    vars: { value, 桶下标: value - minimum, 该值次数: freq[value] },
    caption: `读到 nums[${idx}] = ${value}，++frequency[${value} - (${minimum})]，桶里变成 ${freq[value]}`,
    title: `第 11 行：值 ${value} 的计数加 1（现在出现 ${freq[value]} 次）`,
    text: `数组元素 value = ${value}，对应计数桶下标 ${value} - (-10000) = ${value + 10000}，执行自增后这个值一共记录了 ${freq[value]} 次。`,
    tone: 'info'
  });
});

let k = k0;
let returned = false, ans = minimum, ansLine = 18, lastCheckedVal = null, lastCopies = 0;

// 按代码倒序扫描所有可能命中的非零值（copies=0 的桶既不触发返回也不改变 k，行为等价）
const descVals = nonzeroDesc();
for (let vi = 0; vi < descVals.length; vi++) {
  const value = descVals[vi];
  const copies = freq[value];
  lastCheckedVal = value;
  lastCopies = copies;

  // 计算当前值在 sortedDesc 里的名次段（相对于当前剩余 k 的段起点）
  const higherTotal = sortedDesc.findIndex(x => x === value);
  const segFrom = higherTotal, segTo = higherTotal + copies - 1;
  const hitMain = k <= copies;
  const hitBuggy = k < copies;
  const hit = buggy ? hitBuggy : hitMain;
  const boundaryTrap = buggy && !hit && k === copies;

  if (hit) {
    returned = true; ans = value; ansLine = 15;
    frames.push({
      rows: makeRows({ curVal: value, segFrom, segTo, segCls: 'answer', boxColor: 'green', boxLabel: `包含第 ${k0} 个`, kPos: k, bucketCls: { [value]: 'answer' } }),
      line: 15,
      vars: { value, copies, k, 条件: `${k} <= ${copies}` },
      caption: `${k} ${buggy ? '<' : '<='} ${copies} 成立，直接返回 value = ${value} · 答案JSON：` + JSON.stringify(value),
      title: `第 15 行命中：返回 value = ${value}`,
      text: `当前剩余名次 k = ${k}，值 ${value} 有 ${copies} 个副本，它们占据第 ${k} 到第 ${k + copies - 1} 名（从当前往前数）。` +
        (buggy ? `错法判断 \`k < copies\`（${k} < ${copies}）成立，返回 ${value}（本步碰巧也对）。` : `判断 \`k <= copies\`（${k} <= ${copies}）成立：第 k 个最大元素就落在这堆 ${value} 里面，返回 ${value}。`),
      tone: buggy ? 'info' : 'success'
    });
    break;
  }

  k -= copies;
  frames.push({
    rows: makeRows({
      curVal: value,
      segFrom, segTo,
      segCls: boundaryTrap ? 'warn' : '',
      boxColor: boundaryTrap ? 'rose' : 'blue',
      boxLabel: boundaryTrap ? `k=${lastCopies} 卡在边界外` : `跳过 ${copies} 个 ${value}`,
      kPos: k > 0 ? k : undefined,
      bucketCls: { [value]: 'dim' }
    }),
    line: 16,
    vars: { value, copies, 新k: k },
    caption: boundaryTrap ? `错法 ${lastCopies} < ${copies} 不成立！k 减到 ${k}，掉出这一段` : `本段不含目标名次，k -= ${copies} → k = ${k}`,
    title: boundaryTrap ? `错法第 15 行漏掉相等：k = ${lastCopies} 恰好等于 copies = ${copies}` : `k 减去 ${copies} 后变为 ${k}，继续往下找`,
    text: boundaryTrap
      ? `当前剩余名次 k = ${lastCopies}，而值 ${value} 正好有 ${copies} 个，说明我们要找的就是这 ${copies} 个 ${value} 里面的最后一个（第 ${k + copies - 1} 个大的位置已经到本段末尾）！正确写法 \`k <= copies\` 在这里成立；错法写成 \`k < copies\`（${lastCopies} < ${copies}）得到 false，漏过了正确答案，接着把 k 减成 0。`
      : (k === 0
        ? `k 减成了 0。后面遇到非零桶时无论错法还是正确写法都可能把它当成第 0 名去匹配——这就是 k < copies 改动带来的连锁后果。`
        : `值 ${value} 的所有 ${copies} 个副本名次都在目标之前（${k + copies} > ${copies} 是因为目标排在本段之后），把它们整段跳过：k 变成 ${k}。中间 copies = 0 的空桶不改变 k，直接略过。`),
    tone: boundaryTrap ? 'warn' : 'info'
  });
}

if (!returned) {
  // C++ 循环一路减到 minimum 也没 return，走第 18 行 return minimum
  ans = minimum; ansLine = 18;
}

const refKth = sortedDesc[k0 - 1];
const wrong = buggy && ans !== refKth;

if (!returned || !frames[frames.length - 1].caption.includes('答案JSON：')) {
  frames.push({
    rows: makeRows({}),
    line: ansLine,
    vars: wrong ? { 错法结果: ans, 正确答案: refKth } : { 结果: ans },
    caption: (ansLine === 18 ? `倒序循环一直没触发 return，执行第 18 行兜底返回 minimum = ${minimum}` : `最终返回 ${ans}`) + ` · 答案JSON：` + JSON.stringify(ans),
    title: wrong ? `错法结果：返回 ${ans}，正确答案应为 ${refKth}` : `返回 ${ans}`,
    text: ansLine === 18
      ? `错法把 k 扣成了 0 以后，后续非零桶可能因为 0 < copies 提前乱抓一个更小的值，或者一路没人接住 k=0 直到循环结束。这里是连最小值桶都没接住，走到了第 18 行 \`return minimum;\` 返回 -10000，而正确答案是 ${refKth}。`
      : `返回第 ${k0} 大元素 ${ans}。`,
    tone: wrong ? 'warn' : 'success'
  });
} else {
  // 命中返回的那帧已经是最后一帧，补一行结果汇总帧便于末帧对照和统一提取
  frames.push({
    rows: [
      { label: '本次返回', cells: [{ v: ans, cls: wrong ? 'warn' : 'answer' }], pointers: [], boxes: [] },
      { label: '正确答案', cells: [{ v: refKth, cls: wrong ? 'answer' : 'dim' }], pointers: [], boxes: [] }
    ],
    line: 15,
    vars: wrong ? { 错法结果: ans, 正确答案: refKth } : { 结果: ans },
    caption: `第 ${k0} 大元素返回 ${ans}（排序后第 ${k0} 个为 ${refKth}） · 答案JSON：` + JSON.stringify(ans),
    title: wrong ? `错法结果：返回 ${ans}，正确应为 ${refKth}` : (buggy ? `本例返回 ${ans}（碰巧与正确答案一致）` : `返回第 ${k0} 大元素 = ${ans}`),
    text: wrong
      ? `因为第 15 行把 <= 写成 <，当 k 恰好等于某段副本数 copies 时没有及时停下，错把下一段的值 ${ans} 当成答案；正确第 ${k0} 大应为 ${refKth}。`
      : (buggy
        ? `本例目标名次 k 每次都落在某段的内部（或只走到 k 小于 copies 的段），没有卡在 k == copies 的边界上，错法碰巧返回正确值 ${ans}。点「错法典型 [5,4] k=1」或「手算」看相等边界出错。`
        : `从最大值往最小值数，前面几段累计跳过若干个数后，第 ${k0} 个最大元素正好是 ${refKth}。`),
    tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
  });
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔数组和 k，例如 4 2 4 5 1 | 3');
const left = parts[0].replace(/[\[\]]/g, '').trim();
const nums = left ? left.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (!nums.length || nums.length > 14) throw new Error('数组元素个数需为 1~14 个');
if (nums.some(v => !Number.isInteger(v) || v < -10000 || v > 10000)) throw new Error('元素需为 -10000~10000 的整数（代码 frequency 表下标范围）');
const k = Number(parts[1].trim());
if (!Number.isInteger(k) || k < 1 || k > nums.length) throw new Error(`k 需满足 1 <= k <= ${nums.length}`);
return { nums, k };
"""

SPEC = {
    "id": "215",
    "title": "力扣 215 数组中的第 K 个最大元素（计数频率表倒查）",
    "modes": [
        {"key": "main", "label": "与提交版一致（k <= copies 返回）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：写成 k < copies", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组和 k：",
    "custom_placeholder": "格式：数组 | k，如 4 2 4 5 1 | 3",
    "cases": [
        {"label": "手算 [4,2,4,5,1] k=3", "input": {"nums": [4, 2, 4, 5, 1], "k": 3}, "customText": "4 2 4 5 1 | 3"},
        {"label": "示例1 [3,2,1,5,6,4] k=2", "input": {"nums": [3, 2, 1, 5, 6, 4], "k": 2}, "customText": "3 2 1 5 6 4 | 2"},
        {"label": "示例2 k=4（错法也中）", "input": {"nums": [3, 2, 3, 1, 2, 4, 5, 5, 6], "k": 4}, "customText": "3 2 3 1 2 4 5 5 6 | 4"},
        {"label": "错法典型 [5,4] k=1", "input": {"nums": [5, 4], "k": 1}, "customText": "5 4 | 1"},
        {"label": "同值边界 [9,9] k=2", "input": {"nums": [9, 9], "k": 2}, "customText": "9 9 | 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
