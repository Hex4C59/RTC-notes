from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/238.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            answer[i] *= suffix;\n            if (i > 0) suffix *= nums[i];",
    "            if (i > 0) suffix *= nums[i];\n            answer[i] *= suffix;"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前下标 i"},
    {"type": "fill", "color": "orange", "text": "answer 暂存左积（前缀积）"},
    {"type": "fill", "color": "green", "text": "answer 已乘上右积（最终答案）"},
    {"type": "fill", "color": "purple", "text": "刚更新的格子"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前下标 i"},
    {"type": "fill", "color": "orange", "text": "answer 暂存左积"},
    {"type": "fill", "color": "rose", "text": "把 nums[i] 自己也乘进去的错答案格"},
    {"type": "fill", "color": "green", "text": "本例碰巧正确的答案格"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入至少 2 个整数，例如 1 2 3 4');
const nums = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 2 || nums.length > 8) throw new Error('为了看清两趟扫描，请输入 2~8 个整数');
if (nums.some(v => !Number.isInteger(v) || v < -10 || v > 10)) throw new Error('演示请用 -10~10 的整数（力扣原题为 -30~30）');
return { nums };
"""

GENERATOR_JS = r"""
const nums = input.nums.slice();
const n = nums.length;
const buggy = modeKey === 'buggy';
const ans = new Array(n).fill(1);
let suffix = 1;
const stage = new Array(n).fill('init'); // init | left | final
const frames = [];

const buildRows = (opt = {}) => {
  const r1 = nums.map((v, j) => ({ v, cls: opt.i === j ? 'active' : (j < opt.leftOnlyUpTo ? '' : '') }));
  if (opt.i !== undefined && opt.i !== null) r1[opt.i] = { v: nums[opt.i], cls: 'compare', ring: 'blue-solid' };
  const r2 = ans.map((v, j) => {
    let cls = stage[j] === 'wrong' ? 'warn' : (stage[j] === 'final' ? 'answer' : (stage[j] === 'left' ? 'compare' : 'dim'));
    if (opt.hlAns === j && stage[j] !== 'wrong') cls = opt.wrongCell ? 'warn' : 'active';
    return { v, cls };
  });
  const ptrs = [];
  if (opt.i !== undefined && opt.i !== null) ptrs.push({ idx: opt.i, label: `i=${opt.i}`, pos: 'top', color: 'blue' });
  return [
    { label: 'nums', cells: r1, pointers: ptrs, boxes: [] },
    { label: 'answer', cells: r2, pointers: [], boxes: [] }
  ];
};

const prefixOnly = nums.map(v => v);
const brute = nums.map((_, idx) => {
  let p = 1;
  for (let j = 0; j < n; j++) if (j !== idx) p *= nums[j];
  return p;
});

frames.push({
  rows: buildRows(),
  line: 7,
  vars: { n, answer: '全为 1' },
  caption: 'answer 初始化为全 1（每个位置先填「空一侧」的中性元 1）',
  title: '初始化输出数组 answer 全为 1',
  text: `乘法的空集合积是 1 而不是 0，所以第一格左侧没数时左积为 1，最后一格右侧没数时右积也为 1。`,
  tone: 'info'
});

for (let i = 1; i < n; i++) {
  const prevLeft = ans[i - 1];
  ans[i] = prevLeft * nums[i - 1];
  stage[i] = 'left';
  frames.push({
    rows: buildRows({ i, hlAns: i }),
    line: 9,
    vars: { i, 'answer[i-1]': prevLeft, 'nums[i-1]': nums[i - 1], 写入左积: ans[i] },
    caption: `answer[${i}] = answer[${i - 1}](${prevLeft}) × nums[${i - 1}](${nums[i - 1]}) = ${ans[i]}`,
    title: `第 9 行：把 i = ${i} 左边的积写进 answer[${i}]`,
    text: `从左往右扫描时，answer[${i - 1}] = ${prevLeft} 已经存好了 i−1 左边所有数的积（i=1 时 answer[0] 就是初始的 1），再乘上紧邻左边的 nums[${i - 1}] = ${nums[i - 1]}，得到左积 ${ans[i]}（橙底格）。`,
    tone: 'info'
  });
}

frames.push({
  rows: buildRows(),
  line: 11,
  vars: { suffix: 1 },
  caption: '第一趟结束：answer 各格已存好「严格左边所有数」的积；现在 suffix = 1 准备从右往左扫',
  title: '左积第一趟完成，准备维护右侧后缀积 suffix',
  text: `橙底格是当前保存的左积 [${ans.join(', ')}]。接下来从 i = ${n - 1} 往左走到 0，变量 suffix 始终代表「严格在 i 右边所有数」的乘积（初始右侧为空，所以 suffix = 1）。` + (buggy ? '注意错法把第 13、14 行的先后顺序对调了！' : ''),
  tone: 'info'
});

for (let i = n - 1; i >= 0; i--) {
  // 严格按照 C++ 当前模式下两行代码的实际先后顺序执行
  if (!buggy) {
    const before = ans[i];
    ans[i] = before * suffix;
    stage[i] = 'final';
    frames.push({
      rows: buildRows({ i, hlAns: i }),
      line: 13,
      vars: { i, suffix, '乘积 answer[i]×suffix': ans[i] },
      caption: `先用后更新：answer[${i}] = ${before} × suffix(${suffix}) = ${ans[i]}（suffix 还没乘入 nums[${i}]）`,
      title: `第 13 行：answer[${i}] 乘上右积 ${suffix}`,
      text: `此时 suffix = ${suffix} 只包含下标 > ${i} 的数，不包含 nums[${i}] = ${nums[i]}。左积 ${before} × 右积 ${suffix} = ${ans[i]}，正好是「除了 ${i} 以外」的乘积。`,
      tone: 'info'
    });
    const oldSuf = suffix;
    if (i > 0) suffix *= nums[i];
    frames.push({
      rows: buildRows({ i }),
      line: 14,
      vars: { i, 更新前suffix: oldSuf, 更新后suffix: suffix },
      caption: i > 0 ? `if (i > 0) 成立：suffix = ${oldSuf} × nums[${i}](${nums[i]}) = ${suffix}` : 'i = 0：if (i > 0) 不成立，不再更新 suffix',
      title: i > 0 ? `第 14 行：把 nums[${i}] 纳入后续格子的右积` : '第 14 行：已到 i = 0，无需再更新 suffix',
      text: i > 0
        ? `下一轮要算 i−1 = ${i - 1}，它右边的数包含了刚处理完的 nums[${i}] = ${nums[i]}，所以 suffix 乘上 ${nums[i]} 变成 ${suffix}。本格答案已经写好，不受影响。`
        : `已经到最左一格 i = 0，循环马上结束，不需要再算 suffix（这也是错法第 13 行在 i = 0 不犯错的原因）。`,
      tone: 'info'
    });
  } else {
    const oldSuf = suffix;
    if (i > 0) suffix *= nums[i];
    const didMul = i > 0;
    frames.push({
      rows: buildRows({ i, hlAns: i }),
      line: 13,
      vars: { i, suffix更新前: oldSuf, suffix更新后: suffix },
      caption: didMul
        ? `错法先把 nums[${i}](${nums[i]}) 乘进 suffix：${oldSuf} → ${suffix}，里面已经包含当前位置自己了！`
        : `错法 i = 0：if (i > 0) 不成立，suffix 保持 ${suffix}`,
      title: didMul ? `错法第 13 行：提前把本格乘进 suffix` : `错法第 13 行：i = 0 时 if 不执行`,
      text: didMul
        ? `错法把代码写成了先 if (i > 0) suffix *= nums[i] 再 answer[i] *= suffix。下一句要用到的 suffix = ${suffix} 现在多乘了一个 nums[${i}] = ${nums[i]}！`
        : `在 i = 0 时错法有 if (i > 0) 保护，不会把 nums[0] 乘进 suffix，所以第一格的 suffix 仍然正确（只是其他格子已经错了）。`,
      tone: didMul ? 'warn' : 'info'
    });
    const before = ans[i];
    ans[i] = before * suffix;
    const wrongCell = ans[i] !== brute[i];
    stage[i] = wrongCell ? 'wrong' : 'final';
    frames.push({
      rows: buildRows({ i, hlAns: i, wrongCell }),
      line: 14,
      vars: { i, suffix, 本格写入: ans[i] },
      caption: `answer[${i}] = ${before} × suffix(${suffix}) = ${ans[i]}` + (wrongCell ? `（正确应为 ${brute[i]}，把自身乘进去了）` : ''),
      title: wrongCell ? `错法第 14 行：answer[${i}] 误得 ${ans[i]}` : `错法第 14 行：answer[0] 碰巧正确`,
      text: wrongCell
        ? `因为上一行已经提前乘过 nums[${i}]，现在 answer[${i}] 乘进去的 suffix 包含了本格自己的值，所以结果 ${ans[i]} 是正确答案 ${brute[i]} 的 ${nums[i] === 0 ? '偏差（乘零）' : nums[i] + ' 倍'}。`
        : `i = 0 时错法的 suffix 仍是严格右侧的积 ${suffix}，所以第一格答案 ${ans[i]} 碰巧算对了。`,
      tone: wrongCell ? 'warn' : 'info'
    });
  }
}

const out = ans.slice();
const wrong = JSON.stringify(out) !== JSON.stringify(brute);
frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v, cls: 'dim' })), pointers: [], boxes: [] },
    { label: 'answer', cells: out.map((v, j) => ({ v, cls: buggy && wrong ? (v === brute[j] ? 'answer' : 'warn') : 'answer' })), pointers: [], boxes: [] }
  ],
  line: 16,
  vars: { 结果: '[' + out.join(',') + ']', 正确答案: '[' + brute.join(',') + ']' },
  caption: `返回 answer = [${out.join(',')}] · 答案JSON：${JSON.stringify(out)}`,
  title: !buggy ? `完成：[${out.join(',')}]` : (wrong ? `错法结果与正确答案不一致` : `错法碰巧也得到正确结果`),
  text: !buggy
    ? `每个位置都等于严格左积 × 严格右积。即使数组里有 0（如 [${nums.join(',')}]），也完全不需要除法。两遍线性扫描，时间 O(n)，除输出数组外只用了一个 suffix 变量。`
    : (wrong
      ? `错法在 i > 0 时先执行 suffix *= nums[i] 再写 answer[i]，导致第 1 到 ${n - 1} 格都多乘了自己。最终结果 [${out.join(',')}]，正确应为 [${brute.join(',')}]。`
      : '本例错法结果与正确结果一致。'),
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info')
});
return frames;
"""

SPEC = {
    "id": "238",
    "title": "力扣 238 除了自身以外数组的乘积（左右积两趟扫描）",
    "input_label": "选数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "2~8 个整数，如 1 2 3 4",
    "modes": [
        {"key": "main", "label": "与提交版一致（先用 suffix 再更新）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：先 suffix*=nums[i] 再写答案", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方示例 [1,2,3,4]", "input": {"nums": [1, 2, 3, 4]}, "customText": "1 2 3 4"},
        {"label": "笔记手算 [2,0,3,4]（含一个 0）", "input": {"nums": [2, 0, 3, 4]}, "customText": "2 0 3 4"},
        {"label": "错法典型 [2,3]（笔记点名）", "input": {"nums": [2, 3]}, "customText": "2 3"},
        {"label": "两个零 [0,0,5]", "input": {"nums": [0, 0, 5]}, "customText": "0 0 5"},
        {"label": "负数 [-2,3,4]", "input": {"nums": [-2, 3, 4]}, "customText": "-2 3 4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
