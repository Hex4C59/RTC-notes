from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/72.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "int diagonal = distance[0];\n            distance[0] = static_cast<int>(row);",
    "distance[0] = static_cast<int>(row);\n            int diagonal = distance[0];",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前格 distance[col]"},
    {"type": "outline", "color": "blue", "text": "蓝框格：左邻来源（插入 insert）"},
    {"type": "fill", "color": "green", "text": "绿底格：distance 当前值"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前格 distance[col]"},
    {"type": "fill", "color": "rose", "text": "错法先覆盖 distance[0] 再读 diagonal，导致左上角第一格就存了错值"},
    {"type": "fill", "color": "green", "text": "绿底格：distance 当前内容"},
]

GENERATOR_JS = r"""
const w1 = String(input.a), w2 = String(input.b);
const buggy = modeKey === 'buggy';
const m = w1.length, n = w2.length;
const frames = [];

// 独立参考解：二维编辑距离
const dp = Array.from({ length: m + 1 }, (_, i) => Array.from({ length: n + 1 }, (_, j) => (i === 0 ? j : j === 0 ? i : 0)));
for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) {
  dp[i][j] = Math.min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (w1[i - 1] === w2[j - 1] ? 0 : 1));
}
const refAns = dp[m][n];

const distance = Array.from({ length: n + 1 }, (_, j) => j);
let diagonal = 0;
let curR = 0, curC = -1, dCur = -1, dLeft = -1, dBad = false;

const makeRows = (opt = {}) => {
  const aCells = ['·', ...w1.split('')].map((ch, i) => ({
    v: ch, cls: i === curR && i > 0 ? 'compare' : (i < curR ? 'dim' : (i === 0 ? 'placeholder' : '')), hideIndex: false,
  }));
  const bCells = ['·', ...w2.split('')].map((ch, j) => ({
    v: ch, cls: j === curC && j > 0 ? 'compare' : (j < curC ? 'dim' : (j === 0 ? 'placeholder' : '')), hideIndex: false,
  }));
  const dCells = distance.map((v, i) => {
    let cls = 'answer';
    if (i === dLeft) cls = 'active';
    if (i === dCur) cls = dBad ? 'warn' : 'compare';
    return { v, cls };
  });
  const aPtrs = curR > 0 ? [{ idx: curR, label: `row=${curR}`, pos: 'top', color: 'orange' }] : [];
  const bPtrs = curC > 0 ? [{ idx: curC, label: `col=${curC}`, pos: 'top', color: 'orange' }] : [];
  const dPtrs = [];
  if (dCur >= 0) dPtrs.push({ idx: dCur, label: `列${dCur}`, pos: 'top', color: 'orange' });
  if (dLeft >= 0 && dLeft !== dCur) dPtrs.push({ idx: dLeft, label: `左${dLeft}`, pos: 'bottom', color: 'blue' });
  return [
    { label: 'word1', cells: aCells, pointers: aPtrs, boxes: [] },
    { label: 'word2', cells: bCells, pointers: bPtrs, boxes: [] },
    { label: 'dist', cells: dCells, pointers: dPtrs, boxes: [] },
  ];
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
  lines: [8, 9, 10, 11],
  vars: { distance: '[' + distance.join(', ') + ']' },
  caption: `初始化 distance[0..${n}] = [${distance.join(', ')}]：空源串变成前 j 个目标字符需插入 j 次`,
  title: '编辑距离压成一行 distance：需要同时维护「上方、左方、左上」三种来源',
  text: '把 word1 的前 i 个字符变成 word2 的前 j 个字符，最后一步只有三种动作：① 删掉 word1 末尾字符 → 看上方格 distance[col]（费用 +1）；② 在末尾插入 word2 第 j 个字符 → 看左邻格 distance[col−1]（费用 +1）；③ 保留或替换两边末尾字符 → 看左上格（若两字符相同费用 +0，不同费用 +1）。因此必须同时拿到上、左、左上三个值。第 0 列和 0 号哨兵代表空前缀，先初始化成 0..n。',
});

for (let row = 1; row <= m; row++) {
  curR = row; curC = 0; dCur = 0; dLeft = -1; dBad = false;
  if (buggy) {
    const oldD0 = distance[0];
    distance[0] = row;
    diagonal = distance[0];
    dBad = diagonal !== (row - 1);
    pushF({
      lines: [13, 14],
      vars: { row, 原distance0: oldD0, 覆盖后distance0: row, 错误diagonal: diagonal, 正确左上旧值应为: row - 1 },
      caption: `错法先写 distance[0] = ${row} 再写 diagonal = distance[0]，diagonal 变成 ${diagonal}（本应为左上旧值 ${row - 1}）`,
      title: `错法顺序颠倒：diagonal 拿到了刚被覆盖的新首格值 ${diagonal}，而不是旧值 ${row - 1}`,
      text: `在二维表里，distance[0] 的本行新值是「word1 前 ${row} 个字符变成空串」= 删 ${row} 次 = ${row}，这是对的；但下一格 col=1 需要的「左上角旧值」是上一行第 0 列的旧 distance[0] = ${row - 1}（即 word1 前 ${row - 1} 个字符变成空串的距离）。错法先把 distance[0] 覆盖成 ${row}，再执行 diagonal = distance[0]，结果 diagonal 存成了 ${diagonal}。接下来算 col=1 时就会把对齐来源错算成 ${diagonal} + 字符差代价，把原本免费的字符对齐多算 1 次代价！`,
      tone: 'warn',
    });
  } else {
    diagonal = distance[0];
    distance[0] = row;
    pushF({
      lines: [13, 14],
      vars: { row, 保存旧distance0给diagonal: diagonal, 新distance0: row },
      caption: `正解先存 diagonal = distance[0] = ${diagonal}（旧上方首格），再写 distance[0] = ${row}`,
      title: `首列更新：先把旧 distance[0]=${diagonal} 存进 diagonal，再把新 distance[0] 改为 ${row}`,
      text: `顺序不能反：先执行 diagonal = distance[0] 把「上一行第 0 列的旧值」${diagonal} 保存到标量里，然后才能把 distance[0] 覆盖成本行新值 ${row}。这样马上处理 col=1 时，diagonal 里的 ${diagonal} 恰好就是二维表 (row−1, 0) 格的左上角旧值。`,
    });
  }

  for (let col = 1; col <= n; col++) {
    curC = col; dCur = col; dLeft = col - 1; dBad = false;
    const above = distance[col];
    const left = distance[col - 1];
    const eq = w1[row - 1] === w2[col - 1];
    const diagBefore = diagonal;
    const remove = above + 1;
    const insert = left + 1;
    const align = diagBefore + (eq ? 0 : 1);
    distance[col] = Math.min(remove, insert, align);
    diagonal = above;
    dBad = buggy && distance[col] !== dp[row][col];

    pushF({
      lines: [16, 17, 18, 19, 20, 21],
      vars: {
        col, '源末尾': w1[row - 1], '目标末尾': w2[col - 1], 相等: eq ? '是(+0)' : '否(+1)',
        'remove 上方+1': remove, 'insert 左邻+1': insert, 'align 左上+差': align,
        ['新 distance[' + col + ']']: distance[col],
        ...(dBad ? { 真实应为: dp[row][col] } : {}),
      },
      caption: `(${row}, ${col})：remove=${above}+1=${remove}，insert=${left}+1=${insert}，align=${diagBefore}+${eq ? 0 : 1}=${align} → min = ${distance[col]}` + (dBad ? `（真值 ${dp[row][col]}）` : ''),
      title: `distance[${col}] = min(${remove}, ${insert}, ${align}) = ${distance[col]}（左上来源用的是 ${diagBefore}）`,
      text: `来源拆解：删除 word1[${row - 1}] 看上方 distance[${col}]=${above} 加 1 得 ${remove}；插入 word2[${col - 1}] 看左邻 distance[${col - 1}]=${left} 加 1 得 ${insert}；对齐/替换末尾用左上角旧值 diagonal=${diagBefore} 加 ${eq ? 0 : 1} 得 ${align}。三者最小为 ${distance[col]}。` +
        (buggy && col === 1 && row === 1 && dBad
          ? ` 看！由于刚才错法先覆盖了 distance[0]，这里 col=1 拿到的 diagonal 是 1 而不是 0。明明两个字母 '${w1[0]}' 和 '${w2[0]}' 相同可以免费对齐（align 本应是 0 + 0 = 0），这里却算成 1 + 0 = 1，把「一个字都不用改」算成了「要改 1 步」！`
          : '') +
        (dBad ? ` 当前完整二维表真值为 ${dp[row][col]}，错法算出的 ${distance[col]} 已受污染。` : '') +
        ` 最后执行 diagonal = above（${above}），把本轮刚读的旧上方值交给下一列当左上角。`,
      tone: dBad ? 'warn' : 'info',
    });
  }
}

const ans = distance[n];
const wrong = buggy && ans !== refAns;
curC = n; dCur = n; dLeft = -1; dBad = wrong;
pushF({
  lines: [24],
  vars: buggy ? { 错法返回: ans, 正确步数: refAns } : { 返回: ans, 最终distance: '[' + distance.join(', ') + ']' },
  caption: `第 24 行 return distance.back() = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，正确编辑距离是 ${refAns}` : `返回 distance.back() = ${ans}`,
  text: wrong
    ? `错法只在每一行的第一格把「先存旧 diagonal」和「先覆盖 distance[0]」的顺序写反了。别看只错在 col=1，后续 col=2、3... 的 diagonal 是由第 1 列的 above 接力传递的，错误会顺着 diagonal 一路往后传，最终导致 distance[${n}]=${ans}（真实应为 ${refAns}）。比如 "a" 与 "a" 明明是 0 步，错法却报 1 步。`
    : (buggy
      ? `虽然错法每行第 1 列的 diagonal 取错了，但本例 min(删除, 插入, 对齐) 的较小者恰好由「删除 +1」或「插入 +1」胜出（例如两边首字母本就不同且长度不同），最终 distance.back() = ${ans} 与正确答案碰巧一致。试试 cat 与 cut 或 a 与 a。`
      : `每行先存旧 distance[0] 再覆盖首格，内部从左往右依次读取上方旧值、左方新值、diagonal 左上旧值，准确得到最少编辑次数 ${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
let parts = raw.split(/\s+/);
if (parts.length !== 2 && raw.includes('/')) parts = raw.split('/').map(x => x.trim());
if (parts.length !== 2) throw new Error('请输入源串和目标串，用空格或 / 分隔，例如 cat cut（空串写 -）');
const a = parts[0] === '-' ? '' : parts[0];
const bClean = parts[1] === '-' ? '' : parts[1];
if (a.length > 10 || bClean.length > 10) throw new Error('每个字符串请不超过 10 个字符');
if (!/^[\x20-\x7E]*$/.test(a) || !/^[\x20-\x7E]*$/.test(bClean)) throw new Error('字符串请只包含可打印 ASCII 字符，不要含空格或中文');
return { a, b: bClean };
"""

SPEC = {
    "id": "72",
    "title": "力扣 72 编辑距离（上/左/左上三来源压缩与首格 diagonal 保存顺序）",
    "input_label": "选源串与目标串：",
    "mode_label": "写法对比：",
    "custom_placeholder": "空格分隔，空串写 -，如 cat cut",
    "modes": [
        {"key": "main", "label": "与提交版一致：先存 diagonal=distance[0] 再覆盖", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：先写 distance[0]=row 再读 diagonal", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 a → a（正 0 错 1）", "input": {"a": "a", "b": "a"}, "customText": "a a"},
        {"label": "cat → cut（正 1 错 2）", "input": {"a": "cat", "b": "cut"}, "customText": "cat cut"},
        {"label": "abc → abc（正 0 错 1）", "input": {"a": "abc", "b": "abc"}, "customText": "abc abc"},
        {"label": "a → ab（正 1 错 2）", "input": {"a": "a", "b": "ab"}, "customText": "a ab"},
        {"label": "ab → ba（碰巧一致：正错同 2）", "input": {"a": "ab", "b": "ba"}, "customText": "ab ba"},
        {"label": "空 → ab（碰巧一致：正错同 2）", "input": {"a": "", "b": "ab"}, "customText": "- ab"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
