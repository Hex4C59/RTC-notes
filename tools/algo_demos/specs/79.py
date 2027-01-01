from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/79.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        board[row][col] = '#';",
    "        // 错法：删掉标记 '#' 这一行"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "当前正在匹配的格子 (row, col)"},
    {"type": "fill", "color": "blue", "text": "本路径已走过、标为 '#' 的格子"},
    {"type": "fill", "color": "green", "text": "匹配成功的整条路径 / 末位命中"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "当前正在匹配的格子 (row, col)"},
    {"type": "fill", "color": "blue", "text": "沿当前路线走过的格子（错法未标 #，可重复踩）"},
    {"type": "fill", "color": "rose", "text": "错法通过「回头重用同一格」走出来的假成功路径"},
]

PARSE_JS = r"""
// 支持格式：行字符串以 / 或 ; 分隔，再用 | 分隔 word，如 ABCE/SFCS/ADEE | ABCCED
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按「棋盘行1/行2/... | 单词」格式输入，如 ABX | ABA');
const rowsRaw = parts[0].split(/[\/;；\n]+/).map(s => s.replace(/[\[\]'",\s]/g, '')).filter(Boolean);
if (rowsRaw.length < 1 || rowsRaw.length > 3) throw new Error('棋盘行数限 1~3 行');
const cols = rowsRaw[0].length;
if (cols < 1 || cols > 4) throw new Error('每行列数限 1~4 列');
if (rowsRaw.some(r => r.length !== cols)) throw new Error('棋盘每行长度必须相同');
if (!rowsRaw.every(r => /^[A-Za-z]+$/.test(r))) throw new Error('棋盘只能含英文字母');
const board = rowsRaw.map(r => r.split(''));
const word = parts[1].replace(/[\[\]"'\s]/g, '');
if (!word || word.length > 8) throw new Error('单词长度需为 1~8 个英文字母');
if (!/^[A-Za-z]+$/.test(word)) throw new Error('单词只能由英文字母组成');
return { board, word };
"""

GENERATOR_JS = r"""
const initBoard = input.board.map(r => r.slice());
const word = String(input.word);
const R = initBoard.length, C = initBoard[0].length;
const buggy = modeKey === 'buggy';
const dirs = [[-1, 0, '上'], [1, 0, '下'], [0, -1, '左'], [0, 1, '右']];

const board = initBoard.map(r => r.slice());
let curPos = null;
let pathCells = [];      // [[r,c], ...] 当前递归路径经过的格子
const frames = [];
let result = false;
let finalPath = null;

const pathStr = () => pathCells.map(([r, c]) => `${initBoard[r][c]}(${r},${c})`).join(' → ');

const makeRows = (rFocus, cFocus, opts = {}) => {
  const rows = [];
  const pathIdxMap = new Map();
  pathCells.forEach((p, i) => pathIdxMap.set(p[0] + ',' + p[1], i));

  for (let r = 0; r < R; r++) {
    rows.push({
      label: `行${r}`,
      cells: Array.from({ length: C }, (_, c) => {
        const ch = board[r][c];
        const key = r + ',' + c;
        let cls = '';
        if (ch === '#' && !opts.restoreAll) cls = 'active';
        if (pathIdxMap.has(key)) cls = opts.donePath ? 'answer' : 'active';
        if (r === rFocus && c === cFocus) cls = opts.focusCls || 'compare';
        if (opts.roseSet && opts.roseSet.has(key)) cls = 'warn';
        return { v: ch, cls };
      }),
      pointers: (rFocus === r && cFocus !== null && cFocus !== undefined) ? [{ idx: cFocus, label: `(${r},${cFocus})`, pos: 'bottom', color: opts.focusColor || 'orange' }] : [],
      boxes: []
    });
  }
  rows.push({
    label: '路径',
    cells: pathCells.length
      ? pathCells.map(([pr, pc], i) => ({ v: `${initBoard[pr][pc]}@${pr},${pc}`, text: `${initBoard[pr][pc]}`, cls: opts.donePath ? 'answer' : 'active' }))
      : [{ v: '尚未进入', cls: 'placeholder' }],
    pointers: [], boxes: []
  });
  rows.push({
    label: 'word',
    cells: word.split('').map((ch, i) => ({
      v: ch,
      cls: i < pathCells.length ? (opts.donePath ? 'answer' : 'active') : (i === pathCells.length && opts.hlNextWord ? 'compare' : '')
    })),
    pointers: [], boxes: []
  });
  return rows;
};

frames.push({
  rows: makeRows(-1, null),
  lines: [26, 27],
  vars: { 棋盘大小: `${R}×${C}=${R * C}`, 单词长度: word.length, 单词: word },
  caption: `exist(board, "${word}")：先检查 ${word.length} <= ${R * C}，再从每个格子试作起点`,
  title: '单词搜索：沿上下左右四邻前进，走过的格子临时标成 #',
  text: `从每个格子出发尝试匹配 word[0]。当前格字符和 word[index] 对上后，提交版会把本格改成 '#'（代表这条路径上已经占用），再去上、下、左、右四个邻格找下一个字母；不管子调用最后成没成功，返回时都要恢复 \`board[row][col] = saved\`，不能把改脏的棋盘留给别的分支。`,
  tone: 'info'
});

if (word.length > R * C) {
  result = false;
  frames.push({
    rows: makeRows(-1, null, { focusCls: 'warn' }),
    line: 26,
    vars: { 单词长度: word.length, 格子总数: R * C, 返回: false },
    caption: `word.size()=${word.length} > 棋盘格数 ${R * C}，直接 return false`,
    title: '第 26 行：格子总数都不够单词用，直接返回 false',
    text: `每个格子在同一条路线里只能用一次，所以只要单词长度超过棋盘格总数就不可能拼出来。`,
    tone: 'info'
  });
} else {
  // 严格按 C++ 的 || 短路顺序递归；为了控制帧数，把四邻的「字符不符/越界/已标#」汇总到回溯帧里说明
  function follow(row, col, index) {
    if (row < 0 || row >= R || col < 0 || col >= C) return false;
    if (board[row][col] !== word[index]) return false;
    pathCells.push([row, col]);
    curPos = [row, col];

    if (index + 1 === word.length) {
      frames.push({
        rows: makeRows(row, col, { focusCls: 'answer' }),
        line: 12,
        vars: { row, col, index, 匹配字符: word[index], 剩余字符: 0 },
        caption: `board[${row}][${col}]='${word[index]}' 命中末位 word[${index}]（index+1==${word.length}），返回 true`,
        title: `最后一个字母 '${word[index]}' 匹配成功，找到路径！`,
        text: `路径为 ${pathStr()}。第 12 行 \`if (index + 1 == word.size()) return true;\` 直接短路返回 true，上层 || 不再继续往后查其余方向。`,
        tone: buggy ? 'warn' : 'success'
      });
      finalPath = pathCells.map(p => p.slice());
      pathCells.pop();
      return true;
    }

    const saved = board[row][col];
    if (!buggy) {
      board[row][col] = '#';
      frames.push({
        rows: makeRows(row, col, { focusCls: 'compare' }),
        line: 14,
        vars: { row, col, 当前字母: saved, 标记为: '#', 下一字母: `word[${index + 1}]='${word[index + 1]}'` },
        caption: `把 board[${row}][${col}] 暂改为 '#'，依次试 上/下/左/右 找 '${word[index + 1]}'`,
        title: `第 14 行：标记本格已走（改为 '#'），防止路线绕回自己`,
        text: `当前路径已走到 (${row},${col}) 匹配 '${saved}'，接下来要在四邻找 word[${index + 1}] = '${word[index + 1]}'。先把本格改成 '#'，这样紧接着探四周时一旦走回 (${row},${col})，第 11 行比较 '#'(字符35) 不等于字母就会立刻拒绝。` +
          (buggy ? '' : ''),
        tone: 'info'
      });
    } else {
      frames.push({
        rows: makeRows(row, col, { focusCls: 'warn' }),
        line: 14,
        vars: { 本应为: `board[${row}][${col}] = '#'`, 错法执行: '仅注释，无标记' },
        caption: `错法跳过了把 (${row},${col}) 改成 '#' 的步骤：本格仍是 '${saved}'，下一步还能踩回来`,
        title: `错法不标 '#'：格子 (${row},${col}) 在搜索期间仍然可以被重新访问`,
        text: `本格存的是 saved = '${saved}'，错法删去了 \`board[row][col] = '#'\`。于是递归去上下左右邻居找下一个字母时，四邻里的某格只要它的邻居还是这个 '${saved}'，就可能掉头踩回 (${row},${col}) 重复使用同一个格子。`,
        tone: 'warn'
      });
    }

    let found = false;
    const rejects = [];
    for (let d = 0; d < 4; d++) {
      const [dr, dc, name] = dirs[d];
      const nr = row + dr, nc = col + dc;
      if (nr < 0 || nr >= R || nc < 0 || nc >= C) {
        rejects.push(`${name}(${nr},${nc})越界`);
        continue;
      }
      const ch = board[nr][nc];
      if (ch !== word[index + 1]) {
        rejects.push(`${name}(${nr},${nc})='${ch}'≠'${word[index + 1]}'`);
        continue;
      }
      // 触发短路的右侧子调用
      const sub = follow(nr, nc, index + 1);
      if (sub) { found = true; break; }
      rejects.push(`${name}(${nr},${nc})子搜索返回 false`);
      if (found) break;
    }

    // C++ 第 19 行恢复
    board[row][col] = saved;
    if (!found) {
      frames.push({
        rows: makeRows(row, col),
        lines: [15, 19],
        vars: { 格子: `(${row},${col})`, found, 四邻结果: rejects.slice(0, 4).join('；') || '无有效邻格' },
        caption: `从 (${row},${col}) 出发四条路都没通，恢复 board[${row}][${col}]='${saved}'，返回 false`,
        title: `本格 (${row},${col}) 的四邻分支都失败：恢复 '${saved}' 并退回`,
        text: `第 15–18 行的四个 || 子调用全都没找到，第 19 行把 board[${row}][${col}] 恢复成 '${saved}'（不把 '#' 留给兄弟分支），返回 false。四邻详情：${rejects.slice(0, 4).join('；')}。`,
        tone: 'info'
      });
    } else {
      // 找到真/假成功，同样恢复原字母
      frames.push({
        rows: makeRows(row, col, { donePath: true, focusCls: found ? (buggy ? 'warn' : 'answer') : 'compare' }),
        line: 19,
        vars: { 子分支: '返回 true', 恢复后: `board[${row}][${col}]='${saved}'`, 是否合法路径: buggy ? '需核对是否重用格子' : '是（每格仅用一次）' },
        caption: `本格成功连通末位，执行恢复 board[${row}][${col}]='${saved}' 并逐层向上返回 true`,
        title: buggy ? `错法这条路径要核对一下：有没有格子被走了两次？` : `本格确认可通：恢复棋盘后向上返回 true`,
        text: `第 19 行把临时改过的格子恢复为原字母 '${saved}'，使调用方棋盘不受污染。当前 path 依次经过：${pathCells.map(([pr, pc]) => `(${pr},${pc})`).join('→')}。`,
        tone: buggy ? 'warn' : 'info'
      });
    }
    pathCells.pop();
    return found;
  }

  outer:
  for (let row = 0; row < R; row++) {
    for (let col = 0; col < C; col++) {
      if (board[row][col] !== word[0]) continue;
      const startBefore = [row, col];
      const ok = follow(row, col, 0);
      // 注意：found 返回后 board 已恢复、pathCells 已空，补一帧给 exist 的 return true（短路退出）
      if (ok) {
        result = true;
        frames.push({
          rows: makeRows(-1, null, { donePath: true }),
          lines: [28, 29],
          vars: { 起点: `(${startBefore[0]},${startBefore[1]})`, 返回: true, 找到坐标路线: finalPath ? finalPath.map(p => `(${p[0]},${p[1]})`).join('→') : '' },
          caption: `第 29 行 follow 返回 true，exist 立即 return true 结束全部循环`,
          title: `找到单词 "${word}"：exist 返回 true`,
          text: `从 (${startBefore[0]},${startBefore[1]}) 出发的搜索返回 true，外层 \`if (follow(...)) return true;\` 立即结束整个函数。`,
          tone: 'info'
        });
        break outer;
      } else {
        frames.push({
          rows: makeRows(row, col),
          line: 29,
          vars: { 尝试起点: `(${row},${col})`, 结果: false },
          caption: `起点 (${row},${col}) 尝试失败，棋盘已复原，继续检查下一个起点`,
          title: `起点 (${row},${col}) 走不通，继续扫下一个格子`,
          text: `以 (${row},${col}) 为首字母没能拼出 "${word}"，棋盘保持干净，外层的 row/col 双重循环继续检查下一个等于 '${word[0]}' 的起点。`,
          tone: 'info'
        });
      }
    }
  }
  result = frames.some(f => f.vars && f.vars['返回'] === true);
}

// 独立参考解（用 visited 集合严格禁止重走）
let refFound = false;
const refVisited = new Set();
function refDFS(r, c, idx) {
  if (r < 0 || r >= R || c < 0 || c >= C) return false;
  if (initBoard[r][c] !== word[idx]) return false;
  if (idx + 1 === word.length) return true;
  refVisited.add(r + ',' + c);
  for (const [dr, dc] of [[-1,0],[1,0],[0,-1],[0,1]]) {
    if (refDFS(r + dr, c + dc, idx + 1)) { refVisited.delete(r + ',' + c); return true; }
  }
  refVisited.delete(r + ',' + c);
  return false;
}
if (word.length <= R * C) {
  for (let r = 0; r < R && !refFound; r++) for (let c = 0; c < C && !refFound; c++) {
    if (refDFS(r, c, 0)) refFound = true;
  }
}
const wrong = buggy && result !== refFound;
const reused = finalPath && new Set(finalPath.map(p => p.join(','))).size !== finalPath.length;

frames.push({
  rows: [
    ...Array.from({ length: R }, (_, r) => ({
      label: `行${r}`,
      cells: initBoard[r].map(ch => ({ v: ch, cls: '' })),
      pointers: [], boxes: []
    })),
    {
      label: '结果',
      cells: [{ v: result ? 'true' : 'false', text: result ? '返回 true' : '返回 false', cls: wrong ? 'warn' : (result ? 'answer' : 'dim') }],
      pointers: [], boxes: []
    }
  ],
  line: result ? 29 : 32,
  vars: wrong
    ? { 错法返回: String(result), 正确答案: String(refFound), 错走路径: finalPath ? finalPath.map(p => `(${p[0]},${p[1]})`).join('→') : '无' }
    : { 返回结果: String(refFound), 棋盘是否复原: '已全部恢复原字母' },
  caption: `exist 返回 ${result} · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法错误返回 true：它走回头路重用了格子，正确应为 false`
    : (buggy ? `本例错法返回 ${result}（碰巧与正确答案一致）` : `单词搜索完成：${word} ${refFound ? '存在（true）' : '不存在（false）'}`),
  text: wrong
    ? `错法找到的路线是 ${finalPath ? finalPath.map(p => `(${p[0]},${p[1]})`).join(' → ') : ''}，坐标序列里**重复踩了同一个格子**（没有标 '#' 拦着）。而题目要求同一路径不能重复使用一个格子，正确答案是 false。`
    : (buggy
      ? `这张棋盘和单词 "${word}" 上没有能被回头路利用的相邻字母组合（或确实有一条不重走格子的真路径），所以错法碰巧给出了正确答案 ${String(result)}。试笔记里的「错法典型 ABX 找 ABA」就能稳定复现假 true。`
      : `所有临时标记 '#' 都在返回前恢复成了 saved，棋盘没有残留修改，结果 ${refFound} 与严格 visited 参考解一致。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "79",
    "title": "力扣 79 单词搜索（四邻 DFS：标 # 防重用，返回恢复 saved）",
    "modes": [
        {"key": "main", "label": "与提交版一致（标 # 禁止重用格子）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：不标 # 允许走回头路", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选棋盘与单词：",
    "custom_placeholder": "行用 / 分隔，| 后接单词，如 ABX | ABA",
    "cases": [
        {"label": "官方例1 ABCCED", "input": {"board": [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], "word": "ABCCED"}, "customText": "ABCE/SFCS/ADEE | ABCCED"},
        {"label": "官方例3 SEE", "input": {"board": [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], "word": "SEE"}, "customText": "ABCE/SFCS/ADEE | SEE"},
        {"label": "错法典型 ABX|ABA", "input": {"board": [["A","B","X"]], "word": "ABA"}, "customText": "ABX | ABA"},
        {"label": "不能斜走 AB/CD|AD", "input": {"board": [["A","B"],["C","D"]], "word": "AD"}, "customText": "AB/CD | AD"},
        {"label": "单格 A|A 碰巧同", "input": {"board": [["A"]], "word": "A"}, "customText": "A | A"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
