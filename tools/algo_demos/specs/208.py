# -*- coding: utf-8 -*-
"""力扣 208 —— 动画 spec（第 21 组：实现 Trie 前缀树）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/208.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        return last != -1 && nodes[last].ends;",
    "        return last != -1; // 错法：只看能不能走到，漏查词尾标记 ends"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底节点 / current：当前读到的前缀位置（节点下方小字标节点编号 id）"},
    {"type": "fill", "color": "green", "text": "绿框 / ★标记：ends=true（有完整单词恰好在此结束）或本次插入新建的节点"},
    {"type": "fill", "color": "blue", "text": "蓝底节点 / 蓝粗边：本次 walk 查找经过的路径"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底节点 / current：当前读到的前缀位置"},
    {"type": "fill", "color": "rose", "text": "红底：错法把「仅存在前缀、ends=false」误报成 search=true 的位置"},
    {"type": "fill", "color": "green", "text": "绿框 / ★标记：ends=true（完整单词结尾）或本次插入新建的节点"},
]

PARSE_JS = r"""
// 支持格式：操作:参数 用逗号/分号/空格分隔，如 insert apple, search apple, search app, startsWith app, insert app
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入操作序列，如 insert apple, search apple, startsWith app');
const tokens = raw.split(/[,，;；\n]+/).map(s => s.trim()).filter(Boolean);
let flat = [];
for (const tk of tokens) {
  const sp = tk.split(/\s+/).filter(Boolean);
  if (sp.length === 1) flat.push(sp[0]);
  else if (sp.length === 2) { flat.push(sp[0], sp[1]); }
  else throw new Error(`无法解析「${tk}」，每条操作请写成 insert 单词 或 search 单词`);
}
const ops = [];
for (let i = 0; i < flat.length;) {
  const c = flat[i].toLowerCase();
  if (c === 'trie' || c === 'trie()' || c === 'init') { i += 1; continue; }
  if (c !== 'insert' && c !== 'i' && c !== 'search' && c !== 's' && c !== 'startswith' && c !== 'starts' && c !== 'p') {
    throw new Error(`不认识的操作 "${flat[i]}"（支持 insert / search / startsWith）`);
  }
  if (i + 1 >= flat.length) throw new Error(`${flat[i]} 后面缺少单词参数`);
  const w = flat[i + 1];
  if (!/^[a-z]+$/.test(w)) throw new Error(`单词 "${w}" 只能由小写英文字母组成`);
  if (w.length > 8) throw new Error(`单词 "${w}" 过长：演示限每个单词 1~8 个小写字母`);
  const name = (c === 'insert' || c === 'i') ? 'insert' : (c === 'search' || c === 's') ? 'search' : 'startsWith';
  ops.push([name, w]);
  i += 2;
}
if (!ops.length || ops.length > 12) throw new Error('操作条数需为 1~12 条');
return ops;
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const ops = input.map(op => op.slice());
// 每次演示从全新 Trie() 开始（构造函数会 emplace 一个 0 号根节点）
const child = [new Array(26).fill(0)];
const ends = [false];
const refs = new Set(); // 独立暴力参考解：已插入的完整单词集合

const colIdx = ch => ch.charCodeAt(0) - 97;
const colName = c => String.fromCharCode(97 + c);

// 收集当前树结构（孩子邻接表），供布局与绘图使用
function snapshotTree() {
  const kids = child.map(arr => arr.map(v => v).filter(v => v !== 0));
  // 注意：上面按字母槽顺序得到孩子列表即可，边字母另查
  const labelMap = {};
  for (let u = 0; u < child.length; u++) {
    for (let s = 0; s < 26; s++) if (child[u][s] !== 0) labelMap[u + '->' + child[u][s]] = colName(s);
  }
  const prefixOf = (id) => {
    if (id === 0) return '';
    // 沿 parent 回溯（记录 parent 表更直接）
    let cur = id, s = '';
    while (cur !== 0 && parentOf[cur] !== undefined) {
      s = parentCh[cur] + s;
      cur = parentOf[cur];
    }
    return s;
  };
  // parent 表由外部维护
  const pos = {};
  const maxX = 1; // placeholder
  // 递归按「叶子在 x 方向依次排开，父节点取孩子 x 均值」分配位置，节点多时自动分层压缩
  const sub = [];
  (function collect(u) { sub.push(u); for (let s = 0; s < 26; s++) if (child[u][s] !== 0) collect(child[u][s]); })(0);
  let leafX = 0;
  const xOf = {}, yOf = {};
  (function layout(u, depth) {
    let hasKid = false;
    for (let s = 0; s < 26; s++) {
      const v = child[u][s];
      if (v !== 0) { hasKid = true; layout(v, depth + 1); }
    }
    if (!hasKid) xOf[u] = leafX++;
    else {
      let sum = 0, cnt = 0;
      for (let s = 0; s < 26; s++) { const v = child[u][s]; if (v !== 0) { sum += xOf[v]; cnt++; } }
      xOf[u] = sum / cnt;
    }
    yOf[u] = depth;
  })(0, 0);
  const nLeaves = Math.max(1, leafX);
  const gapX = nLeaves <= 6 ? 104 : (nLeaves <= 9 ? 86 : 72);
  const gapY = 92;
  let minX = Infinity, maxX2 = -Infinity, maxDepth = 0;
  sub.forEach(u => { minX = Math.min(minX, xOf[u]); maxX2 = Math.max(maxX2, xOf[u]); maxDepth = Math.max(maxDepth, yOf[u]); });
  const W = Math.max(480, (maxX2 - minX) * gapX + 140);
  const H = (maxDepth + 1) * gapY + 50;
  sub.forEach(u => { pos[u] = { x: 70 + (xOf[u] - minX) * gapX, y: 55 + yOf[u] * gapY }; });
  return { pos, labelMap, W, H, sub };
}
const parentOf = {}, parentCh = {};

function makeGraph(opts = {}) {
  const { pos, labelMap, W, H, sub } = snapshotTree();
  const curId = opts.curId !== undefined ? opts.curId : -1;
  const walkSet = opts.walkSet || new Set();
  const newIds = opts.newIds || new Set();
  const hlEdge = opts.hlEdge || null; // 'u->v'
  const wrongNode = opts.wrongNode;
  const nodes = sub.map(u => {
    const p = pos[u];
    const pref = prefixOf(u);
    let label = u === 0 ? '根' : (pref.length <= 5 ? pref : '…' + pref.slice(-4));
    let subText = u === 0 ? 'id 0' : `id ${u}${ends[u] ? ' · ends' : ''}`;
    let cls = '';
    if (walkSet.has(u)) cls = 'active';
    if (ends[u]) cls = 'answer';
    if (newIds.has(u)) cls = 'answer';
    if (u === curId) cls = opts.curCls || 'compare';
    if (wrongNode === u) cls = 'warn';
    const badges = [];
    if (u === curId && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    else if (wrongNode === u) badges.push({ text: '误报', color: 'rose' });
    return { id: 'n' + u, x: Math.round(p.x), y: p.y, w: 64, h: 40, label, sub: subText, fontSize: 13, cls, badges };
  });
  const edges = [];
  for (let u = 0; u < child.length; u++) {
    for (let s = 0; s < 26; s++) {
      const v = child[u][s];
      if (!v) continue;
      const key = u + '->' + v;
      const onWalk = walkSet.has(u) && walkSet.has(v);
      const onHl = hlEdge === key;
      edges.push({
        from: 'n' + u, to: 'n' + v,
        color: onHl ? (opts.edgeColor || 'orange') : (onWalk ? 'blue' : 'slate'),
        width: onHl || onWalk ? 2.4 : 1.2,
        dashed: false,
        fromPort: 'bottom', toPort: 'top',
        label: (v === curId || wrongNode === v) ? '' : labelMap[key]
      });
    }
  }
  return { width: Math.round(W), height: Math.round(H), nodes, edges };
}

function prefixOf(id) {
  if (id === 0) return '';
  let cur = id, s = '';
  while (cur !== 0 && parentOf[cur] !== undefined) { s = parentCh[cur] + s; cur = parentOf[cur]; }
  return s;
}

const frames = [];
const retRowCells = [];   // 非 insert 操作的返回值格子（按出现顺序）
const opLabelCells = [];  // 对应操作名
const addReturnRow = () => ({
  label: '返回值',
  cells: retRowCells.length ? retRowCells.map(c => ({ v: c.v, text: c.text, cls: c.cls })) : [{ v: '暂无查询', cls: 'placeholder' }],
  pointers: [], boxes: []
});
const addOpRow = () => ({
  label: '操作',
  cells: opLabelCells.length ? opLabelCells.map(s => ({ v: s, text: s, cls: '' })) : [{ v: '尚未执行', cls: 'placeholder' }],
  pointers: [], boxes: []
});

const recordResult = (op, arg, val, refVal, extraWrong) => {
  const isWrong = buggy && val !== refVal;
  retRowCells.push({ v: String(val), text: String(val), cls: isWrong ? 'warn' : (val ? 'answer' : 'dim') });
  opLabelCells.push(`${op === 'insert' ? '插' : op === 'search' ? '查' : '首'}:${arg}`);
  return isWrong || extraWrong;
};

// 开场
frames.push({
  graph: makeGraph({}),
  rows: [addOpRow(), addReturnRow()],
  lines: [22],
  vars: { 节点数: child.length, 已存完整单词数: refs.size, 操作条数: ops.length },
  caption: `Trie() 创建 0 号根节点：child 26 格全为 0（表示无孩子），ends=false`,
  title: '前缀树初始化：根节点编号 0，所有孩子槽为空',
  text: '提交版用 `std::deque<Node> nodes` 存节点：每个 Node 有 26 个 int 孩子编号（0 表示空边）和布尔 `ends`。只有 insert 读完整个单词时才把终点 `ends = true`。下方「返回值」行只收集 search / startsWith 的结果，并与暴力词集合参考解实时对照。',
  tone: 'info'
});

function doInsert(word, opIdx) {
  let current = 0;
  const walkSet = new Set([0]);
  const newIds = new Set();
  const reused = [];
  for (let k = 0; k < word.length; k++) {
    const letter = word[k];
    const slot = colIdx(letter);
    const existed = child[current][slot] !== 0;
    if (!existed) {
      const next = child.length;
      child.push(new Array(26).fill(0));
      ends.push(false);
      child[current][slot] = next;
      parentOf[next] = current;
      parentCh[next] = letter;
      newIds.add(next);
      frames.push({
        graph: makeGraph({ curId: current, walkSet, newIds, hlEdge: current + '->' + next, badgeText: `建${next}` }),
        rows: [addOpRow(), addReturnRow()],
        lines: [28, 29, 30],
        vars: { word: `"${word}"`, letter, slot, 原child槽: 0, 新建节点: next, 父节点: current },
        caption: `insert("${word}") 第 ${k + 1} 字母 '${letter}'：${current} 号缺 '${letter}' 边，新建 ${next} 号节点`,
        title: `插入 ${word}：缺边就建，把新编号 ${next} 写进 ${current} 号的第 ${slot} 格`,
        text: `第 27 行判断 child[${slot}]==0 成立：新编号取当前 nodes.size() = ${next}，追加到 nodes 尾部后填回父节点 child[${slot}] = ${next}。`,
        tone: 'info'
      });
      current = next;
    } else {
      const next = child[current][slot];
      reused.push(`'${letter}'→${next}`);
      current = next;
      walkSet.add(next);
      frames.push({
        graph: makeGraph({ curId: current, walkSet, newIds, hlEdge: parentOf[current] + '->' + current, badgeText: '复用' }),
        rows: [addOpRow(), addReturnRow()],
        lines: [32],
        vars: { word: `"${word}"`, letter, slot, 已有孩子编号: next, 动作: '复用已有边' },
        caption: `insert("${word}") 第 ${k + 1} 字母 '${letter}'：${current} 号节点已有边直接复用`,
        title: `公共前缀复用：'${letter}' 这条边已经存在，直接走到 ${next} 号`,
        text: `前缀相同的词在 Trie 里共享前半段路线。这里 child[${slot}] 已经是 ${next}，不新建节点，只把 current 移到 ${next}。`,
        tone: 'info'
      });
      continue;
    }
    walkSet.add(current);
  }
  const alreadyEnd = ends[current];
  ends[current] = true;
  refs.add(word);
  frames.push({
    graph: makeGraph({ curId: current, walkSet, newIds, curCls: 'answer', badgeText: 'ends=true', badgeColor: 'green' }),
    rows: [addOpRow(), addReturnRow()],
    lines: [34],
    vars: { word: `"${word}"`, 终点节点: current, 此前ends: String(alreadyEnd), 当前ends: 'true', 树上完整词数: refs.size },
    caption: `insert("${word}") 读完末位：nodes[${current}].ends = true（节点数 ${child.length}，完整词 ${refs.size} 个）`,
    title: `整词读完才盖章：${current} 号节点 ends 标为 true`,
    text: alreadyEnd
      ? `"${word}" 的终点 ${current} 号本来就已经 ends=true（可能是重复插入），重复标 true 结果不变，也不会新建节点。`
      : `只有完整走完 ${word.length} 个字母才执行第 34 行。注意此时它的祖先节点（如果前缀较短还没单独插入）ends 仍是 false——这正是 search 与 startsWith 的区别所在。`,
    tone: 'success'
  });
}

function doWalk(text, kind) {
  // kind: 'search' | 'startsWith'
  const isSearch = kind === 'search';
  let current = 0;
  const walkSet = new Set([0]);
  let failedAt = -1;
  let failInfo = '';

  for (let k = 0; k < text.length; k++) {
    const letter = text[k];
    const slot = colIdx(letter);
    const next = child[current].slice()[slot];
    if (next === 0) {
      failedAt = k;
      failInfo = `${current} 号节点没有 '${letter}'（child[${slot}]=0）这条边`;
      walkSet.add(-100 - k);
      frames.push({
        graph: makeGraph({ curId: current, walkSet, curCls: 'warn', badgeText: `缺'${letter}'`, badgeColor: 'rose' }),
        rows: [addOpRow(), addReturnRow()],
        line: 15,
        vars: { 查询串: `"${text}"`, 卡在字母: `'${letter}' (下标${k})`, 当前节点: current, walk返回: -1 },
        caption: `${kind}("${text}")：在 ${current} 号节点找不到 '${letter}' 边，walk 第 15 行立刻 return -1`,
        title: `walk 提前断掉：连 "${text}" 这段路线都不存在`,
        text: isSearch
          ? `第 37 行 last = walk("${text}") 得到 −1，第 38 行 \`last != -1\` 先判假短路，不会访问 nodes[-1]。${kind} 返回 false。`
          : `startsWith 第 40 行只看 walk 是否等于 −1，这里 walk 返回 −1，所以 startsWith("${text}") 返回 false。`,
        tone: 'info'
      });
      const val = false;
      const refVal = isSearch ? refs.has(text) : Array.from(refs).some(w => w.startsWith(text));
      const wrongHere = recordResult(kind, text, val, refVal);
      emitWalkResult(kind, text, val, refVal, walkSet, current, { failed: true, reason: failInfo, wrongHere });
      return;
    }
    current = next;
    walkSet.add(current);
    frames.push({
      graph: makeGraph({ curId: current, walkSet, hlEdge: parentOf[current] + '->' + current, edgeColor: 'blue', badgeText: `读到${letter}`, badgeColor: 'blue' }),
      rows: [addOpRow(), addReturnRow()],
      lines: [14, 16],
      vars: { 查询串: `"${text}"`, 当前字母: `'${letter}'`, slot, 走到节点: current, 该点ends: String(ends[current]) },
      caption: `walk("${text}") 第 ${k + 1} 步：沿 '${letter}' 边走到 ${current} 号（ends=${ends[current]}）`,
      title: `walk 前进到 ${current} 号：已匹配前缀 "${prefixOf(current)}"`,
      text: `把 ${current} 的 child[${slot}] 读出非零编号，说明树上确实存在这条前缀路线。注意 walk 只负责走路，不管 nodes[current].ends 是真是假。`,
      tone: 'info'
    });
  }

  const val = isSearch ? (buggy ? true : ends[current]) : true;
  const refVal = isSearch ? refs.has(text) : Array.from(refs).some(w => w.startsWith(text));
  // search 走通后还要看 ends；先在帧中解释最后一步判断
  const isWrong = buggy && val !== refVal;
  const reasonMain = isSearch
    ? `walk("${text}") 返回 ${current}（非 −1），但 nodes[${current}].ends = ${ends[current]}，第 38 行 \`last != -1 && nodes[last].ends\` = ${val}`
    : `walk("${text}") 返回 ${current}（非 −1），第 40 行 \`walk(prefix) != -1\` 直接为 true`;

  // 在 recordResult 之前单独推「判定瞬间」帧，便于观察错法在哪一行丢掉 ends 判断
  recordResult(kind, text, val, refVal);
  frames.push({
    graph: makeGraph({
      curId: current, walkSet,
      curCls: isWrong ? 'warn' : (val ? 'answer' : 'compare'),
      badgeText: isWrong ? '错报true' : (val ? 'true' : 'ends=false'),
      badgeColor: isWrong ? 'rose' : (val ? 'green' : 'orange'),
      wrongNode: isWrong ? current : undefined
    }),
    rows: [addOpRow(), addReturnRow()],
    lines: isSearch ? [37, 38] : [40],
    vars: { 操作: `${kind}("${text}")`, walk结果: current, ends值: String(ends[current]), 本次返回: String(val), 参考解返回: String(refVal) },
    caption: isWrong
      ? `错法第 38 行 return last != -1（=${current != -1}）直接返回 true，漏看 nodes[${current}].ends=false`
      : reasonMain,
    title: isWrong
      ? `错法误报：${current} 号 ends=false，错法却把 search("${text}") 报成 true`
      : (isSearch
        ? (val ? `search("${text}") = true：既能走到，${current} 号又标了 ends` : `search("${text}") = false：路线能走到，但 ${current} 号 ends=false（它只是前缀）`)
        : `startsWith("${text}") = true：能走到 ${current} 号就代表存在以它为前缀的单词`),
    text: isWrong
      ? `错法把第 38 行改成 \`return last != -1;\`：只要树上有这段前缀就返回真。当前只插入了 ${Array.from(refs).map(w => '"' + w + '"').join('、')}，并没有完整插入过 "${text}"。正确做法必须同时检查 nodes[${current}].ends。`
      : (isSearch && !val
        ? `例如只插入过更长的词（如 "${Array.from(refs).find(w => w.startsWith(text)) || ''}"）时，"${text}" 只是它的中间前缀节点，ends 仍为 false，所以 search 必须是 false，而 startsWith("${text}") 是 true。`
        : (isSearch ? `ends=true 说明"${text}"确实被 insert 完整读过一次，且插入后未被删除（本类没有 erase 接口）。` : 'startsWith 不检查 ends：空根虽然能走完空前缀，但本题 prefix 长度 ≥ 1。')),
    tone: isWrong ? 'warn' : (val ? 'success' : 'info')
  });
}

function emitWalkResult(kind, text, val, refVal, walkSet, lastNode, info) {
  const isWrong = buggy && val !== refVal;
  frames.push({
    graph: makeGraph({ curId: lastNode, walkSet, curCls: isWrong ? 'warn' : (val ? 'answer' : 'dim'), badgeText: String(val), badgeColor: isWrong ? 'rose' : (val ? 'green' : 'slate') }),
    rows: [addOpRow(), addReturnRow()],
    lines: kind === 'search' ? [37, 38] : [40],
    vars: { 操作: `${kind}("${text}")`, 返回: String(val), 参考解返回: String(refVal), 结果正确: String(val === refVal) },
    caption: `${kind}("${text}") 返回 ${val}（正确答案 ${refVal}）${isWrong ? ' —— 与正确结果不符！' : ''}`,
    title: `${kind}("${text}") → ${val}${val !== refVal ? '（错法误报）' : ''}`,
    text: info.reason + `。暴力参考解（检查所有已插入完整单词集合）给出 ${refVal}，两者${val === refVal ? '一致' : '不一致'}。`,
    tone: val !== refVal ? 'warn' : (val ? 'success' : 'info')
  });
}

for (let i = 0; i < ops.length; i++) {
  const [cmd, w] = ops[i];
  if (cmd === 'insert') doInsert(w, i);
  else doWalk(w, cmd);
}

const finalReturns = retRowCells.map(c => c.v === 'true');
const refReturns = [];
// 重算参考序列（严格按顺序维护 refsRef）
const refSet = new Set();
for (const [cmd, w] of ops) {
  if (cmd === 'insert') refSet.add(w);
  else refReturns.push(cmd === 'search' ? refSet.has(w) : Array.from(refSet).some(x => x.startsWith(w)));
}
const allSame = finalReturns.length === refReturns.length && finalReturns.every((v, i) => v === refReturns[i]);

frames.push({
  graph: makeGraph({}),
  rows: [addOpRow(), addReturnRow()],
  lines: [35, 40],
  vars: { 总节点数: child.length, 完整单词数: refSet.size, 返回值序列: JSON.stringify(finalReturns), 正确序列: JSON.stringify(refReturns) },
  caption: `操作执行完毕，search / startsWith 返回序列 ${JSON.stringify(finalReturns)} · 答案JSON：` + JSON.stringify(finalReturns),
  title: !buggy
    ? `前缀树操作完成：返回值 ${JSON.stringify(finalReturns)} 与参考解一致`
    : (allSame
      ? `错法在这组操作上碰巧全对：返回 ${JSON.stringify(finalReturns)}（未出现「前缀非整词」的 search）`
      : `错法返回 ${JSON.stringify(finalReturns)}，正确应为 ${JSON.stringify(refReturns)}`),
  text: !buggy
    ? 'insert 只负责补边并在末位标 ends，search 要求「能走到 && ends 为真」，startsWith 只要求「能走到」。共享前缀的节点被多个单词复用，互不影响。'
    : (allSame
      ? '错法把 search 写成 `return last != -1;`。如果所有 search 查询的字符串要么真被插入过、要么在树上根本没这条前缀路线，结果就会碰巧一样。试试「错法典型」预设。'
      : '上方「返回值」行红格就是错法误报的位置：把「能走到前缀」误当成「存在完整单词」。把第 38 行的 `&& nodes[last].ends` 补回来即可修复。'),
  tone: !buggy ? 'success' : (allSame ? 'info' : 'warn')
});
return frames;
"""

SPEC = {
    "id": "208",
    "title": "力扣 208 实现 Trie（26 孩子编号 + ends 区分「前缀存在」与「完整单词」）",
    "modes": [
        {"key": "main", "label": "与提交版一致：search 同时看 walk != -1 和 ends", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：search 也写成 return walk(word) != -1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选操作序列：",
    "custom_placeholder": "如 insert apple, search apple, search app, startsWith app, insert app（最多 12 步）",
    "cases": [
        {"label": "官方示例 apple→app（正 [true,false,true,true] / 错第2个误报true）", "input": [
            ["insert", "apple"], ["search", "apple"], ["search", "app"], ["startsWith", "app"], ["insert", "app"], ["search", "app"]
        ], "customText": "insert apple, search apple, search app, startsWith app, insert app, search app"},
        {"label": "手算 cat→ca→car（正 [false,true,true] / 错 [true,true,true]）", "input": [
            ["insert", "cat"], ["search", "ca"], ["startsWith", "ca"], ["insert", "ca"], ["search", "ca"]
        ], "customText": "insert cat, search ca, startsWith ca, insert ca, search ca"},
        {"label": "错法典型 插ab查a（正 [false,true] / 错 [true,true]）", "input": [
            ["insert", "ab"], ["search", "a"], ["startsWith", "a"]
        ], "customText": "insert ab, search a, startsWith a"},
        {"label": "重复插入与双分支（正 [true,false,true,true] / 错 [true,true,true,true]）", "input": [
            ["insert", "cat"], ["insert", "car"], ["insert", "cat"], ["search", "cat"], ["search", "ca"], ["startsWith", "ca"], ["search", "car"]
        ], "customText": "insert cat, insert car, insert cat, search cat, search ca, startsWith ca, search car"},
        {"label": "查整词加查前缀碰巧同（正 [true,true,true] / 错碰巧同）", "input": [
            ["insert", "abc"], ["search", "abc"], ["startsWith", "ab"], ["insert", "ab"], ["search", "ab"]
        ], "customText": "insert abc, search abc, startsWith ab, insert ab, search ab"},
        {"label": "空树先查后插（正 [false,false,true] / 错碰巧同）", "input": [
            ["search", "a"], ["startsWith", "a"], ["insert", "a"], ["search", "a"]
        ], "customText": "search a, startsWith a, insert a, search a"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
