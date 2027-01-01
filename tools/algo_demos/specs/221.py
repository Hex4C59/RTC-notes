from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/221.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "side[col] = 1 + std::min({above, side[col - 1], diagonal});",
    "side[col] = 1 + std::min(above, side[col - 1]);",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前矩阵格与 side[col]（右下角所在位置）"},
    {"type": "fill", "color": "active", "text": "蓝框格：左邻来源 side[col-1]（左方连续边长）"},
    {"type": "fill", "color": "purple", "text": "紫框格：上方来源 side[col]（上方旧边长 above）"},
    {"type": "fill", "color": "green", "text": "绿底格：side 数组已更新的边长值"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前矩阵格与 side[col]"},
    {"type": "fill", "color": "rose", "text": "错法只取 min(above, side[col-1])，漏掉左上角 diagonal（对角线是空洞也照扩）"},
    {"type": "fill", "color": "green", "text": "绿底格：side 当前边长"},
]

GENERATOR_JS = r"""
const matrix = input.matrix.map(r => String(r));
const buggy = modeKey === 'buggy';
const m = matrix.length, n = matrix[0].length;
const frames = [];

// 独立参考解：朴素枚举所有左上角与边长
let refLargest = 0;
for (let r1 = 0; r1 < m; r1++) {
  for (let c1 = 0; c1 < n; c1++) {
    const maxL = Math.min(m - r1, n - c1);
    for (let L = 1; L <= maxL; L++) {
      let ok = true;
      for (let dr = 0; dr < L && ok; dr++) {
        for (let dc = 0; dc < L; dc++) {
          if (matrix[r1 + dr][c1 + dc] !== '1') { ok = false; break; }
        }
      }
      if (ok && L > refLargest) refLargest = L;
    }
  }
}
const refAns = refLargest * refLargest;

// side 下标 0..n，多出来的第 0 格恒为 0 作为左边界哨兵；矩阵第 col-1 列对应 side[col]
const side = new Array(n + 1).fill(0);
let largest = 0, diagonal = 0;
let curR = -1, curC = -1, sCur = -1, sLeft = -1, sBad = false;

const makeRows = (opt = {}) => {
  const rows = matrix.map((str, r) => {
    const cells = str.split('').map((ch, c) => {
      let cls = ch === '1' ? 'answer' : '';
      if (r < curR || (r === curR && c < curC)) cls = ch === '1' ? 'dim' : '';
      if (r === curR && c === curC) cls = 'compare';
      return { v: ch, cls, hideIndex: true };
    });
    const ptrs = (r === curR && curC >= 0) ? [{ idx: curC, label: `列${curC}`, pos: 'top', color: 'orange' }] : [];
    return { label: `行${r}`, cells, pointers: ptrs, boxes: [] };
  });
  const sCells = side.map((v, i) => {
    let cls = v > 0 ? 'answer' : '';
    if (i === 0) cls = 'placeholder';
    if (i === sLeft) cls = 'active';
    if (i === sCur) cls = sBad ? 'warn' : 'compare';
    return { v, cls };
  });
  const ptrs = [];
  if (sCur >= 0 && sCur <= n) ptrs.push({ idx: sCur, label: `col=${sCur}`, pos: 'top', color: 'orange' });
  if (sLeft >= 0 && sLeft <= n && sLeft !== sCur) ptrs.push({ idx: sLeft, label: `左${sLeft}`, pos: 'bottom', color: 'blue' });
  rows.push({ label: 'side', cells: sCells, pointers: ptrs, boxes: [] });
  return rows;
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  lines: [7, 8, 9, 10],
  vars: { 'side 长度': n + 1, largest: 0, '首格 side[0]': '固定 0（哨兵，对应矩阵左边界之外）' },
  caption: `side 开 n+1 = ${n + 1} 格全 0（比矩阵多 1 格左哨兵），largest = 0`,
  title: '把正方形 DP 压成一行 side[col]，并用标量 diagonal 记住左上角旧值',
  text: 'side[col]（col 从 1 到 n，对应矩阵第 col−1 列）表示「以当前格子为右下角的最大全 1 正方形边长」。要算出它的边长，需要看三个邻居：正上方的旧 side[col]（代码里存为 above）、左方已更新的 side[col−1]、以及左上角的旧值。左上角那个旧值如果存在 side 里会被左邻覆盖掉，所以代码专门用标量 diagonal 在每轮覆盖前把它保存下来（第 10、19 行）。',
});

for (let r = 0; r < m; r++) {
  diagonal = 0;
  pushF({
    lines: [9, 10],
    vars: { r, diagonal: 0, 说明: '每进新的一行，左上角之外没有格子，diagonal 重置为 0' },
    caption: `进入第 ${r} 行：第 10 行 diagonal 重置为 0`,
    title: `第 ${r} 行开始：diagonal 归 0，准备保存每格的「左上角旧值」`,
    text: `矩阵第 ${r} 行最左边的格子，左上角其实在矩阵之外，按 0 处理。每遍历到下一个 col 时，都会先把旧 side[col] 存进 above，再把更新完当前格后腾出来的旧值交给 diagonal，作为下一格的左上角旧值。`,
  });

  for (let col = 1; col <= n; col++) {
    curR = r; curC = col - 1; sCur = col; sLeft = col - 1; sBad = false;
    const above = side[col];
    diagonal = diagonal; // 进入本轮时的 diagonal 即左上角旧值
    const diagBefore = diagonal;
    const ch = matrix[r][col - 1];
    const leftNow = side[col - 1];

    // 执行更新（main 与 buggy 都按 C++ 代码顺序）
    if (ch === '1') {
      side[col] = buggy ? (1 + Math.min(above, leftNow)) : (1 + Math.min(above, leftNow, diagBefore));
      largest = Math.max(largest, side[col]);
      sBad = buggy && side[col] !== computeRefSide(r, col - 1);
      diagonal = above;
      pushF({
        lines: [12, 13, 14, 15, 19],
        vars: {
          col, '矩阵格': '1',
          'above (上方旧值)': above, ['side[' + (col - 1) + '] (左方新值)']: leftNow, 'diagonal (左上旧值)': diagBefore,
          ['新 side[' + col + '] 边长']: side[col], largest,
          ...(sBad ? { 真实边长: computeRefSide(r, col - 1) } : {}),
        },
        caption: buggy
          ? `错法第 14 行 side[${col}] = 1 + min(${above}, ${leftNow}) = ${side[col]}（忽略了左上 diagonal=${diagBefore}）`
          : `第 14 行 side[${col}] = 1 + min(${above}, ${leftNow}, ${diagBefore}) = ${side[col]}，largest = ${largest}，diagonal 更新为 ${above}`,
        title: sBad
          ? `错法漏看左上角：左上和左上都为 1 但左上角 diagonal = ${diagBefore}，边长虚报为 ${side[col]}`
          : `格子为 '1'：三邻居取最小 + 1，得到边长 ${side[col]}`,
        text: (buggy
          ? `错法把第 14 行的三个候选改成只比较 above=${above} 和 side[${col - 1}]=${leftNow}，把 diagonal=${diagBefore} 排除了。这样算出的边长是 1 + min(${above}, ${leftNow}) = ${side[col]}。`
          : `格子是 '1' 时可以以它为右下角扩正方形。上方最多能撑 above=${above}，左方最多能撑 ${leftNow}，左上角最多能撑 ${diagBefore}。正方形四条边都必须完整，所以取三者最小值 ${Math.min(above, leftNow, diagBefore)} 再加本格 1 得边长 ${side[col]}。同时 diagonal 要保存本轮旧 above（${above}），给右边的格子当左上角旧值。`) +
          (sBad ? ` 注意：本格真实最大边长只有 ${computeRefSide(r, col - 1)}，错法把中间缺 '0' 的空洞忽略掉了！` : ''),
        tone: sBad ? 'warn' : 'info',
      });
    } else {
      side[col] = 0;
      diagonal = above;
      sBad = false;
      pushF({
        lines: [12, 16, 17, 19],
        vars: { col, '矩阵格': '0', ['side[' + col + ']']: 0, 更新后diagonal: above },
        caption: `格子为 '0'：side[${col}] 清 0，diagonal 记录旧 above = ${above} 传给右邻`,
        title: `格子为 '0' 不能作正方形内部：边长清 0`,
        text: `当前矩阵格是字符 '0'，以它为右下角不可能构成任何正面积正方形，所以 side[${col}] = 0。同时旧 above = ${above} 依然要交给 diagonal（因为右边那格的「左上角」正是当前位置在上一行的状态），这正是第 19 行 diagonal = above 每轮都执行的原因。`,
      });
    }
  }
}

function computeRefSide(rr, cc) {
  let best = 0;
  for (let L = 1; rr - L + 1 >= 0 && cc - L + 1 >= 0; L++) {
    let ok = true;
    for (let dr = 0; dr < L && ok; dr++) for (let dc = 0; dc < L; dc++) {
      if (matrix[rr - dr][cc - dc] !== '1') { ok = false; break; }
    }
    if (ok) best = L; else break;
  }
  return best;
}

const ans = largest * largest;
const wrong = buggy && ans !== refAns;
curR = -1; curC = -1; sCur = -1; sLeft = -1; sBad = wrong;
pushF({
  lines: [22],
  vars: buggy ? { '错法 largest': largest, 错法面积: ans, 正确面积: refAns } : { 最大边长: largest, 返回面积: ans },
  caption: `第 22 行 return largest * largest = ${largest} × ${largest} = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回面积 ${ans}，正确面积是 ${refAns}` : `返回面积 largest² = ${ans}`,
  text: wrong
    ? `错法在求最小边长时省掉了左上角 diagonal，只看上方和左方。于是只要右下方连着两条 '1'，哪怕正方形左上角是个 '0' 空洞，错法也以为整个正方形都是实心的！以 [[01],[11]] 为例，右下角 (1,1) 的上方、左方边长都是 1，但左上角 (0,0) 是 0，真实最大正方形只能取单格（边长 1、面积 1），错法却报出边长 2、面积 ${ans}。注意最后返回的是面积 largest*largest，不是边长。`
    : (buggy
      ? `本例虽然错法漏看了左上角 diagonal，但矩阵里没有出现「左、上皆 1 而左上为 0」的缺角结构（或这种结构没造出更大的最大边长），最大面积 ${ans} 与正确答案碰巧一致。试试 01 / 11 或 101 / 111 看分歧。`
      : `同时参考上方、左方、左上三个来源并用 diagonal 滚动保存旧值，算出最大边长 ${largest}，返回平方面积 ${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const rawRows = String(text).trim().split(/\s*(?:\/|;|\n)\s*/).filter(Boolean);
if (rawRows.length < 1 || rawRows.length > 8) throw new Error('请用 / 分隔各行（1~8 行），每行写 0 和 1，例如 01 / 11');
const matrix = rawRows.map(r => {
  const compact = r.replace(/[\s,，]+/g, '');
  if (!/^[01]+$/.test(compact)) throw new Error('每行只能由字符 0 和 1 组成（可空格分隔）：' + r);
  if (compact.length < 1 || compact.length > 8) throw new Error('每行列数需在 1~8 之间');
  return compact;
});
const n = matrix[0].length;
for (const r of matrix) if (r.length !== n) throw new Error('每一行列数必须一致（首行 ' + n + ' 列）');
return { matrix };
"""

SPEC = {
    "id": "221",
    "title": "力扣 221 最大正方形（一维边长 side + diagonal 保存左上角旧值）",
    "input_label": "选 0/1 矩阵（用 / 分行）：",
    "mode_label": "写法对比：",
    "custom_placeholder": "0/1 行用 / 分隔，如 01 / 11",
    "modes": [
        {"key": "main", "label": "与提交版一致：1 + min(above, side[col-1], diagonal)", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只看 min(above, side[col-1]) 漏掉左上", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 01 / 11（正 1 错 4）", "input": {"matrix": ["01", "11"]}, "customText": "01 / 11"},
        {"label": "左上有洞 101 / 111（正 1 错 4）", "input": {"matrix": ["101", "111"]}, "customText": "101 / 111"},
        {"label": "官方例 011 / 111 / 011（碰巧一致：正错同 4）", "input": {"matrix": ["011", "111", "011"]}, "customText": "011 / 111 / 011"},
        {"label": "11 / 00 / 11（碰巧一致：正错同 1）", "input": {"matrix": ["11", "00", "11"]}, "customText": "11 / 00 / 11"},
        {"label": "全 1 3×3（碰巧一致：正错同 9）", "input": {"matrix": ["111", "111", "111"]}, "customText": "111 / 111 / 111"},
        {"label": "全 0 单格（碰巧一致：正错同 0）", "input": {"matrix": ["0"]}, "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
