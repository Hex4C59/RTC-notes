from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/77.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "value <= last",
    "value < last "
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "outline", "color": "orange", "text": "循环上界 last 允许选择的数字（含等号）"},
    {"type": "fill", "color": "blue", "text": "当前循环尝试的 value"},
    {"type": "fill", "color": "green", "text": "已选进 path 的数字 / 已存满 k 个的结果"},
    {"type": "dashed", "color": "slate", "text": "因上界剪枝而不选的尾部数字"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "错法循环 value < last 仍会尝试的数字"},
    {"type": "fill", "color": "rose", "text": "被错法用 value<last 多排除掉的边界 value=last"},
    {"type": "fill", "color": "green", "text": "错法成功保存的组合"},
]

PARSE_JS = r"""
const raw = String(text).replace(/[()]/g, ' ').replace(/[,，|]/g, ' ').trim();
const parts = raw.split(/\s+/).filter(Boolean).map(Number);
if (parts.length !== 2) throw new Error('请按「n k」格式输入两个整数，例如 4 2');
const [n, k] = parts;
if (!Number.isInteger(n) || !Number.isInteger(k) || n < 1 || n > 5 || k < 1 || k > n) {
  throw new Error('需满足 1 <= k <= n <= 5（限制 n<=5 保证决策树与帧数清晰可读）');
}
return { n, k };
"""

GENERATOR_JS = r"""
const n = input.n, k = input.k;
const buggy = modeKey === 'buggy';
const C = (a, b) => { if (b < 0 || b > a) return 0; let r = 1; for (let i = 1; i <= b; i++) r = r * (a - i + 1) / i; return Math.round(r); };
const expectedCount = C(n, k);

// 构建搜索树节点：key 用所选数字路径编码（根为空）
// 预先算出可达节点并布局：第 depth 层（已选个数）对应 y
const nodes = [], byId = {}, leaves = [];
const buildTree = (first, missing, path, parentId) => {
  const id = 't' + nodes.length;
  const depth = path.length;
  const last = n - missing + 1;
  const tn = { id, first, last, missing, vals: path.slice(), depth, parentId, kids: [], skipVals: [] };
  nodes.push(tn); byId[id] = tn;
  if (missing === 0) { leaves.push(tn); return tn; }
  const limit = buggy ? last - 1 : last;
  for (let value = first; value <= limit; value++) {
    tn.kids.push(buildTree(value + 1, missing - 1, path.concat(value), id));
  }
  return tn;
};
const root = buildTree(1, k, [], null);
const allNodes = nodes.slice();
const treeRoot = nodes[0];

// 用真实 C++ main 对应的合法树作为背景骨架，但展示错法时把被剪分支用红色虚线标出
// 重算一棵「完整应有」树用于静态布局，保证 main / buggy 两模式坐标完全一致、可对比
const fullNodes = [], fullById = {}, fullLeaves = [];
let nodeSeq = 0;
const buildFull = (first, missing, path, parentId) => {
  const id = 't' + (nodeSeq++);
  const last = n - missing + 1;
  const tn = { id, first, last, missing, vals: path.slice(), depth: path.length, parentId, kids: [], fullLimit: last, lastChildKey: null };
  fullNodes.push(tn); fullById[id] = tn;
  if (missing === 0) { fullLeaves.push(tn); return tn; }
  for (let value = first; value <= last; value++) {
    tn.kids.push(buildFull(value + 1, missing - 1, path.concat(value), id));
  }
  return tn;
};
const fullRoot = buildFull(1, k, [], null);

const leafGap = 96;
const span = Math.max(0, (fullLeaves.length - 1) * leafGap);
const W = Math.max(460, span + 140);
const startX = (W - span) / 2;
fullLeaves.forEach((lf, i) => { lf.x = startX + i * leafGap; });
const placeX = tn => {
  if (!tn.kids.length) return tn.x;
  const xs = tn.kids.map(placeX);
  tn.x = (xs[0] + xs[xs.length - 1]) / 2;
  return tn.x;
};
placeX(fullRoot);
fullNodes.forEach(tn => { tn.y = 58 + tn.depth * 74; });
const H = 58 + k * 74 + 64;

// 把运行时递归路径映射到 fullTree 节点 id（按 path 精确匹配）
const keyToFullId = {};
fullNodes.forEach(tn => { keyToFullId[tn.vals.join(',')] = tn.id; });

const fmtArr = a => '[' + a.join(',') + ']';
const makeGraph = opts => {
  const curKey = (opts.path || []).join(',');
  const stackPaths = new Set((opts.stackPaths || []).map(p => p.join(',')));
  const doneIds = new Set(opts.doneIds || []);
  const savedIds = new Set(opts.savedIds || []);
  const prunedKeys = opts.prunedKeys || {}; // nodeId -> Set(value)

  const gn = fullNodes.map(tn => {
    const pKey = tn.vals.join(',');
    const isCur = pKey === curKey && opts.hlCurrent !== false;
    let cls = '';
    if (isCur) cls = opts.curCls || 'compare';
    else if (stackPaths.has(pKey)) cls = 'active';
    else if (savedIds.has(tn.id)) cls = 'answer';
    else if (doneIds.has(tn.id)) cls = 'dim';

    let label = tn.depth === 0 ? '起点' : (tn.depth === k ? fmtArr(tn.vals) : fmtArr(tn.vals));
    if (tn.depth > 0 && tn.depth < k) label = fmtArr(tn.vals);
    const badges = [];
    if (isCur && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    if (opts.prunedHighlight && opts.prunedHighlight[tKeyOf(tn)]) badges.push({ text: '被剪', color: 'rose' });

    return { id: tn.id, x: tn.x, y: tn.y, w: Math.min(96, Math.max(52, label.length * 8 + 12)), h: 36, label, fontSize: 12, cls, badges };
  });
  function tKeyOf(tn) { return tn.vals.join(','); }

  const ge = [];
  fullNodes.forEach(tn => {
    if (tn.parentId === null) return;
    const parent = fullById[tn.parentId];
    const value = tn.vals[tn.vals.length - 1];
    const tKey = tn.vals.join(',');
    const wasPruned = prunedKeys[parent.id] && prunedKeys[parent.id].has(value);
    const onStack = stackPaths.has(tKey) && stackPaths.has(parent.vals.join(','));
    let color = onStack ? 'blue' : (savedIds.has(tn.id) ? 'green' : 'slate');
    if (wasPruned) color = 'rose';
    ge.push({
      from: tn.parentId, to: tn.id,
      color, width: onStack || wasPruned ? 2.2 : 1.3,
      dashed: !!wasPruned, fromPort: 'bottom', toPort: 'top',
      label: ''
    });
  });
  return { width: W, height: H, nodes: gn, edges: ge };
};

const makeRows = (cand, first, last, value, path, result, opts = {}) => [
  {
    label: '1..n',
    cells: Array.from({ length: n }, (_, i) => {
      const v = i + 1;
      let cls = '';
      if (opts.candSet && opts.candSet.has(v)) cls = opts.candCls || 'compare';
      if (opts.dimVals && opts.dimVals.has(v)) cls = 'dim';
      if (opts.roseVals && opts.roseVals.has(v)) cls = 'warn';
      return { v, cls };
    }),
    pointers: value !== undefined && value >= 1 && value <= n ? [{ idx: value - 1, label: `value=${value}`, pos: 'bottom', color: opts.roseVals && opts.roseVals.has(value) ? 'rose' : 'orange' }] : [],
    boxes: last >= first && last >= 1 && first <= n && last <= n && first >= 1
      ? [{ from: first - 1, to: last - 1, color: opts.boxColor || 'green', style: opts.boxStyle || 'dashed', label: opts.boxLabel || `可选 [${first}, ${last}]` }]
      : []
  },
  {
    label: 'path',
    cells: path.length ? path.map(v => ({ v, cls: 'active' })) : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: `结果${result.length}`,
    cells: result.length
      ? result.map(a => ({ v: fmtArr(a), text: fmtArr(a), cls: 'answer' }))
      : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

const path = [];
const result = [];
const frames = [];
const stackPaths = [];
const doneIds = new Set();
const savedIds = new Set();
const prunedKeys = {};

frames.push({
  rows: makeRows([], 1, n - k + 1, undefined, path, result),
  graph: makeGraph({ path: [], stackPaths: [], savedIds, doneIds, prunedKeys }),
  lines: [22, 23, 24],
  vars: { n, k, '1..n 上界': `last = n - missing + 1`, 预期组合数: expectedCount },
  caption: `combine(${n}, ${k})：空 path，调用 choose(first=1, n=${n}, missing=${k})`,
  title: `组合搜索：规定升序，选 k 个即收，不够填就剪枝`,
  text: `把每组数字按从小到大排列，第一次只从 [1, ${n}] 里挑第 1 个数。树上每条边标的是本次选入的数字，到深度 ${k} 的叶子就是选满 ${k} 个的合法组合（本题共 C(${n},${k}) = ${expectedCount} 组）。`,
  tone: 'info'
});

function choose(first, missing, curPath, key) {
  stackPaths.push(curPath.slice());
  if (missing === 0) {
    const resId = keyToFullId[curPath.join(',')];
    result.push(path.slice());
    if (resId) savedIds.add(resId);
    const ret = stackPaths.pop(); doneIds.add(keyToFullId[ret.join(',')]);
    frames.push({
      rows: makeRows([], first, first - 1, undefined, path, result),
      graph: makeGraph({ path: curPath, stackPaths, savedIds, doneIds, prunedKeys, curCls: 'answer', badgeText: '存组合', badgeColor: 'green' }),
      lines: [7, 8, 9],
      vars: { first, missing, 本次保存: fmtArr(path), 'result.size()': result.length },
      caption: `missing == 0：保存组合 ${fmtArr(path)}（第 ${result.length} 个）`,
      title: `已选满 ${k} 个数：保存 ${fmtArr(path)}`,
      text: `参数 missing 表示还差几个没选。当前 missing = 0，说明 path 里已经有 ${k} 个严格递增的数字，第 8 行复制一份存进 result，第 9 行返回（不再读循环上界，所以 first 超过 n 也不会越界）。`,
      tone: 'info'
    });
    return;
  }

  const last = n - missing + 1;
  const curId = keyToFullId[curPath.join(',')];
  frames.push({
    rows: makeRows([], first, last, undefined, path, result, { candSet: new Set(Array.from({ length: Math.max(0, last - first + 1) }, (_, i) => first + i)) }),
    graph: makeGraph({ path: curPath, stackPaths, savedIds, doneIds, prunedKeys }),
    line: 11,
    vars: { first, missing, last: `${n}-${missing}+1=${last}`, 可用个数: Math.max(0, last - first + 1) },
    caption: `计算上界 last = n - missing + 1 = ${last}，本轮只试 first=${first} 到 last=${last}`,
    title: `第 11 行剪枝：本轮 value 只需从 ${first} 试到 ${last}`,
    text: `后面还要选 ${missing} 个数，选完当前这个后至少还要留 ${missing - 1} 个比它大的数。因此当前能选的最大数字是 n − missing + 1 = ${last}：比 ${last} 更大的数一旦选作下一个，后面就凑不够 ${missing} 个了。` +
      (buggy && last >= first ? `（错法把条件改成 \`value < last\`，连 ${last} 本身也不让选。）` : ''),
    tone: 'info'
  });

  const loopLimit = buggy ? last - 1 : last;
  if (buggy && last <= n) {
    if (!prunedKeys[curId || '']) prunedKeys[curId || ''] = new Set();
    if (last >= first) prunedKeys[curId || ''].add(last);
    frames.push({
      rows: makeRows([], first, last, last, path, result, { roseVals: last >= first ? new Set([last]) : new Set(), boxColor: 'rose', boxLabel: `错法上限 ${loopLimit}` }),
      graph: makeGraph({ path: curPath, stackPaths, savedIds, doneIds, prunedKeys: prunedKeys }),
      line: 12,
      vars: { 条件: `value < last (${loopLimit})`, 被排除的等号值: last, 是否够用: last - first + 1 >= 1 ? '恰好够 / 仍需选' : '不够' },
      caption: `错法第 12 行 value < last：value=${last} 不满足严格小于 ${last}，被直接排除`,
      title: `错法在循环入口就漏掉等号：${last} 不被尝试`,
      text: `笔记错法把 \`value <= last\` 写成了 \`value < last\`。last 的定义本身就是“允许选的最大数”（因为选完它之后还差 missing−1 个时，后面从 last+1 到 n 正好有 n−last = missing−1 个数），所以 last 必须能选；改成 < 后所有恰好只够用、必须拿 last 的组合都被剪掉。`,
      tone: 'warn'
    });
  }

  for (let value = first; value <= loopLimit; value++) {
    const availAfter = n - value;
    path.push(value);
    frames.push({
      rows: makeRows([], first, last, value, path, result),
      graph: makeGraph({ path: curPath, stackPaths, savedIds, doneIds, prunedKeys, badgeText: '试' + value }),
      lines: [12, 13, 14],
      vars: { value, first, last, 递归first: value + 1, 递归missing: missing - 1 },
      caption: `push_back(${value}) → path=${fmtArr(path)}，调用 choose(value+1=${value + 1}, missing=${missing - 1})`,
      title: `第 13–14 行：选 ${value}，进入下一层只许选 ≥ ${value + 1} 的数`,
      text: `把 ${value} 追加到 path（当前 ${fmtArr(path)}），下一层从 first = ${value + 1} 开始、还缺 missing = ${missing - 1} 个。起点变成 value+1 保证组合严格递增，不会把 [1,3] 和 [3,1] 重复列两次。（后面从 ${value + 1} 到 ${n} 还剩 ${availAfter} 个数可选。）`,
      tone: 'info'
    });
    choose(value + 1, missing - 1, path.slice(), '');
    path.pop();
    const cId = keyToFullId[path.join(',')];
    if (cId) doneIds.add(cId);
    frames.push({
      rows: makeRows([], first, last, value, path, result),
      graph: makeGraph({ path: curPath, stackPaths, savedIds, doneIds, prunedKeys, badgeText: '退' + value }),
      line: 15,
      vars: { 弹出: value, path: fmtArr(path), 下一value: value + 1 },
      caption: `子调用返回，path.pop_back() 弹出 ${value} → path=${fmtArr(path)}，接着 ++value`,
      title: `第 15 行：撤销 ${value}，for 循环继续试 value = ${value + 1}`,
      text: `子递归负责的所有以 ${value} 开头的分支都已搜完。把末尾的 ${value} 弹掉，path 回到 ${fmtArr(path)}，本层 for 自增后继续尝试下一个数字。`,
      tone: 'info'
    });
  }
  stackPaths.pop();
}

choose(1, k, [], '');

// 独立参考解（升序组合）
const refCombs = [];
(function combRef(start, cur) {
  if (cur.length === k) { refCombs.push(cur.slice()); return; }
  for (let v = start; v <= n; v++) { cur.push(v); combRef(v + 1, cur); cur.pop(); }
})(1, []);
const canon = list => list.map(x => JSON.stringify(x)).sort().join('|');
const wrong = buggy && canon(result) !== canon(refCombs);

frames.push({
  rows: [
    makeRows([], 1, n, undefined, path, result)[0],
    makeRows([], 1, n, undefined, path, result)[1],
    {
      label: `结果${result.length}`,
      cells: result.length
        ? result.map(a => ({ v: fmtArr(a), text: fmtArr(a), cls: wrong ? 'warn' : 'answer' }))
        : [{ v: '空', cls: wrong ? 'warn' : 'placeholder' }],
      pointers: [], boxes: []
    }
  ],
  graph: makeGraph({ hlCurrent: false, savedIds, doneIds, prunedKeys }),
  line: 25,
  vars: wrong
    ? { 错法组合数: result.length, 正确答案数: expectedCount }
    : { 组合总数: result.length, 公式C_n_k: `C(${n},${k})=${expectedCount}` },
  caption: `combine 返回 ${result.length} 个组合（期望 ${expectedCount} 个） · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法只得到 ${result.length} 个组合，漏掉了 ${expectedCount - result.length} 个`
    : (buggy ? `本例错法返回 ${result.length} 个组合（碰巧同正确答案）` : `组合枚举完成：共 ${result.length} 个，符合 C(${n},${k})`),
  text: wrong
    ? `错法得到 ${JSON.stringify(result)}，正确应有 ${expectedCount} 组：${JSON.stringify(refCombs)}。图中红色虚线边表示因为 value < last 而在循环里根本没被试到的分支。注意：缺最后 1 个数时 last=n，但 value=n 不满足 value<last，所以含最大数 n 的组合（至少会有 [..,n]）在错法下必定丢失。`
    : (buggy
      ? `错法排除了上界 last，含最大数 n 的组合在对应层必然漏掉。`
      : `每次只向后选更大的数并设好剪枝上界，所有组合恰好各被生成一次。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "77",
    "title": "力扣 77 组合（回溯 + 上界剪枝 last = n - missing + 1）",
    "modes": [
        {"key": "main", "label": "与提交版一致（value <= last 允许等号）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：value < last 漏掉上界", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选 (n, k)：",
    "custom_placeholder": "格式 n k（1 <= k <= n <= 5），如 4 2",
    "cases": [
        {"label": "示例1 n=4 k=2", "input": {"n": 4, "k": 2}, "customText": "4 2"},
        {"label": "n=1 k=1 错法空数组", "input": {"n": 1, "k": 1}, "customText": "1 1"},
        {"label": "错法典型 n=2 k=2", "input": {"n": 2, "k": 2}, "customText": "2 2"},
        {"label": "n=3 k=2 部分漏", "input": {"n": 3, "k": 2}, "customText": "3 2"},
        {"label": "n=5 k=1 漏[5]", "input": {"n": 5, "k": 1}, "customText": "5 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
