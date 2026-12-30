from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/46.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("            used[index] = false;", "            // 错法：漏掉恢复 used")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前递归所在的搜索路径"},
    {"type": "fill", "color": "blue", "text": "当前所在的树节点"},
    {"type": "fill", "color": "green", "text": "已经存入 answers 的满长排列叶子"},
    {"type": "outline", "color": "orange", "text": "本轮 for 正在尝试的下标"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前路径上的节点"},
    {"type": "fill", "color": "green", "text": "成功保存下来的排列（数量偏少）"},
    {"type": "fill", "color": "rose", "text": "因为 used 没复原而被漏掉的排列叶子"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入 1~3 个互不相同的整数，例如 1 2 3');
const nums = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 1 || nums.length > 3) throw new Error('为了看清整棵搜索树，自定义最多演示 3 个元素');
if (nums.some(v => !Number.isInteger(v) || v < -9 || v > 99)) throw new Error('元素需为 -9~99 的整数（两位数以内方便画节点）');
if (new Set(nums).size !== nums.length) throw new Error('全排列要求数组元素互不相同');
return { nums };
"""

GENERATOR_JS = r"""
const nums = input.nums.slice();
const n = nums.length;
const buggy = modeKey === 'buggy';
const leafFactorial = n === 1 ? 1 : (n === 2 ? 2 : 6);

// 预先生成完整静态决策树，用于展示搜索全貌与最后哪些叶子被漏掉
const treeNodes = [];
const buildTrie = (prefixIdx, parentKey) => {
  const key = prefixIdx.length ? prefixIdx.join(',') : 'ROOT';
  const tn = { key, prefixIdx: prefixIdx.slice(), parentKey, depth: prefixIdx.length, kids: [] };
  treeNodes.push(tn);
  if (prefixIdx.length < n) {
    for (let i = 0; i < n; i++) {
      if (!prefixIdx.includes(i)) {
        const child = buildTrie(prefixIdx.concat(i), key);
        tn.kids.push(child);
      }
    }
  }
  return tn;
};
const rootNode = buildTrie([], null);

let leafCursor = 0;
const placeTree = tn => {
  if (tn.depth === n) {
    tn.x = 58 + leafCursor * 100;
    leafCursor++;
  } else {
    tn.kids.forEach(k => placeTree(k));
    tn.x = tn.kids.length ? tn.kids.reduce((s, k) => s + k.x, 0) / tn.kids.length : 60;
  }
  tn.y = 54 + tn.depth * 72;
};
placeTree(rootNode);

const allLeafKeys = treeNodes.filter(tn => tn.depth === n).map(tn => tn.key);
const keyForIdxPath = idxs => (idxs.length ? idxs.join(',') : 'ROOT');
const leafKeyOfVals = vals => vals.map(v => nums.indexOf(v)).join(',');

const makeGraph = (opts = {}) => {
  const leafCount = Math.max(allLeafKeys.length, 1);
  const W = Math.max(560, 116 + (leafCount - 1) * 100);
  const H = 54 + n * 72 + 52;
  const curPath = opts.idxPath || [];
  const currentKey = keyForIdxPath(curPath);
  const stackKeys = new Set();
  for (let d = 0; d <= curPath.length; d++) stackKeys.add(keyForIdxPath(curPath.slice(0, d)));

  const savedKeys = new Set(opts.savedKeys || []);
  const missingSet = new Set(opts.missingKeys || []);
  const doneSet = opts.doneNodes || new Set();

  const gn = treeNodes.map(tn => {
    const pathVals = tn.prefixIdx.map(i => nums[i]);
    let cls = '';
    if (missingSet.has(tn.key)) cls = 'warn';
    else if (savedKeys.has(tn.key)) cls = 'answer';
    else if (tn.key === currentKey && opts.hlCurrent) cls = opts.curCls || 'compare';
    else if (stackKeys.has(tn.key)) cls = 'active';
    else if (doneSet.has(tn.key) && tn.depth < n) cls = 'dim';

    const badges = [];
    if (tn.key === currentKey && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'blue' });
    if (missingSet.has(tn.key)) badges.push({ text: '漏掉', color: 'rose' });
    return {
      id: 'tn_' + tn.key, x: tn.x, y: tn.y, w: 88, h: 36,
      label: pathVals.length ? pathVals.join(',') : '∅',
      sub: '', fontSize: 13, cls, badges
    };
  });
  const ge = treeNodes.filter(tn => tn.parentKey).map(tn => {
    const pk = tn.parentKey;
    const onStack = stackKeys.has(tn.key) && stackKeys.has(pk);
    return {
      from: 'tn_' + pk, to: 'tn_' + tn.key,
      color: missingSet.has(tn.key) ? 'rose' : (onStack ? 'blue' : (savedKeys.has(tn.key) ? 'green' : 'slate')),
      width: onStack ? 2.4 : 1.4,
      fromPort: 'bottom', toPort: 'top'
    };
  });
  return { width: W, height: H, nodes: gn, edges: ge };
};

const fmtPerm = arr => arr.join(',');
const makeRows = (used, path, answers, opts = {}) => [
  {
    label: 'nums',
    cells: nums.map((v, i) => ({ v, cls: opts.index === i ? 'compare' : (used[i] ? 'dim' : '') })),
    pointers: opts.index !== undefined ? [{ idx: opts.index, label: `index=${opts.index}`, pos: 'bottom', color: 'orange' }] : [],
    boxes: []
  },
  {
    label: 'used 标记',
    cells: used.map(u => ({ v: u ? 1 : 0, cls: u ? (opts.stuckIdx !== undefined && opts.stuckIdx.length ? 'warn' : 'active') : '' })),
    pointers: [], boxes: []
  },
  {
    label: 'path 当前',
    cells: path.length ? path.map(v => ({ v, cls: 'active' })) : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: `已存(${answers.length})`,
    cells: answers.length ? answers.map(a => ({ v: fmtPerm(a), text: fmtPerm(a), cls: 'answer' })) : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

// 独立暴力参考全排列（多重集核对）
const refPerms = [];
(function refSearch(p, u) {
  if (p.length === n) { refPerms.push(p.slice()); return; }
  for (let i = 0; i < n; i++) if (!u[i]) {
    u[i] = true; p.push(nums[i]);
    refSearch(p, u);
    p.pop(); u[i] = false;
  }
})([], new Array(n).fill(false));

const used = new Array(n).fill(false);
const path = [], idxPath = [];
const answers = [];
const doneNodes = new Set();
const frames = [];

frames.push({
  rows: makeRows(used, path, answers),
  graph: makeGraph({ idxPath, hlCurrent: true, badgeText: '入口' }),
  lines: [22, 23, 24, 25],
  vars: { n, 已存排列数: 0, 应有排列数: refPerms.length },
  caption: `初始化空 path 和 ${n} 个 false 的 used，进入 search`,
  title: '回溯搜索：决策树上的选择、递归与撤销',
  text: `树每一层代表 path 里多选一个元素：根是空路径，往下每条边选一个未使用的下标。叶子有 ${n} 个数，代表一个完整排列（n=${n} 时正确全排列应有 ${refPerms.length} 个）。下面 used 行用 T/F 标出每个下标当前是否被占用。`,
  tone: 'info'
});

const search = () => {
  const curIdxPath = idxPath.slice();
  const curVals = curIdxPath.map(i => nums[i]);
  if (path.length === nums.length) {
    answers.push(path.slice());
    doneNodes.add(keyForIdxPath(curIdxPath));
    frames.push({
      rows: makeRows(used, path, answers),
      graph: makeGraph({ idxPath: curIdxPath, hlCurrent: true, curCls: 'answer', badgeText: '保存', badgeColor: 'blue', savedKeys: answers.map(a => leafKeyOfVals(a)), doneNodes }),
      line: 7,
      vars: { 已保存数: answers.length, 本次保存: fmtPerm(curVals) },
      caption: `path.size() == ${n}：保存排列 ${fmtPerm(curVals)}（第 ${answers.length} 个）`,
      title: `到达满长叶子：保存排列 ${fmtPerm(curVals)}`,
      text: `第 6 行 ` + '`path.size() == nums.size()`' + ` 成立，第 7 行 \`answers.push_back(path)\` 把当前 path 复制一份存进答案列表（目前已有 ${answers.length} 个），第 8 行 return 返回上一层。存的是副本，等下 path 往回退不会影响这片已经存下的叶子。`,
      tone: 'info'
    });
    return;
  }

  for (let index = 0; index < n; ++index) {
    if (used[index]) {
      frames.push({
        rows: makeRows(used, path, answers, { index }),
        graph: makeGraph({ idxPath: curIdxPath, hlCurrent: true, savedKeys: answers.map(a => leafKeyOfVals(a)), doneNodes }),
        line: 11,
        vars: { index, 'used[index]': 'true' },
        caption: `index = ${index} 时 used[${index}] = true，continue 跳过值 ${nums[index]}`,
        title: `第 11 行：used[${index}] 已是 true，跳过值 ${nums[index]}`,
        text: `used[${index}] = true 表示这个下标对应的值 ${nums[index]} 已经占在当前祖先路径上，不能再选第二次。执行 continue 试下一个 index。`,
        tone: 'info'
      });
      continue;
    }

    used[index] = true;
    path.push(nums[index]);
    idxPath.push(index);
    frames.push({
      rows: makeRows(used, path, answers, { index }),
      graph: makeGraph({ idxPath: idxPath.slice(), hlCurrent: true, badgeText: '选' + nums[index], savedKeys: answers.map(a => leafKeyOfVals(a)), doneNodes }),
      lines: [12, 13],
      vars: { index, 选中值: nums[index], path: fmtPerm(path) },
      caption: `used[${index}]=true，path.push_back(${nums[index]}) → path=${fmtPerm(path)}`,
      title: `第 12–13 行：做选择，把 ${nums[index]} 放进 path`,
      text: `used[${index}] 置为 true 并 push 值 ${nums[index]}，path 变为 ${fmtPerm(path)}。第 14 行递归调用 search 继续填下一个位置。`,
      tone: 'info'
    });

    search();

    path.pop();
    idxPath.pop();
    if (!buggy) used[index] = false;
    doneNodes.add(keyForIdxPath(curIdxPath.concat(index)));

    frames.push({
      rows: makeRows(used, path, answers, { stuckIdx: buggy ? [index] : [] }),
      graph: makeGraph({ idxPath: idxPath.slice(), hlCurrent: true, badgeText: '退回', savedKeys: answers.map(a => leafKeyOfVals(a)), doneNodes }),
      lines: [15, 16],
      vars: buggy ? { path弹出: nums[index], used状态: `used[${index}] 仍为 T` } : { path弹出: nums[index], 恢复used: `used[${index}]=F` },
      caption: buggy
        ? `path 弹出 ${nums[index]}，但 used[${index}] 没复原，仍是 T`
        : `回溯恢复现场：path 弹出 ${nums[index]}，used[${index}] 设回 false`,
      title: buggy ? `错法回溯只退了一半：used[${index}] 还卡在 T` : `第 15–16 行：撤销选择，path 和 used 都恢复原样`,
      text: buggy
        ? `子递归返回后，第 15 行 pop_back 把 ${nums[index]} 从 path 末尾去掉了，path 现在回到 ${fmtPerm(path)}；但错法删掉了第 16 行 \`used[index] = false;\`，used[${index}] 仍是红底的 T。外层循环继续试后面的兄弟下标时，会把 ${nums[index]} 误判成“还在当前路径里”而跳过，甚至回到根后首元素也被卡住。`
        : `子递归搜完后必须撤销刚才的选择：path 弹出 ${nums[index]}，used[${index}] 恢复 false。这样上层循环换下一个兄弟下标时，used 表精确反映的只是“当前祖先路径正在用的下标”。`,
      tone: buggy ? 'warn' : 'info'
    });
  }
};

search();

const canon = list => list.map(p => JSON.stringify(p)).sort().join('|');
const wrong = buggy && canon(answers) !== canon(refPerms);
const foundKeys = new Set(answers.map(a => leafKeyOfVals(a)));
const missingPerms = [];
if (wrong) {
  const foundCanon = new Set(answers.map(p => JSON.stringify(p)));
  refPerms.forEach(p => { if (!foundCanon.has(JSON.stringify(p))) missingPerms.push(p); });
}
const missingKeys = wrong ? allLeafKeys.filter(k => !foundKeys.has(k)) : [];

frames.push({
  rows: [
    { label: '最终 used', cells: used.map(u => ({ v: u ? 1 : 0, cls: u ? 'warn' : '' })), pointers: [], boxes: [] },
    { label: '已找到排列', cells: answers.length ? answers.map(a => ({ v: fmtPerm(a), text: fmtPerm(a), cls: wrong ? 'warn' : 'answer' })) : [{ v: '空', cls: 'warn' }], pointers: [], boxes: [] },
    { label: '漏掉的排列', cells: missingPerms.length ? missingPerms.map(p => ({ v: fmtPerm(p), text: fmtPerm(p), cls: 'warn' })) : [{ v: wrong ? '无' : '无', cls: 'placeholder' }], pointers: [], boxes: [] }
  ],
  graph: makeGraph({ savedKeys: answers.map(a => leafKeyOfVals(a)), missingKeys }),
  line: 26,
  vars: wrong ? { 错法结果: answers.length + ' 个排列', 正确答案: refPerms.length + ' 个排列' } : { 排列个数: answers.length },
  caption: `permute 返回共 ${answers.length} 个排列 · 答案JSON：` + JSON.stringify(answers),
  title: wrong
    ? `错法只找出 ${answers.length} 个排列，漏掉了 ${missingPerms.length} 个（正确应有 ${refPerms.length} 个）`
    : (buggy ? `本例返回 ${answers.length} 个排列（碰巧与正确答案一致）` : `全排列完成：共 ${answers.length} 个排列`),
  text: wrong
    ? `错法实际只返回了 ${answers.map(fmtPerm).join('、')}。树上标红「漏掉」的叶子代表没被走到的排列：${missingPerms.map(fmtPerm).join('、')}。原因在回溯第 16 行没把 used 设回 false：path 虽然弹空了，used 表却一路被占成 ${used.map(u => u ? 'T' : 'F').join('')}，后续分支一看到 used 为 true 就跳过，整棵树的右边一大片根本没展开。`
    : (buggy
      ? `当 n = ${n} 时循环最多只走 ${n} 次，${n === 1 ? '只有一个元素，根本没有回溯后再进入兄弟分支的机会，' : ''}错法碰巧返回了全部 ${answers.length} 个排列。点「错法典型 [1,2]」或「示例1 [1,2,3]」看漏掉的叶子变红。`
      : `搜索与撤销成对出现，used 标记只在当前祖先路径上为 true，所有 ${leafFactorial} 个合法排列都恰好被找到一次（图中 ${answers.length} 片叶子全部变绿）。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "46",
    "title": "力扣 46 全排列（回溯：选择、递归、撤销 used）",
    "modes": [
        {"key": "main", "label": "与提交版一致（回溯恢复 used=false）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：漏掉 used[index] = false", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组：",
    "custom_placeholder": "1~3 个互不相同整数（空格分隔），如 1 2 3",
    "cases": [
        {"label": "示例1 [1,2,3]", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "示例2 [0,1]", "input": {"nums": [0, 1]}, "customText": "0 1"},
        {"label": "示例3 [1]", "input": {"nums": [1]}, "customText": "1"},
        {"label": "错法典型 [1,2] 笔记例", "input": {"nums": [1, 2]}, "customText": "1 2"},
        {"label": "非 1 起始 [2,3,5]", "input": {"nums": [2, 3, 5]}, "customText": "2 3 5"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
