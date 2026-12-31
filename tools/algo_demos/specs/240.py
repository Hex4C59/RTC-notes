from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/240.hpp").read_text(encoding="utf-8").strip()

OLD240 = """        int rows = static_cast<int>(matrix.size());
        int row = 0;
        int col = static_cast<int>(matrix.front().size()) - 1;
        while (row < rows && col >= 0) {
            int value = matrix[row][col];
            if (value == target) return true;
            if (value > target)
                --col;
            else
                ++row;
        }
        return false;"""

NEW240 = """        std::vector<int> flat;
        for (const auto& line : matrix) flat.insert(flat.end(), line.begin(), line.end());
        int left = 0;
        int right = static_cast<int>(flat.size()) - 1;
        while (left <= right) {
            int mid = (left + right) / 2;
            int value = flat[mid];
            if (value == target) return true;
            if (value > target) right = mid - 1;
            else left = mid + 1;
        }
        return false;"""

CODE_BUGGY = CODE_MAIN.replace(OLD240, NEW240)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：刚读取并比较的当前格 matrix[row][col]（起点在右上角，每步向左或向下）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：下一步要检查的候选格；灰底 dim 格：已被排除、保证不含 target 的行列段"},
    {"type": "fill", "color": "green", "text": "绿底格：命中 target 的格子"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：错法拉平成一维数组后，二分中点 mid 对应的矩阵格（下方「拉平行」行同步显示 mid 指针）"},
    {"type": "fill", "color": "rose", "text": "红底格：矩阵里真实存在 target、但被错误二分区间排除掉的漏网位置（下方「拉平行」行对应红格同步变红）"},
    {"type": "fill", "color": "green", "text": "绿底格：二分中点恰好命中 target"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const mat = input.matrix.map(r => r.slice());
const target = input.target;
const R = mat.length, C = mat[0].length;
const frames = [];

// 独立暴力参考解：直接全表 O(R*C) 遍历找 target
const truePositions = [];
for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) if (mat[r][c] === target) truePositions.push([r, c]);
const bruteFound = truePositions.length > 0;
const trueFlatIdx = new Set(truePositions.map(([r, c]) => r * C + c));

const cell = (R <= 4 && C <= 4) ? 54 : 46;
const gap = 8, x0 = 46, y0 = 52;
const colX = c => x0 + c * (cell + gap) + cell / 2;
const rowY = r => y0 + r * (cell + gap) + cell / 2;
const gridW = C * cell + (C - 1) * gap;
const gridH = R * cell + (R - 1) * gap;

const buildGraph = (opt = {}) => {
  const { mainCell = null, nextCell = null, elimSet = new Set(), badTargetSet = new Set(), foundCell = null } = opt;
  const nodes = [];
  for (let r = 0; r < R; r++) {
    for (let c = 0; c < C; c++) {
      const k = r + '_' + c;
      let cls = elimSet.has(k) ? 'dim' : '';
      if (badTargetSet.has(k)) cls = 'warn';
      if (mainCell && mainCell[0] === r && mainCell[1] === c) cls = 'compare';
      if (nextCell && nextCell[0] === r && nextCell[1] === c) cls = 'active';
      if (foundCell && foundCell[0] === r && foundCell[1] === c) cls = 'answer';
      nodes.push({
        id: `m_${r}_${c}`,
        x: colX(c), y: rowY(r),
        w: cell, h: cell, rx: 8,
        cls,
        label: String(mat[r][c]),
        fontSize: 15,
        sub: badTargetSet.has(k) ? '目标在这' : (nextCell && nextCell[0] === r && nextCell[1] === c ? `(${r},${c})` : '')
      });
    }
  }
  return { width: Math.ceil(x0 * 2 + gridW + 12), height: Math.ceil(y0 + gridH + 40), nodes, edges: [] };
};

let ans = false;
let finalOpt = {};

if (!buggy) {
  const elimSet = new Set();
  let row = 0, col = C - 1;
  frames.push({
    graph: buildGraph({ nextCell: [row, col] }),
    rows: [{ label: '候选', cells: mat[0].map(v => ({ v, cls: 'active' })), pointers: [{ idx: C - 1, label: 'col', color: 'blue' }], boxes: [] }],
    vars: { row, col, target, 剩余候选: `${R} 行 × ${C} 列` },
    lines: [7, 8, 9],
    caption: `从右上角 (${row}, ${col}) 出发（值 = ${mat[row][col]}），target = ${target}。每看一格就能排除一整列下方或一整行剩余候选`,
    title: '站在右上角：比 target 大就左移排除本列，比 target 小就下移排除本行',
    text: `矩阵每行从左到右递增、每列从上到下递增。站在右上角 (0, ${C - 1})：如果当前值大于 target，那么它下面的所有数更大，这一列剩余格子全都不用看；如果当前值小于 target，它左边的数都更小，这一行左边整段都不用看。蓝底格内的坐标小字标出下一步落脚位置。`,
    tone: 'info'
  });

  let foundAt = null;
  while (row < R && col >= 0) {
    const r0 = row, c0 = col;
    const value = mat[r0][c0];
    if (value === target) {
      ans = true;
      foundAt = [r0, c0];
      break;
    }
    const cmpText = value > target ? `value(${value}) > target(${target})` : `value(${value}) < target(${target})`;
    if (value > target) {
      for (let rr = r0; rr < R; rr++) elimSet.add(rr + '_' + c0);
      col--;
    } else {
      for (let cc = 0; cc <= c0; cc++) elimSet.add(r0 + '_' + cc);
      row++;
    }
    const nextOk = row < R && col >= 0;
    frames.push({
      graph: buildGraph({ mainCell: [r0, c0], nextCell: nextOk ? [row, col] : null, elimSet }),
      rows: [{
        label: '当前行',
        cells: mat[r0].map((v, cc) => ({ v, cls: elimSet.has(r0 + '_' + cc) ? 'dim' : (cc === c0 ? 'compare' : '') })),
        pointers: [{ idx: c0, label: '刚看', color: 'orange' }],
        boxes: []
      }],
      vars: { 比较格: `(${r0},${c0})`, value, target, 新row: row, 新col: col },
      lines: value > target ? [11, 13, 14] : [11, 15, 16],
      caption: `matrix[${r0}][${c0}] = ${value}，${cmpText} → ${value > target ? `排除第 ${c0} 列剩余 ${R - r0} 格，col 左移到 ${col}` : `排除第 ${r0} 行已查 ${c0 + 1} 格，row 下移到 ${row}`}`,
      title: `${cmpText}，${value > target ? '左移排除整列' : '下移排除整行'}`,
      text: value > target
        ? `因为每一列从上到下递增，matrix[${r0}][${c0}] = ${value} 下方的格子都比 ${value} 还大、更不可能等于 ${target}，所以 (row=${r0}..${R - 1}, col=${c0}) 整段变灰排除（上方若有已排除格本来就已经灰了）。列指针 col 减一。`
        : `因为每一行从左到右递增，matrix[${r0}][0..${c0}] 都不超过当前值 ${value}（前面格子要么已查要么不比它大），继续留在这一行左边不可能找到 ${target}。行指针 row 加一，向下探索。`,
      tone: 'info'
    });
  }

  finalOpt = { foundCell: foundAt, elimSet };
} else {
  const flat = [];
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) flat.push(mat[r][c]);
  let left = 0, right = flat.length - 1;
  let foundAt = null, lostTarget = false;

  const mkBuggyFrame = (extra = {}) => {
    const badSet = new Set();
    const elimSet = new Set();
    const badFlatSet = new Set();
    if (lostTarget) {
      for (const [r, c] of truePositions) {
        badSet.add(r + '_' + c);
        badFlatSet.add(r * C + c);
      }
    }
    const cells = flat.map((v, i) => {
      let cls = '';
      if (i === extra.mid) cls = extra.found ? 'answer' : 'compare';
      else if (badFlatSet.has(i)) cls = 'warn';
      else if (i < left || i > right) cls = 'dim';
      return { v, cls };
    });
    const pointers = extra.mid !== undefined && extra.mid >= 0 && extra.mid < cells.length
      ? [{ idx: extra.mid, label: 'mid', color: 'orange' }] : [];
    const boxes = left <= right && left >= 0 && right < cells.length
      ? [{ from: left, to: right, color: lostTarget ? 'rose' : 'blue', style: 'dashed' }] : [];
    return {
      graph: buildGraph({ mainCell: extra.mcell || null, foundCell: extra.fcell || null, badTargetSet: badSet, elimSet }),
      rows: [{ label: '拉平行', cells, pointers, boxes }],
      vars: extra.vars
    };
  };

  frames.push({
    ...mkBuggyFrame({ vars: { left, right, target, 拉平长度: flat.length } }),
    lines: [7, 8, 9, 10],
    caption: `错法把矩阵按行拉平成长度 ${flat.length} 的一维数组 flat = [${flat.join(', ')}]，准备在 [0, ${right}] 上做二分找 ${target}`,
    title: '错法把矩阵拉平成一维数组做普通二分（忽略行间交错）',
    text: `按行拉平后的序列是 [${flat.join(', ')}]。它每一行内部递增、每一列内部递增，但跨行处会突然掉下去（例如行末 27 下一行开头 18），整体并不是有序数组。把蓝虚线框当作二分的闭区间 [left, right]。`,
    tone: 'warn'
  });

  while (left <= right) {
    const mid = Math.floor((left + right) / 2);
    const value = flat[mid];
    const mr = Math.floor(mid / C), mc = mid % C;
    if (value === target) {
      ans = true;
      foundAt = [mr, mc];
      frames.push({
        ...mkBuggyFrame({ mid, mcell: [mr, mc], found: true, vars: { left, right, mid, value, target } }),
        lines: [12, 13, 14],
        caption: `mid = ${mid}，flat[${mid}] = ${value} == target(${target})，错法二分命中`,
        title: `mid = ${mid} 恰好命中 target = ${value}`,
        text: '这次二分中点正好落在了目标值所在的位置上，所以返回 true。注意二分能返回 true 一定是因为真读到了 target，错法的问题在于「该返回 true 时可能提前把目标排除掉而返回 false」。',
        tone: 'info'
      });
      break;
    }
    let cmpDesc;
    if (value > target) {
      right = mid - 1;
      cmpDesc = `flat[${mid}] = ${value} > target(${target}) → right = mid - 1 = ${right}`;
    } else {
      left = mid + 1;
      cmpDesc = `flat[${mid}] = ${value} < target(${target}) → left = mid + 1 = ${left}`;
    }
    // 检查所有真实 target 位置是否还在新区间 [left, right] 内
    lostTarget = bruteFound && truePositions.some(([r, c]) => {
      const idx = r * C + c;
      return !(idx >= left && idx <= right);
    });
    frames.push({
      ...mkBuggyFrame({ mid, mcell: [mr, mc], vars: { left, right, mid, value, 丢失目标: lostTarget ? '是' : '否' } }),
      lines: value > target ? [11, 12, 13, 15] : [11, 12, 13, 16],
      caption: `mid = ${mid} 对应矩阵 (${mr}, ${mc})：${cmpDesc}` + (lostTarget ? `！目标位置 [${truePositions.map(p => p[0] * C + p[1]).join(', ')}] 已被挤出新区间` : ''),
      title: lostTarget ? `二分误排除：${cmpDesc}，把真答案赶到了区间外！` : `${cmpDesc}，目标暂时仍在搜索区间内`,
      text: lostTarget
        ? `看红底位置！拉平后的下标 ${truePositions.map(p => p[0] * C + p[1]).join('、')} 上明明放着 target = ${target}，但因为拉平数组不是全局有序，mid = ${mid} 处的值 ${value} 并不能说明 ${value > target ? '右侧' : '左侧'}没有 target。错法照旧砍掉一半区间，目标就这样被永久跳过了（蓝/红框外灰掉的格不会再被检查）。`
        : `中点下标 mid = ${mid} 落在矩阵 (${mr}, ${mc})。虽然这一步还没把答案排除掉，但「与 flat[mid] 比较就能丢掉一半」的前提是数组整体单调递增，而按行拉平破坏了行间单调性。`,
      tone: lostTarget ? 'warn' : 'info'
    });
  }

  finalOpt = { foundAt, lostTarget };
}

// 统一末帧（包含答案JSON，供自动一致性校验读取）
if (!buggy) {
  const elimSet = finalOpt.elimSet;
  frames.push({
    graph: buildGraph({ foundCell: finalOpt.foundCell, elimSet }),
    rows: [{ label: '展开', cells: mat.flat().map((v, i) => ({ v, cls: finalOpt.foundCell && Math.floor(i / C) === finalOpt.foundCell[0] && i % C === finalOpt.foundCell[1] ? 'answer' : '' })), pointers: [], boxes: [] }],
    vars: { 返回: String(ans), 暴力全表搜索: String(bruteFound) },
    lines: ans ? [12] : [18],
    caption: `${ans ? `在 ${finalOpt.foundCell} 找到 target=${target}，第 12 行 return true` : 'row 或 col 越出剩余范围，第 18 行 return false'} · 答案JSON：${JSON.stringify(ans)}`,
    title: ans ? `找到目标 ${target}（true）` : `走遍候选边界仍未找到 ${target}（false）`,
    text: `右上角起点法每走一步都严格排除掉不可能含 target 的一整行剩余段或一整列剩余段，最多走 ${R + C - 1} 步，时间 O(m+n)。独立全表遍历结果同样是 ${bruteFound}。`,
    tone: 'success'
  });
} else {
  const { foundAt, lostTarget: lostAtEnd } = finalOpt;
  const badSet = new Set();
  if (!ans && bruteFound) for (const [r, c] of truePositions) badSet.add(r + '_' + c);
  frames.push({
    graph: buildGraph({ foundCell: foundAt, badTargetSet: badSet }),
    rows: [{
      label: '拉平行',
      cells: mat.flat().map((v, i) => ({ v, cls: trueFlatIdx.has(i) ? (!ans ? 'warn' : 'answer') : '' })),
      pointers: [], boxes: []
    }],
    vars: { 错法返回: String(ans), 正确答案: String(bruteFound), 是否一致: ans === bruteFound ? '一致' : '不一致' },
    lines: ans ? [14] : [18],
    caption: `${ans ? `错法二分中途命中 flat 元素 ${target}，return true` : 'left > right，二分区间为空，return false'} · 答案JSON：${JSON.stringify(ans)}`,
    title: ans === bruteFound
      ? `错法本例返回 ${ans}，与全表暴力结果碰巧一致`
      : `错法漏掉矩阵里的 ${target}，错误返回 false（正确为 true）`,
    text: ans === bruteFound
      ? `正确答案 ${bruteFound}，错法也返回 ${ans}。${!ans && !bruteFound ? '矩阵中本来就没有 target，错法自然也不会误报 true（二分只有在真实读到相等的值时才返回 true），所以错法只会漏找、不会凭空多报。' : '本例二分路径恰好踩到了目标格。'}切到「2×2 反例」或「3×3 交错漏找」可看到错法把真答案排除到区间外。`
      : `矩阵里明明有 target = ${target}（上方红格位置），但拉平数组 [${mat.flat().join(', ')}] 在行间不是递增的，一次不恰当的 mid 比较把包含目标的那一半当成「不可能有解」砍掉了。正解右上角走法与独立全表暴力结果均为 ${bruteFound}。`,
    tone: ans === bruteFound ? 'success' : 'warn'
  });
}

return frames;
"""

PARSE_JS = r"""
const idx = String(text || '').lastIndexOf('|');
if (idx < 0) throw new Error('格式：矩阵行用 / 分隔，再用 | 分隔目标值，例如 1 4 / 2 5 | 2');
const matPart = text.slice(0, idx).trim();
const tPart = text.slice(idx + 1).trim();
const target = Number(tPart);
if (tPart === '' || !Number.isInteger(target) || Math.abs(target) > 1e9) {
  throw new Error(`target 必须是 -1e9~1e9 的整数，收到：${tPart}`);
}
const rows = matPart.split(/[\/;\n]+/).map(s => s.trim()).filter(Boolean);
if (!rows.length || rows.length > 5) throw new Error('矩阵需为 1~5 行，行与行之间用 / 分隔');
const matrix = rows.map(r => {
  const nums = r.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (!nums.length || nums.some(x => !Number.isInteger(x) || Math.abs(x) > 1e9)) {
    throw new Error(`每行需为 -1e9~1e9 的整数：检查「${r}」`);
  }
  return nums;
});
const C = matrix[0].length;
if (C < 1 || C > 5) throw new Error('每行需为 1~5 列');
for (const r of matrix) if (r.length !== C) throw new Error('每一行列数必须一致');
return { matrix, target };
"""

SPEC = {
    "id": "240",
    "title": "力扣 240 搜索二维矩阵 II（右上角单调搜索 vs 拉平二分）",
    "mode_label": "写法对比：",
    "input_label": "选矩阵与目标：",
    "custom_placeholder": "自定义：行用 / 分隔，最后加 | target（如 1 4 8 / 2 5 9 / 3 7 11 | 7）",
    "modes": [
        {"key": "main", "label": "与提交版一致：右上角起点逐步排除行/列", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：按行拉平成一维数组做二分", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算找 7（正 true 错碰巧 true）", "input": {"matrix": [[1, 4, 8], [2, 5, 9], [3, 7, 11]], "target": 7}, "customText": "1 4 8 / 2 5 9 / 3 7 11 | 7"},
        {"label": "2×2 反例找 2（正 true 错 false）", "input": {"matrix": [[1, 4], [2, 5]], "target": 2}, "customText": "1 4 / 2 5 | 2"},
        {"label": "3×3 交错漏找 18（正 true 错 false）", "input": {"matrix": [[14, 25, 27], [18, 29, 31], [32, 34, 41]], "target": 18}, "customText": "14 25 27 / 18 29 31 / 32 34 41 | 18"},
        {"label": "单格 2 找 1（正 false 错 false）", "input": {"matrix": [[2]], "target": 1}, "customText": "2 | 1"},
        {"label": "大跨度 ±1e9 找 0（正 false 错 false）", "input": {"matrix": [[-1000000000, 1000000000]], "target": 0}, "customText": "-1000000000 1000000000 | 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
