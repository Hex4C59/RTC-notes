from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/78.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        path.pop_back();",
    "        // 错法：漏掉 path.pop_back()"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "当前递归调用 / 调用栈上的祖先（决策树下标 i 待决定）"},
    {"type": "outline", "color": "orange", "text": "正在执行的当前节点"},
    {"type": "fill", "color": "green", "text": "已保存到 result 的子集叶子 / path 已选元素"},
    {"type": "dashed", "color": "slate", "text": "已返回完成的子树（变淡）"},
]

LEGEND_BUGGY = [
    {"type": "outline", "color": "orange", "text": "当前递归节点"},
    {"type": "fill", "color": "green", "text": "已保存的 path 副本（可能含残留值）"},
    {"type": "fill", "color": "rose", "text": "错法未弹出而残留在共享 path 里的元素"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入 1~3 个互不相同的整数，例如 1 2 3');
const nums = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 1 || nums.length > 3) throw new Error('为看清整棵决策树，自定义限 1~3 个元素');
if (nums.some(v => !Number.isInteger(v) || v < -99 || v > 99)) throw new Error('每个元素需为 -99~99 的整数');
if (new Set(nums).size !== nums.length) throw new Error('本题要求 nums 中元素互不相同');
return { nums };
"""

GENERATOR_JS = r"""
const nums = input.nums.slice();
const n = nums.length;
const buggy = modeKey === 'buggy';

// 静态满二叉决策树：第 d 层对应决定下标 d 的元素，左支不选、右支选
const nodesByKey = {};
const leaves = [];
const allNodes = [];
const buildTree = (depth, key, parentKey) => {
  const node = { key, parentKey, depth, kids: [], leafKey: key };
  allNodes.push(node);
  nodesByKey[key] = node;
  if (depth === n) {
    leaves.push(node);
    return node;
  }
  node.kids.push(buildTree(depth + 1, key + '0', key));
  node.kids.push(buildTree(depth + 1, key + '1', key));
  return node;
};
buildTree(0, '', null);

const leafGap = 84;
const treeSpan = Math.max(0, (leaves.length - 1) * leafGap);
const W = Math.max(480, treeSpan + 140);
const startX = (W - treeSpan) / 2;
leaves.forEach((lf, i) => { lf.x = startX + i * leafGap; });
const layoutX = node => {
  if (node.depth === n) return node.x;
  const xs = node.kids.map(layoutX);
  node.x = (xs[0] + xs[xs.length - 1]) / 2;
  return node.x;
};
layoutX(allNodes[0]);
allNodes.forEach(node => { node.y = 58 + node.depth * 68; });
const H = 58 + n * 68 + 56;

const fmtArr = a => '[' + a.join(',') + ']';
const fmtNested = list => '[' + list.map(a => fmtArr(a)).join(', ') + ']';

const makeGraph = opts => {
  const curKey = opts.curKey || '';
  const stackKeys = new Set(opts.stackKeys || []);
  const doneKeys = new Set(opts.doneKeys || []);
  const savedLeafKeys = new Set(opts.savedLeafKeys || []);
  const nodes = allNodes.map(nd => {
    let cls = '';
    if (nd.key === curKey && opts.hlCurrent !== false) cls = opts.curCls || 'compare';
    else if (stackKeys.has(nd.key)) cls = 'active';
    else if (savedLeafKeys.has(nd.key)) cls = 'answer';
    else if (doneKeys.has(nd.key)) cls = 'dim';

    const label = nd.depth === n ? '叶子' : `${nums[nd.depth]}?`;
    const badges = [];
    if (nd.key === curKey && opts.badgeText) {
      badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    }
    return { id: 'n_' + (nd.key || 'root'), x: nd.x, y: nd.y, w: 58, h: 34, label, fontSize: 13, cls, badges };
  });
  const edges = [];
  allNodes.forEach(nd => {
    if (!nd.parentKey && nd.depth !== 0) return;
    if (nd.parentKey === null) return;
    const pKey = nd.parentKey;
    const pNode = nodesByKey[pKey];
    const onPath = (curKey === nd.key || (curKey.startsWith(nd.key) && curKey.length > nd.key.length)) && curKey.startsWith(pKey) && stackKeys.has(pKey);
    const isRight = nd.key.endsWith('1');
    let color = onPath ? 'blue' : 'slate';
    let width = onPath ? 2.4 : 1.4;
    if (savedLeafKeys.has(nd.key)) { color = 'green'; width = 1.8; }
    edges.push({
      from: 'n_' + (pKey || 'root'), to: 'n_' + nd.key,
      color, width, fromPort: 'bottom', toPort: 'top',
      label: isRight ? '选' : '不选'
    });
  });
  return { width: W, height: H, nodes, edges };
};

const makeRows = (index, path, result, opts = {}) => [
  {
    label: 'nums',
    cells: nums.map((v, i) => ({
      v,
      cls: i === index ? (opts.indexCls || 'compare') : (i < index ? 'dim' : '')
    })),
    pointers: index < n ? [{ idx: index, label: `index=${index}`, pos: 'bottom', color: 'orange' }] : [],
    boxes: []
  },
  {
    label: 'path',
    cells: path.length
      ? path.map((v, i) => ({ v, cls: opts.residueFrom !== undefined && i >= opts.residueFrom ? 'warn' : 'active' }))
      : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: `结果${result.length}`,
    cells: result.length
      ? result.map((sub, i) => { const full = fmtArr(sub); const txt = full.length <= 6 ? full : `第${i + 1}组`; return { v: txt, text: txt, cls: i === result.length - 1 && opts.lastSavedCls ? opts.lastSavedCls : 'answer' }; })
      : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

const path = [];
const result = [];
const frames = [];
const doneKeys = new Set();
const savedLeafKeys = new Set();
const stackKeys = new Set();

const stackList = () => Array.from(stackKeys);

frames.push({
  rows: makeRows(0, path, result),
  graph: makeGraph({ curKey: '', stackKeys: [], savedLeafKeys, doneKeys, badgeText: '入口' }),
  lines: [20, 21, 22],
  vars: { n, 'path.size()': 0, 'result.size()': 0 },
  caption: '创建空 path 和空 result，调用 decide(nums, 0, path, result)',
  title: '子集回溯：每个下标决定「不选」还是「选」',
  text: `树按固定下标顺序逐层展开：第 0 层决定 nums[0] = ${nums[0]} 要不要，往左是「不选」（第 11 行直接递归 index+1），往右是「选」（第 12 行先 push_back 再递归）。到 index == ${n} 的叶子时，把当前 path 复制一份存进 result。`,
  tone: 'info'
});

function decide(index, key) {
  stackKeys.add(key);
  const parentSnap = Array.from(stackKeys);
  if (index === n) {
    result.push(path.slice());
    savedLeafKeys.add(key);
    stackKeys.delete(key);
    doneKeys.add(key);
    frames.push({
      rows: makeRows(n, path, result, { lastSavedCls: 'answer' }),
      graph: makeGraph({ curKey: key, stackKeys: stackList(), savedLeafKeys, doneKeys, curCls: 'answer', badgeText: '保存', badgeColor: 'green' }),
      lines: [8, 9],
      vars: { index, 本次保存: fmtArr(path), 'result.size()': result.length },
      caption: `index == ${n}：result.push_back(path) 保存 ${fmtArr(path)}`,
      title: `到达叶子：保存子集 ${fmtArr(path)}（第 ${result.length} 个）`,
      text: `下标 index = ${index} 已等于数组长度 ${n}，所有位置都决定完了。第 8 行把当前 path 的**独立副本**存进 result，第 9 行 return 返回上一层。result 里现在共有 ${result.length} 个子集。`,
      tone: 'info'
    });
    return;
  }

  // 分支 1：不选 nums[index]
  frames.push({
    rows: makeRows(index, path, result),
    graph: makeGraph({ curKey: key, stackKeys: stackList(), savedLeafKeys, doneKeys, badgeText: '不选' }),
    lines: [7, 11],
    vars: { index, 当前元素: nums[index], 决定: '不选' },
    caption: `index=${index}：先走「不选」分支 decide(index+1)，path 仍为 ${fmtArr(path)}`,
    title: `第 11 行：不选 nums[${index}] = ${nums[index]}，直接进入下一层`,
    text: `第 7 行判断 index(${index}) != nums.size()(${n})。第一个递归调用直接传 index+1、不改动 path，代表跳过 ${nums[index]}。`,
    tone: 'info'
  });
  decide(index + 1, key + '0');

  // 分支 2：选 nums[index]（先 push_back）
  const beforeLen = path.length;
  path.push(nums[index]);
  frames.push({
    rows: makeRows(index, path, result),
    graph: makeGraph({ curKey: key, stackKeys: stackList(), savedLeafKeys, doneKeys, badgeText: '选' + nums[index] }),
    lines: [12, 13],
    vars: { index, 选中值: nums[index], path: fmtArr(path) },
    caption: `path.push_back(${nums[index]}) → path=${fmtArr(path)}，再递归 index+1`,
    title: `第 12–13 行：做选择，把 ${nums[index]} 放进 path 后递归`,
    text: `左分支已经返回，现在执行第 12 行 push_back(${nums[index]})，共享的 path 变成 ${fmtArr(path)}，第 13 行带着它进入右分支 index+1。` +
      (buggy && beforeLen > 0 ? ` 注意：由于上层错法漏了 pop_back，path 里还带着之前分支没清掉的值（共 ${beforeLen} 个旧元素）。` : ''),
    tone: 'info'
  });
  decide(index + 1, key + '1');

  // 返回撤销
  if (buggy) {
    doneKeys.add(key);
    stackKeys.delete(key);
    frames.push({
      rows: makeRows(index, path, result, { residueFrom: 0 }),
      graph: makeGraph({ curKey: key, stackKeys: stackList(), savedLeafKeys, doneKeys, curCls: 'warn', badgeText: '未撤销', badgeColor: 'rose' }),
      line: 14,
      vars: { 期望操作: 'path.pop_back()', 错法实际: '未执行 pop', 当前path: fmtArr(path) },
      caption: `错法第 14 行被注释：右分支返回后 path 仍停在 ${fmtArr(path)}，没有弹出末项！`,
      title: `错法回溯没复原：path 仍残留为 ${fmtArr(path)}`,
      text: `右分支搜索结束后，正常代码应执行第 14 行 \`path.pop_back()\` 把刚选的值撤掉；错法把这一行删掉了。当前层 return 后，共享的 path 没有恢复成本层进入时的样子，下一层的兄弟分支或上层调用会继续带着这些残留值往后排。`,
      tone: 'warn'
    });
  } else {
    const popped = path.pop();
    doneKeys.add(key);
    stackKeys.delete(key);
    frames.push({
      rows: makeRows(index, path, result),
      graph: makeGraph({ curKey: key, stackKeys: stackList(), savedLeafKeys, doneKeys, badgeText: '退回' }),
      line: 14,
      vars: { 弹出值: popped, path: fmtArr(path) },
      caption: `path.pop_back() 弹出 ${popped}，恢复为 ${fmtArr(path)}，本层返回`,
      title: `第 14 行：撤销选择，path 恢复为 ${fmtArr(path)}`,
      text: `右分支搜完后执行 path.pop_back()，把本层第 12 行加入的 ${popped} 从末尾拿走。path 是本层调用前共享的状态，上层换下一个决定时不会受到本层干扰。`,
      tone: 'info'
    });
  }
}

decide(0, '');

// 独立参考子集（用于本帧内对错判定）
const refSubsets = [];
(function genRef(pos, cur) {
  if (pos === n) { refSubsets.push(cur.slice()); return; }
  genRef(pos + 1, cur);
  cur.push(nums[pos]); genRef(pos + 1, cur); cur.pop();
})(0, []);
const canonSet = list => list.map(x => JSON.stringify(x)).sort().join('|');
const sameAsRef = canonSet(result) === canonSet(refSubsets);
const wrong = buggy && !sameAsRef;

frames.push({
  rows: [
    makeRows(n, path, result, result.length && wrong ? { lastSavedCls: 'warn' } : {})[0],
    makeRows(n, path, result)[1],
    {
      label: `结果${result.length}`,
      cells: result.length
        ? result.map((sub, i) => { const full = fmtArr(sub); const txt = full.length <= 6 ? full : `第${i + 1}组`; return { v: txt, text: txt, cls: wrong ? 'warn' : 'answer' }; })
        : [{ v: '空', cls: wrong ? 'warn' : 'placeholder' }],
      pointers: [], boxes: []
    }
  ],
  graph: makeGraph({ hlCurrent: false, savedLeafKeys, doneKeys }),
  line: 23,
  vars: wrong
    ? { 错法子集数: result.length, 正确子集数: refSubsets.length, 返回path: fmtArr(path) }
    : { 子集总数: result.length, 预期数量: `${n} 个元素应为 2^${n}=${Math.pow(2, n)}` },
  caption: `subsets 返回共 ${result.length} 个子集${result.some(x => fmtArr(x).length > 6) ? '（格子标「第k组」，完整依次为 ' + fmtNested(result) + '）' : ''} · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法返回 ${result.length} 个子集（正确应为 ${refSubsets.length} 个且无重复）`
    : (buggy ? `本例错法返回 ${result.length} 个子集（碰巧与正确结果一致）` : `子集枚举完成：共 ${result.length} 个子集，不重不漏`),
  text: wrong
    ? `错法返回了 ${fmtNested(result)}。多出来的项（如带旧分支残留数字、顺序颠倒或重复出现的组合）都来自第 14 行没把刚选进共享 path 的数弹出去。`
    : (buggy
      ? `当 nums 只有 1 个元素时，「不选」分支结束后 path 仍为空，「选」分支加进去的是最后一个元素，后面没有兄弟分支再受影响，所以漏掉一次 pop_back 在本例碰巧没改变最终结果。换 [2,5] 或 [1,2,3] 立即看到残留。`
      : `每个下标的「不选」与「选」两路互斥且覆盖全部可能，进入下一层前路径正确、返回后撤销干净，最终得到 2^${n} = ${Math.pow(2, n)} 个子集（含空集）。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "78",
    "title": "力扣 78 子集（回溯：每个下标的选与不选）",
    "modes": [
        {"key": "main", "label": "与提交版一致（返回时 pop_back 撤销）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：漏掉 path.pop_back()", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组：",
    "custom_placeholder": "1~3 个互不相同整数（空格分隔），如 1 2 3",
    "cases": [
        {"label": "示例1 [1,2,3]", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "示例2 [0] 碰巧同", "input": {"nums": [0]}, "customText": "0"},
        {"label": "错法典型 [2,5]", "input": {"nums": [2, 5]}, "customText": "2 5"},
        {"label": "最小触发 [1,2]", "input": {"nums": [1, 2]}, "customText": "1 2"},
        {"label": "含负数 [-1,4]", "input": {"nums": [-1, 4]}, "customText": "-1 4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
