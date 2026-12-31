from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/373.hpp").read_text(encoding="utf-8").strip()
lines_b = CODE_MAIN.splitlines()
# 第 23 行（下标 22）追加去重记录数组，第 27 行（下标 26）改为先查重再决定是否放进答案
assert lines_b[22].strip() == "std::vector<std::vector<int>> answer;"
assert lines_b[26].strip() == "answer.push_back({nums1[best.row], nums2[best.col]});"
lines_b[22] = lines_b[22] + " std::vector<int> seenA, seenB;"
lines_b[26] = "        bool dup = false; for (int i = 0; i < (int)seenA.size(); ++i) if (seenA[i] == nums1[best.row] && seenB[i] == nums2[best.col]) dup = true; if (!dup) { seenA.push_back(nums1[best.row]); seenB.push_back(nums2[best.col]); answer.push_back({nums1[best.row], nums2[best.col]}); }"
CODE_BUGGY = "\n".join(lines_b)
assert CODE_BUGGY != CODE_MAIN and len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底格：最小堆 pending 中的候选位置（格内为下标对 (行,列)，对应数值与和见说明与变量）；顶徽章指向堆顶"},
    {"type": "fill", "color": "orange", "text": "橙底格：两排输入数组中刚被选中数对所对应的元素位置"},
    {"type": "fill", "color": "green", "text": "绿底格：已放进结果 answer 的下标对 (行,列)（不同下标可对应同一数值对，所以格文可不同而数值对相同）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底格：出现在「结果对」末尾时，表示这个下标位置明明该收录，却因数值对重复被错法去重丢掉"},
    {"type": "fill", "color": "orange", "text": "橙底格：刚弹出的最小候选数对对应的数组位置"},
    {"type": "fill", "color": "green", "text": "绿底格：错法放进结果 answer 的下标对 (行,列)（凑不够 k 个时循环提前结束）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const a = input.a.slice();
const b = input.b.slice();
const k = input.k;
const rows = a.length, cols = b.length;

// 最小堆：严格按提交版 comparator later（先比 sum，再比 row）排序取出最小项
const pending = [];
const cmpPair = (x, y) => (x.sum !== y.sum ? x.sum - y.sum : x.row - y.row);
const pushHeap = (item) => pending.push(item);
const popHeap = () => {
  pending.sort(cmpPair);
  return pending.shift();
};
const peekHeap = () => {
  if (!pending.length) return null;
  let best = pending[0];
  for (const p of pending) if (cmpPair(p, best) < 0) best = p;
  return best;
};

const answer = [];
const ansPos = []; // 与 answer 一一对应的下标对 {row, col}
const retTrace = [];
const frames = [];
const hiRow = new Set();
let curPos = null; // {row, col}
const rejected = [];

const fmtP = (p) => `(${p[0]},${p[1]})`;
const makeGridRow = (label, arr, isB) => ({
  label,
  cells: arr.map((v, j) => {
    let cls = '';
    if (curPos && ((isB && curPos.col === j) || (!isB && curPos.row === j))) cls = 'active';
    if (hiRow.has(isB ? j : -999)) cls = 'dim';
    return { v, cls };
  }),
  pointers: [],
  boxes: [],
});

const heapCells = () => {
  const sorted = pending.slice().sort(cmpPair);
  return sorted.map((p, idx) => ({
    v: `(${p.row},${p.col})`,
    cls: idx === 0 ? 'active' : 'compare',
    hideIndex: true,
  }));
};

const ansCells = (extra) => {
  const arr = ansPos.map((q) => ({ v: `(${q.row},${q.col})`, cls: 'answer', hideIndex: true }));
  if (extra) arr.push(extra);
  return arr;
};

frames.push({
  rows: [
    makeGridRow('第一排', a, false),
    makeGridRow('第二排', b, true),
    { label: '候选堆', cells: [], pointers: [], boxes: [] },
    { label: '结果对', cells: [], pointers: [], boxes: [] },
  ],
  lines: [6, 17, 18, 19],
  vars: { 行数rows: rows, 列数cols: cols, 目标k: k, 总可用下标对: rows * cols },
  caption: `第一排 ${JSON.stringify(a)}、第二排 ${JSON.stringify(b)}，要找和最小的前 ${k} 对（按下标位置取，不是按数值去重）`,
  title: 'K 对最小和：把每行当有序列表，堆顶只放各行第一个未用候选',
  text: '两排都已升序排列。固定第一排下标 row 后，随第二排下标 col 增大，和 nums1[row]+nums2[col] 单调不减。因此最小堆只需要放若干行的「当前第一对」，取出哪行的哪格就补它右边一格。',
  tone: 'info',
});

for (let row = 0; row < rows && row < k; row++) {
  const item = { sum: a[row] + b[0], row, col: 0 };
  pushHeap(item);
  hiRow.add(row);
  curPos = { row, col: 0 };
  frames.push({
    rows: [
      { ...makeGridRow('第一排', a, false), pointers: [{ idx: row, label: '行', color: 'blue' }] },
      makeGridRow('第二排', b, true),
      { label: '候选堆', cells: heapCells(), pointers: pending.length ? [{ idx: 0, label: '顶', color: 'blue' }] : [], boxes: [] },
      { label: '结果对', cells: ansCells(), pointers: [], boxes: [] },
    ],
    lines: [20, 21, 22],
    vars: { 入堆行号row: row, 候选对和: item.sum, 候选坐标: `(${item.row},${item.col})`, 堆大小: pending.length },
    caption: `第 20~21 行：把首列候选 (${row},0) 和 ${item.sum} 放进最小堆（最多放前 min(rows,k) 行）`,
    title: `初始化第 ${row} 行候选：${a[row]}+${b[0]}=${item.sum}`,
    text: `为什么最多放前 k 行就够？因为 rows 第 k 行（下标 k）的第一项不会比第 0~k-1 行的 k 个首项更小，若还没取到前 k 小就轮不到第 k 行开外的首项。`,
    tone: 'info',
  });
}

while (answer.length < k && pending.length) {
  const best = popHeap();
  curPos = { row: best.row, col: best.col };
  const x = a[best.row], y = b[best.col];
  // 判断这一步是否属于「正解序列中的一步」（用同步模拟一份无去重正解流）
  frames.push({
    rows: [
      { ...makeGridRow('第一排', a, false), pointers: [{ idx: best.row, label: '行', color: 'orange' }] },
      { ...makeGridRow('第二排', b, true), pointers: [{ idx: best.col, label: '列', color: 'blue' }] },
      { label: '候选堆', cells: heapCells(), pointers: pending.length ? [{ idx: 0, label: '顶', color: 'blue' }] : [], boxes: [] },
      { label: '结果对', cells: ansCells(), pointers: [], boxes: [] },
    ],
    lines: [24, 25, 26],
    vars: { 弹出下标对: `(${best.row},${best.col})`, 弹出和: best.sum, 数值对: `(${x},${y})`, 堆剩余: pending.length },
    caption: `弹出最小候选下标 (${best.row},${best.col})：${x} + ${y} = ${best.sum}`,
    title: `弹出堆顶：下标 (${best.row},${best.col}) 对应数值 (${x},${y})`,
    text: `第 25 行取堆顶、第 26 行弹掉它。注意区分「下标对 (${best.row},${best.col})」与「数值对 (${x},${y})」——不同下标完全可以对应同一对数值！`,
    tone: 'info',
  });

  const seenKey = `${x},${y}`;
  let added = false;
  if (!buggy) {
    answer.push([x, y]);
    ansPos.push({ row: best.row, col: best.col });
    retTrace.push(seenKey);
    added = true;
  } else {
    const already = retTrace.includes(seenKey);
    if (!already) {
      answer.push([x, y]);
      ansPos.push({ row: best.row, col: best.col });
      retTrace.push(seenKey);
      added = true;
    }
  }

  if (!added) {
    frames.push({
      rows: [
        { ...makeGridRow('第一排', a, false), pointers: [{ idx: best.row, label: '行', color: 'orange' }] },
        { ...makeGridRow('第二排', b, true), pointers: [{ idx: best.col, label: '列', color: 'blue' }] },
        { label: '候选堆', cells: heapCells(), pointers: pending.length ? [{ idx: 0, label: '顶', color: 'blue' }] : [], boxes: [] },
        { label: '结果对', cells: ansCells({ v: `(${best.row},${best.col})`, cls: 'warn', hideIndex: true }), pointers: [], boxes: [] },
      ],
      lines: [27, 24],
      vars: { 被丢弃下标对: `(${best.row},${best.col})`, 被丢弃数值对: `(${x},${y})`, 原因: `该数值对已在结果里出现过（来自别的下标），错法判 dup=true`, 当前答案数: answer.length },
      caption: `错法拒绝放入下标对 (${best.row},${best.col})：数值 (${x},${y}) 已经在答案里出现过——但它是不同下标贡献的一份，正确本应收录！（红格仅标出被丢掉的位置，不计入答案）`,
      title: `错法去重漏收：下标 (${best.row},${best.col}) 给出的数值对 (${x},${y}) 被要求只能出现一次`,
      text: `题目要的是 nums1[i] + nums2[j] 的 K 对下标组合，像第一排有多个 1 时，(0,0) 和 (1,0) 是两个完全合法的来源，应当输出两份 (1,1)。错法把它们当成同一个值合并了。`,
      tone: 'warn',
    });
  } else {
    frames.push({
      rows: [
        { ...makeGridRow('第一排', a, false), pointers: [{ idx: best.row, label: '行', color: 'orange' }] },
        { ...makeGridRow('第二排', b, true), pointers: [{ idx: best.col, label: '列', color: 'blue' }] },
        { label: '候选堆', cells: heapCells(), pointers: pending.length ? [{ idx: 0, label: '顶', color: 'blue' }] : [], boxes: [] },
        { label: '结果对', cells: ansCells(), pointers: [], boxes: [] },
      ],
      lines: [27],
      vars: { 新加入下标对: `(${best.row},${best.col})`, 新加入数值对: fmtP([x, y]), 当前答案个数: answer.length, 目标k: k },
      caption: `把下标对 (${best.row},${best.col}) 对应的数值对 ${fmtP([x, y])} 放入结果，当前已收集 ${answer.length} / ${k} 对`,
      title: `收下第 ${answer.length} 对：下标 (${best.row},${best.col}) → 数值 ${fmtP([x, y])}`,
      text: '这一对来自合法下标组合，放入 answer。下方「结果对」格子里画的是它来自哪个下标位置。',
      tone: 'info',
    });
  }

  const next = best.col + 1;
  if (next < cols) {
    const item = { sum: a[best.row] + b[next], row: best.row, col: next };
    pushHeap(item);
    curPos = { row: best.row, col: next };
    frames.push({
      rows: [
        { ...makeGridRow('第一排', a, false), pointers: [{ idx: best.row, label: '行', color: 'blue' }] },
        { ...makeGridRow('第二排', b, true), pointers: [{ idx: next, label: '补入', color: 'blue' }] },
        { label: '候选堆', cells: heapCells(), pointers: [{ idx: 0, label: '顶', color: 'blue' }], boxes: [] },
        { label: '结果对', cells: ansCells(), pointers: [], boxes: [] },
      ],
      lines: [28, 29, 30, 31],
      vars: { 补入坐标: `(${best.row},${next})`, 补入数值: `(${a[best.row]},${b[next]})`, 补入和: item.sum, 堆大小: pending.length },
      caption: `第 28~30 行：第 ${best.row} 行刚用掉第 ${best.col} 列，揭开右边一格 (${best.row},${next}) 补进最小堆`,
      title: `补入同一行的下一列：下标 (${best.row},${next})，${a[best.row]}+${b[next]}=${item.sum}`,
      text: '刚才这一行取走的是当前行最小可用项，所以它的右邻就是该行下一个候选；把它推进最小堆后，堆顶重新代表全局最小候选。',
      tone: 'info',
    });
  } else {
    frames.push({
      rows: [
        makeGridRow('第一排', a, false),
        makeGridRow('第二排', b, true),
        { label: '候选堆', cells: heapCells(), pointers: pending.length ? [{ idx: 0, label: '顶', color: 'blue' }] : [], boxes: [] },
        { label: '结果对', cells: ansCells(), pointers: [], boxes: [] },
      ],
      lines: [29],
      vars: { 行号: best.row, 原因: `第 ${best.row} 行所有 ${cols} 列都已进过堆，没有右邻可补` },
      caption: `第 ${best.row} 行已取完最后一列，不再补入新候选`,
      title: `该行已到底：next=${next} ≥ cols=${cols}`,
      text: '当这一行的每一列都依次进过最小堆后，这一行就不再产生新候选了。',
      tone: 'info',
    });
  }
}

const allPairs = [];
for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) allPairs.push({ sum: a[i] + b[j], row: i, col: j });
allPairs.sort(cmpPair);
const bruteSumSorted = allPairs.slice(0, Math.min(k, allPairs.length)).map(p => p.sum).sort((x, y) => x - y);
const ansSumSorted = answer.map(p => p[0] + p[1]).sort((x, y) => x - y);
const sumMatch = JSON.stringify(ansSumSorted) === JSON.stringify(bruteSumSorted);

frames.push({
  rows: [
    makeGridRow('第一排', a, false),
    makeGridRow('第二排', b, true),
    { label: '候选堆', cells: heapCells(), pointers: [], boxes: [] },
    { label: '结果对', cells: ansPos.map(q => ({ v: `(${q.row},${q.col})`, cls: sumMatch ? 'answer' : 'warn', hideIndex: true })), pointers: [], boxes: [] },
  ],
  lines: [33],
  vars: { 返回数值对: JSON.stringify(answer), 返回对数: answer.length, 目标k: k, 和的多重集正确: sumMatch ? '是' : '否（错法把重复来源去掉了）' },
  caption: `答案JSON：${JSON.stringify(answer)}`,
  title: sumMatch
    ? `共找到 ${answer.length} 对，最小 k 个和的多重集合完全正确`
    : `错法只返回 ${answer.length} 对且和的多重集不符：[${ansSumSorted.join(',')}] 应为 [${bruteSumSorted.join(',')}]`,
  text: sumMatch
    ? '「最小 k 个和」的比较标准是所有数对的和值序列相同（并列和的不同顺序都合法）。这里结果的和与暴力枚举全表前 k 小和逐项一致。'
    : `暴力枚举两排全部 ${rows * cols} 个下标对后，最小的 ${Math.min(k, rows * cols)} 个和应为 [${bruteSumSorted.join(', ')}]，而错法给出的和只有 [${ansSumSorted.join(', ')}]。`,
  tone: sumMatch ? 'info' : 'warn',
});

return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('输入不能为空：格式为 第一排 | 第二排 | k，如 1,1,2 | 1,2,3 | 2');
const parts = s.split('|');
if (parts.length !== 3) throw new Error('请用两个竖线 | 分成三段：第一排 | 第二排 | k');
const parseRow = (txt, name) => {
  const toks = txt.trim().split(/[\s,，]+/).filter(Boolean);
  if (toks.length < 1 || toks.length > 8) throw new Error(`${name} 长度需在 1~8 之间`);
  const arr = toks.map(t => {
    if (!/^[+-]?\d+$/.test(t)) throw new Error(`${name} 中的 "${t}" 不是整数`);
    const v = Number(t);
    if (v < -1000000000 || v > 1000000000) throw new Error(`${name} 数值需在 ±10^9 内`);
    return v;
  });
  for (let i = 1; i < arr.length; i++) {
    if (arr[i] < arr[i - 1]) throw new Error(`${name} 必须是非递减升序数组（提交版算法依赖有序）`);
  }
  return arr;
};
const a = parseRow(parts[0], '第一排');
const b = parseRow(parts[1], '第二排');
const kt = parts[2].trim();
if (!/^\d+$/.test(kt)) throw new Error('k 必须是正整数');
const k = Number(kt);
if (k < 1 || k > 20) throw new Error('k 需在 1~20 之间');
return { a, b, k };
"""

SPEC = {
    "id": "373",
    "title": "力扣 373 查找和最小的 K 对数字（按行维护最小堆候选）",
    "modes": [
        {"key": "main", "label": "与提交版一致：按下标对收集，不去重数值", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：按数值对去重（seen 集合）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选示例：",
    "custom_placeholder": "自定义：第一排 | 第二排 | k，如 1,1,2 | 1,2,3 | 2（两排需升序，长度≤8）",
    "cases": [
        {"label": "笔记例 [1,1,2]与[1,2,3] k=2（正两份[1,1] 错第二对[1,2]）", "input": {"a": [1, 1, 2], "b": [1, 2, 3], "k": 2}, "customText": "1,1,2 | 1,2,3 | 2"},
        {"label": "全 1 小表 k=5（正 5 份 [1,1] 错只返回 1 份）", "input": {"a": [1, 1, 1], "b": [1, 1, 1], "k": 5}, "customText": "1,1,1 | 1,1,1 | 5"},
        {"label": "笔记自测 [1,4]与[2,3,8] k=4（正错碰巧同）", "input": {"a": [1, 4], "b": [2, 3, 8], "k": 4}, "customText": "1,4 | 2,3,8 | 4"},
        {"label": "变式 [1,2,10]与[1,3] k=2（正错碰巧同）", "input": {"a": [1, 2, 10], "b": [1, 3], "k": 2}, "customText": "1,2,10 | 1,3 | 2"},
        {"label": "负极值单元素 k=1（正错均唯一对）", "input": {"a": [-1000000000], "b": [-1000000000], "k": 1}, "customText": "-1000000000 | -1000000000 | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
