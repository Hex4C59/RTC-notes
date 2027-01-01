from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/1143.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("length[col] = diagonal + 1;", "length[col] = length[col - 1] + 1;")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前比较的字符位置"},
    {"type": "outline", "color": "blue", "text": "蓝框格：左邻 length[col-1]（已更新的本行值）"},
    {"type": "fill", "color": "green", "text": "绿底格：length 数组当前值"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前比较的字符位置"},
    {"type": "fill", "color": "rose", "text": "错法在字符相同时用左邻 length[col-1]+1，导致同一位置被重复配对"},
    {"type": "fill", "color": "green", "text": "绿底格：length 当前内容"},
]

GENERATOR_JS = r"""
const t1 = String(input.a), t2 = String(input.b);
const buggy = modeKey === 'buggy';
const m = t1.length, n = t2.length;
const frames = [];

// 独立参考解：完整二维 LCS 表
const dp = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));
for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) {
  dp[i][j] = t1[i - 1] === t2[j - 1] ? dp[i - 1][j - 1] + 1 : Math.max(dp[i - 1][j], dp[i][j - 1]);
}
const refAns = dp[m][n];

const length = new Array(n + 1).fill(0);
let diagonal = 0;
let rowIdx = 0, curCol = -1, lCur = -1, lLeft = -1, lBad = false;

const makeRows = (opt = {}) => {
  const aCells = ['·', ...t1.split('')].map((ch, i) => ({
    v: ch,
    cls: i === rowIdx ? 'compare' : (i < rowIdx ? 'dim' : (i === 0 ? 'placeholder' : '')),
    hideIndex: false,
  }));
  const bCells = ['·', ...t2.split('')].map((ch, j) => ({
    v: ch,
    cls: j === curCol ? 'compare' : (j < curCol ? 'dim' : (j === 0 ? 'placeholder' : '')),
    hideIndex: false,
  }));
  const lCells = length.map((v, i) => {
    let cls = 'answer';
    if (i === lLeft) cls = 'active';
    if (i === lCur) cls = lBad ? 'warn' : 'compare';
    return { v, cls };
  });
  const aPtrs = rowIdx > 0 ? [{ idx: rowIdx, label: `i=${rowIdx}`, pos: 'top', color: 'orange' }] : [];
  const bPtrs = curCol > 0 ? [{ idx: curCol, label: `j=${curCol}`, pos: 'top', color: 'orange' }] : [];
  const lPtrs = [];
  if (lCur >= 1 && lCur <= n) lPtrs.push({ idx: lCur, label: `列${lCur}`, pos: 'top', color: 'orange' });
  if (lLeft >= 1 && lLeft <= n && lLeft !== lCur) lPtrs.push({ idx: lLeft, label: `左${lLeft}`, pos: 'bottom', color: 'blue' });
  return [
    { label: 'text1', cells: aCells, pointers: aPtrs, boxes: [] },
    { label: 'text2', cells: bCells, pointers: bPtrs, boxes: [] },
    { label: 'length', cells: lCells, pointers: lPtrs, boxes: [] },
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
  lines: [8],
  vars: { 'length 长度': n + 1, 初值: '全 0（空前缀的 LCS 长度都是 0）' },
  caption: `length 开 ${n + 1} 格全 0，下标 0 是空前缀哨兵`,
  title: 'LCS 一维压缩：length[col] 表示「当前 text1 前缀与 text2 前 col 个字符的最长公共子序列长度」',
  text: '子序列允许在中间跳过字符（不要求连续），但先后顺序不能乱。要算 text1[0..i−1] 与 text2[0..j−1] 的最长公共子序列（记作 LCS(i, j)）：如果两边最后一个字符相等，就把它们配成一对，答案是 LCS(i−1, j−1) + 1（左上角旧值 + 1）；如果不等，则这对末尾不能配对，答案取「丢 text1 末尾」（上方 length[col]）或「丢 text2 末尾」（左邻 length[col−1]）的较大者。',
});

for (let r = 1; r <= m; r++) {
  rowIdx = r;
  const first = t1[r - 1];
  diagonal = 0;
  pushF({
    lines: [9, 10],
    vars: { row: r, 'first 字符': first, 'diagonal 重置': 0 },
    caption: `进入第 ${r} 个字符 first = '${first}'（text1[${r - 1}]），第 10 行 diagonal 重置为 0`,
    title: `处理 text1[${r - 1}] = '${first}'：diagonal 从 0 开始接力左上角旧值`,
    text: `左上角旧值 dp[i−1][j−1] 如果直接留在 length 数组里，会在算完第 j−1 列时被本行覆盖掉。所以代码用标量 diagonal 把它存下来：每轮循环先读出 above = length[col]（上方旧值），用完后再把 diagonal = above 交给下一列当左上角。`,
  });

  for (let col = 1; col <= n; col++) {
    curCol = col; lCur = col; lLeft = col - 1;
    const above = length[col];
    const leftBefore = length[col - 1];
    const diagBefore = diagonal;
    const eq = first === t2[col - 1];
    if (eq) {
      length[col] = buggy ? leftBefore + 1 : diagBefore + 1;
    } else {
      length[col] = Math.max(above, leftBefore);
    }
    diagonal = above;
    lBad = buggy && length[col] !== dp[rowIdx][col];

    pushF({
      lines: eq ? [13, 14, 18] : [15, 16, 18],
      vars: {
        col, first, ['text2[' + (col - 1) + ']']: t2[col - 1],
        '末尾相等?': eq ? '是' : '否',
        'above (上方旧值)': above,
        ['左邻 length[' + (col - 1) + ']']: leftBefore,
        'diagonal (左上旧值)': diagBefore,
        ['新 length[' + col + ']']: length[col],
        ...(lBad ? { 真实应为: dp[rowIdx][col] } : {}),
      },
      caption: eq
        ? `${buggy ? '错法' : '正解'} 字符相同（'${first}'='${t2[col - 1]}'）：length[${col}] = ${buggy ? `左邻 ${leftBefore}` : `左上旧值 ${diagBefore}`} + 1 = ${length[col]}` + (lBad ? `（真实 LCS 只有 ${dp[rowIdx][col]}！）` : '')
        : `字符不同（'${first}'≠'${t2[col - 1]}'）：length[${col}] = max(${above}, ${leftBefore}) = ${length[col]}`,
      title: eq
        ? (lBad
          ? `错法重复利用同一字符：用左邻 ${leftBefore}+1 得到 ${length[col]}，但左上旧值只有 ${diagBefore}`
          : `末尾相同：从左上角 ${diagBefore} 延长一位，得到 ${length[col]}`)
        : `末尾不同：放弃上方或左方末尾，取 max(${above}, ${leftBefore}) = ${length[col]}`,
      text: eq
        ? (buggy
          ? `末尾两个字符 '${first}' 和 '${t2[col - 1]}' 虽然一样，但可以把它们配成同一对的前提，是「只用掉 text1 的当前这一个字符、text2 的第 ${col} 个字符，然后让剩下的问题变成 text1 前 ${rowIdx - 1} 个字符与 text2 前 ${col - 1} 个字符的 LCS」，对应表格左上格 dp[i−1][j−1] = ${diagBefore}。错法却写成左邻 length[${col - 1}] + 1 = ${leftBefore} + 1 = ${length[col]}。左邻 length[${col - 1}] 已经把 text2 的第 ${col - 1} 个字符配给了当前这个 first（或前序位置），再加 1 相当于把同一个字符位置重复使用！完整二维表真值是 ${dp[rowIdx][col]}。`
          : `末尾字符相等，最佳配对方案是把它们放在匹配末尾，前缀问题缩小到「text1 前 ${rowIdx - 1} 个字符」与「text2 前 ${col - 1} 个字符」，即左上角旧值 ${diagBefore}。加 1 得到 ${length[col]}，同时把旧 above（${above}）存入 diagonal 供下一列当左上角。`)
        : `末尾 '${first}' 与 '${t2[col - 1]}' 不相等，不能把它们俩配在同一对末尾。只能二选一：不配 text1 当前末尾（看上方旧值 above = ${above}），或者不配 text2 当前末尾（看左邻新值 length[${col - 1}] = ${leftBefore}）。取较大者 ${Math.max(above, leftBefore)}。注意 length[${col - 1}] 已经是本行刚更新的值，正好对应 text2 前 ${col - 1} 个字符与 text1 前 ${rowIdx} 个字符比较的结果。`,
      tone: lBad ? 'warn' : (eq ? 'success' : 'info'),
    });
  }
}

const ans = length[n];
const wrong = buggy && ans !== refAns;
lCur = n; lLeft = -1; lBad = wrong; curCol = n; rowIdx = m;
pushF({
  lines: [21],
  vars: buggy ? { 错法返回: ans, 正确LCS长度: refAns, '最终 length.back()': ans } : { 返回: ans, 最终length: '[' + length.join(', ') + ']' },
  caption: `第 21 行 return length.back() = length[${n}] = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，正确 LCS 长度是 ${refAns}` : `返回 length.back() = ${ans}`,
  text: wrong
    ? `以 "${t1}" 与 "${t2}" 为例，text2 中同一个位置的字符被错法反复用来和 text1 配对，导致长度虚高为 ${ans}。正确的最长公共子序列长度是 ${refAns}。改回 length[col] = diagonal + 1（左上角旧值 + 1），就能保证每次匹配都同时消耗两边各一个新位置。`
    : (buggy
      ? `虽然错法在相同时误用了左邻 length[col−1]+1，但本组字符串的最优匹配路径没有因此把总长度推高（例如字符匹配位置分散，左邻本就等于左上旧值），返回 ${ans} 与正确答案碰巧一致。试试 a 与 aa 看分歧。`
      : `每轮用 above 暂存旧值、diagonal 传递左上角，左→右顺序更新保证左邻是本行新值、上方是上一行旧值，得到准确 LCS 长度 ${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
let parts = raw.split(/\s+/);
if (parts.length !== 2 && raw.includes('/')) parts = raw.split('/').map(x => x.trim());
if (parts.length !== 2) throw new Error('请输入两个字符串，用空格或 / 分隔，例如 a aa 或 abc / ac');
const a = parts[0] === '-' ? '' : parts[0];
const b = parts[1] === '-' ? '' : parts[1];
if (a.length > 10 || b.length > 10) throw new Error('每个字符串请不超过 10 个字符，便于逐格展示');
if (!/^[\x20-\x7E]*$/.test(a) || !/^[\x20-\x7E]*$/.test(b)) throw new Error('字符串请只包含可打印 ASCII 字母或符号，空串用 - 表示');
return { a, b };
"""

SPEC = {
    "id": "1143",
    "title": "力扣 1143 最长公共子序列（一行 length + diagonal 传递左上旧值）",
    "input_label": "选两个字符串（空格分隔）：",
    "mode_label": "写法对比：",
    "custom_placeholder": "两个字符串空格分隔，空串写 -，如 a aa",
    "modes": [
        {"key": "main", "label": "与提交版一致：相同时 length[col] = diagonal + 1", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：相同时写 length[col] = length[col-1] + 1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 a 与 aa（正 1 错 2）", "input": {"a": "a", "b": "aa"}, "customText": "a aa"},
        {"label": "a 与 aaa（正 1 错 3）", "input": {"a": "a", "b": "aaa"}, "customText": "a aaa"},
        {"label": "aa 与 aaa（正 2 错 3）", "input": {"a": "aa", "b": "aaa"}, "customText": "aa aaa"},
        {"label": "xabc 与 axxbc（正 3 错 4）", "input": {"a": "xabc", "b": "axxbc"}, "customText": "xabc axxbc"},
        {"label": "abc 与 ac（碰巧一致：正错同 2）", "input": {"a": "abc", "b": "ac"}, "customText": "abc ac"},
        {"label": "abc 与 cba（碰巧一致：正错同 1）", "input": {"a": "abc", "b": "cba"}, "customText": "abc cba"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
