from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/547.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "正在合并的两座城市/其根"},
    {"type": "fill", "color": "green", "text": "当前是集合根（parent[i] == i）"},
]

GENERATOR_JS = r"""
const mat = input.mat;
const n = mat.length;
const parent = Array.from({ length: n }, (_, i) => i);
const size = new Array(n).fill(1);
let groups = n;
const frames = [];

const findRoot = x => {
  while (x !== parent[x]) {
    parent[x] = parent[parent[x]];
    x = parent[x];
  }
  return x;
};

const makeRows = (a, b) => [
  { label: 'parent', cells: parent.map((v, i) => ({ v, cls: (i === a || i === b) ? 'compare' : (v === i ? 'answer' : '') })) },
  { label: 'size', cells: size.map((v, i) => ({ v, cls: parent[i] === i ? 'active' : 'dim' })) }
];

frames.push({
  rows: makeRows(-1, -1),
  lines: [20, 21, 22],
  vars: { n, groups },
  caption: `初始 ${n} 座城市各自为一组，parent[i]=i，size[i]=1`,
  title: '初始化并查集（Union-Find）',
  text: '每次发现相连边 `(a, b)` 且根不同，就按集合大小把小树挂到大树根下，并让 `groups--`。'
});

for (let a = 0; a < n; a++) {
  for (let b = a + 1; b < n; b++) {
    if (mat[a][b] === 0) continue;
    let ra = findRoot(a), rb = findRoot(b);
    if (ra === rb) {
      frames.push({
        rows: makeRows(a, b),
        line: 28,
        vars: { edge: `(${a},${b})`, rootA: ra, rootB: rb, groups },
        caption: `城市 ${a} 与 ${b} 已同属根 ${ra}，跳过`,
        title: `边 (${a}, ${b}) 已连通`,
        text: '两城市根相同，无需合并，`groups` 保持不变。'
      });
    } else {
      if (size[ra] < size[rb]) { const t = ra; ra = rb; rb = t; }
      parent[rb] = ra;
      size[ra] += size[rb];
      groups--;
      frames.push({
        rows: makeRows(ra, rb),
        lines: [30, 31, 32],
        vars: { edge: `(${a},${b})`, merge: `${rb}→${ra}`, groups },
        caption: `合并集合：parent[${rb}] = ${ra}，size[${ra}] = ${size[ra]}，groups = ${groups}`,
        title: `合并 (${a}, ${b}) → 剩 ${groups} 个省份`,
        text: `小集合根 \`${rb}\` 挂到大集合根 \`${ra}\` 下，省份总数减 1。`
      });
    }
  }
}

frames.push({
  rows: makeRows(-1, -1),
  line: 35,
  vars: { groups },
  caption: `返回省份总数 groups = ${groups}`,
  title: `结束：共有 ${groups} 个省份`,
  text: '按大小合并 + 路径折半压缩，单次查询接近 O(1)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const rows = String(text).trim().split(/\s*;\s*/).filter(Boolean).map(r => r.split(/[\s,]+/).filter(Boolean).map(Number));
const n = rows.length;
if (n < 1 || n > 5 || rows.some(r => r.length !== n || r.some(x => x !== 0 && x !== 1))) {
  throw new Error('请输入 1~5 阶 0/1 矩阵，行间用 ; 分隔，如：1 1 0; 1 1 0; 0 0 1');
}
return { mat: rows };
"""

SPEC = {
    "id": "547",
    "title": "力扣 547 省份数量（并查集按大小合并）",
    "code": CODE,
    "input_label": "选矩阵：",
    "custom_placeholder": "行间用 ; 分隔 0/1 矩阵，如：1 1 0; 1 1 0; 0 0 1",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 → 2 省", "input": {"mat": [[1, 1, 0], [1, 1, 0], [0, 0, 1]]}, "customText": "1 1 0; 1 1 0; 0 0 1"},
        {"label": "互不相连 → 3 省", "input": {"mat": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}, "customText": "1 0 0; 0 1 0; 0 0 1"},
        {"label": "链式全连 → 1 省", "input": {"mat": [[1, 1, 0, 0], [1, 1, 1, 0], [0, 1, 1, 1], [0, 0, 1, 1]]}, "customText": "1 1 0 0; 1 1 1 0; 0 1 1 1; 0 0 1 1"},
        {"label": "单城边界 → 1 省", "input": {"mat": [[1]]}, "customText": "1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
