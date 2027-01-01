from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/22.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        if (closed < opened) {",
    "        else if (closed < opened) {"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "path 里已放入的括号字符"},
    {"type": "fill", "color": "green", "text": "本次允许放入的 '(' 或 ')' / 已保存的合法串"},
    {"type": "dashed", "color": "slate", "text": "本分支未走但另一个 if 仍会独立判断的分支"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "path 里已放入的括号字符"},
    {"type": "fill", "color": "green", "text": "错法成功保存的括号串"},
    {"type": "fill", "color": "rose", "text": "因为 else if 互斥而被错法跳过的 ')' 分支"},
]

PARSE_JS = r"""
const t = String(text).trim().replace(/^n\s*[=＝:]?\s*/i, '');
if (!/^\d+$/.test(t)) throw new Error('请输入 1~4 的正整数 n（不能含负号、小数或其他字符）');
const n = Number(t);
if (!Number.isInteger(n) || n < 1 || n > 4) throw new Error('n 需为 1~4 的整数（限 <=4 保证搜索树清晰）');
return { n };
"""

GENERATOR_JS = r"""
const n = input.n;
const buggy = modeKey === 'buggy';

// 静态完整括号树（合法前缀树：closed <= opened <= n）
const fullNodes = [];
let seq = 0;
const buildFull = (opened, closed, prefix, parentId, charAdded) => {
  const id = 'b' + (seq++);
  const nd = { id, opened, closed, prefix, parentId, charAdded, kids: [] };
  fullNodes.push(nd);
  if (closed === n) return nd;
  if (opened < n) nd.kids.push(buildFull(opened + 1, closed, prefix + '(', id, '('));
  if (closed < opened) nd.kids.push(buildFull(opened, closed + 1, prefix + ')', id, ')'));
  return nd;
};
const fullRoot = buildFull(0, 0, '', null, '');
const leaves = fullNodes.filter(nd => nd.kids.length === 0 && nd.closed === n);
const maxDepth = 2 * n;
const leafGap = 92;
const span = Math.max(0, (leaves.length - 1) * leafGap);
const W = Math.max(440, span + 120);
const startX = (W - span) / 2;
leaves.forEach((lf, i) => { lf.x = startX + i * leafGap; });
const placeX = nd => {
  if (!nd.kids.length) return nd.x;
  const xs = nd.kids.map(placeX);
  nd.x = (xs[0] + xs[xs.length - 1]) / 2;
  return nd.x;
};
placeX(fullRoot);
fullNodes.forEach(nd => { nd.y = 56 + (nd.prefix.length) * 66; });
const H = 56 + maxDepth * 66 + 58;

const idByPrefix = {};
fullNodes.forEach(nd => { idByPrefix[nd.prefix] = nd.id; });

const makeGraph = opts => {
  const curPrefix = opts.prefix || '';
  const stackPrefixes = new Set(opts.stackPrefixes || []);
  const doneIds = new Set(opts.doneIds || []);
  const savedIds = new Set(opts.savedIds || []);
  const skippedIds = new Set(opts.skippedIds || []);

  const gn = fullNodes.map(nd => {
    let cls = '';
    if (nd.prefix === curPrefix && opts.hlCurrent !== false) cls = opts.curCls || 'compare';
    else if (stackPrefixes.has(nd.prefix)) cls = 'active';
    else if (savedIds.has(nd.id)) cls = 'answer';
    else if (skippedIds.has(nd.id)) cls = 'warn';
    else if (doneIds.has(nd.id)) cls = 'dim';
    const label = nd.prefix === '' ? '空' : nd.prefix;
    const badges = [];
    if (nd.prefix === curPrefix && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    return {
      id: nd.id, x: nd.x, y: nd.y, w: Math.min(100, Math.max(36, label.length * 9 + 12)), h: 32,
      label, fontSize: 12.5, cls, badges
    };
  });
  const ge = fullNodes.filter(nd => nd.parentId !== null).map(nd => {
    const parent = fullNodes.find(p => p.id === nd.parentId);
    const onStack = stackPrefixes.has(nd.prefix) && stackPrefixes.has(parent.prefix);
    const isSkip = skippedIds.has(nd.id);
    return {
      from: nd.parentId, to: nd.id,
      color: isSkip ? 'rose' : (onStack ? 'blue' : (savedIds.has(nd.id) ? 'green' : 'slate')),
      width: onStack || isSkip ? 2.3 : 1.3,
      dashed: isSkip, fromPort: 'bottom', toPort: 'top',
      label: (nd.prefix === curPrefix && opts.hlCurrent !== false) ? '' : nd.charAdded
    };
  });
  return { width: W, height: H, nodes: gn, edges: ge };
};

const makeRows = (path, opened, closed, result, opts = {}) => [
  {
    label: '括号数',
    cells: [
      { v: `${opened}`, text: `(${opened}`, cls: opened < n ? 'active' : 'dim' },
      { v: `${closed}`, text: `)${closed}`, cls: closed < opened ? 'answer' : (closed === n ? 'answer' : '') }
    ],
    pointers: [], boxes: [],
  },
  {
    label: 'if判断',
    cells: [
      { v: opened < n ? '可开' : '不开', text: opened < n ? '开(' : '否(', cls: opened < n ? 'answer' : 'dim' },
      { v: closed < opened ? '可关' : '不关', text: closed < opened ? '闭)' : '否)', cls: closed < opened ? (opts.closeCls || 'answer') : 'dim' }
    ],
    pointers: [], boxes: []
  },
  {
    label: 'path',
    cells: path.length
      ? path.split('').map((ch, i) => ({ v: ch, cls: i === path.length - 1 ? (opts.lastCls || 'active') : 'active' }))
      : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: `结果${result.length}`,
    cells: result.length
      ? result.map(s => ({ v: s, text: s, cls: 'answer' }))
      : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

const pathArr = [];
const pathStr = () => pathArr.join('');
const result = [];
const frames = [];
const stackPrefixes = [];
const doneIds = new Set();
const savedIds = new Set();
const skippedIds = new Set();

frames.push({
  rows: makeRows('', 0, 0, result),
  graph: makeGraph({ prefix: '', stackPrefixes: [], savedIds, doneIds }),
  lines: [27, 28, 29],
  vars: { n, opened: 0, closed: 0, 规则: '前缀里已开左括号必须不少于已关右括号' },
  caption: `generateParenthesis(${n})：opened=0, closed=0, 空 path，进入 build`,
  title: '括号生成：两个独立的 if 不是二选一，而是两种都可走的分支',
  text: `任何合法括号串都满足：任意前缀里 '(' 的数量不少于 ')'（所以只有 closed < opened 才能写 ')'），且总 '(' 数不超过 n。到 closed == n 时恰好用了 n 个 '(' 和 n 个 ')'，串长 2n，保存返回。`,
  tone: 'info'
});

function build(opened, closed) {
  const curPrefix = pathStr();
  stackPrefixes.push(curPrefix);
  if (closed === n) {
    result.push(curPrefix);
    savedIds.add(idByPrefix[curPrefix]);
    doneIds.add(idByPrefix[curPrefix]);
    stackPrefixes.pop();
    frames.push({
      rows: makeRows(curPrefix, opened, closed, result, { lastCls: 'answer' }),
      graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds, curCls: 'answer', badgeText: '保存', badgeColor: 'green' }),
      lines: [8, 9, 10],
      vars: { opened, closed, 本次保存: curPrefix, 'result.size()': result.length },
      caption: `closed == ${n}：左右括号都已用完，保存 "${curPrefix}"`,
      title: `完成一对合法括号串：保存 "${curPrefix}"`,
      text: `closed 已经达到 ${n}（此时 opened 也必为 ${n}），字符串 "${curPrefix}" 长 2n = ${2 * n} 且每个前缀都合法，复制保存后 return。`,
      tone: 'info'
    });
    return;
  }

  if (opened < n) {
    pathArr.push('(');
    frames.push({
      rows: makeRows(pathStr(), opened, closed, result),
      graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds, badgeText: 'if 1' }),
      lines: [12, 13, 14],
      vars: { opened: `${opened} < ${n}`, closed, path: pathStr() },
      caption: `第 1 个 if(opened<n) 成立：push '(' → "${pathStr()}"，递归 build(opened+1=${opened + 1}, closed=${closed})`,
      title: `第 12–14 行：opened(${opened}) < n(${n})，追加 '(' 并递归`,
      text: `左括号还没用完，写 '(' 后未配对左括号数变为 opened+1 = ${opened + 1}，仍满足不会提前闭合右括号。递归返回后会在第 15 行把它 pop_back 掉。` +
        (buggy ? ` 注意错法在下面写的是 \`else if (closed < opened)\`，一旦这里 \`if (opened < n)\` 为真并执行完，后面的 \`else if\` 会被整段跳过。` : ''),
      tone: 'info'
    });
    build(opened + 1, closed);
    pathArr.pop();
    frames.push({
      rows: makeRows(pathStr(), opened, closed, result),
      graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds, badgeText: '撤(' }),
      line: 15,
      vars: { 撤销: "'('", path: pathStr() || '(空)' },
      caption: `左分支返回，path.pop_back() 删掉 '(' → "${pathStr() || '(空)'}"`,
      title: `第 15 行：撤销刚写的 '('，准备判断第二个 if`,
      text: `把 '(' 分支完整搜完并恢复 path 后，` +
        (buggy
          ? `错法因为是 else if，上面 if(opened<n) 已执行过，本层的 \`else if (closed < opened)\` 直接不进入，哪怕此刻 closed(${closed}) < opened(${opened}) 成立也不能再写 ')'！`
          : `代码接着执行第 17 行独立的 \`if (closed < opened)\`。它和上面的 if 互不排斥：只要 opened < n 且 closed < opened 同时成立，两种括号都可以分别试一次。`),
      tone: 'info'
    });
  }

  const canClose = buggy ? (opened >= n && closed < opened) : (closed < opened);
  if (canClose) {
    pathArr.push(')');
    frames.push({
      rows: makeRows(pathStr(), opened, closed, result),
      graph: makeGraph({ prefix: pathStr(), stackPrefixes, savedIds, doneIds, badgeText: 'if 2' }),
      lines: [17, 18, 19],
      vars: { closed: `${closed} < ${opened}`, opened, path: pathStr() },
      caption: `第 2 个 if(closed<opened) 成立：push ')' → "${pathStr()}"，递归 build(opened=${opened}, closed+1=${closed + 1})`,
      title: `第 17–19 行：closed(${closed}) < opened(${opened})，允许补一个 ')'`,
      text: `当前还有 ${opened - closed} 个左括号没被右括号配对，所以写 ')' 不会产生非法前缀。递归处理后续位置，返回后由第 20 行撤销。`,
      tone: 'info'
    });
    build(opened, closed + 1);
    pathArr.pop();
    frames.push({
      rows: makeRows(pathStr(), opened, closed, result),
      graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds, badgeText: '撤)' }),
      line: 20,
      vars: { 撤销: "')'", path: pathStr() || '(空)' },
      caption: `右分支返回，path.pop_back() 删掉 ')' → "${pathStr() || '(空)'}"，本层结束`,
      title: `第 20 行：撤销 ')'，本层 build 返回`,
      text: `右括号分支的所有延伸已搜完，把刚加的 ')' 弹出，path 回到 "${pathStr() || '(空)'}"，本层函数结束返回上一层。`,
      tone: 'info'
    });
  } else if (buggy && opened < n) {
    // opened < n 已走过，closed < opened 被 else 跳过（理论上此处 closed<opened 在 opened<n 分支外层判断）
  }

  if (buggy && opened < n && closed < opened) {
    // 在 opened<n 分支内部已经标过 text；此处把未走的右子树标记为 skippedIds
    const collectSkipped = (o, c, pre) => {
      if (c === n) return;
      if (o < n) collectSkipped(o + 1, c, pre + '(');
      if (c < o) {
        const pid = idByPrefix[pre + ')'];
        if (pid) skippedIds.add(pid);
        collectSkipped(o, c + 1, pre + ')');
      }
    };
    const sub = idByPrefix[curPrefix];
    // 只标记 curPrefix + ')' 的直接分支（因为更深层本来也可能是另一条合法路径的节点，按前缀子树标红仅示意被跳过的 ')' 入口）
    if (idByPrefix[curPrefix + ')']) skippedIds.add(idByPrefix[curPrefix + ')']);
    frames.push({
      rows: makeRows(curPrefix, opened, closed, result, { closeCls: 'warn' }),
      graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds, skippedIds }),
      line: 17,
      vars: { 'closed < opened': `${closed} < ${opened} 为真`, 错法条件: 'else if (closed < opened)', 结果: '被 else 短路跳过' },
      caption: `错法第 17 行是 else if：上面 if(opened<n) 已走，closed(${closed})<opened(${opened}) 明明成立却被跳过！`,
      title: `错法漏掉右分支：本可补 ')' 却被 else if 拦下`,
      text: `此时 opened=${opened}、closed=${closed}，还有 ${opened - closed} 个未闭合的左括号等着补 ')'，例如后面完全可以走出 "${curPrefix})..." 开头的合法串。但错法把第 17 行改成了 else if，由于第 12 行 \`if(opened<n)\` 刚刚为真，这一整个 else 分支都不会进入，导致形如 "${curPrefix})..." 的解（典型如 ()()）永久丢失。`,
      tone: 'warn'
    });
  }
  stackPrefixes.pop();
}

build(0, 0);

// 独立卡特兰数与合法串参考
const refList = [];
(function refP(opened, closed, s) {
  if (closed === n) { refList.push(s); return; }
  if (opened < n) refP(opened + 1, closed, s + '(');
  if (closed < opened) refP(opened, closed + 1, s + ')');
})(0, 0, '');
const canon = list => list.slice().sort().join('|');
const wrong = buggy && canon(result) !== canon(refList);

frames.push({
  rows: [
    makeRows('', 0, 0, result)[0],
    makeRows('', 0, 0, result)[1],
    makeRows('', 0, 0, result)[2],
    {
      label: `结果${result.length}`,
      cells: result.length
        ? result.map(s => ({ v: s, text: s, cls: wrong ? 'warn' : 'answer' }))
        : [{ v: '空', cls: wrong ? 'warn' : 'placeholder' }],
      pointers: [], boxes: []
    }
  ],
  graph: makeGraph({ hlCurrent: false, savedIds, doneIds, skippedIds }),
  line: 30,
  vars: wrong
    ? { 错法串数: result.length, 正确串数: refList.length }
    : { 括号串总数: result.length, 预期卡特兰数: refList.length },
  caption: `generateParenthesis 返回 ${result.length} 个串（正确应为 ${refList.length} 个） · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法只生成 ${result.length} 个括号串，漏掉了 ${refList.length - result.length} 个`
    : (buggy ? `本例错法生成 ${result.length} 个串（碰巧同正确答案）` : `括号生成完成：共 ${result.length} 个合法串`),
  text: wrong
    ? `错法返回 ${JSON.stringify(result)}，正确应为 ${JSON.stringify(refList)}。红色节点/虚线边就是本可合法扩展、却因 else if 被挡在门外的 ')' 入口。`
    : (buggy
      ? `n = 1 时写完 '(' 后 opened=1=n，第 12 行 \`if(opened<n)\` 为假，else if 反而能正常进入补上 ')'，所以只有这一个解，碰巧没错。n ≥ 2 时中间层两个条件会同时成立，错误立刻暴露。`
      : `两个 if 各管一件事、各做一次 push/递归/pop，互不抢分支，最后得到第 ${n} 个卡特兰数 C(${n}) = ${refList.length} 种合法括号串。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "22",
    "title": "力扣 22 括号生成（两个独立 if 分别剪枝，不是 else if）",
    "modes": [
        {"key": "main", "label": "与提交版一致（两个独立 if 都能走）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：第二个写成 else if", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选 n：",
    "custom_placeholder": "输入 1~4 的整数 n，如 3",
    "cases": [
        {"label": "示例1 n=3", "input": {"n": 3}, "customText": "3"},
        {"label": "示例2 n=1 碰巧同", "input": {"n": 1}, "customText": "1"},
        {"label": "错法典型 n=2 漏()()", "input": {"n": 2}, "customText": "2"},
        {"label": "n=4（14种）", "input": {"n": 4}, "customText": "4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
