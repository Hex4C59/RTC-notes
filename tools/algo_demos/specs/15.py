from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/15.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (nums[first] > 0) break;", "if (nums[first] >= 0) break;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "if (nums[first] >= 0) break;" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "badge", "color": "purple", "text": "紫徽章 first：固定的第一项"},
    {"type": "badge", "color": "blue", "text": "蓝徽章 left / 橙徽章 right：剩余区间两端"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮参与求和的三个位置"},
    {"type": "fill", "color": "green", "text": "绿底格 / 已找到行：刚收入答案的一组三元组"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "purple", "text": "紫徽章 first：固定的第一项"},
    {"type": "fill", "color": "rose", "text": "红底格：被错法 >= 0 条件提前剪掉的首项位置"},
    {"type": "fill", "color": "green", "text": "绿底格 / 已找到行：已收集到的三元组"},
]

GENERATOR_JS = r"""
const a = input.slice().sort((x, y) => x - y);
const n = a.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：枚举原输入 i<j<k，按数值组合去重
const refThreeSum = () => {
  const seen = new Set();
  for (let i = 0; i < input.length; i++) {
    for (let j = i + 1; j < input.length; j++) {
      for (let k = j + 1; k < input.length; k++) {
        if (input[i] + input[j] + input[k] === 0) {
          const tri = [input[i], input[j], input[k]].sort((x, y) => x - y);
          seen.add(JSON.stringify(tri));
        }
      }
    }
  }
  return Array.from(seen).map(s => JSON.parse(s)).sort((x, y) => x[0] - y[0] || x[1] - y[1] || x[2] - y[2]);
};
const refAns = refThreeSum();
const canonical = arr => arr.map(t => JSON.stringify(t)).sort().join('|');

let triples = [];
let first = -1, left = -1, right = -1;

const buildRows = (opt = {}) => {
  const nCells = a.map((v, k) => {
    let cls = '';
    if (opt.prunedFirst !== undefined && k === opt.prunedFirst) cls = 'warn';
    else if (first >= 0 && k < first) cls = 'dim';
    if (k === left || k === right) cls = 'compare';
    if (k === first) cls = 'active';
    if (opt.hitIndices && (k === opt.hitIndices[0] || k === opt.hitIndices[1])) cls = 'answer';
    return { v, cls };
  });
  const pointers = [];
  if (first >= 0 && first < n) pointers.push({ idx: first, label: 'first', pos: 'top', color: 'purple' });
  if (left >= 0 && left < n && !(opt.hideLR)) pointers.push({ idx: left, label: 'left', pos: 'bottom', color: 'blue' });
  if (right >= 0 && right < n && !(opt.hideLR)) pointers.push({ idx: right, label: 'right', pos: 'bottom', color: 'orange' });
  const boxes = (!opt.hideLR && left >= 0 && right < n && left <= right) ? [{ from: left, to: right, color: 'blue', style: 'dashed' }] : [];
  const tCells = triples.length
    ? triples.map((t, ti) => ({ v: `[${t.join(',')}]`, cls: (opt.newIdx !== undefined && ti === opt.newIdx) ? 'answer' : '', hideIndex: true }))
    : [{ v: '暂无', cls: 'placeholder', hideIndex: true }];
  return [
    { label: 'nums', cells: nCells, pointers, boxes },
    { label: '已找到', cells: tCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({ hideLR: true }),
  line: 8,
  vars: { n, 排序前: input.join(', '), 排序后: a.join(', ') },
  caption: `第 8 行 sort 把数组从小到大排好：${a.join('  ')}（允许改次序，因为返回的是数值组合）`,
  title: '第 8 行：先排序，再利用有序性双指针与去重',
  text: `排序不会丢掉任何解，因为题目只要数值三元组、不关心下标。排序后重复数字相邻，既能跳过相同首项，也能在命中后整段跳过相同左右值。`,
  tone: 'info'
});

let brokeAtFirst = false;
for (first = 0; first + 2 < n; first++) {
  frames.push({
    rows: buildRows({ hideLR: true }),
    line: 11,
    vars: { first, 首项值: a[first] },
    caption: `外层循环第 ${first + 1} 个位置：first = ${first}，固定首项值 ${a[first]}，后面还需凑出和为 ${-a[first]} 的两个数`,
    title: `固定首项 first = ${first}（值 ${a[first]}）`,
    text: `第 11 行条件 first + 2 < n 保证 first 右边至少还有两个不同位置。首项固定后，问题就转化成在右侧有序子数组里找两数之和等于 ${-a[first]}（也就是三数之和为 0）。`,
    tone: 'info'
  });

  if (first > 0 && a[first] === a[first - 1]) {
    frames.push({
      rows: buildRows({ hideLR: true }),
      line: 12,
      vars: { first, 首项值: a[first], 上一首项值: a[first - 1] },
      caption: `nums[${first}] = ${a[first]} 与 nums[${first - 1}] 相同 → continue 跳过这个重复首项`,
      title: `第 12 行去重：首项 ${a[first]} 已处理过`,
      text: `第一个值相同的 ${a[first]} 在第一次出现时，右边可用的候选伙伴最全，已经把所有含「一个 ${a[first]} 的最小三元组」找齐了。再拿后面这个重复的 ${a[first]} 当首项，只会重复产出同一组数值组合。`,
      tone: 'info'
    });
    continue;
  }

  const shouldBreak = buggy ? (a[first] >= 0) : (a[first] > 0);
  if (shouldBreak) {
    brokeAtFirst = true;
    const wrongPrune = buggy && a[first] === 0;
    frames.push({
      rows: buildRows({ hideLR: true, prunedFirst: wrongPrune ? first : undefined }),
      line: 13,
      vars: { first, 首项值: a[first], 当前写法判断: wrongPrune ? 'nums[first] >= 0 成立' : (buggy ? 'nums[first] >= 0 成立' : 'nums[first] > 0 成立') },
      caption: wrongPrune
        ? `错法第 13 行 nums[${first}] = 0 >= 0 成立 → 提前 break！`
        : `第 13 行 nums[${first}] = ${a[first]} > 0 成立：后面所有首项都更大，不可能凑出和为 0`,
      title: wrongPrune ? `错法把首项 0 也剪掉了！` : `首项 ${a[first]} > 0，提前结束外层循环`,
      text: wrongPrune
        ? `正解写的是 > 0：首项等于 0 时，若后面还有两个 0（[0,0,0]），三数之和正好为 0，仍要进入内层查找。错法把条件改成 >= 0，首项为 0 就直接 break，把 [0,0,0] 这组答案漏掉了。`
        : `数组已经升序排列，当前首项已经大于 0，后面的首项只会更大或相等。三个正数相加不可能等于 0，所以第 13 行直接 break 节省剩余所有检查。`,
      tone: wrongPrune ? 'warn' : 'info'
    });
    break;
  }

  left = first + 1;
  right = n - 1;
  frames.push({
    rows: buildRows(),
    lines: [14, 15],
    vars: { first, left, right },
    caption: `在首项右侧的 [${left}, ${right}] 区间两端放置 left 和 right`,
    title: `第 14–15 行：内层左右指针初始化`,
    text: `left 从 first + 1 = ${left} 起步（保证三个下标互不相同，数组里的同一个位置不会被重复使用），right 从末尾 ${right} 起步。`,
    tone: 'info'
  });

  let innerGuard = 0;
  while (left < right && innerGuard++ < 40) {
    const oldL = left, oldR = right;
    const sum = a[first] + a[left] + a[right];
    if (sum < 0) {
      left++;
      frames.push({
        rows: buildRows(),
        lines: [17, 18, 19],
        vars: { first, 原left: oldL, left, right, sum },
        caption: `sum = ${a[first]} + ${a[oldL]} + ${a[oldR]} = ${sum} < 0 → ++left（left: ${oldL} → ${left}）`,
        title: `总和 ${sum} 偏小：左端右移一格`,
        text: `当前三项 ${a[first]}, ${a[oldL]}, ${a[oldR]} 相加为 ${sum} < 0。right 已是剩余区间里最大的值，连它配 nums[${oldL}] 都嫌小，说明 nums[${oldL}] 配剩余任何数都太小，只能把左端 ++left 换更大的数试试。`,
        tone: 'info'
      });
    } else if (sum > 0) {
      right--;
      frames.push({
        rows: buildRows(),
        lines: [17, 20, 21],
        vars: { first, left, 原right: oldR, right, sum },
        caption: `sum = ${a[first]} + ${a[oldL]} + ${a[oldR]} = ${sum} > 0 → --right（right: ${oldR} → ${right}）`,
        title: `总和 ${sum} 偏大：右端左移一格`,
        text: `三项相加为 ${sum} > 0。left 已是剩余区间里最小的值，配最大的 nums[${oldR}] 都嫌大，说明 nums[${oldR}] 不可能再和区间内任何左值配成 0，执行 --right 换更小的右值。`,
        tone: 'info'
      });
    } else {
      const middle = a[left];
      const last = a[right];
      const lBefore = left, rBefore = right;
      triples.push([a[first], middle, last]);
      frames.push({
        rows: buildRows({ newIdx: triples.length - 1, hitIndices: [left, right] }),
        lines: [22, 23, 24, 25],
        vars: { first, left, right, middle, last, 当前组数: triples.length },
        caption: `三数之和为 0！收下三元组 [${a[first]}, ${middle}, ${last}]（存的是数值本身）`,
        title: `命中第 ${triples.length} 组：[${a[first]}, ${middle}, ${last}]`,
        text: `第 23–25 行先用 middle 和 last 记住当前左右两端的值，再把数值三元组 push_back 进 triples。存下这两个值是为了接下来跳过左右两侧的相同副本。`,
        tone: 'success'
      });

      let skipL = 0;
      while (left < right && a[left] === middle) { left++; skipL++; }
      if (skipL > 0) {
        frames.push({
          rows: buildRows(),
          lines: [26, 27],
          vars: { 跳过左值: middle, 跳过格数: skipL, 新left: left, right },
          caption: `左端连续跳过 ${skipL} 个值同为 ${middle} 的位置：left 从 ${lBefore} 移到 ${left}`,
          title: `左端跳过同值副本：left 移到 ${left}`,
          text: `左端值仍然是 ${middle} 的话，配同样的右值 ${last} 只会得到重复三元组。第 26–27 行把左边所有等于 ${middle} 的位置一次性移过（始终守住 left < right，不会越过右端）。`,
          tone: 'info'
        });
      }
      let skipR = 0;
      while (left < right && a[right] === last) { right--; skipR++; }
      if (skipR > 0) {
        frames.push({
          rows: buildRows(),
          lines: [28, 29],
          vars: { 跳过右值: last, 跳过格数: skipR, left, 新right: right },
          caption: `右端连续跳过 ${skipR} 个值同为 ${last} 的位置：right 从 ${rBefore} 退到 ${right}`,
          title: `右端跳过同值副本：right 退到 ${right}`,
          text: `同理把右端所有等于 ${last} 的副本移过（while 条件里 left < right 防止两端交叉重叠）。这样同一组数值不会因重复下标被收集第二次。`,
          tone: 'info'
        });
      }
    }
  }
}

const same = canonical(triples) === canonical(refAns);
frames.push({
  rows: buildRows({ hideLR: true }),
  line: 33,
  vars: { 返回三元组: JSON.stringify(triples), 正确解: JSON.stringify(refAns) },
  caption: `第 33 行返回 triples（共 ${triples.length} 组）${!same ? `；正确解应为 ${JSON.stringify(refAns)}` : ''} · 答案JSON：${JSON.stringify(triples)}`,
  title: buggy && !same ? `错法漏掉了组合，返回 ${JSON.stringify(triples)}` : `返回全部不重复三元组（共 ${triples.length} 组）`,
  text: buggy && !same
    ? `错法在第 13 行遇到首项为 0 就 break，把最小值恰好为 0 的合法组合漏掉了。本题完整答案应为 ${JSON.stringify(refAns)}。`
    : (buggy
        ? `本例错法漏掉的是首项值为 0 的 [0,0,0] 类组合；当前输入不含这类组合，所以错法返回的 ${JSON.stringify(triples)} 与正解一致。`
        : `首项去重（第 12 行）保证同一个最小值不重复起头，命中后跳过两端同值（第 26–29 行）保证同一组合只收一次，同时保留了数组里真实的重复元素副本（如两个 -1）。`),
  tone: (buggy && !same) ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 3 || parts.length > 10) throw new Error('请输入 3~10 个整数（方便观察排序与去重）');
const nums = parts.map(s => Number(s));
if (nums.some((v, i) => !/^-?\d+$/.test(parts[i]) || v < -100 || v > 100)) throw new Error('每个整数需在 -100~100 之间');
return nums;
"""

SPEC = {
    "id": "15",
    "title": "力扣 15 三数之和（排序固定首项与双端去重）",
    "input_label": "选整数数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 -1 0 1 2 -1 -4 或 0 0 0（3~10 个 -100~100 整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：首项 > 0 才剪枝", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：首项 >= 0 就 break", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记反例 [0,0,0]（正 [[0,0,0]] 错 []）", "input": [0, 0, 0], "customText": "0 0 0"},
        {"label": "首项 0 被剪 [-1,0,0,0,1]（漏 [0,0,0]）", "input": [-1, 0, 0, 0, 1], "customText": "-1 0 0 0 1"},
        {"label": "官方例1 [-1,0,1,2,-1,-4]（正 2 组）", "input": [-1, 0, 1, 2, -1, -4], "customText": "-1 0 1 2 -1 -4"},
        {"label": "副本只留一组 [-2,0,0,2,2]（正 1 组）", "input": [-2, 0, 0, 2, 2], "customText": "-2 0 0 2 2"},
        {"label": "全正剪枝 [1,2,3]（正 []）", "input": [1, 2, 3], "customText": "1 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
