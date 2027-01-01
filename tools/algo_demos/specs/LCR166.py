from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR166.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "当前计算的格子 frame[r][col]"},
    {"type": "fill", "color": "blue", "text": "above（best[col] 旧值）"},
    {"type": "fill", "color": "purple", "text": "left（best[col-1] 新值）"},
    {"type": "fill", "color": "green", "text": "已更新完成的 best[col] / 最终答案"},
]

GENERATOR_JS = r"""
const frame = input.grid;
const rowsCount = frame.length;
const width = frame[0].length;
const best = new Array(width).fill(0);
const frames = [];

const makeRows = (curR, curC, done) => {
  const out = frame.map((rowArr, r) => ({
    label: `行${r}`,
    cells: rowArr.map((v, c) => ({
      v,
      cls: done && r === rowsCount - 1 && c === width - 1
        ? 'answer'
        : (r === curR && c === curC ? 'compare' : (r < curR || (r === curR && c < curC) ? 'dim' : '')),
    })),
    pointers: r === curR && curC >= 0 ? [{ idx: curC, label: `c=${curC}`, pos: 'top', color: 'orange' }] : [],
    boxes: [],
  }));
  out.push({
    label: 'best',
    cells: best.map((v, c) => ({
      v,
      cls: done && c === width - 1
        ? 'answer'
        : (curC === c ? 'answer' : (curC > 0 && c === curC - 1 ? 'active' : '')),
    })),
    pointers: curC >= 0
      ? [
          { idx: curC, label: 'above', pos: 'bottom', color: 'blue' },
          ...(curC > 0 ? [{ idx: curC - 1, label: 'left', pos: 'top', color: 'purple' }] : []),
        ]
      : [],
    boxes: [],
  });
  return out;
};

frames.push({
  rows: makeRows(-1, -1, false),
  lines: [9, 10],
  vars: { rows: rowsCount, width, best: `[${best.join(',')}]` },
  caption: `滚动数组 best 长度 = ${width}，初始全为 0`,
  title: `初始化滚动数组 best（${rowsCount}×${width} 矩阵）`,
  text: '原地覆盖 `best` 时：更新 `best[col]` **之前**它存的是上一行同列（`above`），而 `best[col - 1]` 已经被本行更新过（`left`）。',
});

for (let r = 0; r < rowsCount; r++) {
  for (let col = 0; col < width; col++) {
    const above = best[col];
    const left = col === 0 ? 0 : best[col - 1];
    const pick = Math.max(above, left);
    const val = frame[r][col];
    best[col] = pick + val;
    frames.push({
      rows: makeRows(r, col, false),
      lines: [13, 14, 15],
      vars: { r, col, above, left, 当前格: val, 'best[col]': best[col] },
      caption: `(${r},${col})：max(above=${above}, left=${left}) + ${val} = ${best[col]}`,
      title: `更新 best[${col}] = ${best[col]}`,
      text: `从上方来可得 \`${above}\`，从左方来可得 \`${left}\`；取更大值 \`${pick}\` 再加上 \`frame[${r}][${col}] = ${val}\`，覆盖写入 \`best[${col}] = ${best[col]}\`。`,
    });
  }
}

const ans = best[width - 1];
frames.push({
  rows: makeRows(rowsCount, -1, true),
  line: 21,
  vars: { 返回: ans },
  caption: `右下角最大总价值 best[${width - 1}] = ${ans}`,
  title: `结束：最高珠宝价值为 ${ans}`,
  text: '时间复杂度 O(R×C)，额外空间从 O(R×C) 压缩到 O(C)。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const rowStrs = String(text).split(';').map(s => s.trim()).filter(Boolean);
if (!rowStrs.length || rowStrs.length > 4) {
  throw new Error('格式：用分号分隔 1~4 行，如：1 3 1; 1 5 1; 4 2 1');
}
const grid = rowStrs.map(rs => {
  const arr = rs.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (!arr.length || arr.length > 4 || arr.some(x => !Number.isInteger(x) || x < 0)) {
    throw new Error('每行需为 1~4 个非负整数');
  }
  return arr;
});
const w = grid[0].length;
if (grid.some(r => r.length !== w)) {
  throw new Error('每行的列数必须一致');
}
return { grid };
"""

SPEC = {
    "id": "LCR166",
    "title": "LCR 166 珠宝的最高价值（滚动一维 DP）",
    "code": CODE,
    "input_label": "选矩阵：",
    "custom_placeholder": "行间用 ; 分隔（≤4×4），如：1 3 1; 1 5 1; 4 2 1",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 3×3 → 12", "input": {"grid": [[1, 3, 1], [1, 5, 1], [4, 2, 1]]}, "customText": "1 3 1; 1 5 1; 4 2 1"},
        {"label": "笔记手算 3×3 → 17", "input": {"grid": [[2, 4, 1], [3, 1, 2], [8, 1, 3]]}, "customText": "2 4 1; 3 1 2; 8 1 3"},
        {"label": "单格零值 [[0]] → 0", "input": {"grid": [[0]]}, "customText": "0"},
        {"label": "单行 [2,5,1] → 8", "input": {"grid": [[2, 5, 1]]}, "customText": "2 5 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
