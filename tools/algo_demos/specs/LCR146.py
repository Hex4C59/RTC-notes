from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR146.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前正在读取并写入 order 的矩阵元素"},
    {"type": "fill", "color": "green", "text": "已完成螺旋收集的元素"},
    {"type": "fill", "color": "orange", "text": "本轮刚追加进 order 的末尾元素"},
]

GENERATOR_JS = r"""
const mat = input.mat.map(r => r.slice());
const m = mat.length;
const n = m ? mat[0].length : 0;
const frames = [];
const visited = mat.map(r => r.map(() => false));
const order = [];

const makeRows = (curR, curC, highlightLast) => {
  const rows = mat.map((r, ri) => ({
    label: `row ${ri}`,
    cells: r.map((v, ci) => ({
      v,
      cls: (ri === curR && ci === curC) ? 'active' : (visited[ri][ci] ? 'answer' : '')
    })),
    pointers: ri === curR ? [{ idx: curC, label: `(${ri},${ciLabel(curC)})`, pos: 'top', color: 'blue' }] : []
  }));
  rows.push({
    label: 'order',
    cells: order.map((v, i) => ({ v, cls: highlightLast && i === order.length - 1 ? 'compare' : 'answer' })),
    pointers: order.length ? [{ idx: order.length - 1, label: 'tail', pos: 'bottom', color: 'orange' }] : []
  });
  return rows;
};
const ciLabel = c => c;

if (m === 0 || n === 0) {
  frames.push({
    rows: [{ label: 'order', cells: [], pointers: [] }],
    line: 7,
    vars: { rows: m, cols: n },
    caption: '矩阵为空，第 7 行直接返回空数组',
    title: '边界：空矩阵',
    text: '`array.empty() || array.front().empty()` 成立，直接返回 `[]`。',
    tone: 'warn'
  });
  frames.push({
    rows: [{ label: 'order', cells: [], pointers: [] }],
    line: 7,
    vars: { result: '[]' },
    caption: '返回 []',
    title: '结束：无元素可遍历',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

let top = 0, bottom = m, left = 0, right = n;
frames.push({
  rows: makeRows(-1, -1, false),
  lines: [8, 9],
  vars: { top, bottom, left, right },
  caption: `使用半开区间 [${top}, ${bottom}) × [${left}, ${right})，每次收完一条边立刻收缩对应边界`,
  title: `初始化 ${m}×${n} 矩阵四边界`,
  text: '循环条件是 `top < bottom && left < right`。收完顶行和右列后都要立即检查是否提前清空，防止单行或单列重复扫描。'
});

const pushStep = (r, c, line, dir) => {
  visited[r][c] = true;
  order.push(mat[r][c]);
  frames.push({
    rows: makeRows(r, c, true),
    line,
    vars: { dir, 'pos': `(${r},${c})`, val: mat[r][c], bounds: `[${top},${bottom})×[${left},${right})` },
    caption: `${dir}读取 array[${r}][${c}] = ${mat[r][c]}`,
    title: `${dir}：收集 ${mat[r][c]}`,
    text: `当前已收集 \`${order.length}/${m * n}\` 个元素。`
  });
};

while (top < bottom && left < right) {
  for (let col = left; col < right; col++) pushStep(top, col, 12, '顶行 →');
  top++;
  if (top === bottom) {
    frames.push({
      rows: makeRows(-1, -1, false),
      lines: [13, 14],
      vars: { top, bottom, left, right },
      caption: '顶行收完后 top == bottom，已无剩余行，break 防止底行重复遍历',
      title: '单行收尾：提前跳出',
      text: '第 14 行守卫避免了 `底行 ←` 再次读入刚才同一行元素。'
    });
    break;
  }
  right--;
  for (let row = top; row < bottom; row++) pushStep(row, right, 17, '右列 ↓');
  if (left === right) {
    frames.push({
      rows: makeRows(-1, -1, false),
      lines: [15, 18],
      vars: { top, bottom, left, right },
      caption: '右列收完后 left == right，已无剩余列，break 防止左列重复遍历',
      title: '单列收尾：提前跳出',
      text: '第 18 行守卫避免了 `左列 ↑` 再次读入刚才同一列元素。'
    });
    break;
  }
  bottom--;
  for (let col = right - 1; col >= left; col--) pushStep(bottom, col, 21, '底行 ←');
  for (let row = bottom - 1; row >= top; row--) pushStep(row, left, 23, '左列 ↑');
  left++;
}

frames.push({
  rows: makeRows(-1, -1, false),
  line: 26,
  vars: { total: order.length, result: `[${order.join(',')}]` },
  caption: `螺旋遍历完成，共 ${order.length} 个元素`,
  title: '结束：返回 order',
  text: `结果 \`[${order.join(', ')}]\`。每个格子恰好访问 1 次，时间 **O(m·n)**、额外空间 **O(1)**（不含输出数组）。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw) return { mat: [] };
const rowStrs = raw.split(';').map(s => s.trim()).filter(Boolean);
const mat = rowStrs.map(rs => {
  const row = rs.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (!row.length || row.some(x => !Number.isInteger(x))) throw new Error('每行必须是整数，行之间用 ; 分隔');
  return row;
});
const cols = mat[0].length;
if (mat.some(r => r.length !== cols)) throw new Error('矩阵各行列数必须相同');
if (mat.length > 4 || cols > 5) throw new Error('为便于展示，请控制矩阵不超过 4 行 5 列');
return { mat };
"""

SPEC = {
    "id": "LCR146",
    "title": "LCR146 螺旋遍历二维数组（半开四边界收缩）",
    "code": CODE,
    "input_label": "选矩阵：",
    "custom_placeholder": "行内空格分隔，行间用 ; 分隔，如：1 2 3; 4 5 6; 7 8 9",
    "legend": LEGEND,
    "cases": [
        {"label": "3×3 方阵", "input": {"mat": [[1, 2, 3], [4, 5, 6], [7, 8, 9]]}, "customText": "1 2 3; 4 5 6; 7 8 9"},
        {"label": "1×4 单行（触发 top==bottom）", "input": {"mat": [[1, 2, 3, 4]]}, "customText": "1 2 3 4"},
        {"label": "3×1 单列（触发 left==right）", "input": {"mat": [[1], [2], [3]]}, "customText": "1; 2; 3"},
        {"label": "空矩阵 []", "input": {"mat": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
