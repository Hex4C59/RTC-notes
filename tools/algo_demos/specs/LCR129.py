from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR129.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前 DFS 探测格 (row, col)"},
    {"type": "fill", "color": "green", "text": "已匹配并占用路径（used=true）"},
    {"type": "fill", "color": "orange", "text": "字符不匹配/回溯撤销"},
    {"type": "fill", "color": "rose", "text": "频次剪枝直接失败"},
]

GENERATOR_JS = r"""
const grid = input.grid;
const target = input.target;
const H = grid.length, W = grid[0].length;
const frames = [];
const MAX_FRAMES = 48;

const makeRows = (used, rCur, cCur, matchIdx, stateCls) => {
  const rows = grid.map((line, r) => ({
    label: `r=${r}`,
    cells: line.map((ch, c) => {
      if (r === rCur && c === cCur) return { v: ch, cls: stateCls || 'active' };
      if (used[r][c]) return { v: ch, cls: 'answer' };
      return { v: ch, cls: '' };
    }),
    pointers: r === rCur && cCur >= 0 && cCur < W
      ? [{ idx: cCur, label: `c=${cCur}`, pos: 'top', color: stateCls === 'warn' ? 'rose' : (stateCls === 'compare' ? 'orange' : 'blue') }]
      : [],
    boxes: []
  }));
  rows.push({
    label: 'target',
    cells: Array.from(target).map((ch, i) => ({
      v: ch,
      cls: i < matchIdx ? 'answer' : (i === matchIdx ? 'active' : 'placeholder')
    })),
    pointers: matchIdx >= 0 && matchIdx < target.length
      ? [{ idx: matchIdx, label: `idx=${matchIdx}`, pos: 'bottom', color: 'blue' }]
      : [],
    boxes: []
  });
  return rows;
};

const used = Array.from({ length: H }, () => Array(W).fill(false));

// 阶段 1：字符频次剪枝
const avail = {};
for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) avail[grid[r][c]] = (avail[grid[r][c]] || 0) + 1;
let pruneFail = null;
const copyAvail = Object.assign({}, avail);
for (const ch of target) {
  copyAvail[ch] = (copyAvail[ch] || 0) - 1;
  if (copyAvail[ch] < 0) { pruneFail = ch; break; }
}
if (pruneFail !== null) {
  frames.push({
    rows: makeRows(used, -1, -1, 0, ''),
    lines: [28, 29, 30, 31, 32],
    vars: { H, W, target },
    caption: `先统计网格中每个字符的可用次数，准备核对 "${target}"`,
    title: '步骤 1：统计字符频次',
    text: '在 DFS 前用 `available[256]` 预检查，若目标串需要某个字母的次数超过网格总量，直接剪枝返回 `false`。'
  });
  frames.push({
    rows: makeRows(used, -1, -1, target.indexOf(pruneFail), 'warn'),
    lines: [33, 34],
    vars: { missing: pruneFail, ret: false },
    caption: `字符 '${pruneFail}' 在网格中数量不足，直接剪枝返回 false！`,
    title: `剪枝结束：缺少 '${pruneFail}'`,
    text: '第 34 行 `--available[letter] < 0`，连一次 DFS 也不用启动。',
    tone: 'warn'
  });
  return frames;
}

frames.push({
  rows: makeRows(used, -1, -1, 0, ''),
  lines: [28, 35, 38],
  vars: { H, W, target },
  caption: `字符频次检查通过，从每个格子尝试四方向 DFS 匹配 "${target}"`,
  title: '初始化：通过频次预检查',
  text: '接下来枚举起点 `(row, col)`，按“下、右、上、左”顺序递归并回溯 `used[row][col]`。'
});

let found = false;
function follow(r, c, idx) {
  if (r < 0 || r >= H || c < 0 || c >= W) return false;
  if (used[r][c] || grid[r][c] !== target[idx]) {
    if (!used[r][c] && frames.length < MAX_FRAMES - 1) {
      frames.push({
        rows: makeRows(used, r, c, idx, 'compare'),
        line: 13,
        vars: { row: r, col: c, gridChar: grid[r][c], need: target[idx], idx },
        caption: `(${r}, ${c}) 是 '${grid[r][c]}' ≠ 需要 '${target[idx]}'，返回 false`,
        title: `不匹配：${grid[r][c]} ≠ ${target[idx]}`,
        text: '第 13 行剪枝当前分支。'
      });
    }
    return false;
  }
  if (idx + 1 === target.length) {
    used[r][c] = true;
    frames.push({
      rows: makeRows(used, r, c, idx + 1, 'answer'),
      line: 14,
      vars: { row: r, col: c, idx, ret: true },
      caption: `(${r}, ${c}) 命中末字符 '${target[idx]}'，整条路径匹配成功！`,
      title: `结束：找到 "${target}"`,
      text: '第 14 行 `index + 1 == target.size()`，直接返回 `true`。',
      tone: 'success'
    });
    return true;
  }
  used[r][c] = true;
  if (frames.length < MAX_FRAMES - 1) {
    frames.push({
      rows: makeRows(used, r, c, idx + 1, 'answer'),
      line: 16,
      vars: { row: r, col: c, matched: target.slice(0, idx + 1), idx },
      caption: `(${r}, ${c}) 匹配 '${target[idx]}'，标记 used=true，向四方向找 '${target[idx + 1]}'`,
      title: `占格 (${r}, ${c}) 匹配 '${target[idx]}'`,
      text: '已把当前格加入路径，递归尝试下、右、上、左四个邻居。'
    });
  }
  const ok = follow(r + 1, c, idx + 1) ||
             follow(r, c + 1, idx + 1) ||
             follow(r - 1, c, idx + 1) ||
             follow(r, c - 1, idx + 1);
  if (ok) return true;
  used[r][c] = false;
  if (frames.length < MAX_FRAMES - 1) {
    frames.push({
      rows: makeRows(used, r, c, idx, 'compare'),
      line: 21,
      vars: { row: r, col: c, backtrack: target[idx], idx },
      caption: `(${r}, ${c}) 的四方向都失败，回溯撤销 used[${r}][${c}] = false`,
      title: `回溯释放 (${r}, ${c})`,
      text: '第 21 行恢复现场，让其他路径还能复用这个格子。'
    });
  }
  return false;
}

outer:
for (let r = 0; r < H; r++) {
  for (let c = 0; c < W; c++) {
    if (follow(r, c, 0)) { found = true; break outer; }
  }
}

if (!found) {
  frames.push({
    rows: makeRows(used, -1, -1, 0, ''),
    line: 44,
    vars: { target, ret: false },
    caption: `所有起点均搜索失败，返回 false`,
    title: `结束：未找到 "${target}"`,
    text: '已遍历所有合法起点且回溯完成，第 44 行返回 `false`。',
    tone: 'warn'
  });
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：行1;行2;... | target，如：ABCE;SFCS;ADEE | ABCCED');
const grid = parts[0].trim().split(';').map(r => Array.from(r.trim().replace(/\s+/g, '')));
const target = parts[1].trim();
if (!grid.length || !grid[0].length || !target.length) throw new Error('网格和目标串都不能为空');
const w = grid[0].length;
if (grid.length > 4 || w > 5 || grid.some(r => r.length !== w)) {
  throw new Error('网格需为矩形，最多 4 行 5 列');
}
return { grid, target };
"""

SPEC = {
    "id": "LCR129",
    "title": "LCR 129 字母迷宫（频次剪枝 + DFS 回溯）",
    "code": CODE,
    "input_label": "选案例：",
    "custom_placeholder": "行1;行2 | target，如：ABCE;SFCS;ADEE | ABCCED",
    "legend": LEGEND,
    "cases": [
        {"label": "命中 ABCCED", "input": {"grid": [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], "target": "ABCCED"}, "customText": "ABCE;SFCS;ADEE | ABCCED"},
        {"label": "频次剪枝 AAE", "input": {"grid": [["A","B"],["C","D"]], "target": "AAE"}, "customText": "AB;CD | AAE"},
        {"label": "回溯失败 ACBD", "input": {"grid": [["A","B"],["C","D"]], "target": "ACBD"}, "customText": "AB;CD | ACBD"},
        {"label": "单格 A → A", "input": {"grid": [["A"]], "target": "A"}, "customText": "A | A"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
