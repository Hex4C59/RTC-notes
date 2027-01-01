from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/416.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("for (int sum = target; sum >= value; --sum) {", "for (int sum = value; sum <= target; ++sum) {")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "橙底格：当前内层循环要更新的 possible[sum]"},
    {"type": "fill", "color": "active", "text": "蓝框格：递推来源 possible[sum − value]"},
    {"type": "fill", "color": "green", "text": "绿底格：possible[sum] = true（能凑出和 sum）"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "warn", "text": "错法：sum 从小到大正序遍历，刚写的 true 在同一张卡片内被反复读回（一张卡当多张用）"},
    {"type": "fill", "color": "green", "text": "绿底格：possible[sum] = true"},
    {"type": "badge", "color": "orange", "text": "橙底格：当前 sum 位置"},
]

GENERATOR_JS = r"""
const nums = input.nums.map(Number);
const buggy = modeKey === 'buggy';
const frames = [];

const total = nums.reduce((a, b) => a + b, 0);
const isOdd = total % 2 !== 0;
const target = Math.floor(total / 2);

// 独立参考解：回溯枚举每张卡片「分给左堆 / 分给右堆」
let refAns = false;
if (!isOdd) {
  const dfs = (idx, leftSum) => {
    if (leftSum > target) return;
    if (leftSum === target) { refAns = true; return; }
    if (idx === nums.length) return;
    dfs(idx + 1, leftSum + nums[idx]);
    dfs(idx + 1, leftSum);
  };
  dfs(0, 0);
}

const possible = new Array(target + 1).fill(false);
if (!isOdd) possible[0] = true;

const makeRows = (opt = {}) => {
  const nCells = nums.map((v, i) => ({ v, cls: i === opt.cardIdx ? 'compare' : (i < (opt.cardIdx ?? -1) ? 'dim' : '') }));
  const pCells = possible.map((ok, s) => {
    let cls = ok ? 'answer' : '';
    if (opt.srcSum === s) cls = 'active';
    if (s === opt.sumCur) cls = opt.bad ? 'warn' : 'compare';
    if (opt.ansMode) {
      if (s === target) cls = ok === refAns ? 'answer' : 'warn';
      else cls = ok ? 'dim' : '';
    }
    return { v: ok ? 'T' : 'F', cls };
  });
  const ptrs = [];
  if (opt.sumCur !== undefined && opt.sumCur !== null && opt.sumCur >= 0 && opt.sumCur <= target) {
    ptrs.push({ idx: opt.sumCur, label: `sum=${opt.sumCur}`, pos: 'top', color: 'orange' });
  }
  if (opt.srcSum !== undefined && opt.srcSum !== null && opt.srcSum !== opt.sumCur) {
    ptrs.push({ idx: opt.srcSum, label: `源${opt.srcSum}`, pos: 'bottom', color: 'blue' });
  }
  return [
    { label: '卡片', cells: nCells, pointers: [], boxes: [] },
    { label: `和0~${target}`, cells: pCells, pointers: ptrs, boxes: [] },
  ];
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  sumCur: -1,
  lines: [7, 8, 9, 10, 11].filter(l => !(isOdd && l === 9) && !(isOdd && l >= 10)),
  vars: { 总和: total, 奇偶: isOdd ? '奇数（第 8 行直接返回 false）' : `偶数，target = ${target}`, possible: isOdd ? '未创建（提前返回）' : `[0..${target}] 初始 false，possible[0] = true` },
  caption: isOdd ? `第 7–8 行：总和 ${total} 是奇数，不可能平分成两个整数和相等的子集，直接 return false` : `第 7–11 行：总和 ${total}，target = ${target}，possible 开 ${target + 1} 格且 possible[0] = true`,
  title: isOdd ? `总和为奇数 ${total}，直接排除` : `转化为 0/1 背包：能否从卡片里挑出若干张凑出 ${target}`,
  text: isOdd
    ? `总和为奇数时，无论怎么分，两堆的和也不可能相等，所以第 8 行提前返回 false，后面表格都不用建。`
    : `设总和为 total，若存在两堆和相等，则每堆和都必须是 target = total/2 = ${target}。问题变成「每个数字只能用一次，能否凑出 target」。possible[s] 表示用已处理过的卡片能否凑出和 s；初值只有 possible[0] = true（什么都不选就凑出 0）。`,
});

if (isOdd) {
  frames.push({
    rows: makeRows({ sumCur: -1 }),
    lines: [8],
    vars: { 返回值: false, target },
    caption: `第 8 行 return false · 答案JSON：false`,
    title: `返回 false（奇数总和无法平分）`,
    text: `总和 ${total} 是奇数，直接返回 false。这个例子在错法里同样在第 8 行提前返回，所以结果碰巧一致。`,
    tone: 'success',
  });
  return frames;
}

for (let idx = 0; idx < nums.length; idx++) {
  const value = nums[idx];
  const orderText = [];
  pushF({
    cardIdx: idx, sumCur: -1,
    lines: [12, 13],
    vars: { 当前卡片: value, 遍历方向: buggy ? `正序 sum = ${value} → ${target}（错！）` : `倒序 sum = ${target} → ${value}（保证同轮只读旧值）` },
    caption: `第 ${idx + 1} 张卡片 value = ${value}：${buggy ? '错法正序累加 sum++，新写的 true 会被同轮继续读到' : '倒序 sum--，保证读 possible[sum-value] 时它还是本轮之前的旧状态'}`,
    title: `处理数值为 ${value} 的卡片（第 ${idx + 1} 张）`,
    text: buggy
      ? `每张卡片物理上只有一张，本轮要么选它（给某个能凑出的和加上 ${value}），要么不选。正确做法倒序遍历 sum，这样写 possible[sum] 时，下一轮读到的来源格编号更小、还没被本轮改过。错法正序从 ${value} 涨到 ${target}，刚写的格马上就能当来源再写下一格，等于同一张卡片被用了好几次。`
      : `对卡片 ${value}，能更新的和是 sum ∈ [${value}, ${target}]。为了「每张卡最多用一次」，内层必须倒序从 ${target} 往下走到 ${value}。`,
    tone: buggy ? 'warn' : 'info',
  });

  const sumsSeq = [];
  if (buggy) {
    for (let s = value; s <= target; s++) sumsSeq.push(s);
  } else {
    for (let s = target; s >= value; s--) sumsSeq.push(s);
  }

  for (const sum of sumsSeq) {
    const oldVal = possible[sum];
    const src = sum - value;
    const srcVal = possible[src];
    const nextVal = oldVal || srcVal;
    const changed = nextVal !== oldVal;
    // 错法只在第一次因正序污染写出 true 时详细停一帧，其余快速略过以控制帧数
    const isPollute = buggy && !oldVal && srcVal && sum >= 2 * value;
    const shouldPush = !buggy || changed || sum === sumsSeq[sumsSeq.length - 1] || isPollute;

    possible[sum] = nextVal;
    if (shouldPush) {
      pushF({
        cardIdx: idx, sumCur: sum, srcSum: src, bad: buggy && isPollute,
        lines: [14],
        vars: {
          value, sum,
          ['旧 possible[' + sum + ']']: oldVal,
          ['来源 possible[' + src + ']']: srcVal,
          新值: nextVal,
          ...(buggy && isPollute ? { 同卡重复警告: `sum=${src} 刚在本轮被这张卡写为 true，现在又被 ${sum} 读走` } : {}),
        },
        caption: `possible[${sum}] = possible[${sum}] || possible[${src}] = ${oldVal} || ${srcVal} = ${nextVal}` + (buggy && isPollute ? '（同一张卡被重复累加！）' : ''),
        title: buggy && isPollute
          ? `错法正序污染：sum=${sum} 读到了本轮刚改写的 possible[${src}]`
          : `更新 possible[${sum}] = ${nextVal}`,
        text: buggy && isPollute
          ? `注意 possible[${src}] 在「本轮开始」之前其实是 false（本卡 value=${value}，${src} 是本轮内刚被这张卡写成的 true）。正序遍历让它在同一张卡片内被读了第二次：sum=${sum} = src(${src}) + value(${value})。一张卡片只有一张，却被连续累加了多次，把本来凑不出的和写成了 true。`
          : (nextVal
            ? `possible[${sum}] 为 true：要么原本就是 true（${oldVal}），要么来源 possible[${src}] = ${srcVal} 为 true，加上当前这张 ${value} 正好凑出 ${sum}。`
            : `possible[${src}] = false 且原 possible[${sum}] = false，两边都不支持，possible[${sum}] 保持 false。`),
        tone: buggy && isPollute ? 'warn' : 'info',
      });
    }
  }
}

const ans = possible[target];
const wrong = buggy && ans !== refAns;
pushF({
  ansMode: true, sumCur: target,
  lines: [17],
  vars: buggy ? { 错法返回: ans, 正确答案: refAns, 是否一致: wrong ? '否' : '碰巧一致' } : { 返回: ans, target },
  caption: `第 17 行 return possible[${target}] = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 true，但正确答案是 false` : `返回 possible[${target}] = ${ans}`,
  text: wrong
    ? `卡片 [${nums.join(', ')}] 的总和为 ${total}，target = ${target}，但没有任何一组卡片之和等于 ${target}。错法正序遍历把同一张卡片重复累加，硬凑出了一个不存在的组合（典型如 [1,2,5] 用一张 1 和一张 2 硬凑出了 4 = target）。`
    : (buggy
      ? `虽然错法正序遍历会重复用卡，但本组卡片在错法下求出的 possible[${target}] 恰好也是 ${ans}（例如本来就真能凑出 target，或目标足够大没被虚假和覆盖）。试试 [1,2,5] 可看到 false 被误判成 true。`
      : `倒序 0/1 背包严格保证每张卡最多用一次，possible[${target}] = ${ans} 与是否存在平分方案完全一致。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 1 || parts.length > 10) throw new Error('请输入 1~10 个正整数（空格分隔），便于动画展示');
const nums = parts.map(p => {
  if (!/^\d+$/.test(p)) throw new Error('每个元素必须是正整数：' + p);
  const v = Number(p);
  if (v < 1 || v > 20) throw new Error('每个卡片数值需在 1~20 之间（使 target 不太大）：' + p);
  return v;
});
const total = nums.reduce((a, b) => a + b, 0);
if (total > 60) throw new Error('数组总和请不超过 60（当前 ' + total + '），以便格子完整展示');
return { nums };
"""

SPEC = {
    "id": "416",
    "title": "力扣 416 分割等和子集（0/1 背包倒序遍历）",
    "input_label": "选卡片数组 nums：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~10 个 1~20 的正整数且总和≤60，如 1 2 5",
    "modes": [
        {"key": "main", "label": "与提交版一致：内层倒序 sum = target → value", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：内层正序 sum = value → target", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 [1,2,5]（正 false 错 true）", "input": {"nums": [1, 2, 5]}, "customText": "1 2 5"},
        {"label": "正序也能造假 [2,2,3,5]（正 false 错 true）", "input": {"nums": [2, 2, 3, 5]}, "customText": "2 2 3 5"},
        {"label": "笔记自测 [1,2,3]（碰巧一致：正错同 true）", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "官方例 [1,5,11,5]（碰巧一致：正错同 true）", "input": {"nums": [1, 5, 11, 5]}, "customText": "1 5 11 5"},
        {"label": "奇数和 [1] 总和1（碰巧一致：正错同 false）", "input": {"nums": [1]}, "customText": "1"},
        {"label": "奇数和 [2,3,6] 总和11（碰巧一致：正错同 false）", "input": {"nums": [2, 3, 6]}, "customText": "2 3 6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
