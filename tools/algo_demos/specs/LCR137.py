from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR137.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前填表位置 dp[i][j]"},
    {"type": "fill", "color": "orange", "text": "本步引用的转移来源格"},
    {"type": "fill", "color": "green", "text": "匹配成功（T）"},
    {"type": "fill", "color": "slate", "text": "匹配失败（F）"},
]

GENERATOR_JS = r"""
const s = input.s;
const p = input.p;
const n = s.length, m = p.length;
const dp = Array.from({ length: n + 1 }, () => Array(m + 1).fill(null));
const frames = [];

const makeRows = (ci, cj, srcList) => {
  const srcKey = new Set((srcList || []).map(([r, c]) => `${r},${c}`));
  const rows = [];
  rows.push({
    label: 'p→',
    cells: ['ε'].concat(Array.from(p)).map((ch, j) => ({
      v: ch,
      cls: j === cj ? 'active' : 'placeholder'
    })),
    pointers: cj >= 0 && cj <= m ? [{ idx: cj, label: `j=${cj}`, pos: 'top', color: 'blue' }] : [],
    boxes: []
  });
  for (let i = 0; i <= n; i++) {
    rows.push({
      label: i === 0 ? 'ε' : `${i}:${s[i - 1]}`,
      cells: dp[i].map((val, j) => {
        if (i === ci && j === cj) return { v: val === null ? '?' : (val ? 'T' : 'F'), cls: 'active' };
        if (srcKey.has(`${i},${j}`)) return { v: val ? 'T' : 'F', cls: 'compare' };
        if (val === true) return { v: 'T', cls: 'answer' };
        if (val === false) return { v: 'F', cls: 'dim' };
        return { v: '·', cls: 'placeholder' };
      }),
      pointers: [],
      boxes: []
    });
  }
  return rows;
};

dp[0][0] = true;
frames.push({
  rows: makeRows(0, 0, []),
  line: 5,
  vars: { s: `"${s}"`, p: `"${p}"`, 'dp[0][0]': true },
  caption: 'dp[i][j] 表示 s 前 i 个字符能否匹配 p 前 j 个字符；空串匹配空模式 dp[0][0] = true',
  title: '初始化 DP 表',
  text: '第 0 行表示空串 `""`，第 0 列表示空模式 `""`。'
});

for (let j = 2; j <= m; j++) {
  if (p[j - 1] === '*') {
    dp[0][j] = dp[0][j - 2];
    frames.push({
      rows: makeRows(0, j, [[0, j - 2]]),
      line: 6,
      vars: { j, pat: `${p[j - 2]}*`, from: `dp[0][${j - 2}]`, val: dp[0][j] },
      caption: `p[${j - 1}]=='*' 可把前一个 '${p[j - 2]}' 消掉 0 次：dp[0][${j}] = dp[0][${j - 2}] = ${dp[0][j]}`,
      title: `空串匹配：${p.slice(0, j)} → ${dp[0][j] ? 'T' : 'F'}`,
      text: '第 6 行处理形如 `a*`、`a*b*` 匹配空串的情况。'
    });
  }
}
for (let j = 1; j <= m; j++) if (dp[0][j] === null) dp[0][j] = false;
for (let i = 1; i <= n; i++) dp[i][0] = false;

for (let i = 1; i <= n; i++) {
  for (let j = 1; j <= m; j++) {
    const chS = s[i - 1], chP = p[j - 1];
    if (chP === '*' && j >= 2) {
      const prevP = p[j - 2];
      const matchChar = prevP === '.' || prevP === chS;
      const takeZero = Boolean(dp[i][j - 2]);
      const takeMore = matchChar && Boolean(dp[i - 1][j]);
      dp[i][j] = takeZero || takeMore;
      const srcs = matchChar ? [[i, j - 2], [i - 1, j]] : [[i, j - 2]];
      frames.push({
        rows: makeRows(i, j, srcs),
        line: 8,
        vars: { i, j, sCh: chS, pPair: prevP + '*', val: dp[i][j] },
        caption: matchChar
          ? `'${prevP}*' 匹配 '${chS}'：取 0 次(${takeZero ? 'T' : 'F'}) 或 多匹配 1 个(${takeMore ? 'T' : 'F'}) → ${dp[i][j] ? 'T' : 'F'}`
          : `'${prevP}*' 不匹配 '${chS}'：只能取 0 次 dp[${i}][${j - 2}] = ${takeZero ? 'T' : 'F'}`,
        title: `dp[${i}][${j}] = ${dp[i][j] ? 'T' : 'F'}（通配 *）`,
        text: matchChar ? '两个来源取逻辑或 `||`。' : '前字符对不上，只能让 `*` 消掉 0 次。'
      });
    } else if (chP === '.' || chP === chS) {
      dp[i][j] = Boolean(dp[i - 1][j - 1]);
      frames.push({
        rows: makeRows(i, j, [[i - 1, j - 1]]),
        line: 9,
        vars: { i, j, sCh: chS, pCh: chP, val: dp[i][j] },
        caption: `'${chP}' 匹配 '${chS}'，继承左上角 dp[${i - 1}][${j - 1}] = ${dp[i][j] ? 'T' : 'F'}`,
        title: `dp[${i}][${j}] = ${dp[i][j] ? 'T' : 'F'}（单字符匹配）`,
        text: '`.` 可匹配任意单个字符，否则要求两字符相等。'
      });
    } else {
      dp[i][j] = false;
      frames.push({
        rows: makeRows(i, j, []),
        line: 9,
        vars: { i, j, sCh: chS, pCh: chP, val: false },
        caption: `'${chP}' 与 '${chS}' 不匹配 → dp[${i}][${j}] = F`,
        title: `dp[${i}][${j}] = F`,
        text: '既不是 `*` 也不是相等字符或 `.`，保持 `false`。'
      });
    }
  }
}

frames.push({
  rows: makeRows(n, m, []),
  line: 11,
  vars: { s: `"${s}"`, p: `"${p}"`, ret: dp[n][m] },
  caption: `返回右下角 dp[${n}][${m}] = ${dp[n][m] ? 'true' : 'false'}`,
  title: `结束：${dp[n][m] ? '匹配成功' : '匹配失败'}`,
  text: '时间 O(nm)，DP 表空间 O(nm)。',
  tone: dp[n][m] ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：s | p，如：aab | c*a*b');
const s = parts[0].trim();
const p = parts[1].trim();
if (s.length > 5 || p.length > 6) throw new Error('为便于表格展示，s ≤ 5 字符、p ≤ 6 字符');
if (p.startsWith('*')) throw new Error('模式 p 不能以 * 开头');
return { s, p };
"""

SPEC = {
    "id": "LCR137",
    "title": "LCR 137 模糊搜索验证（正则匹配 . 与 * DP）",
    "code": CODE,
    "input_label": "选案例：",
    "custom_placeholder": "s | p，如：aab | c*a*b",
    "legend": LEGEND,
    "cases": [
        {"label": "aab | c*a*b → T", "input": {"s": "aab", "p": "c*a*b"}, "customText": "aab | c*a*b"},
        {"label": "ab | .* → T", "input": {"s": "ab", "p": ".*"}, "customText": "ab | .*"},
        {"label": "aa | a → F", "input": {"s": "aa", "p": "a"}, "customText": "aa | a"},
        {"label": "空串 | a* → T", "input": {"s": "", "p": "a*"}, "customText": " | a*"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
