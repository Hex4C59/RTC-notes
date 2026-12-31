from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/134.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (total < 0) return -1;", "if (tank < 0) return -1;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "if (tank < 0) return -1;" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前候选起点 start 到已验证位置 i 的区间"},
    {"type": "fill", "color": "green", "text": "绿底格：净变化 >= 0（加油量够开到下一站），或已验证余油非负的站"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在处理的加油站 i"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：错法最近重置后的候选起点 start 到当前 i 的区间"},
    {"type": "fill", "color": "rose", "text": "红底格：中途油箱曾跌破 0 被清空重置的位置（说明这一段试过且失败）"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在处理的加油站 i"},
]

GENERATOR_JS = r"""
const gas = input.gas.slice();
const cost = input.cost.slice();
const n = gas.length;
const buggy = modeKey === 'buggy';
let start = 0, tank = 0, total = 0;
const frames = [];

// 独立暴力参考解：逐一尝试每个起点完整跑一圈模拟剩余油量
let brute = -1;
for (let s = 0; s < n; s++) {
  let t = 0, ok = true;
  for (let step = 0; step < n; step++) {
    const idx = (s + step) % n;
    t += gas[idx] - cost[idx];
    if (t < 0) { ok = false; break; }
  }
  if (ok) { brute = s; break; }
}

const tankHist = Array(n).fill(null);
const failedReset = Array(n).fill(false);

const buildRows = (opt = {}) => {
  const { i, startPos, endPos } = opt;
  const boxes = [];
  if (startPos !== undefined && endPos !== undefined && startPos <= endPos && startPos < n) {
    boxes.push({ from: startPos, to: Math.min(endPos, n - 1), color: 'blue', style: 'dashed', label: '候选起点段' });
  }
  const netCells = gas.map((g, k) => {
    const d = g - cost[k];
    let cls = d >= 0 ? 'answer' : 'compare';
    if (failedReset[k] && opt.warnReset) cls = 'warn';
    return { v: (d >= 0 ? '+' : '') + d, cls };
  });
  const tankCells = tankHist.map((t, k) => {
    let cls = t === null ? 'placeholder' : (t < 0 ? 'warn' : (k === i ? 'compare' : ''));
    return { v: t === null ? '·' : t, cls };
  });
  const ptrs = [];
  if (i !== undefined && i < n) ptrs.push({ idx: i, label: 'i', pos: 'top', color: 'blue' });
  if (start < n) ptrs.push({ idx: start, label: 'start', pos: 'bottom', color: 'green' });
  return [
    { label: '净变化', cells: netCells, pointers: ptrs, boxes },
    { label: '余油', cells: tankCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  vars: { n, start, tank, total },
  lines: [8, 9, 10],
  caption: `初始化：候选起点 start = 0，当前油箱 tank = 0，全程净收益累加 total = 0（每站净变化 gas[i] - cost[i] 已列在上方）`,
  title: '记录净变化与候选起点，一次遍历找起点',
  text: '每到一个加油站，先加 gas[i] 再花 cost[i] 开往下一站，净变化为 gas[i]-cost[i]。若开一段后油箱余量 tank 变成负数，说明从最近设定的 start 出发走不到这里。',
  tone: 'info'
});

for (let i = 0; i < n; i++) {
  const change = gas[i] - cost[i];
  total += change;
  tank += change;
  tankHist[i] = tank;
  frames.push({
    rows: buildRows({ i, startPos: start, endPos: i }),
    vars: { i, 加油gas: gas[i], 消耗cost: cost[i], 净变化: change, tank, total, start },
    lines: [11, 12, 13],
    caption: `第 ${i} 站：净变化 ${gas[i]} - ${cost[i]} = ${change >= 0 ? '+' : ''}${change}，tank 变为 ${tank}，total = ${total}`,
    title: `经过第 ${i} 站：tank = ${tank}`,
    text: `tank 表示假设从当前候选起点 ${start} 出发、不开倒车的额外余油累计；total 是从第 0 站一路累加到现在的总净变化（不会因中途重置而清零）。`,
    tone: tank < 0 ? 'warn' : 'info'
  });

  if (tank < 0) {
    const failedFrom = start;
    failedReset[i] = true;
    start = i + 1;
    tank = 0;
    frames.push({
      rows: buildRows({ i, startPos: start, endPos: i, warnReset: true }),
      vars: { i, 旧候选start: failedFrom, 新候选start: start, 重置后tank: tank },
      lines: [14, 15, 16, 17, 18],
      caption: `tank(${tankHist[i]}) < 0：从旧 start=${failedFrom} 出发开不到第 ${i} 站，整段排除，改候选 start = ${i + 1}，tank 清零`,
      title: `余油为负：整段排除起点 ${failedFrom}..${i}，新候选起点改为 ${start}`,
      text: `为什么可以直接跳到 ${i + 1}？因为旧 start(${failedFrom}) 出发走到第 ${i - 1} 站时每段到站余油都 >= 0，而到第 ${i} 站却变负了。若从中间的任何一站空箱出发，前面少带了余油，只会更早变负，更开不到 ${i}。所以 ${failedFrom} 到 ${i} 这些站都不可能是解，从 ${start} 重新开始试。tank 被清零表示「当前这一段新起点的余油」重新从 0 计，并不代表全程总账清零。`,
      tone: 'warn'
    });
  }
}

const ret = (buggy ? tank < 0 : total < 0) ? -1 : start;
const checkTank = buggy ? tank : total;
if (buggy) {
  frames.push({
    rows: buildRows({ warnReset: true }),
    vars: { total, tank, start, 错法判断: `tank < 0 => ${tank < 0}` },
    lines: [19, 20],
    caption: `错法第 19 行检查 tank(${tank}) < 0：${tank < 0 ? '成立，返回 -1' : '不成立（tank 刚在失败时被清零过）'}，于是准备返回 start = ${start}`,
    title: tank < 0 ? '错法检查 tank < 0 恰好成立，返回 -1' : `错法只看 tank(${tank}) >= 0 就返回 start = ${start}！`,
    text: tank < 0
      ? `最后一次循环恰好没发生 tank 重置（或结束时 tank 仍为负），错法碰巧返回 -1。但碰到中途重置、结尾 tank 被清零成 0 的情况就会漏判无解。`
      : `错法把第 19 行的 total 写成了 tank。前面一旦发生过「tank < 0 就清零」的操作，结尾的 tank 只是最后一段的余量，完全可以是 0 甚至正数；而全程净收益 total = ${total}。当 total < 0 时无论如何都不可能绕完一圈，错法却返回了一个无效起点 ${start}${start >= n ? '（甚至超出了加油站编号范围 0..' + (n - 1) + '）' : ''}。`,
    tone: tank < 0 ? 'info' : 'warn'
  });
}

frames.push({
  rows: buildRows({}),
  vars: { 返回值: ret, total, tank, start, 暴力验证起点: brute },
  lines: buggy ? [20, 21] : [19, 20, 21],
  caption: `函数返回 ${ret} · 答案JSON：${JSON.stringify(ret)}`,
  title: buggy
    ? (ret === brute ? `错法本例碰巧返回正确起点 ${ret}` : `错法返回 ${ret}（正确结果应为 ${brute}）`)
    : (ret === -1 ? `total = ${total} < 0，无解返回 -1` : `total = ${total} >= 0，返回候选起点 ${ret}`),
  text: buggy
    ? (ret === brute
        ? `本例暴力逐站试跑的真实可行起点是 ${brute}，错法这次返回的 ${ret} 恰好一致（尽管中途判断依据用的是会被清零的 tank）。可切换「笔记错例」或「一站耗尽」看错法返回不存在的站号。`
        : `错法只看结尾 tank 是否小于 0：若最后一次循环结束后 tank(${tank}) >= 0（比如刚失败重置清零过），就直接返回 start=${start}。这无法反映整圈总油量（本例 total = ${total}）。暴力逐站模拟验证：${brute === -1 ? '没有任何起点能走完全程，正确应返回 -1' : `真正可行起点应为 ${brute}`}。`)
    : (ret === -1
        ? '绕一整圈油的总补给减去总消耗为负，物理上不管从哪站出发都不可能完成一圈，所以 total < 0 直接排除所有起点。'
        : `独立暴力逐站模拟验证了从第 ${ret} 站出发每段余油都 >= 0。算法只需一次扫描就找到了候选起点。`),
  tone: buggy && ret !== brute ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = text.split('|').map(x => x.trim());
if (parts.length !== 2) throw new Error('请按 “gas数组 | cost数组” 输入，例如 3 1 1 5 | 1 2 4 3');
const toArr = s => s.split(/[\s,，]+/).filter(Boolean).map(Number);
const gas = toArr(parts[0]), cost = toArr(parts[1]);
if (!gas.length || gas.length !== cost.length) throw new Error('gas 与 cost 长度需相等且非空');
if (gas.length > 12) throw new Error('加油站数量最多 12 个');
if (gas.some(x => !Number.isInteger(x)) || cost.some(x => !Number.isInteger(x))) throw new Error('油量需为整数');
if (gas.some(x => x < 0 || x > 100) || cost.some(x => x < 0 || x > 100)) throw new Error('油量需在 0~100 之间');
return { gas, cost };
"""

SPEC = {
    "id": "134",
    "title": "力扣 134 加油站（净变化与候选起点整段排除）",
    "mode_label": "写法对比：",
    "input_label": "选加油与消耗：",
    "custom_placeholder": "自定义如 3 1 1 5 | 1 2 4 3（| 分隔两组整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：最后看 total < 0", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：最后只看 tank >= 0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算（正 3 错 3）", "input": {"gas": [3,1,1,5], "cost": [1,2,4,3]}, "customText": "3 1 1 5 | 1 2 4 3"},
        {"label": "笔记错例 [1,0,1]（正 -1 错返回 2）", "input": {"gas": [1,0,1], "cost": [1,1,1]}, "customText": "1 0 1 | 1 1 1"},
        {"label": "一站耗尽 [1] / [2]（正 -1 错返回站号 1）", "input": {"gas": [1], "cost": [2]}, "customText": "1 | 2"},
        {"label": "先亏后补 [0,3,2]（正 1）", "input": {"gas": [0,3,2], "cost": [3,1,1]}, "customText": "0 3 2 | 3 1 1"},
        {"label": "零消耗 [0] / [0]（正 0 错 0）", "input": {"gas": [0], "cost": [0]}, "customText": "0 | 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
