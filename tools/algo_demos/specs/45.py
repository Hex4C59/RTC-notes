from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/45.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    """        int goal = static_cast<int>(nums.size()) - 1;
        int end = 0;
        int farthest = 0;
        int jumps = 0;
        for (int i = 0; i < goal; ++i) {
            farthest = std::max(farthest, i + nums[i]);
            if (i == end) {
                ++jumps;
                end = farthest;
            }
        }
        return jumps;""",
    """        int goal = static_cast<int>(nums.size()) - 1;
        int end = 0;
        int farthest = 0;
        int jumps = 0;
        int pos = 0;
        while (pos < goal && nums[pos] > 0) {
            pos = std::min(goal, pos + nums[pos]);
            ++jumps;
            end = pos;
            farthest = std::max(farthest, pos);
        }
        return pos >= goal ? jumps : -1;"""
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "pos = std::min(goal, pos + nums[pos]);" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "green", "text": "绿虚线框：当前跳数层能覆盖到的最远范围 [0, farthest]"},
    {"type": "fill", "color": "blue", "text": "蓝底格：本层（上一层 end 之内）正在逐个检查起跳点 i"},
    {"type": "badge", "color": "orange", "text": "橙徽章 end：本层右边界，扫到 i == end 才确定下一层并 jumps+1"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：贪心直接落脚的位置 pos = pos + nums[pos]"},
    {"type": "fill", "color": "rose", "text": "红底格：贪心落在步数为 0 的格子导致原地卡死，或偏离最优路径"},
]

GENERATOR_JS = r"""
const nums = input.slice();
const n = nums.length;
const goal = n - 1;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立 BFS 最短跳数参考解（同时给出一条最短路线落点序列）
const dist = Array(n).fill(-1);
const parent = Array(n).fill(-1);
dist[0] = 0;
const q = [0];
while (q.length) {
  const u = q.shift();
  if (u === goal) break;
  for (let v = u + 1; v <= Math.min(goal, u + nums[u]); v++) {
    if (dist[v] === -1) { dist[v] = dist[u] + 1; parent[v] = u; q.push(v); }
  }
}
const brute = dist[goal];
const bestPath = [];
for (let x = goal; x !== -1; x = parent[x]) bestPath.unshift(x);

const mainLayerRanges = [];
if (!buggy) {
  let s = 0, e = 0, f = 0;
  for (let i = 0; i < goal; i++) {
    f = Math.max(f, i + nums[i]);
    if (i === e) { mainLayerRanges.push({ from: s, to: e, f }); s = i + 1; e = f; }
  }
}

const buildMainRows = (opt = {}) => {
  const { i, layerStart, end, resultKind } = opt;
  const boxes = [];
  if (farthestRef.v >= 0) {
    boxes.push({ from: 0, to: Math.min(goal, farthestRef.v), color: 'green', style: 'dashed', label: 'farthest=' + farthestRef.v });
  }
  const cells = nums.map((v, k) => {
    let cls = '';
    if (resultKind === 'ok') cls = bestPath.includes(k) ? 'answer' : 'dim';
    else if (opt.posMark !== undefined && k === opt.posMark) cls = 'compare';
    else if (k >= layerStart && k <= end) cls = 'active';
    else if (k > goal || (opt.doneUpTo !== undefined && k < opt.doneUpTo)) cls = 'dim';
    return { v, cls };
  });
  const pointers = [];
  if (i !== undefined && i >= 0 && i <= goal) pointers.push({ idx: i, label: 'i', pos: 'top', color: 'blue' });
  if (end !== undefined && end >= 0) pointers.push({ idx: Math.min(end, goal), label: 'end', pos: 'bottom', color: 'orange' });
  return [{ label: 'nums', cells, pointers, boxes }];
};
const farthestRef = { v: 0 };

const buildBuggyRows = (pos, trail, badIdx) => {
  const boxes = trail.length > 1 ? [{ from: Math.min(...trail), to: Math.max(...trail), color: 'orange', style: 'dashed' }] : [];
  const cells = nums.map((v, k) => {
    let cls = '';
    if (k === badIdx) cls = 'warn';
    else if (k === pos && pos < goal) cls = 'compare';
    else if (trail.includes(k)) cls = trail.indexOf(k) === trail.length - 1 && pos === goal ? 'answer' : 'compare';
    else cls = 'dim';
    return { v, cls };
  });
  return [{ label: 'nums', cells, pointers: pos <= goal ? [{ idx: pos, label: 'pos', pos: 'top', color: 'blue' }] : [], boxes }];
};

if (buggy) {
  let pos = 0, jumps = 0;
  const endInit = 0, farInit = 0;
  const trail = [0];
  frames.push({
    rows: buildBuggyRows(pos, trail),
    vars: { goal, pos, jumps },
    lines: [7, 8, 9, 10, 11],
    caption: `错法初始化：pos = 0，jumps = 0。策略：每次直接跳到 pos + nums[pos]（跳过当前能到的最远一格）`,
    title: '错法：每一步都贪心跳满当前格的步数',
    text: '错法不在一层里挑最优起跳点，而是站在哪就一口气跳到那格的极限 pos + nums[pos]。这有两个风险：单次跳得远不等于后续落点好；若跳满的落点恰好是 0（步数为零），还会被卡在半路。',
    tone: 'warn'
  });

  while (pos < goal && nums[pos] > 0) {
    const oldPos = pos;
    pos = Math.min(goal, pos + nums[pos]);
    trail.push(pos);
    frames.push({
      rows: buildBuggyRows(pos, trail),
      vars: { 起跳pos: oldPos, 步数: nums[oldPos], 落点pos: pos, jumps: jumps + 1, goal },
      lines: [12, 13],
      caption: `从 pos=${oldPos}（nums=${nums[oldPos]}）直接跳到 min(${goal}, ${oldPos}+${nums[oldPos]}) = ${pos}`,
      title: `直接跳满步数：${oldPos} → ${pos}`,
      text: `没有比较同一层其他格子的延伸潜力，直接落在 ${pos}。`,
      tone: 'info'
    });
    jumps++;
    frames.push({
      rows: buildBuggyRows(pos, trail),
      vars: { pos, jumps, goal },
      lines: [14, 15, 16, 17],
      caption: `跳数 jumps 加 1 变为 ${jumps}，pos 当前在 ${pos}`,
      title: `累计跳了 ${jumps} 次`,
      text: `pos ${pos < goal ? '<' : '>='} goal(${goal}) 且当前格步数 nums[${pos}] = ${nums[pos]}。`,
      tone: 'info'
    });
  }

  const stuck = pos < goal;
  const ret = pos >= goal ? jumps : -1;
  if (stuck) {
    frames.push({
      rows: buildBuggyRows(pos, trail, pos),
      vars: { 卡住位置: pos, nums卡住格: nums[pos], goal, 返回: -1 },
      lines: [12, 18],
      caption: `pos = ${pos} 的 nums[pos] = 0，原地跳不动且 pos < goal(${goal})，错法返回 -1 表示未能到达终点`,
      title: `贪心落在零步格 ${pos}，半路卡死！`,
      text: `从起点本来可以绕开这个 0 到达终点（最优路线为 ${bestPath.join(' → ')}，共 ${brute} 跳），但贪心一上来就跳满步数落进了下标 ${pos} 的 0，此处步数为 0，后续永远动弹不得。动画返回 -1 表示错法未能到达终点。`,
      tone: 'warn'
    });
  }
  const same = ret === brute;
  frames.push({
    rows: buildBuggyRows(ret === -1 ? pos : goal, trail, stuck ? pos : undefined),
    vars: { 返回: ret, 正确最少跳数: brute, 最优路线: bestPath.join('→') },
    lines: [18],
    caption: `错法结束返回 ${ret} · 答案JSON：${JSON.stringify(ret)}`,
    title: same ? `错法本例碰巧得到 ${ret}` : `错法返回 ${ret}（正确最少跳数为 ${brute}）`,
    text: same
      ? '本例贪心跳满步数恰好没有绕远也没有踩进 0，跳数与最优解一致。可切换「笔记手算」或「跳上 0 卡死」看贪心失败。'
      : `贪心每一步只顾单跳最远，忽略了「落点位置本身的延伸能力」。正确最少跳数为 ${brute}，一条最短路线是下标 ${bestPath.join(' → ')}。`,
    tone: same ? 'success' : 'warn'
  });
  return frames;
}

let end = 0, farthest = 0, jumps = 0;
farthestRef.v = 0;
frames.push({
  rows: buildMainRows({ i: 0, layerStart: 0, end: 0, doneUpTo: -1 }),
  vars: { i: 0, goal, end, farthest, jumps },
  lines: [7, 8, 9, 10],
  caption: `初始化：goal = ${goal}，end = 0，farthest = 0，jumps = 0（end 标记「当前这一跳能到的最右边界」）`,
  title: '按层扫描：只在到达当前层边界 end 时增加跳数',
  text: 'end 是上一层利用完所有起跳点后确定的本层最右落点；farthest 是在本层所有格子里能延伸到的再下一层最远距离。只有 i 走到旧 end 时，才说明「这一跳能用的起点都看完了」，此时 jumps 加一。' + (goal === 0 ? '本例起点下标 0 就是终点 goal=0，无需任何跳跃。' : ''),
  tone: 'info'
});
for (let i = 0; i < goal; i++) {
  const oldFar = farthest;
  farthest = Math.max(farthest, i + nums[i]);
  farthestRef.v = farthest;
  const isLayerEnd = i === end;
  if (isLayerEnd) {
    jumps++;
    end = farthest;
  }
  const layerStart = mainLayerRanges.length ? mainLayerRanges[mainLayerRanges.length - 1].from : 0;
  frames.push({
    rows: buildMainRows({ i, layerStart, end, doneUpTo: i }),
    vars: { i, goal, 当前层起点: layerStart, end, farthest, jumps },
    lines: isLayerEnd ? [12, 13, 14, 15, 16, 17] : [11, 12, 13],
    caption: `i = ${i}：i+nums[i] = ${i + nums[i]}，farthest = ${farthest}` + (isLayerEnd ? `；i == 旧end，本层扫完，jumps 变为 ${jumps}，end 推进到 ${end}` : `；尚未扫到本层边界 end(${end})，不加跳数`),
    title: isLayerEnd
      ? `第 ${jumps} 层遍历结束：确定下一跳最远可到 ${end}，jumps = ${jumps}`
      : `检查第 ${i} 格：更新本层覆盖范围 farthest = ${farthest}`,
    text: isLayerEnd
      ? `从本层（上一层 end 之内的所有起跳点）出发再跳一次，最远能到 ${farthest}。因此「下一跳」最远就能覆盖 [0, ${end}]，把 end 推进到 farthest 并增加一次跳数。循环只到 i < goal，终点不需要再出发起跳。`
      : `i 还在当前层右边界之内，属于同一跳能到达的落点范围。逐个利用这些点延伸再下一跳的覆盖范围 farthest，还不急着增加跳数（当前已知下一层最远边界 farthest = ${farthest}）。`,
    tone: isLayerEnd ? 'success' : 'info'
  });
}

const same = jumps === brute;
frames.push({
  rows: buildMainRows({ end: Math.min(end, goal), resultKind: 'ok' }),
  vars: { jumps, 正确最少跳数: brute, 最优路线: bestPath.join('→') },
  lines: [18],
  caption: `循环结束（i 已到 goal=${goal}），返回 jumps = ${jumps} · 答案JSON：${JSON.stringify(jumps)}`,
  title: `最少需要 ${jumps} 次跳跃`,
  text: `每到一个旧边界 end 才说明当前这一跳的所有落点都利用完了，此时才把范围推进到 farthest 并计一次跳数。绿底高亮展示了一条最优落点路线：${bestPath.join(' → ')}。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const arr = text.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.some(x => !Number.isInteger(x))) throw new Error('请输入非负整数，如 2 3 1 1 4');
if (arr.length < 1 || arr.length > 12) throw new Error('数组长度需在 1~12 之间');
if (arr.some(x => x < 0 || x > 20)) throw new Error('步数需在 0~20 之间');
const dist = Array(arr.length).fill(false); dist[0] = true;
const queue = [0];
while (queue.length) {
  const u = queue.shift();
  for (let v = u + 1; v <= Math.min(arr.length - 1, u + arr[u]); v++) {
    if (!dist[v]) { dist[v] = true; queue.push(v); }
  }
}
if (!dist[arr.length - 1]) throw new Error('本题题面保证能到达终点，请输入保证可达终点的数组');
return arr;
"""

SPEC = {
    "id": "45",
    "title": "力扣 45 跳跃游戏 II（按跳数分层贪心）",
    "mode_label": "写法对比：",
    "input_label": "选跳跃数组：",
    "custom_placeholder": "自定义如 2 3 1 1 4（1~12 个非负整数且能到终点）",
    "modes": [
        {"key": "main", "label": "与提交版一致：遍历层内所有起跳点", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：每次跳满 pos + nums[pos]", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 [2,3,1,1,4]（正 2 错 3）", "input": [2, 3, 1, 1, 4], "customText": "2 3 1 1 4"},
        {"label": "跳上 0 卡死 [2,3,0,1,4]（正 2 错 -1）", "input": [2, 3, 0, 1, 4], "customText": "2 3 0 1 4"},
        {"label": "贪心非最佳落点 [2,3,1,2,3]（正 2 错 3）", "input": [2, 3, 1, 2, 3], "customText": "2 3 1 2 3"},
        {"label": "一次跨过 0 [2,0,0]（正 1 错 1）", "input": [2, 0, 0], "customText": "2 0 0"},
        {"label": "就在终点 [0]（正 0 错 0）", "input": [0], "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
