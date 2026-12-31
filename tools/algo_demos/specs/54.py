from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/54.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            if (top <= bottom) {",
    "            {",
    1
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "            {\n                for (int col = right; col >= left; --col)" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "绿底格：已经读过并加入 order 的格子；绿线：当前下边界 bottom"},
    {"type": "fill", "color": "blue", "text": "蓝线：当前上边界 top（读完上边后 top 下移一格）"},
    {"type": "fill", "color": "orange", "text": "橙线：当前右边界 right；橙底格：本段刚读取的格子；紫线：当前左边界 left"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "绿底格：已读过的格子（绿线 bottom、蓝线 top）"},
    {"type": "fill", "color": "rose", "text": "红底格：被错法重复读取的行/格（bottom 未与 top 比较就越界重读）；下方「输出」行末尾红格为多输出的元素"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const R = input.length, C = input[0].length;
let matrix = input.map(r => r.slice());
let top = 0, bottom = R - 1, left = 0, right = C - 1;
const order = [];
const badOrderIdx = new Set();
const readCount = Array.from({ length: R }, () => Array(C).fill(0));
const frames = [];

// 独立暴力参考解：顺时针沿矩形外圈走，遇已走或越界就转向（显式访问标记）
const bruteOrder = (() => {
  const seen = Array.from({ length: R }, () => Array(C).fill(false));
  const out = [];
  let r = 0, c = 0, dir = 0;
  const dr = [0, 1, 0, -1], dc = [1, 0, -1, 0];
  for (let step = 0; step < R * C; step++) {
    out.push(input[r][c]);
    seen[r][c] = true;
    let nr = r + dr[dir], nc = c + dc[dir];
    if (nr < 0 || nr >= R || nc < 0 || nc >= C || seen[nr][nc]) {
      dir = (dir + 1) % 4;
      nr = r + dr[dir]; nc = c + dc[dir];
    }
    r = nr; c = nc;
  }
  return out;
})();

const cell = 52, gap = 8, x0 = 44, y0 = 50;
const colX = c => x0 + c * (cell + gap) + cell / 2;
const rowY = r => y0 + r * (cell + gap) + cell / 2;
const gridW = C * cell + (C - 1) * gap;
const gridH = R * cell + (R - 1) * gap;

const orderRows = () => {
  const cells = order.map((v, i) => ({ v, cls: badOrderIdx.has(i) ? 'warn' : 'answer' }));
  if (!cells.length) cells.push({ v: '空', cls: 'placeholder' });
  return [{ label: '输出', cells, pointers: [], boxes: cells.length > 1 ? [{ from: 0, to: order.length - 1, color: 'green', style: 'dashed' }] : [] }];
};

const buildGraph = (opt = {}) => {
  const { readSet = [], reReadSet = [], showBounds = true, bTop = top, bBottom = bottom, bLeft = left, bRight = right } = opt;
  const readMap = {};
  readSet.forEach(([r, c]) => { readMap[r + '_' + c] = 1; });
  const reMap = {};
  reReadSet.forEach(([r, c]) => { reMap[r + '_' + c] = 1; });
  const nodes = [];
  for (let r = 0; r < R; r++) {
    for (let c = 0; c < C; c++) {
      let cls = readCount[r][c] > 0 ? 'answer' : '';
      if (readMap[r + '_' + c]) cls = reMap[r + '_' + c] || readCount[r][c] > 1 ? 'warn' : 'compare';
      if (reMap[r + '_' + c] && !readMap[r + '_' + c]) cls = 'warn';
      nodes.push({
        id: `m_${r}_${c}`,
        x: colX(c), y: rowY(r),
        w: cell, h: cell, rx: 8,
        cls,
        label: String(input[r][c]),
        fontSize: 16
      });
    }
  }
  if (showBounds) {
    // 四条边界线画在格子边缘外侧 2px 处（最后 push，保证叠在格子上方）
    const topY = rowY(bTop) - cell / 2 - 3;
    const botY = rowY(bBottom) + cell / 2 + 3;
    const leftX = colX(bLeft) - cell / 2 - 3;
    const rightX = colX(bRight) + cell / 2 + 3;
    nodes.push({ id: 'line_top', x: x0 + gridW / 2, y: topY, w: gridW + 6, h: 3, rx: 1, cls: 'active', label: '' });
    nodes.push({ id: 'line_bot', x: x0 + gridW / 2, y: botY, w: gridW + 6, h: 3, rx: 1, cls: bTop > bBottom ? 'warn' : 'answer', label: '' });
    nodes.push({ id: 'line_left', x: leftX, y: y0 + gridH / 2, w: 3, h: gridH + 6, rx: 1, cls: 'written', label: '' });
    nodes.push({ id: 'line_right', x: rightX, y: y0 + gridH / 2, w: 3, h: gridH + 6, rx: 1, cls: 'compare', label: '' });
  }
  return { width: Math.ceil(x0 * 2 + gridW + 16), height: Math.ceil(y0 + gridH + 36), nodes, edges: [] };
};

const pushOrder = (positions, isBuggyBottomOverlap) => {
  const reReads = [];
  const newlyBad = [];
  for (const [r, c] of positions) {
    if (readCount[r][c] >= 1) {
      reReads.push([r, c]);
      badOrderIdx.add(order.length);
    }
    readCount[r][c]++;
    order.push(input[r][c]);
    newlyBad.push([r, c]);
  }
  return { reReads };
};

frames.push({
  graph: buildGraph({}),
  rows: orderRows(),
  vars: { top, bottom, left, right, 已读格数: 0 },
  lines: [7, 8, 9, 10, 11],
  caption: `初始化边界：top = 0，bottom = ${bottom}，left = 0，right = ${right}（四条线围住未读的矩形，端点包含在内）`,
  title: '用四个边界圈出尚未读取的矩形',
  text: '蓝线是 top（上边界），绿线是 bottom（下边界），紫线是 left（左边界），橙线是 right（右边界）。每顺时针读完一条边，就把对应边界向内缩一格，这样四个角就不会在同圈被读两次。',
  tone: 'info'
});

let guard = 0;
while (top <= bottom && left <= right) {
  if (++guard > 40) break; // 安全上限，正常边界严格收缩至多绕几圈

  // 1. 读上边
  const topPos = [];
  for (let col = left; col <= right; ++col) topPos.push([top, col]);
  pushOrder(topPos);
  top++;
  frames.push({
    graph: buildGraph({ readSet: topPos, bTop: top - 1, bBottom: bottom }),
    rows: orderRows(),
    vars: { 动作: '读上边后 top+1', top, bottom, left, right, 本次读取: topPos.map(p => input[p[0]][p[1]]).join(' ') },
    lines: [13, 14, 15],
    caption: `读上边（原 top=${top - 1}，列 ${left}~${right}）→ 追加 ${topPos.map(p => input[p[0]][p[1]]).join(' ')}，随后 ++top 变为 ${top}`,
    title: `顺时针第 1 步：向右读上边并收缩 top 到 ${top}`,
    text: '上边界这一整行一次性读完，读过的格子变绿。紧接着 ++top 把上边界往下挪一格，原来右上角那一格就不再属于剩余矩形了。',
    tone: 'info'
  });

  // 2. 读右边
  const rightPos = [];
  for (let row = top; row <= bottom; ++row) rightPos.push([row, right]);
  if (rightPos.length) {
    pushOrder(rightPos);
    const newRight = right - 1;
    frames.push({
      graph: buildGraph({ readSet: rightPos, bTop: top, bBottom: bottom, bLeft: left, bRight: right }),
      rows: orderRows(),
      vars: { 动作: '读右边后 right-1', top, bottom, left, right: newRight },
      lines: [16, 17, 18],
      caption: `读右边（top=${top} 到 bottom=${bottom}，列 right=${right}）→ 追加 ${rightPos.map(p => input[p[0]][p[1]]).join(' ')}，--right 变为 ${newRight}`,
      title: `顺时针第 2 步：向下读右边并收缩 right 到 ${newRight}`,
      text: '右边从新的 top 开始向下读到 bottom，左上角刚读过的那一格不会重读。读完后 right 减一。',
      tone: 'info'
    });
  }
  right--;

  // 3. 读下边（正解有 if (top <= bottom) 保护，错法无条件执行）
  const runBottom = buggy ? true : (top <= bottom);
  if (runBottom) {
    const botPos = [];
    for (let col = right; col >= left; --col) botPos.push([bottom, col]);
    const overlapBefore = top > bottom;
    const { reReads } = pushOrder(botPos, overlapBefore);
    const badHere = botPos.filter(([r, c]) => reReads.some(([rr, cc]) => rr === r && cc === c));
    frames.push({
      graph: buildGraph({
        readSet: botPos, reReadSet: badHere,
        bTop: top, bBottom: bottom, bLeft: left, bRight: right
      }),
      rows: orderRows(),
      vars: { 动作: overlapBefore ? '越界重读下边！' : '读下边后 bottom-1', top, bottom, left, right, 重读格数: reReads.length },
      lines: [19, 20, 21, 22, 23],
      caption: (buggy ? `错法不判断 top <= bottom：当前 top=${top}、bottom=${bottom}` : `正解检查 top(${top}) <= bottom(${bottom}) 成立`) +
        `，下边循环读取 ${botPos.length ? botPos.map(p => input[p[0]][p[1]]).join(' ') : '（列区间 right < left 已为空，未读到格子）'}`,
      title: overlapBefore
        ? `单行已被读完：错法仍拿旧 bottom(${bottom}) 重读一遍，多出 ${botPos.length} 个元素！`
        : `顺时针第 3 步：向左读下边（bottom = ${bottom}）`,
      text: overlapBefore
        ? `顶边只有一行时，++top 后 top(${top}) 已经大于 bottom(${bottom})，说明整张矩阵读完了。正解第 19 行 if (top <= bottom) 为假会跳过下边；错法去掉这个判断，仍然访问 matrix[${bottom}][col]，把刚才读过的 ${botPos.map(p => input[p[0]][p[1]]).join('、')} 又倒着读了一遍（下方红格）。`
        : (reReads.length
            ? `注意这里 bottom 行里有 ${reReads.length} 个格子此前已经读过（标红）：错法在没有保护的情况下发生了重读。`
            : `读下边前确认 top(${top}) <= bottom(${bottom})，说明还剩未读的行，从右往左读这一行后把 bottom 减一（变成 ${bottom - 1}）。`),
      tone: overlapBefore || reReads.length ? 'warn' : 'info'
    });
    bottom--;
  } else {
    frames.push({
      graph: buildGraph({ bTop: top, bBottom: bottom, bLeft: left, bRight: right }),
      rows: orderRows(),
      vars: { 动作: '跳过下边', top, bottom, left, right, 原因: 'top > bottom' },
      lines: [19],
      caption: `读下边前检查 if (top <= bottom)：top(${top}) > bottom(${bottom})，跳过下边读取，bottom 不减少`,
      title: `第 19 行保护生效：剩余行已为空，不读下边`,
      text: '上面读完顶边后 top 已经越过 bottom，说明竖直方向一行都不剩了。第 19 行的 if 检查让程序跳过下边循环，避免把刚才那一行倒着重读一遍。对比「笔记错法：去掉读下边前的 if」可看到差异。',
      tone: 'success'
    });
  }

  // 4. 读左边
  if (left <= right) {
    const leftPos = [];
    for (let row = bottom; row >= top; --row) leftPos.push([row, left]);
    pushOrder(leftPos);
    const badLeft = leftPos.filter(([r, c]) => readCount[r][c] > 1);
    frames.push({
      graph: buildGraph({ readSet: leftPos, reReadSet: badLeft, bTop: top, bBottom: bottom, bLeft: left, bRight: right }),
      rows: orderRows(),
      vars: { 动作: '读左边后 left+1', top, bottom, left: left + 1, right },
      lines: [24, 25, 26, 27, 28],
      caption: `检查 left(${left}) <= right(${right}) 成立，沿 left 列从下(${bottom})往上(${top})读 ${leftPos.map(p => input[p[0]][p[1]]).join(' ') || '（空）'}，++left`,
      title: `顺时针第 4 步：向上读左边并收缩 left 到 ${left + 1}`,
      text: leftPos.length
        ? '左边从下往上读，因为下边和右边都已收缩过，所以不会碰到这两条边上已经读过的角格。读完后 left 加一，完成一圈。'
        : '当前剩余列已空（left <= right 范围下循环区间为空），left 加一。',
      tone: 'info'
    });
    left++;
  }
}

const same = JSON.stringify(order) === JSON.stringify(bruteOrder);
frames.push({
  graph: buildGraph({ readSet: [], reReadSet: [] }),
  rows: orderRows(),
  vars: { 输出长度: order.length, 正确长度: bruteOrder.length, top, bottom, left, right },
  lines: [12, 30],
  caption: `while 条件 top <= bottom && left <= right 不再满足，返回 order = [${order.join(', ')}] · 答案JSON：${JSON.stringify(order)}`,
  title: buggy
    ? (same ? `错法返回 [${order.join(', ')}]（本例恰好与正确答案相同）` : `错法输出 ${order.length} 个元素，正确应为 ${bruteOrder.length} 个`)
    : `未读矩形缩空，按螺旋顺序输出全部 ${order.length} 个元素`,
  text: buggy
    ? (same
        ? `本例错法虽然去掉了读下边前的 if 判断，但因为循环区间 col = right..left 为空或访问结果恰好没有造成多余有效追加（或重读未落入结果），最终输出与独立参考解 [${bruteOrder.join(', ')}] 完全相同。切到「单行 1 2 3」或「3×4 矩阵」可看到末尾多出一截重读元素。`
        : `对比正确答案 [${bruteOrder.join(', ')}]：错法在 top > bottom（竖直方向已无未读行）时仍然执行 bottom 行的读取循环，把已读过的行倒着又读了一遍，多输出了 ${order.length - bruteOrder.length} 个元素。`)
    : `每次读完一条边就把对应边界往里收，剩余未读区域始终是一个边界围成的矩形。四边越界检查保证只剩一行或一列时不重读，最终 O(mn) 时间恰好输出每个格子一次。`,
  tone: same ? 'success' : 'warn'
});

return frames;
"""

PARSE_JS = r"""
const parts = String(text || '').split(/[\/;\n]+/).map(s => s.trim()).filter(s => s.length > 0);
if (!parts.length) throw new Error('请输入矩阵，行与行之间用 / 分隔，例如 1 2 3 / 4 5 6 / 7 8 9');
if (parts.length > 5) throw new Error('行数请控制在 1~5 行');
const mat = parts.map(p => {
  const nums = p.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (!nums.length || nums.some(x => !Number.isInteger(x) || x < -99 || x > 999)) {
    throw new Error(`每行需为 1~6 个 -99~999 的整数：检查「${p}」`);
  }
  return nums;
});
if (mat.length > 5) throw new Error('最多 5 行');
const cols = mat[0].length;
if (cols < 1 || cols > 6) throw new Error('每行需要 1~6 列');
for (const r of mat) if (r.length !== cols) throw new Error('每一行的列数必须相同（矩形矩阵）');
return mat;
"""

SPEC = {
    "id": "54",
    "title": "力扣 54 螺旋矩阵（四边界顺时针收缩）",
    "mode_label": "写法对比：",
    "input_label": "选矩阵：",
    "custom_placeholder": "自定义：行用 / 分隔、列用空格分隔（如 1 2 3 / 4 5 6 / 7 8 9，1~5 行、1~6 列）",
    "modes": [
        {"key": "main", "label": "与提交版一致：读下边前判断 top <= bottom", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：取消读下边前的 if 保护", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记错例：单行 1 2 3（正 [1,2,3] 错 [1,2,3,2,1]）", "input": [[1, 2, 3]], "customText": "1 2 3"},
        {"label": "3×4 矩阵（正 12 个 错末尾多 6）", "input": [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], "customText": "1 2 3 4 / 5 6 7 8 / 9 10 11 12"},
        {"label": "3×3 标准矩阵（正错碰巧同为 9 个）", "input": [[1, 2, 3], [4, 5, 6], [7, 8, 9]], "customText": "1 2 3 / 4 5 6 / 7 8 9"},
        {"label": "只有一列 1/2/3（正错碰巧同）", "input": [[1], [2], [3]], "customText": "1 / 2 / 3"},
        {"label": "单个格子 1（正 1 错 1）", "input": [[1]], "customText": "1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
