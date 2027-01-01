from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/131.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            if (!palindrome[start][end]) continue;",
    "            if (!palindrome[start][end]) break;   "
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "回文表中为 T 的格 / 已存下的切法"},
    {"type": "fill", "color": "orange", "text": "当前正在判断或尝试的片段 [start, end]"},
    {"type": "fill", "color": "blue", "text": "当前递归 split 调用（path 前缀）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "当前尝试的结尾 end"},
    {"type": "fill", "color": "green", "text": "错法成功保存的切法"},
    {"type": "fill", "color": "rose", "text": "非回文触发 break 而被错法连带放弃的后续分支"},
]

PARSE_JS = r"""
const t = String(text).trim().toLowerCase().replace(/[\s"']/g, '');
if (!/^[a-z]+$/.test(t)) throw new Error('请输入只含小写英文字母的字符串');
if (t.length < 1 || t.length > 5) throw new Error('为看清回文表与分割树，自定义字符串限 1~5 个字符');
return { s: t };
"""

GENERATOR_JS = r"""
const s = String(input.s);
const n = s.length;
const buggy = modeKey === 'buggy';

// 第 1 阶段：区间 DP 填 palindrome 表
const pal = Array.from({ length: n }, () => new Array(n).fill(false));
const dpFrames = [];
for (let left = n - 1; left >= 0; --left) {
  for (let right = left; right < n; ++right) {
    const shortPart = right - left <= 1;
    const inner = shortPart || pal[left + 1][right - 1];
    pal[left][right] = s[left] === s[right] && inner;
    dpFrames.push({ left, right, shortPart, same: s[left] === s[right], val: pal[left][right] });
  }
}

// 精确搜索树：每个 split(start) 调用对应一个节点，边标选择的回文段
const tNodes = [], tEdges = [];
let seq = 0;
const buildTree = (start, parentId, segTaken, depth) => {
  const id = 't' + (seq++);
  const nd = { id, start, parentId, segTaken, depth, x: 0, y: 58 + depth * 72, kids: [] };
  tNodes.push(nd);
  if (start < n) {
    for (let end = start; end < n; end++) {
      if (!pal[start][end]) continue;
      const sub = s.slice(start, end + 1);
      const ch = buildTree(end + 1, id, sub, depth + 1);
      nd.kids.push({ node: ch, label: `[${start},${end}]` });
      tEdges.push({ from: id, to: ch.id, label: sub });
    }
  }
  return nd;
};
const rootNode = buildTree(0, null, '', 0);
const leaves = tNodes.filter(nd => nd.kids.length === 0);
const leafGap = 108;
const span = Math.max(0, (leaves.length - 1) * leafGap);
const treeW = Math.max(480, span + 130);
const startX = (treeW - span) / 2;
leaves.forEach((lf, i) => { lf.x = startX + i * leafGap; });
const placeX = nd => {
  if (!nd.kids.length) return nd.x;
  const xs = nd.kids.map(k => placeX(k.node));
  nd.x = (xs[0] + xs[xs.length - 1]) / 2;
  return nd.x;
};
placeX(rootNode);
const treeH = 58 + (n) * 72 + 60;
const treeStruct = { nodes: tNodes, edges: tEdges, width: treeW, height: treeH };

const makeTableGraph = (curL, curR, opts = {}) => {
  const knownSet = opts.knownSet || new Set();
  const cellW = 50, gap = 10, x0 = 110, y0 = 46;
  const W = Math.max(460, x0 + n * (cellW + gap) + 60);
  const H = Math.max(190, y0 + n * (cellW + gap) + 40);
  const nodes = [];
  for (let l = 0; l < n; l++) {
    for (let r = 0; r < n; r++) {
      const isCur = l === curL && r === curR;
      const inScope = r >= l;
      const known = inScope && (opts.allKnown || knownSet.has(l + ',' + r) || isCur);
      let cls = 'placeholder';
      if (inScope && known) cls = pal[l][r] ? 'answer' : 'dim';
      if (isCur) cls = opts.curCls || 'compare';
      nodes.push({
        id: `p_${l}_${r}`, x: x0 + r * (cellW + gap), y: y0 + l * (cellW + gap),
        w: cellW, h: 46, rx: 8,
        label: inScope ? (known ? (pal[l][r] ? 'T' : 'F') : '?') : '·',
        sub: inScope ? `"${s.slice(l, r + 1)}"` : '',
        fontSize: 15, cls
      });
    }
  }
  return { width: W, height: H, nodes, edges: [] };
};

const makeSearchGraph = (opts = {}) => {
  const stackIds = new Set(opts.stackIds || []);
  const doneIds = new Set(opts.doneIds || []);
  const savedIds = new Set(opts.savedIds || []);
  const skippedIds = new Set(opts.skippedIds || []);
  const nodes = tNodes.map(nd => {
    let cls = '';
    if (nd.id === opts.curId) cls = opts.curCls || 'compare';
    else if (skippedIds.has(nd.id)) cls = 'warn';
    else if (stackIds.has(nd.id)) cls = 'active';
    else if (savedIds.has(nd.id)) cls = 'answer';
    else if (doneIds.has(nd.id)) cls = 'dim';
    const label = nd.parentId === null ? 'split(0)' : `"${nd.segTaken}"`;
    const sub = nd.segTaken ? `split(${nd.start})` : '';
    const badges = [];
    if (nd.id === opts.curId && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    if (skippedIds.has(nd.id)) badges.push({ text: '被漏', color: 'rose' });
    return { id: nd.id, x: nd.x, y: nd.y, w: 82, h: 40, label, sub, fontSize: 12.5, cls, badges };
  });
  const edges = tEdges.map(e => {
    const onStack = stackIds.has(e.from) && stackIds.has(e.to);
    const isSkip = skippedIds.has(e.to);
    return {
      from: e.from, to: e.to,
      color: isSkip ? 'rose' : (onStack ? 'blue' : (savedIds.has(e.to) ? 'green' : 'slate')),
      width: onStack || isSkip ? 2.3 : 1.3, dashed: isSkip,
      fromPort: 'bottom', toPort: 'top', label: ''
    };
  });
  return { width: treeW, height: treeH, nodes, edges };
};

const makeSearchRows = (start, end, path, result, opts = {}) => [
  {
    label: 's下标',
    cells: s.split('').map((ch, i) => {
      let cls = '';
      if (opts.endFrom !== undefined && i >= opts.endFrom && i <= opts.endTo) cls = opts.segCls || 'compare';
      else if (i < start) cls = 'dim';
      else if (i === start) cls = opts.startCls || 'active';
      return { v: ch, cls };
    }),
    pointers: [
      ...(start < n ? [{ idx: start, label: `start=${start}`, pos: 'top', color: 'blue' }] : []),
      ...(end !== undefined && end < n ? [{ idx: end, label: `end=${end}`, pos: 'bottom', color: opts.endColor || 'orange' }] : [])
    ],
    boxes: opts.endFrom !== undefined && opts.endTo >= opts.endFrom
      ? [{ from: opts.endFrom, to: opts.endTo, color: opts.boxColor || 'orange', style: 'dashed', label: opts.boxLabel || '片段' }]
      : []
  },
  {
    label: '片段',
    cells: end !== undefined && end >= start && start >= 0
      ? s.slice(start, end + 1).split('').map(ch => ({ v: ch, cls: pal[start][end] ? 'answer' : (opts.segWarn ? 'warn' : 'dim') }))
      : [{ v: '—', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: 'path',
    cells: path.length ? path.map(p => ({ v: p, text: p, cls: 'active' })) : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: `结果${result.length}`,
    cells: result.length
      ? result.map(arr => ({ v: arr.join('/'), text: arr.join('/'), cls: 'answer' }))
      : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

const frames = [];
const path = [];
const result = [];
const doneIds = new Set();
const savedIds = new Set();
const stackIds = [];
const skippedIds = new Set();

frames.push({
  graph: makeTableGraph(-1, -1, { knownSet: new Set() }),
  rows: makeSearchRows(0, undefined, path, result),
  lines: [26, 27],
  vars: { n, 表初值: '全部 false，只填右上三角 l<=r' },
  caption: '先填 n×n 回文表 palindrome（T=回文，F=非回文，·=不用的左下三角）',
  title: '第 1 阶段：区间动态规划预处理回文表',
  text: '判断 [l, r] 是否回文只需看：首尾 s[l]==s[r]，且内部 [l+1, r−1] 也是回文（长度 ≤2 时 shortPart 直接为真，短路保护不会读到负下标）。因此按 left 从 n−1 递减、每行 right 从 left 递增的顺序填，用 [l+1, r−1] 时它一定已经算好。行=左端 l、列=右端 r。',
  tone: 'info'
});

const knownSet = new Set();
for (const d of dpFrames) {
  knownSet.add(d.left + ',' + d.right);
  const basis = d.shortPart
    ? (d.left === d.right ? '单字符必为回文' : '长度 2，两端相同即为回文')
    : `依赖内部格 palindrome[${d.left + 1}][${d.right - 1}]=${pal[d.left + 1][d.right - 1]}`;
  frames.push({
    graph: makeTableGraph(d.left, d.right, { knownSet, curCls: d.val ? 'answer' : 'warn' }),
    rows: makeSearchRows(d.left, d.right, path, result, { endFrom: d.left, endTo: d.right, segCls: d.val ? 'answer' : 'compare', boxLabel: `(${d.left},${d.right})` }),
    lines: [30, 31, 32],
    vars: { left: d.left, right: d.right, 子串: `"${s.slice(d.left, d.right + 1)}"`, 判断依据: basis, 结果: String(d.val) },
    caption: `palindrome[${d.left}][${d.right}] ("${s.slice(d.left, d.right + 1)}") = ${d.val}：${basis}`,
    title: `填表 (${d.left}, ${d.right}) = ${d.val}：片段 "${s.slice(d.left, d.right + 1)}"`,
    text: `shortPart = (${d.right}−${d.left}<=1) = ${d.shortPart}，两端 s[${d.left}]='${s[d.left]}' 与 s[${d.right}]='${s[d.right]}' ${d.same ? '相同' : '不同'}。依据「${basis}」算得本格为 ${d.val}。`,
    tone: 'info'
  });
}

frames.push({
  graph: makeSearchGraph({ curId: rootNode.id, stackIds: [], badgeText: 'start=0' }),
  rows: makeSearchRows(0, undefined, path, result),
  lines: [36, 37, 38],
  vars: { 表已填完: true, 搜索起点: 'start = 0' },
  caption: '回文表填完，进入第 2 阶段：split(s, 0, palindrome, path, result)',
  title: '第 2 阶段：搜索树——每个节点是一个 split(start) 调用',
  text: '下方把真正的递归树画出来了：每个节点表示一次 split(start) 调用，从父节点往下连的边表示这次切下的一段回文子串。节点标注是本次切下的段名，副标是切完后剩下的起点下标；到叶子时 start 正好等于 n，就把 path 存进 result。',
  tone: 'info'
});

function splitFn(start, node) {
  stackIds.push(node.id);
  if (start === n) {
    const snap = path.slice();
    result.push(snap);
    savedIds.add(node.id);
    stackIds.pop();
    frames.push({
      graph: makeSearchGraph({ curId: node.id, stackIds, doneIds, savedIds, skippedIds, curCls: 'answer', badgeText: '保存', badgeColor: 'green' }),
      rows: makeSearchRows(n, undefined, path, result),
      lines: [11, 12, 13],
      vars: { start, 本次切法: snap.join(' / '), 'result.size()': result.length },
      caption: `start == n(${n})：字符恰好用完，保存 [${snap.map(x => '"' + x + '"').join(', ')}]`,
      title: `切到末尾：保存方案 ${snap.join(' / ')}`,
      text: `start 正好等于 ${n}，说明前面的回文段不重叠、不遗漏地覆盖了 s 的全部字符。第 12 行复制一份 path 存入 result，第 13 行返回上一层。`,
      tone: 'info'
    });
    return;
  }

  for (let end = start; end < n; end++) {
    const sub = s.slice(start, end + 1);
    if (!pal[start][end]) {
      if (buggy) {
        // 找到本层 end+1..n-1 中原本合法的回文分支对应的树节点，标红说明被 break 连带漏掉
        for (let e2 = end + 1; e2 < n; e2++) {
          if (pal[start][e2]) {
            const lost = node.kids.find(k => k.label === `[${start},${e2}]`);
            if (lost) skippedIds.add(lost.node.id);
          }
        }
        frames.push({
          graph: makeSearchGraph({ curId: node.id, stackIds, doneIds, savedIds, skippedIds }),
          rows: makeSearchRows(start, end, path, result, { endColor: 'rose', segWarn: true, boxColor: 'rose', boxLabel: `"${sub}" 非回文` }),
          line: 16,
          vars: { start, end, 片段: `"${sub}"`, 'palindrome值': false, 错法动作: 'break' },
          caption: `错法遇到 palindrome[${start}][${end}]=false 执行 break，本层剩余 end=${end + 1}..${n - 1} 全部不再试`,
          title: `错法把 continue 写成 break：跳过 "${sub}" 时把整个循环也跳了`,
          text: `"${sub}" 不是回文确实不能选作下一段，但错法用 break 直接结束本层 for 循环。凡是从 start=${start} 起、结尾大于 ${end} 的回文段（如后面可能出现的 "${s.slice(start)}" 等）本来还能走出一批合法切法，现在连同后面的循环一起被砍掉了。图中标「被漏」的子树在错法下完全没被展开。`,
          tone: 'warn'
        });
        break;
      } else {
        frames.push({
          graph: makeSearchGraph({ curId: node.id, stackIds, doneIds, savedIds, skippedIds }),
          rows: makeSearchRows(start, end, path, result, { segCls: 'dim', boxColor: 'slate', boxLabel: '非回文' }),
          line: 16,
          vars: { start, end, 片段: `"${sub}"`, 动作: 'continue 试 end+1' },
          caption: `"${sub}" 非回文（表中 false），continue 只跳过 end=${end}，继续试 end=${end + 1}`,
          title: `片段 "${sub}" 非回文：continue 只放弃当前这一个 end`,
          text: `palindrome[${start}][${end}] 为 false，说明下标 [${start}, ${end}] 这段本身不能当切法的一段。第 16 行执行 continue，只跳过这一个 end，循环接着去试包含更多字母的结尾 end+1。`,
          tone: 'info'
        });
      }
      continue;
    }

    path.push(sub);
    const nextNodeObj = node.kids.find(k => k.label === `[${start},${end}]`);
    const childNode = nextNodeObj ? nextNodeObj.node : node;
    frames.push({
      graph: makeSearchGraph({ curId: childNode.id, stackIds: stackIds.concat(childNode.id), doneIds, savedIds, skippedIds, badgeText: '下切' }),
      rows: makeSearchRows(start, end, path, result, { endFrom: start, endTo: end, segCls: 'answer', boxLabel: `切 "${sub}"` }),
      lines: [17, 18],
      vars: { start, end, 切下: `"${sub}"`, 递归start: end + 1 },
      caption: `切下回文段 "${sub}"：path.push_back 后进入 split(start=${end + 1})`,
      title: `第 17–18 行：切下 "${sub}"，从 ${end + 1} 继续切剩余字符`,
      text: `text.substr(${start}, ${end - start + 1}) = "${sub}"（第二个参数是字符个数 end−start+1）。把它放进 path 后递归处理剩余后缀；图里当前高亮跳到代表这次调用的子节点（副标 split(${end + 1})）。`,
      tone: 'info'
    });
    splitFn(end + 1, childNode);
    path.pop();
    doneIds.add(childNode.id);
    frames.push({
      graph: makeSearchGraph({ curId: node.id, stackIds, doneIds, savedIds, skippedIds, badgeText: '撤回' }),
      rows: makeSearchRows(start, end, path, result),
      line: 19,
      vars: { 撤销: `"${sub}"`, path: path.length ? '[' + path.join(',') + ']' : '(空)' },
      caption: `返回后 path.pop_back() 撤掉 "${sub}"，继续本层下一个 end`,
      title: `第 19 行：撤销刚切的 "${sub}"`,
      text: `以 "${sub}" 开头的切法已搜完，把这一段从 path 末尾弹出，接着试下一个结尾。`,
      tone: 'info'
    });
  }
  stackIds.pop();
  doneIds.add(node.id);
}

splitFn(0, rootNode);

// 独立参考切法
const refParts = [];
(function refP(start, cur) {
  if (start === n) { refParts.push(cur.slice()); return; }
  for (let end = start; end < n; end++) {
    const t = s.slice(start, end + 1);
    if (t === t.split('').reverse().join('')) {
      cur.push(t); refP(end + 1, cur); cur.pop();
    }
  }
})(0, []);
const canon = list => list.map(x => JSON.stringify(x)).sort().join('|');
const wrong = buggy && canon(result) !== canon(refParts);

frames.push({
  graph: makeTableGraph(-1, -1, { allKnown: true }),
  rows: [
    makeSearchRows(n, undefined, path, result)[0],
    makeSearchRows(n, undefined, path, result)[2],
    {
      label: `结果${result.length}`,
      cells: result.length
        ? result.map(arr => ({ v: arr.join('/'), text: arr.join('/'), cls: wrong ? 'warn' : 'answer' }))
        : [{ v: '空', cls: wrong ? 'warn' : 'placeholder' }],
      pointers: [], boxes: []
    }
  ],
  line: 38,
  vars: wrong
    ? { 错法方案数: result.length, 正确方案数: refParts.length }
    : { 切法总数: result.length, 正确切法数: refParts.length },
  caption: `partition 返回 ${result.length} 种切法（正确应为 ${refParts.length} 种） · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法只得到 ${result.length} 种切法，漏掉了 ${refParts.length - result.length} 种`
    : (buggy ? `本例错法得到 ${result.length} 种切法（碰巧同正确答案）` : `回文分割完成：共 ${result.length} 种合法切法`),
  text: wrong
    ? `错法返回 ${JSON.stringify(result)}，正确应为 ${JSON.stringify(refParts)}。例如在 start=0 这一层，end=1 的 "ab" 不是回文，正确做法 continue 去试 end=2 的 "aba"，错法直接 break 把整串 "aba" 这条解丢了。`
    : (buggy
      ? `本例所有非回文片段都排在它们所在层所有合法片段之后（比如 "aab" 里 ab 在 end=1，后面没有更长回文了），或者字符串本身全是同字母（任何子串都是回文），所以 break 碰巧没砍掉有效分支。试「aba」必现漏解。`
      : `先靠回文表把非回文片段用 continue 排除，再对剩余合法片段完整回溯，所有切法各出现一次。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "131",
    "title": "力扣 131 分割回文串（先 DP 填回文表，再回溯枚举切点）",
    "modes": [
        {"key": "main", "label": "与提交版一致（非回文 continue）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：非回文直接 break", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选字符串：",
    "custom_placeholder": "1~5 个小写字母，如 aab 或 aba",
    "cases": [
        {"label": "示例1 \"aab\" 碰巧同", "input": {"s": "aab"}, "customText": "aab"},
        {"label": "示例2 \"a\" 碰巧同", "input": {"s": "a"}, "customText": "a"},
        {"label": "错法典型 \"aba\" 漏整串", "input": {"s": "aba"}, "customText": "aba"},
        {"label": "\"abb\" 碰巧同", "input": {"s": "abb"}, "customText": "abb"},
        {"label": "\"aaa\" 全回文 碰巧同", "input": {"s": "aaa"}, "customText": "aaa"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
