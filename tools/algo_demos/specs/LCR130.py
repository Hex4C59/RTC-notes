from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR130.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "可达格（digitSum ≤ cnt 且连通）"},
    {"type": "fill", "color": "rose", "text": "禁入格（digitSum > cnt）"},
    {"type": "fill", "color": "blue", "text": "当前判定位置 (row, col)"},
    {"type": "fill", "color": "slate", "text": "虽 ≤ cnt 但上方与左方均不可达"},
]

GENERATOR_JS = r"""
const m = input.m, n = input.n, cnt = input.cnt;
const dsum = v => { let s = 0; while (v > 0) { s += v % 10; v = Math.floor(v / 10); } return s; };
const frames = [];
const state = Array.from({ length: m }, () => Array(n).fill('?'));
const reach = Array(n).fill(false);
let total = 0;

const makeRows = (rCur, cCur) => {
  const rows = state.map((line, r) => ({
    label: `r=${r}`,
    cells: line.map((s, c) => {
      const ds = dsum(r) + dsum(c);
      if (r === rCur && c === cCur) {
        return { v: s === 'ok' ? `${ds}✓` : (s === 'ban' ? `${ds}×` : `${ds}·`), cls: 'active' };
      }
      if (s === 'ok') return { v: `${ds}✓`, cls: 'answer' };
      if (s === 'ban') return { v: `${ds}×`, cls: 'warn' };
      if (s === 'iso') return { v: `${ds}·`, cls: 'dim' };
      return { v: '?', cls: 'placeholder' };
    }),
    pointers: r === rCur && cCur >= 0 ? [{ idx: cCur, label: `c=${cCur}`, pos: 'top', color: 'blue' }] : [],
    boxes: []
  }));
  rows.push({
    label: 'reach',
    cells: reach.map((ok, c) => ({
      v: ok ? 'T' : 'F',
      cls: c === cCur ? 'active' : (ok ? 'answer' : 'dim')
    })),
    pointers: cCur >= 0 ? [{ idx: cCur, label: `col=${cCur}`, pos: 'bottom', color: 'orange' }] : [],
    boxes: []
  });
  return rows;
};

frames.push({
  rows: makeRows(-1, -1),
  lines: [14, 15],
  vars: { m, n, cnt, total: 0 },
  caption: `网格 ${m}×${n}，阈值 cnt=${cnt}；用一维滚动数组 reachable[n] 逐行判定是否可达`,
  title: '初始化：滚动可达数组',
  text: '格内数字表示 `digitSum(row) + digitSum(col)`；✓ 可达、× 超出 `cnt`、· 被隔断。'
});

for (let row = 0; row < m; row++) {
  for (let col = 0; col < n; col++) {
    const start = row === 0 && col === 0;
    const above = reach[col];
    const left = col > 0 && reach[col - 1];
    const ds = dsum(row) + dsum(col);
    const allowed = ds <= cnt;
    const ok = allowed && (start || above || left);
    reach[col] = ok;
    state[row][col] = ok ? 'ok' : (allowed ? 'iso' : 'ban');
    if (ok) total++;
    frames.push({
      rows: makeRows(row, col),
      lines: [18, 19, 20, 21, 22, 23],
      vars: { row, col, ds, allowed, above, left, total },
      caption: ok
        ? `(${row},${col}) 数位和=${ds} ≤ ${cnt} 且连通 → 可达（total=${total}）`
        : (!allowed
            ? `(${row},${col}) 数位和=${ds} > ${cnt} → 禁入`
            : `(${row},${col}) 数位和=${ds} ≤ ${cnt} 但上方(${above})/左方(${left})均不可达 → 隔断`),
      title: `(${row},${col}) → ${ok ? '可达' : (!allowed ? '禁入' : '隔断')}`,
      text: `只需看 \`above = reachable[${col}]\`（上一行同列）和 \`left = reachable[${col - 1}]\`（同行左格）。`
    });
  }
}

frames.push({
  rows: makeRows(-1, -1),
  line: 26,
  vars: { m, n, cnt, ret: total },
  caption: `扫描完毕，共有 ${total} 个格子可达，返回 ${total}`,
  title: `结束：total = ${total}`,
  text: '时间复杂度 O(m × n)，滚动数组空间仅 O(n)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (parts.length !== 3 || parts.some(x => !Number.isInteger(x))) {
  throw new Error('请输入三个整数 m n cnt，如：3 4 2');
}
const [m, n, cnt] = parts;
if (m < 1 || m > 5 || n < 1 || n > 5 || cnt < 0 || cnt > 20) {
  throw new Error('范围限制：1 ≤ m, n ≤ 5，0 ≤ cnt ≤ 20');
}
return { m, n, cnt };
"""

SPEC = {
    "id": "LCR130",
    "title": "LCR 130 衣橱整理（滚动数组 DP 可达计数）",
    "code": CODE,
    "input_label": "选参数：",
    "custom_placeholder": "m n cnt，如：3 4 2",
    "legend": LEGEND,
    "cases": [
        {"label": "3×4 cnt=2", "input": {"m": 3, "n": 4, "cnt": 2}, "customText": "3 4 2"},
        {"label": "4×4 cnt=3", "input": {"m": 4, "n": 4, "cnt": 3}, "customText": "4 4 3"},
        {"label": "cnt=0（只剩起点）", "input": {"m": 3, "n": 3, "cnt": 0}, "customText": "3 3 0"},
        {"label": "单格 1×1 cnt=0", "input": {"m": 1, "n": 1, "cnt": 0}, "customText": "1 1 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
