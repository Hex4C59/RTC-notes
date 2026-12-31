from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/48.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "for (int col = row + 1; col < n; ++col)",
    "for (int col = 0; col < n; ++col)",
    1
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "for (int col = 0; col < n; ++col)" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "purple", "text": "紫底格：刚完成交换的一对对称格（或刚翻转的一行中的对称格），紫虚线双向箭头连接交换对象"},
    {"type": "fill", "color": "blue", "text": "蓝底格：主对角线上的格子（转置时位置不动）"},
    {"type": "fill", "color": "green", "text": "绿底格：已完成左右翻转的行；下方「展开」行同步显示整表当前数值"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底格：错法多走的多余交换——col < row 的对称对刚才已经换过一次，现在又被换回原样（或同行重复配对）"},
    {"type": "fill", "color": "orange", "text": "橙底格：col == row 自己与自己对调（无效果）；紫底格为正常或本次刚交换的格子"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const n = input.length;
let mat = input.map(r => r.slice());
const frames = [];

// 独立暴力参考解：按坐标映射公式 newMat[c][n - 1 - r] = input[r][c] 直接生成新矩阵
const bruteMat = Array.from({ length: n }, () => Array(n).fill(0));
for (let r = 0; r < n; r++) {
  for (let c = 0; c < n; c++) bruteMat[c][n - 1 - r] = input[r][c];
}

const cell = n <= 3 ? 58 : (n === 4 ? 52 : 46);
const gap = 9, x0 = 44, y0 = 46;
const colX = c => x0 + c * (cell + gap) + cell / 2;
const rowY = r => y0 + r * (cell + gap) + cell / 2;
const gridW = n * cell + (n - 1) * gap;
const gridH = n * cell + (n - 1) * gap;

const buildGraph = (opt = {}) => {
  const { pair = null, extraCls = {}, revRow = -1, doneRows = -1 } = opt;
  const nodes = [];
  const pairSet = new Set();
  if (pair) {
    pairSet.add(pair[0][0] + '_' + pair[0][1]);
    pairSet.add(pair[1][0] + '_' + pair[1][1]);
  }
  const edges = [];
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      let cls = r === c ? 'active' : '';
      if (revRow === r) {
        cls = pairSet.has(r + '_' + c) ? 'compare' : (c < n - 1 - c || c > n - 1 - c ? 'answer' : 'active');
      } else if (revRow >= 0 && r < doneRows) {
        cls = 'answer';
      } else if (pairSet.has(r + '_' + c)) {
        cls = extraCls[r + '_' + c] || 'written';
      }
      nodes.push({
        id: `m_${r}_${c}`,
        x: colX(c), y: rowY(r),
        w: cell, h: cell, rx: 9,
        cls,
        label: String(mat[r][c]),
        fontSize: n <= 4 ? 17 : 14
      });
    }
  }
  if (pair && (pair[0][0] !== pair[1][0] || pair[0][1] !== pair[1][1])) {
    edges.push({
      from: `m_${pair[0][0]}_${pair[0][1]}`,
      to: `m_${pair[1][0]}_${pair[1][1]}`,
      color: 'purple',
      dashed: true,
      both: true,
      curve: 0.22,
      width: 2.4
    });
  }
  return { width: Math.ceil(x0 * 2 + gridW + 12), height: Math.ceil(y0 + gridH + 32), nodes, edges };
};

const flatRow = (opt = {}) => {
  const { hi = [], warn = false } = opt;
  const hiSet = new Set(hi);
  const cells = [];
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      const idx = r * n + c;
      cells.push({ v: mat[r][c], cls: hiSet.has(idx) ? (warn ? 'warn' : 'written') : '' });
    }
  }
  const boxes = [];
  if (opt.rowBox >= 0) boxes.push({ from: opt.rowBox * n, to: opt.rowBox * n + n - 1, color: 'blue' });
  return [{ label: '展开', cells, pointers: [], boxes }];
};

const countDone = (r) => {
  // 统计前 r 行已完成的行数（用于颜色提示）
  return r;
};

frames.push({
  graph: buildGraph({}),
  rows: flatRow({}),
  vars: { n, 阶段: '开始：先转置再逐行反转' },
  lines: [9],
  caption: `方阵边长 n = ${n}。目标：把原 (r, c) 的格子移到新位置 (c, n - 1 - r)（旋转后第 r 列变成倒数第 r+1 列的对称位置）`,
  title: '原地旋转两步走：先沿主对角线转置，再把每行左右翻转',
  text: `直接原地写新位置会覆盖没搬走的值。拆成两步：第一步交换 (row, col) 与 (col, row)，让行变成列（得到转置矩阵）；第二步把每一行 reverse 左右翻转，第一行（原来的第一列）就转到了最右边。蓝底标出的是不动的主对角线。`,
  tone: 'info'
});

for (let row = 0; row < n; row++) {
  for (let col = (buggy ? 0 : row + 1); col < n; ++col) {
    const a = mat[row][col], b = mat[col][row];
    mat[row][col] = b;
    mat[col][row] = a;
    const extra = {};
    let pairCls = 'written';
    let title, text, caption, tone = 'info';
    if (!buggy || col > row) {
      caption = `swap(matrix[${row}][${col}], matrix[${col}][${row}])：交换 ${a} 与 ${b}`;
      title = `交换对角线上方格子 (${row},${col}) 与 (${col},${row})`;
      text = `交换前两格的值是 ${a} 和 ${b}，std::swap 同时保留两份旧值对调，不会互相覆盖。col 从 row + 1 开始，保证每对对称格只碰一次。`;
    } else if (col === row) {
      extra[`${row}_${col}`] = 'compare';
      pairCls = 'compare';
      title = `错法走到对角线：(${row},${row}) 自己和自己交换`;
      text = `错法把内层起点写成 col = 0，所以当 row = ${row}、col = ${row} 时交换的是同一格（${a} 与自身对调），数值不变。正解这里从 col = row + 1 开始，根本不会进入循环或跳过对角线。`;
      caption = `错法多余循环 col = ${col} = row：matrix[${row}][${row}] 自交换（${a} 不变）`;
      tone = 'warn';
    } else {
      extra[`${row}_${col}`] = 'warn';
      extra[`${col}_${row}`] = 'warn';
      title = `错法换回头路：(${row},${col}) 与 (${col},${row}) 又被换回去！`;
      text = `这对位置在前面的轮次已经交换过一次。正解只遍历对角线上半区（col >= row + 1）所以只换一次；错法从 col = 0 起扫，到了下半区又把这对换回原值（${a} ↔ ${b}），前面转置的成果被抵消了。`;
      caption = `错法重复交换 (${row},${col}) 与 (${col},${row})：${a} 与 ${b} 换回原位`;
      tone = 'warn';
    }
    frames.push({
      graph: buildGraph({ pair: [[row, col], [col, row]], extraCls: extra }),
      rows: flatRow({ hi: [row * n + col, col * n + row], warn: buggy && col < row }),
      vars: { row, col, 交换前: `${a} ↔ ${b}`, 当前行列: `${row},${col}` },
      lines: [10, 11, 12, 13],
      caption,
      title,
      text,
      tone
    });
  }
}

const transSnap = mat.map(r => r.slice());
frames.push({
  graph: buildGraph({ doneRows: -1 }),
  rows: flatRow({}),
  vars: { 阶段: '转置完成，开始逐行左右翻转', n },
  lines: [14],
  caption: '第一阶段转置结束（行与列身份已互换）。接下来 for (auto& line : matrix) 逐行 reverse',
  title: '转置完成：接下来把每一行左右对调',
  text: buggy
    ? `看看当前矩阵：因为内层从 col = 0 开始，对角线下方和上方的对称对大多被换了两次回到原位，现在的矩阵基本还是原图！接下来只剩每行内部左右翻转，相当于水平镜像。`
    : `当前每一行对应原矩阵的一列（从上到下变成从左到右）。要顺时针旋转 90°，还需要让每一行反过来：最上面的元素去最右，最右的去最左。`,
  tone: buggy ? 'warn' : 'info'
});

let revIdx = 0;
for (const line of mat) {
  const r = revIdx++;
  const before = line.slice();
  line.reverse();
  const pairCells = [];
  for (let c = 0; c < n; c++) {
    const mirror = n - 1 - c;
    if (c <= mirror) pairCells.push(r * n + c);
    if (mirror !== c) pairCells.push(r * n + mirror);
  }
  frames.push({
    graph: buildGraph({ revRow: r, doneRows: r }),
    rows: flatRow({ hi: pairCells, rowBox: r }),
    vars: { 翻转行号: r, 翻转前: before.join(' '), 翻转后: line.join(' ') },
    lines: [15, 16],
    caption: `第 ${r} 行左右翻转：[${before.join(', ')}] → [${line.join(', ')}]`,
    title: `翻转第 ${r} 行：对称位置两两交换`,
    text: `reverse(line.begin(), line.end()) 把这一行反转。翻转前是 [${before.join(', ')}]，翻转后是 [${line.join(', ')}]。注意参数 auto& line 带引用符，改的就是矩阵本身。`,
    tone: 'info'
  });
}

const same = JSON.stringify(mat) === JSON.stringify(bruteMat);
const fmtM = m => m.map(r => r.join(' ')).join(' / ');
frames.push({
  graph: buildGraph({ doneRows: n }),
  rows: flatRow({}),
  vars: { 最终矩阵: fmtM(mat), 正确结果: fmtM(bruteMat) },
  lines: [18],
  caption: `原地修改完成，matrix = ${fmtM(mat)} · 答案JSON：${JSON.stringify(mat)}`,
  title: buggy
    ? (same ? `错法结果 ${fmtM(mat)}（本例碰巧与正确答案一致）` : `错法只做了水平翻转，结果与旋转不同`)
    : `顺时针旋转 90° 完成：${fmtM(mat)}`,
  text: buggy
    ? (same
        ? `本例错法结果恰好等于正确结果 ${fmtM(bruteMat)}。例如 1×1 矩阵没有对称对，或左右对称的特殊矩阵水平翻转后恰好不变。切到「2×2 笔记例」或「3×3 奇数中心」看典型错误。`
        : `错法转置阶段从 col = 0 起循环，把对称对交换了两次等于没换，因此转置被抵消，最后只剩 std::reverse 的左右翻转，得到 [${mat.map(r => '[' + r.join(',') + ']').join(', ')}]；正确旋转结果是 [${bruteMat.map(r => '[' + r.join(',') + ']').join(', ')}]（独立坐标公式 (r,c)→(c,n-1-r) 验证一致）。`)
    : `转置把 (r,c) 送到 (c,r)，左右翻转再把列号 r 变成 n-1-r，合成正好是旋转公式 (r,c) → (c, n-1-r)。全部用两两交换完成，辅助空间 O(1)，坐标公式暴力参考结果与此完全一致。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const parts = String(text || '').split(/[\/;\n]+/).map(s => s.trim()).filter(s => s.length > 0);
if (!parts.length) throw new Error('请输入方阵，行用 / 分隔，例如 1 2 3 / 4 5 6 / 7 8 9');
if (parts.length > 5) throw new Error('方阵边长请控制在 1~5');
const mat = parts.map(p => {
  const nums = p.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (!nums.length || nums.some(x => !Number.isInteger(x) || x < -999 || x > 999)) {
    throw new Error(`每行需为整数：检查「${p}」`);
  }
  return nums;
});
const n = mat.length;
for (const r of mat) if (r.length !== n) throw new Error(`必须是正方形方阵（当前行数 ${n}，某行列数为 ${r.length}）`);
return mat;
"""

SPEC = {
    "id": "48",
    "title": "力扣 48 旋转图像（先转置、再逐行翻转）",
    "mode_label": "写法对比：",
    "input_label": "选方阵：",
    "custom_placeholder": "自定义：正方形矩阵，行用 / 分隔（如 1 2 3 / 4 5 6 / 7 8 9，1~5 阶）",
    "modes": [
        {"key": "main", "label": "与提交版一致：内层从 col = row + 1 起", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：内层从 col = 0 起重复交换", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "3×3 标准矩阵（正 7 4 1/… 错 3 2 1/…）", "input": [[1, 2, 3], [4, 5, 6], [7, 8, 9]], "customText": "1 2 3 / 4 5 6 / 7 8 9"},
        {"label": "2×2 笔记例（正 3 1/4 2 错 2 1/4 3）", "input": [[1, 2], [3, 4]], "customText": "1 2 / 3 4"},
        {"label": "4×4 方阵（正错结果不同）", "input": [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]], "customText": "1 2 3 4 / 5 6 7 8 / 9 10 11 12 / 13 14 15 16"},
        {"label": "对称矩阵 [[1,2],[2,1]]（正错碰巧同）", "input": [[1, 2], [2, 1]], "customText": "1 2 / 2 1"},
        {"label": "1×1 单格 9（正 9 错 9）", "input": [[9]], "customText": "9"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
