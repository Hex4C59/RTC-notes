from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/189.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "std::reverse(nums.begin(), nums.begin() + k);",
    "std::reverse(nums.begin(), nums.begin() + (n - k));"
).replace(
    "std::reverse(nums.begin() + k, nums.end());",
    "std::reverse(nums.begin() + (n - k), nums.end());"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "outline", "color": "blue", "text": "蓝虚线框 = 本轮正在反转的下标区间 [l, r)"},
    {"type": "badge", "color": "blue", "text": "左端指针 l（向下）"},
    {"type": "badge", "color": "orange", "text": "右端指针 r − 1（向上）"},
    {"type": "fill", "color": "green", "text": "已完成一段反转、顺序已恢复的位置"},
]

LEGEND_BUGGY = [
    {"type": "outline", "color": "orange", "text": "橙虚线框 = 错法反转的区间（分界用了 n − k）"},
    {"type": "badge", "color": "blue", "text": "左端 l"},
    {"type": "badge", "color": "orange", "text": "右端 r − 1"},
    {"type": "fill", "color": "rose", "text": "位置不对的元素（红底）"},
]

PARSE_JS = r"""
const t = String(text).trim();
if (!t) throw new Error('请按「数组 | k」格式输入，例如 1 2 3 4 5 | 2');
const parts = t.split('|');
if (parts.length !== 2) throw new Error('中间要用 | 隔开数组和 k，例如 1 2 3 4 5 | 2');
const raw = parts[0].replace(/[\[\]]/g, '').trim();
const nums = raw ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (nums.length < 1 || nums.length > 8) throw new Error('数组长度需为 1~8 个整数（k 取余要求 n >= 1）');
if (nums.some(v => !Number.isInteger(v) || Math.abs(v) > 9999)) throw new Error('元素需为 -9999~9999 的整数');
const kStr = parts[1].trim();
if (!/^\d+$/.test(kStr)) throw new Error('k 需为不小于 0 的整数');
const k = Number(kStr);
if (k > 1000000) throw new Error('k 最大支持 1000000');
return { nums, k };
"""

GENERATOR_JS = r"""
const orig = input.nums.slice();
const n = orig.length;
const arr = orig.slice();
const buggy = modeKey === 'buggy';
const frames = [];
let k = input.k % n;
let lastRange = null;
let doneZone = null;

const makeRows = (opt = {}) => {
  const cells = arr.map((v, i) => {
    let cls = '';
    if (doneZone && i >= doneZone[0] && i < doneZone[1]) cls = 'answer';
    if (opt.hl && opt.hl.includes(i)) cls = buggy && opt.bad ? 'warn' : 'compare';
    return { v, cls };
  });
  const ptrs = [];
  if (opt.l !== undefined && opt.r !== undefined && opt.l < opt.r) {
    ptrs.push({ idx: opt.l, label: `l=${opt.l}`, pos: 'top', color: 'blue' });
    ptrs.push({ idx: opt.r - 1, label: `r-1=${opt.r - 1}`, pos: 'bottom', color: 'orange' });
  }
  const boxes = opt.range ? [{ from: opt.range[0], to: opt.range[1] - 1, color: buggy && opt.bad ? 'orange' : 'blue', style: 'dashed', label: `[${opt.range[0]}, ${opt.range[1]})` }] : [];
  return [{ label: 'nums', cells, pointers: ptrs, boxes }];
};

frames.push({
  rows: makeRows(),
  line: 8,
  vars: { n },
  caption: `n = static_cast<int>(nums.size()) = ${n}：数组长度是 ${n} 格`,
  title: `第 8 行：先取出长度 n = ${n}`,
  text: `后面要判断 k % n 和两段边界，先把数组长度存进局部变量 n。本题保证数组非空（n ≥ 1），取余数不会除以 0。`,
  tone: 'info'
});
frames.push({
  rows: makeRows(),
  line: 9,
  vars: { n, 'k = k % n': `${input.k} % ${n} = ${k}` },
  caption: `n = ${n}，k = ${input.k} % ${n} = ${k}（先去掉整圈移动）`,
  title: '第 8–9 行：长度 n 与取余后的 k',
  text: k === 0 ? `取余后 k = 0，说明右移整数圈，数组应保持不变。下一步第 10 行会提前返回。` : `右移 ${input.k} 格等价于右移 ${k} 格。目标是把后 ${k} 个元素（B 段）挪到前 ${n - k} 个元素（A 段）前面。`,
  tone: 'info'
});

if (k === 0) {
  frames.push({
    rows: makeRows(),
    line: 10,
    vars: { 'k == 0': true, k },
    caption: `if (k == 0) 条件成立，准备 return`,
    title: `第 10 行判断：k = ${k} == 0，不需要旋转`,
    text: `k 对 n = ${n} 取余后为 0，说明右移了整数圈，数组里每个元素本来就在最终位置上，后面的三次 std::reverse 一次也不用做。`,
    tone: 'info'
  });
  frames.push({
    rows: [{ label: 'nums', cells: arr.map(v => ({ v, cls: 'answer' })), pointers: [], boxes: [] }],
    line: 10,
    vars: { k: 0 },
    caption: `k == 0 成立，第 10 行直接 return，数组保持 [${arr.join(',')}] · 答案JSON：${JSON.stringify(arr)}`,
    title: 'k = 0：整圈移动，直接返回',
    text: '正确版和错法都执行第 10 行的 if (k == 0) return;，后面的三次 reverse 都不会执行，两种写法结果一致。',
    tone: buggy ? 'info' : 'success'
  });
  if (buggy) {
    frames[frames.length - 1].caption = `k = 0 提前返回，错法也原样保留 [${arr.join(',')}] · 答案JSON：${JSON.stringify(arr)}`;
    frames[frames.length - 1].text = '错法只改了第 12–13 行，但 k == 0 时第 10 行就 return 了，错法代码根本没执行到。本例碰巧一致（k 取余后为 0）。';
    frames[frames.length - 1].title = '提前返回：错法与正确版碰巧一致';
  }
  return frames;
}

const reverseHalfOpen = (l0, rEnd, lineNo, titleLabel, isDoneAfter, badBox) => {
  let l = l0, r = rEnd;
  while (l < r - 1) {
    const r1 = r - 1;
    const va = arr[l], vb = arr[r1];
    arr[l] = vb; arr[r1] = va;
    frames.push({
      rows: makeRows({ l, r: rEnd, range: [l0, rEnd], hl: [l, r1], bad: badBox }),
      line: lineNo,
      vars: { l, 'r(开区间)': r },
      caption: `交换 nums[${l}]=${va} 与 nums[${r1}]=${vb}（区间 [${l0}, ${r})）`,
      title: `${titleLabel}：交换下标 ${l} 和 ${r1}`,
      text: `std::reverse 内部用两端下标往中间靠拢交换：把区间两端的 ${va} 和 ${vb} 对调。`,
      tone: 'info'
    });
    l++;
    r--;
  }
  doneZone = isDoneAfter || doneZone;
};

reverseHalfOpen(0, n, 11, '第一次反转：整条数组', null, false);
frames.push({
  rows: makeRows({ range: [0, n] }),
  lines: [11],
  vars: { k },
  caption: `第 11 行完成：[${arr.join(',')}]（B 段和 A 段都被倒序了）`,
  title: '整体反转后：先得到 BA 的倒序形态',
  text: buggy
    ? `整体反转得到 [${arr.join(',')}]，现在要把前 k = ${k} 个还原成 B 的正序，再把后 ${n - k} 个还原成 A 的正序。错法偏偏把分界定成了 n − k = ${n - k}。`
    : `整体反转得到 [${arr.join(',')}]。原来的后 ${k} 个元素已经排到了前 ${k} 格，只是内部顺序颠倒了，所以下一步反转前 ${k} 格即可。`,
  tone: 'info'
});

const firstLen = buggy ? n - k : k;
reverseHalfOpen(0, firstLen, 12, buggy ? '错法第二次反转前 n−k 格' : '第二次反转：前 k 格', [0, firstLen], buggy);

const secStart = firstLen;
reverseHalfOpen(secStart, n, 13, buggy ? '错法第三次反转剩余段' : '第三次反转：剩余的后 n−k 格', [secStart, n], buggy);

const brute = orig.slice();
if (k > 0) {
  brute.reverse();
  brute.splice(0, k, ...brute.slice(0, k).reverse());
  brute.splice(k, n - k, ...brute.slice(k).reverse());
}
const out = arr.slice();
const wrong = JSON.stringify(out) !== JSON.stringify(brute);

frames.push({
  rows: [{
    label: 'nums',
    cells: out.map((v, i) => ({ v, cls: wrong && buggy ? (v === brute[i] ? '' : 'warn') : 'answer' })),
    pointers: [],
    boxes: []
  }],
  line: 14,
  vars: { 结果: '[' + out.join(',') + ']', 正确答案: '[' + brute.join(',') + ']' },
  caption: `三次反转结束，最终 nums = [${out.join(',')}] · 答案JSON：${JSON.stringify(out)}`,
  title: !buggy ? `轮转完成：[${out.join(',')}]` : (wrong ? `错法结果 [${out.join(',')}] ≠ 正确 [${brute.join(',')}]` : `错法碰巧得到正确结果 [${out.join(',')}]`),
  text: !buggy
    ? `右移 k = ${k} 后，后 ${k} 个元素完整平移到前面且内部顺序不变。全程原地交换，额外空间 O(1)，时间 O(n)。`
    : (wrong
      ? `错法整体反转后先翻了前 n − k = ${n - k} 格，但接在开头的前段本来长度应该是 k = ${k}。两次分界反转区间互不匹配，得到 [${out.join(',')}]，正确应为 [${brute.join(',')}]。`
      : `本例 k 取余后恰好满足 n − k = k（或区间长度对称），分界 ${firstLen} 与 k = ${k} 碰巧给出同样的结果。想看明显分歧请选「手算 [1,2,3,4,5] k=2」。`),
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info')
});
return frames;
"""

SPEC = {
    "id": "189",
    "title": "力扣 189 轮转数组（三次反转实现右移 k 位）",
    "input_label": "选数组与 k：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 1 2 3 4 5 | 2",
    "modes": [
        {"key": "main", "label": "与提交版一致（分界用 k）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：反转分界误用 n−k", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "手算 [1,2,3,4,5] k=2（错法典型）", "input": {"nums": [1, 2, 3, 4, 5], "k": 2}, "customText": "1 2 3 4 5 | 2"},
        {"label": "官方示例 [1..7] k=3", "input": {"nums": [1, 2, 3, 4, 5, 6, 7], "k": 3}, "customText": "1 2 3 4 5 6 7 | 3"},
        {"label": "k 超长度 [1,2] k=3（碰巧一致）", "input": {"nums": [1, 2], "k": 3}, "customText": "1 2 | 3"},
        {"label": "整圈不变 [2,3] k=2", "input": {"nums": [2, 3], "k": 2}, "customText": "2 3 | 2"},
        {"label": "只有一项 [0] k=100", "input": {"nums": [0], "k": 100}, "customText": "0 | 100"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
