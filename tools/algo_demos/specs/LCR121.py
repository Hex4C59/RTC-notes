from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR121.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前比较位置 (row, col)"},
    {"type": "fill", "color": "green", "text": "命中 target"},
    {"type": "fill", "color": "orange", "text": "比较后排除整行或整列"},
    {"type": "fill", "color": "slate", "text": "已排除区域"},
]

GENERATOR_JS = r"""
const plants = input.plants;
const target = input.target;
const frames = [];

if (!plants.length || !plants[0].length) {
  frames.push({
    rows: [{ label: '空表', cells: [{ v: '∅', cls: 'placeholder' }], pointers: [], boxes: [] }],
    line: 6,
    vars: { target, ret: false },
    caption: '二维数组为空，直接返回 false',
    title: '边界：空数组',
    text: '第 6 行守卫拦截空行或空列，避免后续访问 `plants.front()` 或下标 `size - 1` 越界。',
    tone: 'warn'
  });
  frames.push({
    rows: [{ label: '结果', cells: [{ v: 'false', cls: 'warn' }], pointers: [], boxes: [] }],
    line: 6,
    vars: { target, ret: false },
    caption: '返回 false',
    title: '结束：未找到',
    text: '空表中不存在任何元素。',
    tone: 'warn'
  });
  return frames;
}

const H = plants.length;
const W = plants[0].length;

const buildRows = (rCur, cCur, elimR, elimC, found) =>
  plants.map((line, r) => ({
    label: `r=${r}`,
    cells: line.map((v, c) => {
      if (r === rCur && c === cCur) {
        return { v, cls: found ? 'answer' : 'active' };
      }
      if (elimR === r || elimC === c) return { v, cls: 'compare' };
      if (r > rCur || c < cCur) return { v, cls: 'dim' };
      return { v, cls: '' };
    }),
    pointers: r === rCur && cCur >= 0 && cCur < W
      ? [{ idx: cCur, label: `c=${cCur}`, pos: 'top', color: found ? 'green' : 'blue' }]
      : [],
    boxes: []
  }));

let row = H - 1;
let col = 0;

frames.push({
  rows: buildRows(row, col, -1, -1, false),
  lines: [7, 8, 9],
  vars: { row, col, target, width: W },
  caption: `从左下角 (${row}, ${col}) 出发：往上变小、往右变大`,
  title: '初始化：定位左下角起点',
  text: '左下角元素是所在行的最小值、所在列的最大值，所以每次比较都能整行或整列排除。'
});

while (row >= 0 && col < W) {
  const height = plants[row][col];
  if (height === target) {
    frames.push({
      rows: buildRows(row, col, -1, -1, true),
      lines: [11, 12],
      vars: { row, col, height, target, ret: true },
      caption: `plants[${row}][${col}] = ${height} == target(${target})，找到目标！`,
      title: `结束：命中 ${target}`,
      text: `位于第 \`${row}\` 行第 \`${col}\` 列，返回 \`true\`。`,
      tone: 'success'
    });
    return frames;
  }
  if (height > target) {
    frames.push({
      rows: buildRows(row, col, row, -1, false),
      lines: [13, 14],
      vars: { row, col, height, target, action: '--row' },
      caption: `${height} > ${target}：当前行右侧只会更大，整行 r=${row} 排除，row 上移`,
      title: `排除第 ${row} 行 → row = ${row - 1}`,
      text: `从 \`(${row}, ${col})\` 向右递增，整行剩余元素都大于 \`${target}\`，安全执行 \`--row\`。`
    });
    row--;
  } else {
    frames.push({
      rows: buildRows(row, col, -1, col, false),
      lines: [15, 16],
      vars: { row, col, height, target, action: '++col' },
      caption: `${height} < ${target}：当前列上方只会更小，整列 c=${col} 排除，col 右移`,
      title: `排除第 ${col} 列 → col = ${col + 1}`,
      text: `从 \`(${row}, ${col})\` 向上递减，整列剩余元素都小于 \`${target}\`，安全执行 \`++col\`。`
    });
    col++;
  }
}

frames.push({
  rows: plants.map((line, r) => ({
    label: `r=${r}`,
    cells: line.map(v => ({ v, cls: 'dim' })),
    pointers: [],
    boxes: []
  })),
  line: 18,
  vars: { row, col, target, ret: false },
  caption: `坐标 (${row}, ${col}) 走出矩阵边界，未找到 ${target}，返回 false`,
  title: `结束：未找到 ${target}`,
  text: '最多移动 `H + W` 步，时间复杂度 O(H + W)，额外空间 O(1)。',
  tone: 'warn'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (s.startsWith('empty')) return { plants: [], target: Number(s.split('|')[1] || 1) };
const parts = s.split('|');
if (parts.length !== 2) throw new Error('格式：行1;行2;... | target，如：1,4,7;2,5,8;3,6,9 | 5');
const rows = parts[0].trim() ? parts[0].trim().split(';').map(r => r.trim().split(/[\s,，]+/).filter(Boolean).map(Number)) : [];
const target = Number(parts[1].trim());
if (!Number.isInteger(target)) throw new Error('target 必须是整数');
if (rows.length) {
  const w = rows[0].length;
  if (!w || rows.length > 5 || w > 6 || rows.some(r => r.length !== w || r.some(x => !Number.isInteger(x)))) {
    throw new Error('矩阵需 1~5 行、1~6 列且每行长度相同，元素为整数');
  }
}
return { plants: rows, target };
"""

SPEC = {
    "id": "LCR121",
    "title": "LCR 121 寻找目标值 - 二维数组（左下角排除法）",
    "code": CODE,
    "input_label": "选案例：",
    "custom_placeholder": "行1;行2 | target，如：1,4,7;2,5,8;3,6,9 | 5",
    "legend": LEGEND,
    "cases": [
        {"label": "找到 5", "input": {"plants": [[1, 4, 7, 11], [2, 5, 8, 12], [3, 6, 9, 16], [10, 13, 14, 17]], "target": 5}, "customText": "1,4,7,11;2,5,8,12;3,6,9,16;10,13,14,17 | 5"},
        {"label": "未找到 20", "input": {"plants": [[1, 4, 7, 11], [2, 5, 8, 12], [3, 6, 9, 16], [10, 13, 14, 17]], "target": 20}, "customText": "1,4,7,11;2,5,8,12;3,6,9,16;10,13,14,17 | 20"},
        {"label": "单元素 [[7]] 找 7", "input": {"plants": [[7]], "target": 7}, "customText": "7 | 7"},
        {"label": "空表 [] 找 1", "input": {"plants": [], "target": 1}, "customText": "empty | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
