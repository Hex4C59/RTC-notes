# -*- coding: utf-8 -*-
"""力扣 212 —— 动画 spec（第 21 组：单词搜索 II / Trie + 棋盘回溯）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/212.hpp").read_text(encoding="utf-8").strip()
_old_lines = CODE_MAIN.splitlines()
# 原第 23–26 行（索引 22..25）共 4 行，替换为 4 行：命中词后直接 return（不清 wordIndex，也不往更深处走）
assert _old_lines[22] == "        if (id != -1) {"
_new_block = [
    "        if (id != -1) {",
    "            result.push_back(words[id]);",
    "            return; // 错法：找到一个词就返回，既漏更长词也不清编号",
    "        }",
]
CODE_BUGGY = "\n".join(_old_lines[:22] + _new_block + _old_lines[26:])
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底棋盘格 / 路径行：当前这条 DFS 路线占用中（已临时标 '#'）的格子"},
    {"type": "fill", "color": "orange", "text": "橙底棋盘格：当前正在检查的格子 (r,c)"},
    {"type": "fill", "color": "green", "text": "绿底棋盘格 / 绿节点：刚命中完整单词（已收入 result）的位置"},
    {"type": "fill", "color": "rose", "text": "红框 / 红字：被剪枝的位置（越界、已标 '#'、或 Trie 无对应字母边）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底棋盘格：当前正在检查的格子 (r,c)"},
    {"type": "fill", "color": "blue", "text": "蓝底格子：当前 DFS 路线占用中（标 '#'）的格子（注意错法命中词就 return，常发生在标 '#' 之前）"},
    {"type": "fill", "color": "rose", "text": "红底：错法「找到词立即 return」造成的长词漏报（如漏 ab、ba）或重复报同一个短词"},
    {"type": "fill", "color": "green", "text": "绿节点：Trie 中 wordIndex != -1 的词尾节点（右侧数字为词号）"},
]

PARSE_JS = r"""
// 格式：棋盘行1/行2/... | 词1,词2,...   例：ab | a,ab,aba,ba  或  aab/abc | ab,bc
const parts = String(text || '').split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔棋盘与候选词，如 ab | a,ab,aba,ba（多行棋盘用 / 分隔）');
const rowsRaw = parts[0].split(/[\/;；\n]+/).map(s => s.replace(/[\[\]"'\s]/g, '')).filter(Boolean);
if (rowsRaw.length < 1 || rowsRaw.length > 4) throw new Error('棋盘行数限 1~4 行');
const C = rowsRaw[0].length;
if (C < 1 || C > 4) throw new Error('每行列数限 1~4 列');
if (rowsRaw.some(r => r.length !== C)) throw new Error('棋盘每行长度必须一致');
if (!rowsRaw.every(r => /^[a-z]+$/.test(r))) throw new Error('棋盘格子只能是小写英文字母（如 ab/cd）');
const R = rowsRaw.length;
if (R * C > 16) throw new Error('棋盘格子总数限 16 格以内（最大 4×4）');
const words = parts[1].split(/[,，、\s]+/).map(s => s.replace(/[\[\]"']/g, '')).filter(Boolean);
if (!words.length || words.length > 6) throw new Error('候选词个数需为 1~6 个');
const seen = new Set();
for (const w of words) {
  if (!/^[a-z]+$/.test(w)) throw new Error(`候选词 "${w}" 只能由小写英文字母组成`);
  if (w.length > 5) throw new Error(`候选词 "${w}" 过长：动画演示限词长 1~5`);
  if (seen.has(w)) throw new Error(`候选词 "${w}" 重复了（题面保证候选词互不相同）`);
  seen.add(w);
}
return { board: rowsRaw.map(r => r.split('')), words };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const initBoard = input.board.map(r => r.slice());
const words = input.words.slice();
const R = initBoard.length, C = initBoard[0].length;

// 1. 建树（与 C++ 完全一致：节点按插入顺序编号，wordIndex 初值 -1）
const child = [new Array(26).fill(0)];
const wordIndex = [-1];
const parentOf = {}, parentCh = {};
for (let id = 0; id < words.length; id++) {
  let cur = 0;
  for (const ch of words[id]) {
    const slot = ch.charCodeAt(0) - 97;
    if (child[cur][slot] === 0) {
      const nxt = child.length;
      child.push(new Array(26).fill(0));
      wordIndex.push(-1);
      child[cur][slot] = nxt;
      parentOf[nxt] = cur;
      parentCh[nxt] = ch;
    }
    cur = child[cur][slot];
  }
  wordIndex[cur] = id;
}

// 独立暴力参考解（对每个候选词在原始棋盘上找不重走格子的路径，不共用 Trie，也不改棋盘）
const refFoundSet = new Set();
const refVis = new Set();
function refDfs(word, r, c, k) {
  if (r < 0 || r >= R || c < 0 || c >= C) return false;
  if (refVis.has(r + ',' + c) || initBoard[r][c] !== word[k]) return false;
  if (k + 1 === word.length) return true;
  refVis.add(r + ',' + c);
  for (const [dr, dc] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) {
    if (refDfs(word, r + dr, c + dc, k + 1)) { refVis.delete(r + ',' + c); return true; }
  }
  refVis.delete(r + ',' + c);
  return false;
}
for (const w of words) {
  let ok = false;
  for (let r = 0; r < R && !ok; r++) for (let c = 0; c < C && !ok; c++) {
    if (refDfs(w, r, c, 0)) ok = true;
  }
  if (ok) refFoundSet.add(w);
}

// Trie 节点布局（按叶子展开横向）
const trieLayout = () => {
  const sub = [], xOf = {}, yOf = {};
  let leafX = 0;
  (function walk(u, d) {
    sub.push(u);
    let sum = 0, cnt = 0;
    for (let s = 0; s < 26; s++) {
      const v = child[u][s];
      if (v !== 0) { walk(v, d + 1); sum += xOf[v]; cnt++; }
    }
    xOf[u] = cnt ? sum / cnt : leafX++;
    yOf[u] = d;
  })(0, 0);
  const nL = Math.max(1, leafX);
  const gapX = nL <= 5 ? 114 : (nL <= 8 ? 96 : 80);
  const gapY = 80;
  let minX = Infinity, maxX = -Infinity, maxD = 0;
  sub.forEach(u => { minX = Math.min(minX, xOf[u]); maxX = Math.max(maxX, xOf[u]); maxD = Math.max(maxD, yOf[u]); });
  const W = Math.max(340, (maxX - minX) * gapX + 120);
  const H = (maxD + 1) * gapY + 40;
  const pos = {};
  sub.forEach(u => { pos[u] = { x: 60 + (xOf[u] - minX) * gapX, y: 48 + yOf[u] * gapY }; });
  return { pos, W, H, sub };
};
const layoutCache = trieLayout();

const makeGraph = (opts = {}) => {
  const curNode = opts.curNode !== undefined ? opts.curNode : -1;
  const pathNodes = new Set(opts.pathNodes || []);
  const hitNodes = new Set(opts.hitNodes || []);
  const triePruneNode = opts.triePruneNode !== undefined ? opts.triePruneNode : -1;
  const { pos, W, H, sub } = layoutCache;
  const nodes = sub.map(u => {
    const wid = wordIndex[u];
    let label = u === 0 ? '根' : (function pf(x) { if (x === 0) return ''; let c = x, st = ''; while (c !== 0) { st = parentCh[c] + st; c = parentOf[c]; } return st; })(u);
    let subText = u === 0 ? '' : (wid !== -1 ? `★词${wid}` : `id${u}`);
    if (u === 0) subText = 'id 0';
    let cls = '';
    if (wid !== -1) cls = 'answer';
    if (pathNodes.has(u)) cls = 'active';
    if (hitNodes.has(u)) cls = 'answer';
    if (u === curNode) cls = opts.curCls || 'compare';
    if (triePruneNode === u) cls = 'warn';
    const badges = [];
    if (u === curNode && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    return { id: 't' + u, x: Math.round(pos[u].x), y: pos[u].y, w: 72, h: 38, label, sub: subText, fontSize: 13, cls, badges };
  });
  const edges = [];
  for (let u = 0; u < child.length; u++) {
    for (let s = 0; s < 26; s++) {
      const v = child[u][s];
      if (!v) continue;
      const onPath = pathNodes.has(u) && pathNodes.has(v);
      edges.push({
        from: 't' + u, to: 't' + v,
        color: onPath ? 'blue' : 'slate',
        width: onPath ? 2.3 : 1.1,
        dashed: false,
        fromPort: 'bottom', toPort: 'top',
        label: ''
      });
    }
  }
  return { width: Math.round(W), height: Math.round(H), nodes, edges };
};

const board = initBoard.map(r => r.slice());
const pathCells = [];   // 当前栈路径坐标 [[r,c],...]（不含已恢复的）
const stackNodes = [];  // 对应 Trie 节点编号（与 pathCells 对齐）
const result = [];
const frames = [];

const makeBoardRows = (opts = {}) => {
  const rF = opts.r, cF = opts.c;
  const onPath = new Set(pathCells.map(p => p[0] + ',' + p[1]));
  const rows = [];
  for (let r = 0; r < R; r++) {
    rows.push({
      label: `行${r}`,
      cells: Array.from({ length: C }, (_, c) => {
        const ch = board[r][c];
        let cls = '';
        if (ch === '#') cls = 'active';
        if (onPath.has(r + ',' + c) && !opts.useRawCls) cls = 'active';
        if (opts.pathHighlight && opts.pathHighlight.some(p => p[0] === r && p[1] === c)) cls = opts.pathCls || 'answer';
        if (opts.cellCls && opts.cellCls[r] && opts.cellCls[r][c]) cls = opts.cellCls[r][c];
        if (r === rF && c === cF) cls = opts.focusCls || 'compare';
        return { v: ch, cls };
      }),
      pointers: (rF === r && cF !== undefined && cF !== null) ? [{ idx: cF, label: `(${r},${cF})`, pos: 'bottom', color: opts.focusColor || 'orange' }] : [],
      boxes: []
    });
  }
  rows.push({
    label: '路径',
    cells: pathCells.length
      ? pathCells.map(([pr, pc], i) => ({ v: `${initBoard[pr][pc]}`, text: initBoard[pr][pc], cls: 'active' }))
      : [{ v: '空', cls: 'placeholder' }],
    pointers: pathCells.length ? [{ idx: pathCells.length - 1, label: '顶', pos: 'top', color: 'blue' }] : [],
    boxes: []
  });
  rows.push({
    label: `结果${result.length}`,
    cells: result.length ? result.map((w, i) => {
      const isRep = opts.repIdx !== undefined && opts.repIdx === i;
      return { v: w, text: w, cls: opts.lastCls !== undefined && i === result.length - 1 ? opts.lastCls : (isRep ? 'warn' : 'answer') };
    }) : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  });
  return rows;
};

// 预演建树帧（简洁展示 3 个关键前缀共享，再一次性给完整树）
frames.push({
  graph: makeGraph({}),
  rows: makeBoardRows({}),
  lines: [39],
  vars: { 棋盘大小: `${R}×${C}`, 候选词数: words.length, Trie节点数: child.length },
  caption: `先把 ${words.length} 个候选词建成前缀树（共 ${child.length} 个节点），词尾存 wordIndex（不是 -1 就标在 sub 上）`,
  title: '第 1 阶段：候选词合并成 Trie，前缀只存一份',
  text: '橙色是刚到达的节点。相比逐个单词去棋盘搜索，Trie 把共同开头合并：棋盘上走出的字母序列一旦在 Trie 里没有对应边（child[slot]==0），说明没有任何候选词以它为开头，立刻剪枝。词尾用 `wordIndex` 存原数组下标，找到后清成 −1 实现「同一词只报一次」，但保留它的孩子边去找更长的词。',
  tone: 'info'
});

let buildShown = false;
const trieSnapshotAtStart = [];
// 给每个词尾拍一张「逐步标上词号」的帧（仅展示词号标记过程，不重画中间节点）
for (let id = 0; id < words.length; id++) {
  // 找到词 id 对应的节点
  let cur = 0;
  for (const ch of words[id]) cur = child[cur][ch.charCodeAt(0) - 97];
  // 临时把后面词的 wordIndex 藏起来显示，突出当前词尾
  const savedLater = [];
  for (let j = id + 1; j < words.length; j++) {
    let c2 = 0;
    for (const ch of words[j]) c2 = child[c2][ch.charCodeAt(0) - 97];
    if (c2 !== cur && wordIndex[c2] === j) { savedLater.push([c2, j]); wordIndex[c2] = -1; }
  }
  frames.push({
    graph: makeGraph({ curNode: cur, badgeText: `词${id}`, badgeColor: 'green', curCls: 'answer' }),
    rows: makeBoardRows({}),
    lines: [51],
    vars: { 当前建词: `words[${id}]="${words[id]}"`, 词尾节点: cur, 记录wordIndex: id },
    caption: `建树：words[${id}]="${words[id]}" 读完末位，把 ${cur} 号节点的 wordIndex 设为 ${id}`,
    title: `登记候选词 ${id}："${words[id]}" 的终点是 Trie ${cur} 号节点`,
    text: wordIndex.filter(v => v !== -1).length > 1
      ? `注意共享前缀：这个词和前面已建的词复用了前半段节点，只在末端分叉或直接在已有节点上登记。wordIndex=${id} 方便命中后直接取 words[${id}]。`
      : '第一个候选词建好一条从根出发的链，末端登记它的下标。后面的词会复用这条链上相同的字母边。',
    tone: 'info'
  });
  for (const [c2, j] of savedLater) wordIndex[c2] = j;
}

const dirs = [[-1, 0, '上'], [1, 0, '下'], [0, -1, '左'], [0, 1, '右']];
let foundHitNodes = new Set();
let bugMultiStartReps = 0;

function searchCell(r, c, current, fromLabel, depth) {
  // C++ 第 15–17 行：越界
  if (r < 0 || r >= R || c < 0 || c >= C) return false;
  const letter = board[r][c];
  // C++ 第 18–19 行：'#' 已占用
  if (letter === '#') return false;
  // C++ 第 20–21 行：Trie 无此边
  const next = child[current][letter.charCodeAt(0) - 97];
  if (next === 0) return false;

  pathCells.push([r, c]);
  stackNodes.push(next);

  let pushedHere = false;
  let hitWord = '';
  let isRepeat = false;

  if (buggy) {
    const id = wordIndex[next];
    if (id !== -1) {
      hitWord = words[id];
      const dupBefore = result.filter(x => x === hitWord).length;
      result.push(hitWord);
      pushedHere = true;
      isRepeat = dupBefore > 0;
      // 错法第 25 行 return：此时还没执行第 27 行 board[r][c]='#'，所以棋盘保持原样！
      frames.push({
        graph: makeGraph({ curNode: next, pathNodes: stackNodes.slice(), curCls: 'warn', badgeText: '命中即return', badgeColor: 'rose' }),
        rows: makeBoardRows({ r, c, focusCls: 'warn', focusColor: 'rose', lastCls: 'warn' }),
        lines: [23, 24],
        vars: { 坐标: `(${r},${c})`, 命中词: hitWord, wordIndex: id, 错法行为: 'result.push 后直接 return', '棋盘未标#': `board[${r}][${c}]仍是'${letter}'` },
        caption: `错法在 (${r},${c}) 找到 "${hitWord}"：push 后立即 return！${isRepeat ? `（注意：这是 "${hitWord}" 第 ${dupBefore + 1} 次被重复收入！）` : '没有继续往邻格找更长的词'}，且没执行清编号和标 '#'`,
        title: isRepeat
          ? `错法重复收词：第 ${dupBefore + 1} 次收入 "${hitWord}"（wordIndex 从未被清成 -1）`
          : `错法提前收工：收了 "${hitWord}" 就不往四周深入，漏掉以它为前缀的长词`,
        text: `错法把第 25 行写成了 return（替换掉了 nodes[next].wordIndex = -1）。后果有二：① 它还没执行第 27 行把棋盘标 '#' 就返回了，后面换起点还能再来；② wordIndex 仍是 ${id}，别的路线再走到这还会再 push 一次；③ 当前层直接退出，以 "${hitWord}" 为开头的更长候选词彻底没机会走到。`,
        tone: 'warn'
      });
      pathCells.pop(); stackNodes.pop();
      return true; // 上层若检查返回值并不使用，但 C++ void search 确实结束了本次调用
    }
  } else {
    const id = wordIndex[next];
    if (id !== -1) {
      hitWord = words[id];
      result.push(hitWord);
      wordIndex[next] = -1;
      foundHitNodes.add(next);
      pushedHere = true;
      const stillWordsUnder = (function countWords(u) {
        let s = u !== 0 && wordIndex[u] !== -1 ? 1 : 0;
        for (let sIdx = 0; sIdx < 26; sIdx++) if (child[u][sIdx]) s += countWords(child[u][sIdx]);
        return s;
      })(next);
      frames.push({
        graph: makeGraph({ curNode: next, pathNodes: stackNodes.slice(), hitNodes: [next], curCls: 'answer', badgeText: '收词清号', badgeColor: 'green' }),
        rows: makeBoardRows({ r, c, focusCls: 'answer', focusColor: 'green', lastCls: 'answer' }),
        lines: [23, 24, 25],
        vars: { 坐标: `(${r},${c})`, 命中词: hitWord, 清后wordIndex: -1, 子树下剩余词尾: stillWordsUnder, 继续深入: '是（不 return）' },
        caption: `在 (${r},${c}) 命中完整词 "${hitWord}"：push 进 result 并把 nodes[${next}].wordIndex 清成 −1，但不 return`,
        title: `找到 "${hitWord}"：清编号去重，但继续往深走找长词`,
        text: `第 25 行把 wordIndex 清成 −1 后，后续其他路径再经过 ${next} 号节点不会重复报告 "${hitWord}"。同时**不 return**，因为 ${stillWordsUnder > 0 ? `它下面还挂着 ${stillWordsUnder} 个更长候选词的词尾（比如以它为前缀的词），继续往下搜` : '虽然它下面暂无其他候选词尾，但保留子树结构、照常走完四邻标记与恢复流程即可'}。`,
        tone: 'success'
      });
    }
  }

  const savedLetter = board[r][c];
  board[r][c] = '#';
  frames.push({
    graph: makeGraph({ curNode: next, pathNodes: stackNodes.slice() }),
    rows: makeBoardRows({ r, c, focusCls: 'compare' }),
    lines: [27],
    vars: { 位置: `(${r},${c})`, 原字母: savedLetter, 标记后: '#', 当前Trie节点: next },
    caption: `board[${r}][${c}] 暂标为 '#'，开始按 上→下→左→右 试四邻（继续沿 Trie ${next} 号往下匹配）`,
    title: `占用 (${r},${c})：本路径内不能再踩回这个格子`,
    text: `把格子改成 '#' 后，四邻递归再走到 (${r},${c}) 时会在第 19 行 \`if (letter == '#') return;\` 被拦下。不同分支之间互不干扰，因为退出本格前会恢复字母。`,
    tone: 'info'
  });

  const skipSummary = [];
  for (let d = 0; d < 4; d++) {
    const [dr, dc, dName] = dirs[d];
    const nr = r + dr, nc = c + dc;
    let why = '';
    if (nr < 0 || nr >= R || nc < 0 || nc >= C) why = '越界';
    else if (board[nr][nc] === '#') why = '已标#';
    else {
      const nch = board[nr][nc];
      const nslot = nch.charCodeAt(0) - 97;
      if (child[next][nslot] === 0) why = `Trie无'${nch}'边`;
    }
    if (why) {
      skipSummary.push(`${dName}(${nr},${nc}):${why}`);
      continue;
    }
    searchCell(nr, nc, next, dName, depth + 1);
  }

  // 恢复
  board[r][c] = savedLetter;
  const sub = skipSummary.length ? skipSummary.slice(0, 4).join('；') : '四邻均已递归返回';
  frames.push({
    graph: makeGraph({ curNode: next, pathNodes: stackNodes.slice() }),
    rows: makeBoardRows({ r, c, focusCls: 'dim', focusColor: 'blue' }),
    line: 32,
    vars: { 恢复位置: `(${r},${c})`, 恢复为: savedLetter, 剪枝跳过的邻格: skipSummary.length },
    caption: `(${r},${c}) 四个方向探完（剪枝跳过：${sub.length > 60 ? sub.slice(0, 58) + '…' : sub}），第 32 行恢复 board='${savedLetter}'`,
    title: `撤销格子标记：board[${r}][${c}] 恢复为 '${savedLetter}'，退回上一层`,
    text: `本格探查完毕，把临时 '#' 还原成原字母 '${savedLetter}'，让外层循环或其他起点接下来仍能把 (${r},${c}) 当正常字母使用。注意 Trie 的 wordIndex 不需要恢复。`,
    tone: 'info'
  });

  pathCells.pop();
  stackNodes.pop();
  return pushedHere;
}

for (let r = 0; r < R; r++) {
  for (let c = 0; c < C; c++) {
    // 外层对每个格子都调 search(board, r, c, 0, ...)，若首字母不在根 child 中则静默返回
    const ch0 = board[r][c];
    const firstSlot = ch0.charCodeAt(0) - 97;
    if (child[0][firstSlot] === 0) {
      frames.push({
        graph: makeGraph({ curNode: 0 }),
        rows: makeBoardRows({ r, c, focusCls: 'dim' }),
        lines: [20, 21, 56],
        vars: { 起点: `(${r},${c})`, 字母: `'${ch0}'`, 根有该边: '否（剪枝）' },
        caption: `外层起点 (${r},${c})='${ch0}'：根 0 号没有 '${ch0}' 边，第 21 行直接 return，不进递归`,
        title: `起点 (${r},${c}) 首字母 '${ch0}' 不在任何候选词开头里，秒剪枝`,
        text: '这就是把候选词合成 Trie 的第一个大好处：那些首字母不在候选集里的格子连第一步都不用往下走。',
        tone: 'info'
      });
      continue;
    }
    searchCell(r, c, 0, '起点', 0);
  }
}

// 末帧：恢复原始棋盘展示，输出与 C++ 顺序完全一致的 result vector
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) board[r][c] = initBoard[r][c];

// 判定「碰巧同」：题目要求每个词各返回一次，但顺序不限；C++ 对拍按 vector 精确比对。
// 此处 wrong 按「词集合一致且无重复且次数全对」还是 vector 相等？统一：错法若 vector 与参考不一致即算错法答错；
// 为与力扣「按集合检查输出」兼容，额外在说明里指出是否有重复词。标签核对用集合+无重复判断，更贴合题意。
const refList = [];
for (const w of words) if (refFoundSet.has(w)) refList.push(w);
// 正解 C++ vector 顺序就是按搜索发现顺序；参考集合 refList 按 words 原顺序，两者集合一致即可。
const actualSet = new Set(result);
const hasDup = result.length !== actualSet.size;
const setEqRef = actualSet.size === refFoundSet.size && Array.from(actualSet).every(w => refFoundSet.has(w));
const bugWrong = buggy && (!setEqRef || hasDup);
const mainCheckOk = setEqRef && !hasDup;

// 缺漏与多出的词列表（用于错法解释）
const missing = Array.from(refFoundSet).filter(w => !actualSet.has(w));
const extraOrDup = [];
for (const w of result) {
  const idx = extraOrDup.findIndex(e => e.w === w);
  if (!refFoundSet.has(w)) {
    if (idx < 0) extraOrDup.push({ w, cnt: 1 }); else extraOrDup[idx].cnt++;
  } else {
    const total = result.filter(x => x === w).length;
    if (total > 1 && idx < 0) extraOrDup.push({ w, cnt: total });
  }
}
const extraText = extraOrDup.map(e => `"${e.w}"×${e.cnt}`).join('、');

const finalRows = [];
for (let r = 0; r < R; r++) {
  finalRows.push({
    label: `行${r}`,
    cells: initBoard[r].map(ch => ({ v: ch, cls: '' })),
    pointers: [], boxes: []
  });
}
finalRows.push({
  label: '结果',
  cells: result.length ? result.map((w, i) => {
    const dup = result.indexOf(w) !== i;
    const notRef = !refFoundSet.has(w);
    return { v: w, text: w, cls: (buggy && (dup || notRef)) ? 'warn' : 'answer' };
  }) : [{ v: '空数组', text: '[]（空）', cls: 'dim' }],
  pointers: [], boxes: []
});
finalRows.push({
  label: '正确词',
  cells: refList.length ? refList.map(w => ({ v: w, text: w, cls: 'answer' })) : [{ v: '空集', text: '空集', cls: 'dim' }],
  pointers: [], boxes: []
});

frames.push({
  graph: makeGraph({}),
  rows: finalRows,
  line: 59,
  vars: {
    result序列: JSON.stringify(result),
    正确词集合: JSON.stringify(refList),
    棋盘是否复原: '是（已全部恢复）'
  },
  caption: `findWords 返回 ${JSON.stringify(result)}${bugWrong ? `（漏报：${missing.join('、') || '无'}${extraText ? '；重复多报：' + extraText : ''}，正确词集合 ${JSON.stringify(refList)}）` : ''} · 答案JSON：` + JSON.stringify(result),
  title: !buggy
    ? `单词搜索 II 完成：找到 ${result.length} 个词 ${JSON.stringify(result)}，棋盘已完整复原`
    : (bugWrong
      ? `错法结果出错：漏掉 [${missing.join(', ')}]${extraText ? `，且重复多报 ${extraText}` : ''}`
      : `错法在这组棋盘与词表上碰巧给出了正确结果 ${JSON.stringify(result)}`),
  text: !buggy
    ? `result 中的每个单词都至少有一条不重走格子的四邻路径（多条路径找到同一词时靠 wordIndex=−1 去重），共 ${refList.length} 个。返回顺序与 C++ 逐格、四方向（上、下、左、右）搜索顺序完全一致。`
    : (bugWrong
      ? `错法一看到词尾就 return：${missing.length ? `导致以短词为前缀的长词走不到（漏了 ${missing.map(w => '"' + w + '"').join('、')}）` : '没有漏掉长词'}${extraText ? `；同时因为没把 wordIndex 清成 −1，同一个词被不同路线重复收进结果（${extraText}），不满足题目「每个只返回一次」` : ''}。把第 25 行的清编号加回来、删掉提前 return 即可修复。`
      : '本例中候选词之间没有「短词挡住通往长词的路」的关系，且找到的词没有被其他路线重复踩中，所以错法恰好蒙对。试试「错法典型」预设可稳定复现漏报与重报。'),
  tone: !buggy ? 'success' : (bugWrong ? 'warn' : 'info')
});
return frames;
"""

SPEC = {
    "id": "212",
    "title": "力扣 212 单词搜索 II（Trie 前缀剪枝 + 棋盘标 # 回溯 + 词尾清编号去重）",
    "modes": [
        {"key": "main", "label": "与提交版一致：命中清 wordIndex 不返回，继续找长词", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：命中词加入 result 后立即 return", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选棋盘与词表：",
    "custom_placeholder": "如 ab | a,ab,aba,ba 或多行 oaan/etae | oath,eat（棋盘≤16格，词≤6个、词长≤5）",
    "cases": [
        {"label": "官方例1 4×4 棋盘（正 [eat,oath] / 错碰巧同）", "input": {
            "board": [["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]],
            "words": ["oath", "pea", "eat", "rain"]
        }, "customText": "oaan/etae/ihkr/iflv | oath,pea,eat,rain"},
        {"label": "手算一行 ab（正 [a,ab,ba] / 错 [a,ba] 漏ab）", "input": {
            "board": [["a", "b"]], "words": ["a", "ab", "aba", "ba"]
        }, "customText": "ab | a,ab,aba,ba"},
        {"label": "错法典型 ab 找 a/ab（正 [a,ab] / 错 [a] 漏ab）", "input": {
            "board": [["a", "b"]], "words": ["a", "ab"]
        }, "customText": "ab | a,ab"},
        {"label": "多条路径同词去重 2×2全a（正 [a,aaa,aaaa] / 错 [a,a,a,a]）", "input": {
            "board": [["a", "a"], ["a", "a"]], "words": ["a", "aaa", "aaaa"]
        }, "customText": "aa/aa | a,aaa,aaaa"},
        {"label": "双词独立起点（正 [ab,ba] / 错碰巧同）", "input": {
            "board": [["a", "b"], ["c", "d"]], "words": ["ab", "ba"]
        }, "customText": "ab/cd | ab,ba"},
        {"label": "ac与ad（正 [ac] 斜走ad无效 / 错碰巧同）", "input": {
            "board": [["a", "b"], ["c", "d"]], "words": ["ac", "ad"]
        }, "customText": "ab/cd | ac,ad"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
