from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/31.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "while (nums[next] <= nums[pivot]) {",
    "while (nums[next] < nums[pivot]) {"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "pivot：左端第一个小于右邻的位置"},
    {"type": "badge", "color": "blue", "text": "next：右段里比 pivot 大的最靠右（最小）值"},
    {"type": "fill", "color": "dim", "text": "灰底后缀：从右往左非递增（已排最大）"},
    {"type": "fill", "color": "green", "text": "刚交换或已翻成升序的新后缀"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "pivot"},
    {"type": "badge", "color": "blue", "text": "next（错法用 < 而不是 <=）"},
    {"type": "fill", "color": "rose", "text": "错法换错了相等值，导致结果错误"},
    {"type": "fill", "color": "green", "text": "正确交换位置"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入 1~7 个非负整数，例如 1 2 1');
const nums = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 1 || nums.length > 7) throw new Error('为看清下一步排列过程，请输入 1~7 个数');
if (nums.some(v => !Number.isInteger(v) || v < 0 || v > 99)) throw new Error('请输入 0~99 的整数');
return { nums };
"""

GENERATOR_JS = r"""
const orig = input.nums.slice();
const arr = orig.slice();
const n = arr.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 暴力参考：把当前排列放进所有去重排列升序表中找下一个，末尾回到最小
const permsSet = new Set();
const permArr = [];
(function genPrefix(prefix, rest) {
  if (!rest.length) {
    const key = prefix.join(',');
    if (!permsSet.has(key)) { permsSet.add(key); permArr.push(prefix.slice()); }
    return;
  }
  for (let i = 0; i < rest.length; i++) {
    const nr = rest.slice(0, i).concat(rest.slice(i + 1));
    genPrefix(prefix.concat(rest[i]), nr);
  }
})([], orig.slice().sort((a, b) => a - b));
permArr.sort((a, b) => {
  for (let i = 0; i < n; i++) if (a[i] !== b[i]) return a[i] - b[i];
  return 0;
});
const idxCur = permArr.findIndex(p => p.every((v, i) => v === orig[i]));
const brute = permArr[(idxCur + 1) % permArr.length];

const suffixBox = (pivot, color = 'blue') => (pivot + 1 <= n - 1
  ? [{ from: pivot + 1, to: n - 1, color, style: 'dashed', label: '后缀' }]
  : []);

const makeRows = (pivot, nextVal = null, opt = {}) => {
  const cells = arr.map((v, i) => {
    let cls = i >= pivot + 1 ? 'dim' : '';
    if (opt.hl && opt.hl.includes(i)) cls = opt.hlCls || 'compare';
    return { v, cls };
  });
  const ptrs = [];
  if (pivot >= 0) ptrs.push({ idx: pivot, label: `pivot=${pivot}`, pos: 'top', color: 'orange' });
  if (nextVal !== null && nextVal >= 0) ptrs.push({ idx: nextVal, label: `next=${nextVal}`, pos: 'top', color: 'blue' });
  return [{ label: 'nums', cells, pointers: ptrs, boxes: opt.noBox ? [] : suffixBox(pivot) }];
};

let pivot = n - 2;
frames.push({
  rows: makeRows(pivot),
  line: 9,
  vars: { n, pivot },
  caption: `pivot = n − 2 = ${n - 2}：从右往左找第一个「左邻 < 右邻」的位置`,
  title: '第一步：定位非递增后缀的起点 pivot',
  text: n === 1 ? `数组只有 n = 1 个元素，pivot = n − 2 = −1。` : `末尾已经呈非递增（如 …a ≥ b ≥ c）的后缀本身已经是这个前缀下的最大排列，把 pivot 放在这个后缀的左边第一格（n−2），从这里往左退。`,
  tone: 'info'
});

while (pivot >= 0 && arr[pivot] >= arr[pivot + 1]) {
  const oldP = pivot;
  --pivot;
  frames.push({
    rows: makeRows(pivot, null, { hl: [oldP, oldP + 1] }),
    lines: [10, 11],
    vars: { 'nums[oldP]': arr[oldP], 'nums[oldP+1]': arr[oldP + 1], 新pivot: pivot },
    caption: `nums[${oldP}](${arr[oldP]}) >= nums[${oldP + 1}](${arr[oldP + 1]}) 成立，pivot 左移到 ${pivot}`,
    title: pivot >= 0 ? `后缀在加长：pivot 从 ${oldP} 退到 ${pivot}` : `pivot 退到 ${pivot}（越过数组最左端）`,
    text: pivot >= 0
      ? `下标 ${oldP} 和 ${oldP + 1} 是递减或相等的，说明 ${oldP} 仍在非递增后缀里，继续往左找。当前后缀为 [${arr.slice(pivot + 1).join(',')}]，从右往左看是非递增的。`
      : `连最左端的 nums[0] 也不小于它的右邻，说明整个数组从右往左完全非递增，已经排在所有排列的最后一位。`,
    tone: 'info'
  });
}

if (pivot >= 0) {
  frames.push({
    rows: makeRows(pivot),
    line: 10,
    vars: { pivot, 'nums[pivot]': arr[pivot], 'nums[pivot+1]': arr[pivot + 1] },
    caption: `nums[${pivot}](${arr[pivot]}) < nums[${pivot + 1}](${arr[pivot + 1]})，pivot 停在下标 ${pivot}`,
    title: `找到 pivot = ${pivot}（值 ${arr[pivot]}）：只需换掉它，后面的后缀重排即可`,
    text: `pivot 左边保持不变。后缀 [${arr.slice(pivot + 1).join(',')}] 是非递增的，里面比 ${arr[pivot]} 大的最小值要和它交换。`,
    tone: 'info'
  });

  let next = n - 1;
  frames.push({
    rows: makeRows(pivot, next, { hl: [next] }),
    line: 14,
    vars: { pivot, next, 'nums[next]': arr[next], 'nums[pivot]': arr[pivot] },
    caption: `从后缀最右端 next = ${n - 1} 开始，找第一个严格大于 nums[pivot] = ${arr[pivot]} 的值`,
    title: `next 初始在下标 ${next}（值 ${arr[next]}），从右往左扫后缀`,
    text: `因为后缀从右往左看是递增的（非递减序列倒过来读），从右往左遇到的第一个严格大于 nums[pivot] 的数，就是所有「严格大于 pivot 的值」里最小、且下标最靠右的那个。` + (buggy ? `错法把 while 条件写成了 nums[next] < nums[pivot]，遇到相等值会不停（或停错位置）。` : ''),
    tone: 'info'
  });

  while (buggy ? (arr[next] < arr[pivot]) : (arr[next] <= arr[pivot])) {
    const oldNext = next;
    --next;
    frames.push({
      rows: makeRows(pivot, next, { hl: [oldNext, next] }),
      lines: [15, 16],
      vars: { next, 'nums[next]': arr[next], 'nums[pivot]': arr[pivot] },
      caption: `nums[${oldNext}](${arr[oldNext]}) ${buggy ? '<' : '<='} nums[${pivot}](${arr[pivot]}) 成立，next 左移到 ${next}`,
      title: `next 左移到 ${next}（值 ${arr[next]}）` + (buggy && arr[oldNext] === arr[pivot] ? '（错法因 `<` 把相等值也跳过了）' : ''),
      text: `继续往前找比 ${arr[pivot]} 大的值。` + (buggy && arr[oldNext] === arr[pivot] ? `注意 nums[${oldNext}] = ${arr[oldNext]} 本来和 pivot 的值相等，正确版 <= 应该停在这一格，错法 < 却把它跳过去了。` : ''),
      tone: buggy && arr[oldNext] === arr[pivot] ? 'warn' : 'info'
    });
  }

  const swappedEqual = arr[next] === arr[pivot];
  frames.push({
    rows: makeRows(pivot, next, { hl: [next], hlCls: swappedEqual && buggy ? 'warn' : 'active' }),
    line: 15,
    vars: { next, 'nums[next]': arr[next], 'nums[pivot]': arr[pivot] },
    caption: `停在 next = ${next}：nums[next] = ${arr[next]} ${arr[next] < arr[pivot] ? '<' : (arr[next] === arr[pivot] ? '=' : '>')} ${arr[pivot]}`,
    title: swappedEqual && buggy ? `错法停在了相等值 next = ${next}（值 ${arr[next]}）！` : `找到可交换值 next = ${next}（值 ${arr[next]}）`,
    text: swappedEqual && buggy
      ? `因为错法条件写成了 <，循环在「相等」时就提前退出了（或恰好扫到与 pivot 相等的格子）。接下来拿一个和 pivot 相等的值去交换，相当于没换！`
      : `循环退出条件满足：nums[${next}] = ${arr[next]} 是后缀里最靠右、且严格大于 pivot 值 ${arr[pivot]} 的元素。`,
    tone: swappedEqual && buggy ? 'warn' : 'info'
  });

  const v1 = arr[pivot], v2 = arr[next];
  const tmp = arr[pivot]; arr[pivot] = arr[next]; arr[next] = tmp;
  const noEffect = v1 === v2;
  frames.push({
    rows: makeRows(pivot, next, { hl: [pivot, next], hlCls: noEffect && buggy ? 'warn' : 'answer' }),
    line: 18,
    vars: { 交换前: `[${v1}, ${v2}]`, 交换后: `[${arr[pivot]}, ${arr[next]}]` },
    caption: `交换 nums[${pivot}](${v1}) 与 nums[${next}](${v2}) → 数组变为 [${arr.join(',')}]`,
    title: noEffect ? `交换完成：换的是两个相等的数 ${v1} 和 ${v2}` : `交换 ${v1} 和 ${v2}：pivot 位置换成了更大的 ${arr[pivot]}`,
    text: noEffect
      ? `两个值都是 ${v1}，交换后数组完全没变，仍是 [${arr.join(',')}]！原因就在前面 next 停错了位置。`
      : `下标 ${pivot} 现在换成了比原来大的值 ${arr[pivot]}，只要再把后面的后缀变成最小（升序）排列，整体就是字典序的下一个排列。`,
    tone: noEffect && buggy ? 'warn' : 'info'
  });
} else {
  frames.push({
    rows: makeRows(pivot, null, { noBox: true }),
    line: 13,
    vars: { pivot: -1 },
    caption: 'pivot = −1 < 0，if (pivot >= 0) 不成立，跳过交换直接反转整个数组',
    title: '无 pivot：全数组都要反转回最小排列',
    text: '原数组已经是最大排列（严格降序或非递增全排满），下一排列循环回到最小字典序排列，只需把整行反转。' + (buggy ? '本步与错法完全相同（错法只改了第 15 行的循环条件）。' : ''),
    tone: 'info'
  });
}

const revL = pivot + 1;
if (revL >= n - 1) {
  frames.push({
    rows: makeRows(pivot, null, { noBox: true }),
    line: 20,
    vars: { 区间起点: `pivot+1 = ${revL}`, 区间终点: `n = ${n}` },
    caption: `后缀区间 [${revL}, ${n}) 长度为 ${Math.max(0, n - revL)}（最多 1 个元素），反转它不需要交换任何两格`,
    title: '后缀最多剩 1 格：反转是空操作',
    text: `std::reverse(nums.begin() + (pivot + 1), nums.end()) 仍然会被调用，但区间长度 ${Math.max(0, n - revL)} 不足 2 个元素，单元素反转后还是自己。`,
    tone: 'info'
  });
}
if (revL < n - 1) {
  frames.push({
    rows: makeRows(pivot, null, { noBox: true }),
    line: 20,
    vars: { 区间起点: `nums.begin() + ${revL}`, 区间终点: 'nums.end()' },
    caption: `第 20 行 std::reverse 准备把下标 [${revL}, ${n - 1}] 这段后缀翻成升序`,
    title: '准备反转后缀，恢复最小内部顺序',
    text: 'std::reverse 是左闭右开区间 [first, last)，所以传 nums.begin() + (pivot + 1) 恰好从下标 pivot + 1 开始翻，pivot 本身不会被翻走。',
    tone: 'info'
  });
}
for (let l = revL, r = n - 1; l < r; l++, r--) {
  const a = arr[l], b = arr[r];
  arr[l] = b; arr[r] = a;
  frames.push({
    rows: makeRows(pivot, null, { hl: [l, r], hlCls: 'compare' }),
    line: 20,
    vars: { 反转区间: `[${revL}, ${n - 1}]` },
    caption: `反转后缀 [${revL}, ${n - 1}]：交换下标 ${l}(${a}) 与 ${r}(${b})`,
    title: `反转后缀：对调 ${l} 和 ${r}`,
    text: `后缀刚换完后仍是「从大到小」的非递增序，用 std::reverse 把它翻成「从小到大」的非递减序，得到该前缀下字典序最小的后缀。`,
    tone: 'info'
  });
}

const out = arr.slice();
const wrong = JSON.stringify(out) !== JSON.stringify(brute);
const expected = brute.slice();
frames.push({
  rows: [{
    label: 'nums',
    cells: out.map((v, i) => ({ v, cls: wrong && buggy && v !== expected[i] ? 'warn' : 'answer' })),
    pointers: [],
    boxes: []
  }],
  line: 21,
  vars: { 结果: '[' + out.join(',') + ']', 正确排列: '[' + expected.join(',') + ']' },
  caption: `下一个排列结果 nums = [${out.join(',')}] · 答案JSON：${JSON.stringify(out)}`,
  title: !buggy ? `完成：下一个排列是 [${out.join(',')}]` : (wrong ? `错法结果 [${out.join(',')}] 错了！正确应为 [${expected.join(',')}]` : `错法本例碰巧得到 [${out.join(',')}]`),
  text: !buggy
    ? (pivot < 0 ? `原数组已是最大排列，反转后回到最小排列 [${out.join(',')}]。` : `pivot = ${pivot} 左侧部分保持不动，下标 ${pivot} 换成了右段里能换的最小更大值，后缀再翻成升序，即为严格更大的最小字典序排列。`)
    : (wrong
      ? `错法在第 15 行把 <= 写成了 <：后缀从右往左本来就可能有重复值，遇到与 pivot 相等的值时本不该继续往前退，错法退过了头或停在了相等的值上，交换无效再反转就回退到了错误排列。正确应为 [${expected.join(',')}]，错法得到 [${out.join(',')}]。`
      : `本例中后缀没有触发「相等值」的边界，< 和 <= 找出的 next 位置相同（或触发后结果碰巧一致）。想看到分歧请点「错法典型 [1,2,1]」或「同值后缀 [2,4,4,2]」。`),
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info')
});
return frames;
"""

SPEC = {
    "id": "31",
    "title": "力扣 31 下一个排列（找 pivot、换更大值、反转后缀）",
    "input_label": "选排列：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 1 5 5 或 1 2 1",
    "modes": [
        {"key": "main", "label": "与提交版一致（next 条件用 <=）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：next 条件误写成 <", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "手算 [1,3,2]（碰巧一致）", "input": {"nums": [1, 3, 2]}, "customText": "1 3 2"},
        {"label": "错法典型 [1,2,1]（笔记点名）", "input": {"nums": [1, 2, 1]}, "customText": "1 2 1"},
        {"label": "同值后缀 [2,4,4,2]", "input": {"nums": [2, 4, 4, 2]}, "customText": "2 4 4 2"},
        {"label": "全降序 [3,2,1]（回到最小）", "input": {"nums": [3, 2, 1]}, "customText": "3 2 1"},
        {"label": "只有一项 [1]", "input": {"nums": [1]}, "customText": "1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
