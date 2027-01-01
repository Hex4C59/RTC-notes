from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/39.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "fill(values, i, remaining - values[i], path, result);",
    "fill(values, i + 1, remaining - values[i], path, result);"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "指针 i 正在考察的候选值"},
    {"type": "dashed", "color": "orange", "text": "本轮循环范围 [first, 末尾]（下一层仍从 i 起可重复选）"},
    {"type": "fill", "color": "green", "text": "当前 path 元素 / 已凑齐 target 的组合"},
    {"type": "fill", "color": "rose", "text": "values[i] > remaining，触发 break 停止本层循环"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "当前尝试的候选值 values[i]"},
    {"type": "fill", "color": "green", "text": "错法成功保存的组合"},
    {"type": "fill", "color": "rose", "text": "错法把下一层起点改成 i+1 而错失的重复选当前值路径"},
]

PARSE_JS = r"""
const raw = String(text).replace(/[\[\]]/g, '').replace(/\|/g, ' ');
const segs = raw.split(/\s+目标\s+|\s+target\s*[:=]?\s*|\s*[:：]\s*/i);
let candStr = '', targetStr = '';
const pipeParts = String(text).split('|');
if (pipeParts.length === 2) {
  candStr = pipeParts[0]; targetStr = pipeParts[1];
} else if (segs.length === 2) {
  candStr = segs[0]; targetStr = segs[1];
} else {
  const toks = String(text).replace(/[\[\]]/g, ' ').split(/\s+/).filter(Boolean);
  if (toks.length < 2) throw new Error('请按「候选列表 | 目标」输入，例如 2 3 6 7 | 7');
  candStr = toks.slice(0, -1).join(' '); targetStr = toks[toks.length - 1];
}
const candidates = candStr.replace(/[\[\]]/g, ' ').split(/[\s,，]+/).filter(Boolean).map(Number);
const target = Number(String(targetStr).replace(/[\[\]]/g, '').trim());
if (candidates.length < 1 || candidates.length > 5) throw new Error('候选数组限 1~5 个整数');
if (candidates.some(v => !Number.isInteger(v) || v < 2 || v > 15)) throw new Error('每个候选值需为 2~15 的整数（与题面一致）');
if (new Set(candidates).size !== candidates.length) throw new Error('本题要求 candidates 内元素互不相同');
if (!Number.isInteger(target) || target < 1 || target > 12) throw new Error('目标 target 需为 1~12 的整数（限 <=12 防止搜索树过大）');
return { candidates, target };
"""

GENERATOR_JS = r"""
const candidates = input.candidates.slice();
const target = input.target;
const buggy = modeKey === 'buggy';
const values = candidates.slice().sort((a, b) => a - b);
const m = values.length;

// 静态完整搜索树（main 语义下合法的递归路径；main/buggy 同坐标展示）
const fullNodes = [], fullLeaves = [];
let seq = 0;
const buildFull = (first, remaining, prefixVals, parentId, viaI) => {
  const id = 'f' + (seq++);
  const nd = { id, first, remaining, vals: prefixVals, parentId, viaI, kids: [] };
  fullNodes.push(nd);
  if (remaining === 0) { fullLeaves.push(nd); return nd; }
  for (let i = first; i < m; i++) {
    if (values[i] > remaining) break;
    nd.kids.push(buildFull(i, remaining - values[i], prefixVals.concat(values[i]), id, i));
  }
  return nd;
};
const fullRoot = buildFull(0, target, [], null, -1);
const tipNodes = fullNodes.filter(nd => nd.kids.length === 0);
const leafGap = 96;
const span = Math.max(0, (tipNodes.length - 1) * leafGap);
const W = Math.max(440, span + 130);
const startX = (W - span) / 2;
tipNodes.forEach((lf, i) => { lf.x = startX + i * leafGap; });
const placeX = nd => {
  if (!nd.kids.length) return nd.x;
  const xs = nd.kids.map(placeX);
  nd.x = (xs[0] + xs[xs.length - 1]) / 2;
  return nd.x;
};
placeX(fullRoot);
fullNodes.forEach(nd => { nd.y = 58 + nd.vals.length * 76; });
const H = 58 + (target >= 2 ? Math.max(...fullNodes.map(nd => nd.vals.length)) : 0) * 76 + 58;

const nodeByState = {};
fullNodes.forEach(nd => {
  // key 包含 first、remaining、已选序列，以区分不同的递归状态
  nd.skey = `${nd.first}|${nd.remaining}|${nd.vals.join(',')}`;
  nodeByState[nd.skey] = nd.id;
});

const fmtArr = a => '[' + a.join(',') + ']';
const makeGraph = opts => {
  const curId = opts.curNodeId;
  const stackIds = new Set(opts.stackIds || []);
  const doneIds = new Set(opts.doneIds || []);
  const savedIds = new Set(opts.savedIds || []);
  const gn = fullNodes.map(nd => {
    let cls = '';
    if (nd.id === curId && opts.hlCurrent !== false) cls = opts.curCls || 'compare';
    else if (stackIds.has(nd.id)) cls = 'active';
    else if (savedIds.has(nd.id)) cls = 'answer';
    else if (doneIds.has(nd.id)) cls = 'dim';
    const label = nd.vals.length ? fmtArr(nd.vals) : '空';
    const badges = [];
    if (nd.id === curId && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    return {
      id: nd.id, x: nd.x, y: nd.y, w: Math.min(108, Math.max(46, label.length * 7.5 + 10)), h: 34,
      label, fontSize: 11.5, cls, badges
    };
  });
  const ge = fullNodes.filter(nd => nd.parentId !== null).map(nd => {
    const onStack = stackIds.has(nd.id) && stackIds.has(nd.parentId);
    return {
      from: nd.parentId, to: nd.id,
      color: onStack ? 'blue' : (savedIds.has(nd.id) ? 'green' : 'slate'),
      width: onStack ? 2.4 : 1.3, fromPort: 'bottom', toPort: 'top',
      label: ''
    };
  });
  return { width: W, height: H, nodes: gn, edges: ge };
};

const makeRows = (first, i, remaining, path, result, opts = {}) => [
  {
    label: '候选值',
    cells: values.map((v, idx) => {
      let cls = '';
      if (idx === i) cls = opts.valsICLS || 'compare';
      else if (idx < first) cls = 'dim';
      if (opts.roseIdx && opts.roseIdx.has(idx)) cls = 'warn';
      return { v, cls };
    }),
    pointers: [
      ...(i !== undefined && i >= 0 && i < m ? [{ idx: i, label: `i=${i}`, pos: 'top', color: 'orange' }] : []),
      ...(first !== undefined && first >= 0 && first < m ? [{ idx: first, label: `first=${first}`, pos: 'bottom', color: 'blue' }] : [])
    ],
    boxes: first !== undefined && first >= 0 && first < m
      ? [{ from: first, to: m - 1, color: opts.boxColor || 'orange', style: 'dashed', label: opts.boxLabel || `[first=${first}..${m - 1}]` }]
      : []
  },
  {
    label: '剩余额度',
    cells: [{ v: remaining, text: String(remaining), cls: remaining === 0 ? 'answer' : 'active' }],
    pointers: [], boxes: []
  },
  {
    label: 'path',
    cells: path.length ? path.map(v => ({ v, cls: 'active' })) : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: `结果${result.length}`,
    cells: result.length
      ? result.map(a => ({ v: fmtArr(a), text: fmtArr(a), cls: opts.resCls ? opts.resCls(a) : 'answer' }))
      : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

const path = [];
const result = [];
const frames = [];
const stackIds = [];
const doneIds = new Set();
const savedIds = new Set();
const skey = (first, remaining, arr) => `${first}|${remaining}|${arr.join(',')}`;

frames.push({
  rows: makeRows(0, undefined, target, path, result),
  graph: makeGraph({ curNodeId: nodeByState[skey(0, target, [])], stackIds: [], savedIds, doneIds, badgeText: '入口' }),
  lines: [26, 27, 28],
  vars: { candidates原输入: fmtArr(candidates), values排序后: fmtArr(values), target, 允许重复选: '下一层传 i（不是 i+1）' },
  caption: `先把 candidates 复制并排序为 ${fmtArr(values)}，调用 fill(values, 0, ${target}, path, result)`,
  title: '组合总和：允许重复选同一个数，靠排序 + 起点 i 去重',
  text: `注意提交版在第 26–27 行先把输入排序成 values = ${fmtArr(values)}，所以哪怕自定义输入顺序乱也不影响后面的 break 剪枝。每条路径按不下降的顺序选数字（避免 [2,3] 和 [3,2] 重复）；因为同一个数字可以选多次，选了 values[i] 后下一层从 **i 本身**继续，而不是 i+1。`,
  tone: 'info'
});

function fill(first, remaining, nodeId) {
  const curVals = path.slice();
  stackIds.push(nodeId);
  if (remaining === 0) {
    result.push(path.slice());
    savedIds.add(nodeId);
    doneIds.add(nodeId);
    stackIds.pop();
    frames.push({
      rows: makeRows(first, undefined, remaining, path, result),
      graph: makeGraph({ curNodeId: nodeId, stackIds, savedIds, doneIds, curCls: 'answer', badgeText: '凑齐', badgeColor: 'green' }),
      lines: [8, 9, 10],
      vars: { remaining, 本次保存: fmtArr(path), 'result.size()': result.length },
      caption: `remaining == 0：恰好凑齐 ${target}，保存组合 ${fmtArr(path)}`,
      title: `剩余额度为 0：保存组合 ${fmtArr(path)}`,
      text: `path 里各数字之和正好是 ${target}，第 9 行复制一份存进 result 并返回。注意即使此时后面还有候选没试，也已经到顶返回了。`,
      tone: 'info'
    });
    return;
  }

  let i = first;
  for (; i < m; i++) {
    if (values[i] > remaining) {
      frames.push({
        rows: makeRows(first, i, remaining, path, result, { valsICLS: 'warn', roseIdx: new Set([i]) }),
        graph: makeGraph({ curNodeId: nodeId, stackIds, savedIds, doneIds, badgeText: 'break' }),
        lines: [12, 13],
        vars: { i, 值: values[i], remaining, 关系: `${values[i]} > ${remaining}` },
        caption: `values[${i}] = ${values[i]} > remaining = ${remaining}，第 13 行 break 结束本层循环`,
        title: `第 13 行剪枝：values[${i}]=${values[i]} 已经超过剩余 ${remaining}，直接 break`,
        text: `因为 values 已经升序排列，第 ${i} 项是 ${values[i]} 都超过剩余额度 ${remaining}，后面的 ${values.slice(i + 1).join('、') || '所有项'}只会更大，再加进去结果必为负，所以用 break 一次跳出，而不是 continue 白试。`,
        tone: 'info'
      });
      break;
    }

    path.push(values[i]);
    const nextFirst = buggy ? i + 1 : i;
    frames.push({
      rows: makeRows(first, i, remaining - values[i], path, result),
      graph: makeGraph({ curNodeId: nodeByState[skey(nextFirst, remaining - values[i], path)] || nodeId, stackIds, savedIds, doneIds, badgeText: '选' + values[i] }),
      lines: [14, 15],
      vars: { i, 选中值: values[i], 下一层first: nextFirst, 剩余额度: remaining - values[i] },
      caption: `选 values[${i}]=${values[i]}：path.push_back，传 first=${nextFirst}、remaining=${remaining - values[i]}`,
      title: `第 14–15 行：选 ${values[i]}，下一层起点传 ${buggy ? 'i+1 = ' + (i + 1) : 'i = ' + i}`,
      text: `把 ${values[i]} 加入 path（现为 ${fmtArr(path)}），剩余额度从 ${remaining} 扣掉 ${values[i]} 变成 ${remaining - values[i]}。` +
        (buggy
          ? `错法把下一层的 first 传成了 \`i+1 = ${i + 1}\`，意思是"${values[i]}"从下一刻起不许再选！这就把需要重复使用同一个数（例如 2+2）的组合整条剪掉了。`
          : `因为允许同一个数字无限制重复使用，下一层传 \`first = i\`（仍是 ${i}），所以还能再选一次 ${values[i]}；同时又不退回到比 i 小的下标，避免了换序重复。`),
      tone: buggy ? 'warn' : 'info'
    });

    fill(nextFirst, remaining - values[i], nodeByState[skey(nextFirst, remaining - values[i], path)] || null);
    path.pop();
    doneIds.add(nodeId);
    frames.push({
      rows: makeRows(first, i, remaining, path, result),
      graph: makeGraph({ curNodeId: nodeId, stackIds, savedIds, doneIds, badgeText: '撤' + values[i] }),
      line: 16,
      vars: { 弹出: values[i], path: fmtArr(path) },
      caption: `返回后 path.pop_back() 弹出 ${values[i]} → ${fmtArr(path)}，++i 试下一个候选`,
      title: `第 16 行：撤销本次选的 ${values[i]}，回到本层循环`,
      text: `子调用返回后撤销刚加的 ${values[i]}，path 恢复为 ${fmtArr(path)}。本层循环 ++i 继续尝试第 ${i + 1} 个候选。`,
      tone: 'info'
    });
  }
  stackIds.pop();
}

fill(0, target, nodeByState[skey(0, target, [])]);

// 独立参考组合总和（多重集合排序后比较）
const refCombs = [];
(function combSumRef(start, remain, cur) {
  if (remain === 0) { refCombs.push(cur.slice()); return; }
  for (let i = start; i < m; i++) {
    if (values[i] > remain) break;
    cur.push(values[i]);
    combSumRef(i, remain - values[i], cur);
    cur.pop();
  }
})(0, target, []);
const canon = list => list.map(x => JSON.stringify(x)).sort().join('|');
const wrong = buggy && canon(result) !== canon(refCombs);

frames.push({
  rows: [
    makeRows(0, undefined, 0, path, result)[0],
    makeRows(0, undefined, target, path, result)[1],
    makeRows(0, undefined, 0, path, result)[2],
    {
      label: `结果${result.length}`,
      cells: result.length
        ? result.map(a => ({ v: fmtArr(a), text: fmtArr(a), cls: wrong ? 'warn' : 'answer' }))
        : [{ v: '空', cls: wrong ? 'warn' : 'placeholder' }],
      pointers: [], boxes: []
    }
  ],
  graph: makeGraph({ hlCurrent: false, savedIds, doneIds }),
  line: 29,
  vars: wrong
    ? { 错法组合数: result.length, 正确组合数: refCombs.length }
    : { 组合总数: result.length, 正确答案数: refCombs.length },
  caption: `combinationSum 返回 ${result.length} 个组合（正确答案 ${refCombs.length} 个） · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法只找到 ${result.length} 组，漏掉了需要重复选同一数的组合`
    : (buggy ? `本例错法返回 ${result.length} 组（碰巧同正确答案）` : `组合总和完成：共 ${result.length} 种搭配`),
  text: wrong
    ? `错法返回 ${JSON.stringify(result)}，正确应为 ${JSON.stringify(refCombs)}。比如用候选 [2] 凑 target=4 时，选第一个 2 后下一层从 i+1=1 开始，数组已经到头了，唯一解 [2,2] 被剪没了。`
    : (buggy
      ? `本题只要所有组合都不需要重复使用同一个值（每个被选数字在解里恰好出现一次），传 i+1 碰巧也能把答案找全。换「[2] 目标4」或「2 3 6 7 目标 7」立即漏解。`
      : `排序让超额的值可以用 break 一次剪干净，而下一层传 i 既允许同一个数重复选，又维持了不下降顺序杜绝换序重复。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "39",
    "title": "力扣 39 组合总和（可重复选：下一层从 i 起 + break 剪枝）",
    "modes": [
        {"key": "main", "label": "与提交版一致（递归传 i 可重复选）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：递归传 i+1 禁止重复选", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选候选与目标：",
    "custom_placeholder": "格式 候选 | 目标，如 2 3 6 7 | 7（target≤12）",
    "cases": [
        {"label": "示例1 [2,3,6,7]|7", "input": {"candidates": [2, 3, 6, 7], "target": 7}, "customText": "2 3 6 7 | 7"},
        {"label": "示例3 [2]|1 碰巧同", "input": {"candidates": [2], "target": 1}, "customText": "2 | 1"},
        {"label": "错法典型 [2]|4 漏[2,2]", "input": {"candidates": [2], "target": 4}, "customText": "2 | 4"},
        {"label": "无序输入 [7,3,2]|6", "input": {"candidates": [7, 3, 2], "target": 6}, "customText": "7 3 2 | 6"},
        {"label": "候选过大 [3,5]|4 碰巧同", "input": {"candidates": [3, 5], "target": 4}, "customText": "3 5 | 4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
