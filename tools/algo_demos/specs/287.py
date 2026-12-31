from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/287.hpp").read_text(encoding="utf-8").strip()
# 在原 do...while 退出时（即 slow == fast 第一次相遇时）立即返回 slow，严格对应笔记错法
CODE_BUGGY = CODE_MAIN.replace(
    "        } while (slow != fast);",
    "        } while (slow != fast); return slow; // 错法：第一次相遇就返回 slow"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "return slow; // 错法" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "slow：每轮沿箭头跳 1 次（蓝徽章）"},
    {"type": "badge", "color": "orange", "text": "fast：每轮沿箭头跳 2 次（橙徽章）"},
    {"type": "badge", "color": "green", "text": "finder：第二阶段从 0 出发同步找入口（绿徽章）"},
    {"type": "outline", "color": "blue", "text": "节点圆角框：下标 i，框内大数字是格中值 nums[i]，下方标注下标"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "slow（每轮跳 1 步）"},
    {"type": "badge", "color": "orange", "text": "fast（每轮跳 2 步）"},
    {"type": "fill", "color": "rose", "text": "红底节点：第一次相遇的非入口节点（错法把它当成重复值返回）"},
]

GENERATOR_JS = r"""
const nums = input.slice();
const m = nums.length; // n + 1 个格子，下标 0..n，格值 1..n
const n = m - 1;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：找唯一重复值（出现次数 > 1 的那个）
let dupValue = -1;
for (let i = 0; i < m; i++) {
  let cnt = 0;
  for (let j = 0; j < m; j++) if (nums[j] === nums[i]) cnt++;
  if (cnt > 1) { dupValue = nums[i]; break; }
}

const idOf = i => 'node' + i;
let slow = 0, fast = 0, finder = -1, phase = 1;
let lastSlowFrom = -1, lastFastMid = -1, lastFastFrom = -1, lastFinderFrom = -1;
let meetRound = 0, phase2Step = 0;

const buildGraph = (opt = {}) => {
  const stepX = m <= 8 ? 98 : 82;
  const W = Math.max(620, m * stepX + 60);
  const H = 300;
  const baseY = 150;
  const nodes = [];
  const edges = [];

  for (let i = 0; i < m; i++) {
    const j = nums[i];
    const selfLoop = i === j;
    const isSlowEdge = lastSlowFrom === i;
    const isFastEdge = lastFastFrom === i;
    const isFinderEdge = lastFinderFrom === i;
    let color = 'slate', width = 1.4;
    if (isSlowEdge || isFinderEdge || isFastEdge) {
      color = isFinderEdge ? 'green' : (isFastEdge && !isSlowEdge ? 'orange' : 'blue');
      width = 2.4;
    }
    const d = Math.abs(j - i);
    if (selfLoop) {
      edges.push({ from: idOf(i), to: idOf(j), color, width });
    } else if (j > i) {
      // 向前跳（下标 i -> 更大下标 j）：统一从顶端出发走上弧，curve<0 在 dx>0 时向上弯
      edges.push({ from: idOf(i), to: idOf(j), fromPort: 'top', toPort: 'top', curve: -(26 + d * 12), color, width });
    } else {
      // 向后跳（下标 i -> 更小下标 j）：统一从底端出发走下弧，dx<0 时 curve<0 向下弯
      edges.push({ from: idOf(i), to: idOf(j), fromPort: 'bottom', toPort: 'bottom', curve: -(18 + d * 6), color, width });
    }
  }

  for (let i = 0; i < m; i++) {
    let cls = '';
    if (opt.meetNode !== undefined && i === opt.meetNode) cls = opt.meetCls || 'answer';
    else if (i === slow && i === fast) cls = 'compare';
    else if (i === slow || i === finder) cls = 'active';
    else if (i === fast) cls = 'compare';
    const badges = [];
    if (phase >= 1 && slow === i) badges.push({ text: 'slow', color: 'blue', pos: 'bottom' });
    if (phase >= 1 && fast === i) badges.push({ text: 'fast', color: 'orange', pos: 'bottom' });
    if (phase === 2 && finder === i) badges.push({ text: 'finder', color: 'green', pos: 'bottom' });
    nodes.push({
      id: idOf(i),
      x: 52 + i * stepX,
      y: baseY,
      w: 56,
      h: 46,
      label: String(nums[i]),
      sub: '下标' + i,
      cls,
      badges
    });
  }
  return { width: W, height: H, nodes, edges };
};

const buildRows = () => {
  const idxCells = [];
  const valCells = [];
  for (let i = 0; i < m; i++) {
    let icls = '';
    if (i === slow || i === fast || (phase === 2 && i === finder)) icls = 'compare';
    idxCells.push({ v: i, cls: icls });
    valCells.push({ v: nums[i], cls: icls });
  }
  const ptrs = [];
  if (slow >= 0 && slow < m) ptrs.push({ idx: slow, label: 'slow', pos: 'top', color: 'blue' });
  if (fast >= 0 && fast < m && fast !== slow) ptrs.push({ idx: fast, label: 'fast', pos: 'bottom', color: 'orange' });
  if (phase === 2 && finder >= 0 && finder < m) ptrs.push({ idx: finder, label: 'finder', pos: 'bottom', color: 'green' });
  return [
    { label: '下标', cells: idxCells, pointers: ptrs, boxes: [] },
    { label: '数值', cells: valCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows(),
  graph: buildGraph({}),
  lines: [7, 8],
  vars: { slow, fast, 起点: '下标 0' },
  caption: '把下标当位置、格里的值 nums[i] 当下一站的地址：箭头图从 i 指向 nums[i]，slow 与 fast 都从 0 出发',
  title: '第 7–8 行：值即地址，构造隐式箭头图',
  text: `每个下标 i 画一个箭头指向 nums[i]，每个下标恰好有 1 条出边（出度为 1），所以从 0 出发一直跳一定会在有限步内进入环。下方框里大数字是 nums[i]，小字「下标 i」是这个格的位置编号；同一格上的箭头来源如果有两条，来源格写的值就都是那个下标。`,
  tone: 'info'
});

let guard = 0;
while (guard++ < 40) {
  const sFrom = slow, fFrom = fast;
  const sNext = nums[slow];
  const fMid = nums[fast];
  const fNext = nums[fMid];
  slow = sNext;
  lastSlowFrom = sFrom; lastFinderFrom = -1; lastFastFrom = -1; lastFastMid = -1;

  frames.push({
    rows: buildRows(),
    graph: buildGraph({}),
    line: 9,
    vars: { 第几轮: guard, slow: `${sFrom}→${slow}`, fast: `仍在 ${fast}` },
    caption: `第 ${guard} 轮前半步（第 9 行）：slow = nums[${sFrom}] = ${slow}（慢者跳 1 格）`,
    title: `slow 走一步：${sFrom} → ${slow}`,
    text: `慢指针读取当前下标 ${sFrom} 格里的值 ${nums[sFrom]}，把它当作下一站下标，于是 slow 从 ${sFrom} 移到 ${slow}。`,
    tone: 'info'
  });

  fast = fNext;
  lastFastFrom = fFrom; lastFastMid = fMid;

  frames.push({
    rows: buildRows(),
    graph: buildGraph({}),
    lines: [10, 11],
    vars: {
      第几轮: guard,
      slow,
      'fast路径': `${fFrom}→${fMid}→${fNext}`,
      fast,
      'slow==fast?': slow === fast ? '是（相遇）' : '否'
    },
    caption: `第 10 行：fast = nums[nums[${fFrom}]] = nums[${fMid}] = ${fast}（快者跳 2 格，途经 ${fMid}）→ 判断第 11 行 slow(${slow}) ${slow === fast ? '==' : '!='} fast(${fast})`,
    title: slow === fast
      ? `第 ${guard} 轮两人在下标 ${slow} 第一次相遇！`
      : `fast 跳两步到 ${fast}（${fFrom}→${fMid}→${fNext}），尚未相遇`,
    text: slow === fast
      ? `注意「途中经过不算」，必须同一轮结束后落点相同才算相遇。这一轮结束 slow 和 fast 都落在下标 ${slow}，第 11 行 while 条件 slow != fast 为假，跳出第一阶段循环。第一次相遇位置只是环里的某个点，不一定是环入口！`
      : `fast 先跳到 nums[${fFrom}] = ${fMid}，再以 ${fMid} 为下标读 nums[${fMid}] = ${fNext}，所以 fast 落在 ${fNext}。当前 slow=${slow}、fast=${fast} 不相等，继续下一轮 do-while。`,
    tone: slow === fast ? 'success' : 'info'
  });

  if (slow === fast) { meetRound = guard; break; }
}

if (buggy) {
  frames.push({
    rows: buildRows(),
    graph: buildGraph({ meetNode: slow, meetCls: 'warn' }),
    line: 11,
    vars: { 错法返回: slow, 首次相遇轮数: meetRound, 正确重复数: dupValue },
    caption: `错法在第一次相遇点下标 ${slow} 就直接 return slow → 返回数值 ${slow} · 答案JSON：${slow}`,
    title: slow === dupValue ? `错法碰巧答对：返回 ${slow}` : `错法返回了相遇格的下标 ${slow}（正确重复数是 ${dupValue}）`,
    text: slow === dupValue
      ? `本例第一次相遇的位置下标恰好等于重复值 ${dupValue}（比如重复数自己指向自己的自环入口），所以错法本例返回 ${slow} 碰巧正确。`
      : `第一次相遇只说明快慢指针在环里撞上了，相遇下标 ${slow} 是环上的普通位置（它上面的格子值是 ${nums[slow]}），并不代表 ${slow} 这个数值重复。错法没有执行第二阶段找入口，直接把相遇点下标 ${slow} 返回了；真正的重复值（环入口下标）是 ${dupValue}。`,
    tone: slow === dupValue ? 'success' : 'warn'
  });
  return frames;
}

phase = 2;
finder = 0;
lastSlowFrom = -1; lastFastFrom = -1; lastFinderFrom = -1;

frames.push({
  rows: buildRows(),
  graph: buildGraph({ meetNode: slow, meetCls: 'compare' }),
  line: 12,
  vars: { finder, slow: `留在相遇点 ${slow}` },
  caption: `第二阶段开始：finder = 0（回起点），slow 留在第一次相遇点 ${slow}，两人接下来每轮都只跳 1 步`,
  title: '第 12 行：派 finder 从 0 出发，与 slow 同速找入口',
  text: `第一次相遇点与环入口的距离，恰好等于起点 0 到环入口的距离（模环长意义下）。让一个人从 0、另一个从相遇格出发，每次各跳一格，他们第一次再相遇的位置就是环入口——而入口有两条来源不同的入边，恰好对应两个相等的数组元素值（重复数）。`,
  tone: 'info'
});

let guard2 = 0;
while (finder !== slow && guard2++ < 40) {
  const fFrom = finder, sFrom = slow;
  finder = nums[finder];
  slow = nums[slow];
  lastFinderFrom = fFrom;
  lastSlowFrom = sFrom;
  lastFastFrom = -1;
  phase2Step++;

  frames.push({
    rows: buildRows(),
    graph: buildGraph({}),
    lines: [13, 14, 15],
    vars: { 第几步: phase2Step, finder: `${fFrom}→${finder}`, slow: `${sFrom}→${slow}`, 是否相等: finder === slow ? '相等' : '不等' },
    caption: `各跳 1 步：finder ${fFrom}→${finder}，slow ${sFrom}→${slow} → ${finder === slow ? '两者相等，即将退出 while' : '尚未相等，继续'}`,
    title: `第二阶段第 ${phase2Step} 步：finder=${finder}，slow=${slow}`,
    text: finder === slow
      ? `两人现在同时落在下标 ${finder}。在这之前 finder 还在从起点过来的直路上（或环外段），不会提前和 slow 撞上，因此这个第一次重合点正是环的入口。`
      : `finder 从 ${fFrom} 跳到 ${finder}，slow 从 ${sFrom} 跳到 ${slow}，还不相等，继续循环（环有限长，两步数差为整圈，必在入口相遇）。`,
    tone: finder === slow ? 'success' : 'info'
  });
}

frames.push({
  rows: buildRows(),
  graph: buildGraph({ meetNode: finder, meetCls: 'answer' }),
  line: 17,
  vars: { finder, 返回值: finder, 暴力核对重复值: dupValue },
  caption: `finder == slow == ${finder}，第 17 行返回环入口下标（也就是重复数字的值）${finder} · 答案JSON：${finder}`,
  title: `找到重复值 ${finder}：入口下标即答案`,
  text: `环入口下标是 ${finder}。从直路进来的那条边和环内绕回的边都落在入口 ${finder}，它们各自出发的格子（以及所有写着 ${finder} 的格子）为：下标 ${(() => { const src = []; for (let i = 0; i < m; i++) if (nums[i] === finder) src.push(i); return src.join(', '); })()}——这些格子里写的值都是 ${finder}，所以 ${finder} 这个数值必然重复。全程只改了 slow、fast、finder 三个整数变量，没有修改原数组，也没有开额外容器。`,
  tone: 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (parts.length < 2 || parts.length > 9) throw new Error('请输入 2~9 个整数（对应 n+1 个格子，n 为 1~8）');
const nums = parts.map(s => Number(s));
const n = nums.length - 1;
if (nums.some((v, i) => !/^\d+$/.test(parts[i]) || v < 1 || v > n)) throw new Error(`每个数字必须在 1~${n} 之间（保证值可作合法下标）`);
const cnt = {};
nums.forEach(v => { cnt[v] = (cnt[v] || 0) + 1; });
const dupKinds = Object.keys(cnt).filter(k => cnt[k] > 1);
if (dupKinds.length !== 1) throw new Error('按题面要求，数组里需恰好只有一种数字出现超过一次');
return nums;
"""

SPEC = {
    "id": "287",
    "title": "力扣 287 寻找重复数（值作下标的箭头图与快慢环检测）",
    "input_label": "选 n+1 格数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 1 3 4 2 2（值在 1~n 间且只有一种数重复，2~9 格）",
    "modes": [
        {"key": "main", "label": "与提交版一致：两阶段 Floyd 找入口", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：第一次相遇就 return slow", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "官方例1 [1,3,4,2,2]（正 2 错相遇点 4）", "input": [1, 3, 4, 2, 2], "customText": "1 3 4 2 2"},
        {"label": "官方例2 [3,1,3,4,2]（正 3 错 2）", "input": [3, 1, 3, 4, 2], "customText": "3 1 3 4 2"},
        {"label": "最短自环 [1,1]（正 1，错碰巧 1）", "input": [1, 1], "customText": "1 1"},
        {"label": "全部相同 [3,3,3,3,3]（正 3，错碰巧 3）", "input": [3, 3, 3, 3, 3], "customText": "3 3 3 3 3"},
        {"label": "较长环 [2,3,1,2]（正 2 错 3）", "input": [2, 3, 1, 2], "customText": "2 3 1 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
