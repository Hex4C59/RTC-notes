from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/918.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("        if (best < 0) return best;\n", "        if (false) return best; // 演示错法：删掉全负保护\n")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前元素 nums[i]"},
    {"type": "fill", "color": "green", "text": "绿底格：已扫描并计入 total 的元素"},
    {"type": "badge", "color": "purple", "text": "endingMax / endingMin：以 i 结尾的最大 / 最小子数组和"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "错法：删掉 if (best < 0) return best; 全负时 total - worst 会变成 0（空段）"},
    {"type": "badge", "color": "purple", "text": "best / worst：全程最大子数组和 / 最小子数组和"},
]

GENERATOR_JS = r"""
const nums = input.nums.map(Number);
const buggy = modeKey === 'buggy';
const frames = [];
const n = nums.length;

// 独立参考解：枚举所有起点 start 与长度 len（1 ≤ len ≤ n），沿环形累加
let refAns = -Infinity;
let refSeg = null;
for (let s = 0; s < n; s++) {
  let sum = 0;
  for (let len = 1; len <= n; len++) {
    sum += nums[(s + len - 1) % n];
    if (sum > refAns) { refAns = sum; refSeg = { s, len }; }
  }
}

let endingMax = nums[0], endingMin = nums[0], best = nums[0], worst = nums[0], total = nums[0];
let curIdx = 0;

const makeRows = (opt = {}) => {
  const cells = nums.map((v, i) => {
    let cls = '';
    if (i < curIdx) cls = 'dim';
    if (i === curIdx) cls = 'compare';
    if (opt.fullCircle) cls = 'answer';
    return { v, cls };
  });
  const ptrs = curIdx < n ? [{ idx: curIdx, label: `i=${curIdx}`, pos: 'top', color: 'orange' }] : [];
  // 环形连线图（SVG）：让「首尾相接」更直观
  return [{ label: '环形值', cells, pointers: ptrs, boxes: opt.box || [] }];
};

const ringGraph = (opt = {}) => {
  // 画一个环形排布的节点图，标出 current i 与最优解区间示意（简化：只画圆环和当前节点高亮）
  const cx = 260, cy = 120, R = 82;
  const nodes = nums.map((v, i) => {
    const ang = -Math.PI / 2 + (2 * Math.PI * i) / n;
    return {
      id: 'n' + i, x: Math.round(cx + R * Math.cos(ang)), y: Math.round(cy + R * Math.sin(ang)),
      label: String(v), sub: `i=${i}`,
      cls: i === curIdx ? 'compare' : (opt.allGreen ? 'answer' : ''),
    };
  });
  const edges = nums.map((_, i) => ({
    from: 'n' + i, to: 'n' + ((i + 1) % n), color: i === curIdx ? 'orange' : 'slate', width: 1.5, curve: 8,
  }));
  return { nodes, edges, width: 520, height: 240 };
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    graph: opt.useGraph ? ringGraph(opt) : undefined,
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  lines: [7, 8, 9, 10, 11],
  vars: { nums: '[' + nums.join(', ') + ']', endingMax: nums[0], endingMin: nums[0], best: nums[0], worst: nums[0], total: nums[0] },
  caption: `五个变量初值都设为 nums[0] = ${nums[0]}（同时记录普通最大和 best 与最小和 worst）`,
  title: '环形最大子数组和 = max(普通最大子数组和, 总和 − 最小子数组和)',
  text: '环形数组的连续子数组分两类：一类不跨过首尾接缝（就是普通子数组，最大和为 best）；另一类跨过接缝（首尾相连），它等于「整圈总和 total」减去「中间那段没被选中的普通连续子数组」。没选中的那段要让它尽量小，所以要同时维护最小子数组和 worst。唯一例外：如果所有数都是负数，total − worst 会变成 0（相当于一段都没选，中间全挖空了），题目禁止空子数组，所以必须有 best < 0 的保护。',
});

for (let i = 1; i < n; i++) {
  curIdx = i;
  const value = nums[i];
  const oldEndMax = endingMax, oldEndMin = endingMin;
  const nextEndMax = Math.max(value, oldEndMax + value);
  const nextEndMin = Math.min(value, oldEndMin + value);
  endingMax = nextEndMax; endingMin = nextEndMin;
  pushF({
    lines: [13, 14, 15],
    vars: { i, value, endingMax, endingMin, 说明: `max(${value}, ${oldEndMax}+${value}) / min(${value}, ${oldEndMin}+${value})` },
    caption: `i=${i} value=${value}：endingMax = max(${value}, ${oldEndMax}+${value}) = ${endingMax}，endingMin = min(${value}, ${oldEndMin}+${value}) = ${endingMin}`,
    title: `更新以 i=${i} 结尾的最大 / 最小连续和`,
    text: `对最大和：要么 value 自己重新开始一段（和为 ${value}），要么接在上一位置的最大和后面（和为 ${oldEndMax}+${value}=${oldEndMax + value}），取大得 ${endingMax}。对最小和同理取小：value=${value} 与 ${oldEndMin}+${value}=${oldEndMin + value} 中较小的是 ${endingMin}。`,
  });

  const oldBest = best, oldWorst = worst;
  best = Math.max(best, endingMax);
  worst = Math.min(worst, endingMin);
  total += value;
  pushF({
    lines: [16, 17, 18],
    vars: { best: `${oldBest}→${best}`, worst: `${oldWorst}→${worst}`, total },
    caption: `更新 best = ${best}、worst = ${worst}、total = ${total}`,
    title: `维护全局最大和 best、全局最小和 worst 与总和 total`,
    text: `到目前处理完前 ${i + 1} 个元素：普通最大子数组和 best = ${best}，普通最小子数组和 worst = ${worst}，元素总和 total = ${total}。若数组在这里收尾，跨接缝方案的候选值就是 total − worst = ${total - worst}。`,
  });
}

curIdx = n;
const nonNegBest = best >= 0;
pushF({
  lines: [20],
  vars: { best, total, worst, 'total - worst': total - worst, 分支判断: `best (${best}) < 0 为 ${best < 0}` },
  caption: `第 20 行判断 if (best < 0)：best = ${best}，条件${best < 0 ? '成立，直接返回 best（全负数保护）' : '不成立，继续算 total - worst'}`,
  title: best < 0 ? 'best < 0 成立：数组全为负数，禁止空段方案！' : 'best ≥ 0：至少存在非负元素，可以安全用 total − worst',
  text: best < 0
    ? `best = ${best} < 0 说明所有元素全为负数。此时最小子数组和 worst 就等于整圈总和 total（选满整圈时和最小），如果盲目算 total − worst = ${total - worst}，相当于一个数都不选（空子数组），而题目要求非空子数组，所以必须提前返回真实最大值 best = ${best}。` + (buggy ? '但错法把这一行保护删掉了！' : '')
    : `best = ${best} ≥ 0，数组中存在非负元素，跨接缝方案 total − worst = ${total} − ${worst} = ${total - worst} 对应非空合法子数组，可与普通最大和 ${best} 比较取大。`,
  tone: best < 0 ? (buggy ? 'warn' : 'info') : 'info',
});

let ans;
if (!buggy && best < 0) {
  ans = best;
  pushF({
    lines: [20],
    vars: { 返回值: ans },
    caption: `第 20 行 return best = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
    title: `返回全负数组的最大单元素 ${ans}`,
    text: `所有元素都是负数时，最优非空子数组就是挑最大的那一个元素，即 ${ans}。`,
    tone: 'success',
  });
} else {
  const wrapAns = total - worst;
  ans = Math.max(best, wrapAns);
  const wrong = buggy && ans !== refAns;
  pushF({
    lines: [21],
    vars: buggy ? { 错法返回: ans, 正确答案: refAns, best, 'total-worst': wrapAns } : { 普通最大best: best, 跨接缝候选: wrapAns, 返回值: ans },
    caption: `第 21 行 return max(${best}, ${total} - ${worst}) = max(${best}, ${wrapAns}) = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
    title: wrong
      ? `错法返回 ${ans}（空段 0 被当成合法子数组），正确答案是 ${refAns}`
      : `返回 max(${best}, ${wrapAns}) = ${ans}`,
    text: wrong
      ? `本例全为负数或 best < 0（全负元素），错法没做保护直接返回 max(best, total − worst) = max(${best}, ${wrapAns}) = ${ans}。total − worst = 0 对应的是「跨过接缝的那一段为空、中间整段被挖掉」，也就是空子数组！而题目不允许空段，真正最大的非空连续段和应为 ${refAns}。`
      : (buggy
        ? `本例 best = ${best} ≥ 0，说明数组里存在非负元素（全负保护本来也不会触发），删掉第 20 行对结果没有影响，所以错法与正确答案 ${refAns} 碰巧一致。试试 [-4] 或 [-5, -2, -8] 即可看到分歧。`
        : `两类候选取最大：不跨接缝的普通最大和 best = ${best}，跨接缝（整圈减去最小段）的候选 total − worst = ${wrapAns}，最终答案是 ${ans}。`),
    tone: wrong ? 'warn' : 'success',
  });
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 1 || parts.length > 14) throw new Error('请输入 1~14 个整数（空格分隔），便于动画逐格展示');
const nums = parts.map(p => {
  if (!/^-?\d+$/.test(p)) throw new Error('每个元素必须是整数：' + p);
  const v = Number(p);
  if (v < -30000 || v > 30000) throw new Error('元素需在 -30000 ~ 30000 之间：' + p);
  return v;
});
return { nums };
"""

SPEC = {
    "id": "918",
    "title": "力扣 918 环形子数组的最大和（最大和 + 最小和互补）",
    "input_label": "选环形数组 nums：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~14 个 -30000~30000 的整数，如 6 -7 4 2",
    "modes": [
        {"key": "main", "label": "与提交版一致：保留 if (best < 0) return best", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：无条件返回 max(best, total - worst)", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 [-4]（正 -4 错 0）", "input": {"nums": [-4]}, "customText": "-4"},
        {"label": "全负 [-5,-2,-8]（正 -2 错 0）", "input": {"nums": [-5, -2, -8]}, "customText": "-5 -2 -8"},
        {"label": "笔记自测 [6,-7,4,2]（碰巧一致：正错同 12）", "input": {"nums": [6, -7, 4, 2]}, "customText": "6 -7 4 2"},
        {"label": "笔记自测 [-3,0,-2]（正 0 错 0 碰巧）", "input": {"nums": [-3, 0, -2]}, "customText": "-3 0 -2"},
        {"label": "笔记自测 [1,2,3]（碰巧一致：正错同 6）", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "含 0 最小 [-4,0,-2]（正 0 错 0 碰巧）", "input": {"nums": [-4, 0, -2]}, "customText": "-4 0 -2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
