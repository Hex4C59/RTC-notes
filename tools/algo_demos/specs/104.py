from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/104.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("return 1 + std::max(leftDepth, rightDepth);", "return 1 + leftDepth + rightDepth;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前递归调用所在节点（栈顶）"},
    {"type": "fill", "color": "green", "text": "已算出最大深度的子树根"},
    {"type": "fill", "color": "orange", "text": "刚返回给父调用的子树深度"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前递归调用所在节点"},
    {"type": "fill", "color": "rose", "text": "错法把左右深度相加导致偏大的返回值"},
    {"type": "fill", "color": "green", "text": "恰好只一侧非空、碰巧正确的节点"},
]

PARSE_JS = r"""
const t = String(text).trim();
if (!t || t === '[]') return { arr: [] };
const raw = t.replace(/[\[\]]/g, '').split(/[\s,，]+/).filter(Boolean);
if (raw.length > 21) throw new Error('最多演示 21 个层序位置（含 null）');
const arr = raw.map(s => {
  if (s === 'null' || s === 'NULL' || s === '#' || s === '空') return null;
  const v = Number(s);
  if (!Number.isInteger(v) || v < -999 || v > 999) throw new Error(`「${s}」不是整数，空位请写 null`);
  return v;
});
if (arr.length && arr[0] === null) throw new Error('根节点位置（第一个数）不能为 null，空树请填 []');
return { arr };
"""

HELPER_TREE_JS = r"""
const arr = input.arr;
const nodes = []; // {val, left, right, parent}
if (arr.length && arr[0] !== null) {
  nodes.push({ val: arr[0], left: null, right: null, parent: null });
  const q = [0];
  let i = 1;
  while (q.length && i < arr.length) {
    const p = q.shift();
    if (i < arr.length && arr[i] !== null && arr[i] !== undefined) {
      const li = nodes.length;
      nodes.push({ val: arr[i], left: null, right: null, parent: p });
      nodes[p].left = li;
      q.push(li);
    }
    i++;
    if (i < arr.length && arr[i] !== null && arr[i] !== undefined) {
      const ri = nodes.length;
      nodes.push({ val: arr[i], left: null, right: null, parent: p });
      nodes[p].right = ri;
      q.push(ri);
    }
    i++;
  }
}
const m = nodes.length;
let maxLv = 0, minX = 0, rankCount = 0;
const nodePos = {};
const calcPos = (u, lv) => {
  if (u === null) return { min: 0, max: 0, c: 0, count: 0 };
  const L = calcPos(nodes[u].left, lv + 1);
  const myRank = rankCount++;
  const R = calcPos(nodes[u].right, lv + 1);
  maxLv = Math.max(maxLv, lv);
  const x = 64 + myRank * 80;
  nodePos[u] = { x, y: 86 + lv * 78 };
  return { min: L.count ? L.min : myRank, max: R.count ? R.max : myRank, c: myRank, count: 1 };
};
if (m) calcPos(0, 0);
const trueDepthMemo = {};
const trueDepth = u => {
  if (u === null) return 0;
  if (trueDepthMemo[u] !== undefined) return trueDepthMemo[u];
  const d = 1 + Math.max(trueDepth(nodes[u].left), trueDepth(nodes[u].right));
  trueDepthMemo[u] = d;
  return d;
};
const refAns = m ? trueDepth(0) : 0;

const makeGraph = (ctx, opts = {}) => {
  const W = Math.max(560, 130 + (rankCount || 1) * 80);
  const H = Math.max(200, 130 + maxLv * 78);
  const nodesG = [];
  if (!m) nodesG.push({ id: 'rootNil', x: W / 2, y: 95, shape: 'circle', r: 20, label: '∅', sub: '空树', cls: 'placeholder' });
  nodes.forEach((nd, u) => {
    const p = nodePos[u];
    const inStack = ctx.stack.includes(u);
    let cls = '';
    if (opts.doneSet && opts.doneSet.has(u)) cls = 'answer';
    if (inStack) cls = 'active';
    if (opts.curNode === u) cls = opts.curCls || 'compare';
    const badges = [];
    if (opts.curNode === u) badges.push({ text: opts.badge || '当前调用', color: opts.badgeColor || 'blue' });
    nodesG.push({
      id: 't' + u, x: p.x, y: p.y, w: 58, h: 50,
      label: String(nd.val), sub: ctx.depthRes[u] !== undefined ? '深度=' + ctx.depthRes[u] : ('节点' + u),
      cls, badges
    });
  });
  const edges = [];
  nodes.forEach((nd, u) => {
    ['left', 'right'].forEach(side => {
      const ch = nd[side];
      if (ch === null) return;
      const onPath = ctx.stack.includes(u) && ctx.stack.includes(ch) && Math.abs(ctx.stack.indexOf(u) - ctx.stack.indexOf(ch)) === 1;
      edges.push({ from: 't' + u, to: 't' + ch, color: onPath ? 'blue' : 'slate', width: onPath ? 2.4 : 1.5, fromPort: 'bottom', toPort: 'top' });
    });
  });
  return { width: W, height: H, nodes: nodesG, edges };
};

const makeRows = ctx => {
  const stCells = ctx.stack.length
    ? ctx.stack.map((u, i) => ({ v: nodes[u].val, cls: i === ctx.stack.length - 1 ? 'compare' : 'active', ring: i === ctx.stack.length - 1 ? 'blue-solid' : '' }))
    : [{ v: '栈已空', cls: 'placeholder' }];
  const doneKeys = Object.keys(ctx.depthRes).map(Number);
  const doneCells = doneKeys.length ? doneKeys.map(u => ({ v: `${nodes[u].val}→${ctx.depthRes[u]}`, cls: 'answer' })) : [{ v: '无', cls: 'placeholder' }];
  return [
    { label: '调用栈', cells: stCells, pointers: [], boxes: [] },
    { label: '已完成返回值', cells: doneCells, pointers: [], boxes: [] }
  ];
};
"""

GENERATOR_JS = HELPER_TREE_JS + r"""
const buggy = modeKey === 'buggy';
const ctx = { stack: [], depthRes: {} };
const frames = [];

if (!m) {
  frames.push({
    rows: makeRows(ctx), graph: makeGraph(ctx), line: 7,
    vars: { root: 'nullptr' }, caption: 'root == nullptr 成立，进入返回分支',
    title: '空树：第 7 行 root == nullptr 成立',
    text: '根指针为空，不进入左右子树递归，下一步执行 return 0。错法也是先执行第 7 行，本例结果一致。',
    tone: 'info'
  });
  frames.push({
    rows: makeRows(ctx), graph: makeGraph(ctx), line: 7,
    vars: { 结果: 0 }, caption: '返回深度 0 · 答案JSON：0',
    title: '返回最大深度 = 0',
    text: '空二叉树的高度约定为 0。正确版与错法在这里都返回 0，末帧结果一致。',
    tone: 'success'
  });
  return frames;
}

frames.push({
  rows: makeRows(ctx), graph: makeGraph(ctx), line: 5,
  vars: { root: '节点' + nodes[0].val },
  caption: '从根节点开始递归调用 maxDepth',
  title: '从根节点进入 maxDepth',
  text: '每个节点的返回值规则是：空节点深度为 0；非空节点 = 1 + max(左子树深度, 右子树深度)。看调用栈和每个节点完成后卡片里写的 `深度=...`。',
  tone: 'info'
});

const dfs = u => {
  ctx.stack.push(u);
  const name = `节点${nodes[u].val}`;
  frames.push({
    rows: makeRows(ctx), graph: makeGraph(ctx, { curNode: u, badge: '进入调用' }),
    line: 7, vars: { root: name, 栈深: ctx.stack.length },
    caption: `进入 maxDepth(${name})：非空，跳过第 7 行 return 0`,
    title: `进入 ${name} 的 maxDepth：先判空`,
    text: `${name} 不是空指针，第 7 行 ` + '`if (root == nullptr) return 0;`' + ` 不成立，继续往下递归它的左右孩子。当前调用栈（左底右顶）共 ${ctx.stack.length} 层。`,
    tone: 'info'
  });

  let l;
  if (nodes[u].left !== null) l = dfs(nodes[u].left);
  else l = 0;
  ctx.lastLeft = l;
  frames.push({
    rows: makeRows(ctx), graph: makeGraph(ctx, { curNode: u, badge: '拿到左深度' }),
    line: 8, vars: { leftDepth: l, 左孩子: nodes[u].left !== null ? String(nodes[u].left) : 'nullptr' },
    caption: `${name} 的 leftDepth = ${l}（左孩子${nodes[u].left !== null ? '递归已返回' : '为空返回 0'}）`,
    title: `第 8 行：${name} 拿到 leftDepth = ${l}`,
    text: nodes[u].left !== null
      ? `左子树 maxDepth 返回 ${l}，赋给 leftDepth。现在接着去算右子树。`
      : `${name} 的左孩子指针是 nullptr，递归空树在第 7 行返回 0，所以 leftDepth = ${l}。`,
    tone: 'info'
  });

  let r;
  if (nodes[u].right !== null) r = dfs(nodes[u].right);
  else r = 0;
  frames.push({
    rows: makeRows(ctx), graph: makeGraph(ctx, { curNode: u, badge: '拿到右深度' }),
    line: 9, vars: { leftDepth: l, rightDepth: r },
    caption: `${name} 的 rightDepth = ${r}`,
    title: `第 9 行：${name} 拿到 rightDepth = ${r}`,
    text: nodes[u].right !== null
      ? `右子树 maxDepth 返回 ${r}，赋给 rightDepth。左右两个子树深度都知道了，准备第 10 行汇总。`
      : `${name} 的右孩子为 nullptr，返回 0，所以 rightDepth = ${r}。`,
    tone: 'info'
  });

  const td = trueDepth(u);
  const ret = buggy ? 1 + l + r : 1 + Math.max(l, r);
  const overcount = ret !== td;
  ctx.depthRes[u] = ret;
  ctx.stack.pop();
  frames.push({
    rows: makeRows(ctx), graph: makeGraph(ctx, { curNode: u, curCls: overcount ? 'warn' : 'answer', badge: '返回深度', badgeColor: overcount ? 'orange' : 'blue' }),
    line: 10,
    vars: { leftDepth: l, rightDepth: r, 返回: ret },
    caption: buggy ? `错法返回 1 + ${l} + ${r} = ${ret}（该子树真实深度应为 ${td}）` : `返回 1 + max(${l}, ${r}) = ${ret}`,
    title: overcount ? `${name} 返回值算错了：得到 ${ret}，真实应为 ${td}` : `${name} 返回子树深度 ${ret}`,
    text: overcount
      ? `错法第 10 行把 \`std::max(leftDepth, rightDepth)\` 写成了 ` + '`leftDepth + rightDepth`' + `：${l} + ${r} = ${l + r}，再加 1 得到 ${ret}。但深度只算“最长的一条路径”，不能把左右两条分支的长度都加上！这棵子树真实高度是 ${td}，这里多算了 ${ret - td}。`
      : (buggy && (l === 0 || r === 0)
        ? `这棵子树只有一边有孩子（leftDepth=${l}, rightDepth=${r}），相加和取 max 碰巧一样，所以错法这一步也算出了 ${ret}。一旦某个节点左右两边都有非空分支就会多加。`
        : `第 10 行 ` + '`1 + std::max(leftDepth, rightDepth)`' + ` = 1 + max(${l}, ${r}) = ${ret}。已把该值返回给上一层调用，并从调用栈弹出。`),
    tone: overcount ? 'warn' : 'info'
  });
  return ret;
};

const ans = dfs(0);
const wrong = buggy && ans !== refAns;
frames.push({
  rows: makeRows(ctx), graph: (() => {
    const doneSet = new Set(nodes.map((_, u) => u));
    const g = makeGraph(ctx, { doneSet, curNode: 0, curCls: wrong ? 'warn' : 'answer', badge: '最终结果', badgeColor: wrong ? 'orange' : 'blue' });
    if (wrong) {
      // 保持已完成节点颜色，但把算偏的节点标成 warn 供观察
      g.nodes.forEach((nd, i) => {
        const u = Number(nd.id.slice(1));
        if (ctx.depthRes[u] !== undefined && ctx.depthRes[u] !== trueDepth(u)) nd.cls = 'warn';
        else if (u !== 0) nd.cls = 'answer';
      });
    }
    return g;
  })(),
  line: 10,
  vars: wrong ? { 错法结果: ans, 正确答案: refAns } : { 结果: ans },
  caption: `maxDepth 返回 ${ans}（真实最大深度 ${refAns}） · 答案JSON：` + JSON.stringify(ans),
  title: wrong ? `错法结果：返回 ${ans}，正确最大深度应为 ${refAns}` : (buggy ? `本例返回 ${ans}（碰巧与正确答案一致）` : `整棵树最大深度 = ${ans}`),
  text: wrong
    ? `根节点的错误累加一路传到了顶层：错法返回 ${ans}，而真实从根到叶子最长路径深度是 ${refAns}。图中红底的节点就是左右子树深度被错误相加的节点；注意左右相加并不会让深度等于节点总数，只会把分叉的两条支路同时算进去。`
    : (buggy
      ? `这棵树每个内部节点都只有单侧非空孩子（是一条链），左右相加和取 max 结果相同，错法碰巧得到正确深度 ${ans}。点「错法典型 [1,2,3]」或「手算 [6,4,9,8]」看左右都有分支时的错法。`
      : `递归全部回到根节点，leftDepth 与 rightDepth 取较大者再加 1，得到最大深度 ${refAns}。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "104",
    "title": "力扣 104 二叉树的最大深度（递归左右子树深度）",
    "modes": [
        {"key": "main", "label": "与提交版一致（1 + max(left, right)）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：1 + leftDepth + rightDepth", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选二叉树：",
    "custom_placeholder": "层序序列（空位写 null），如 3 9 20 null null 15 7",
    "cases": [
        {"label": "示例1 [3,9,20,null,null,15,7]", "input": {"arr": [3, 9, 20, None, None, 15, 7]}, "customText": "3 9 20 null null 15 7"},
        {"label": "手算 [6,4,9,8] 笔记例", "input": {"arr": [6, 4, 9, 8]}, "customText": "6 4 9 8"},
        {"label": "示例2 [1,null,2]", "input": {"arr": [1, None, 2]}, "customText": "1 null 2"},
        {"label": "错法典型 [1,2,3]", "input": {"arr": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "空树 []", "input": {"arr": []}, "customText": "[]"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
