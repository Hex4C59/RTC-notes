from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR132.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "已切出的 3 段（乘积贡献 ×3）"},
    {"type": "fill", "color": "orange", "text": "剩余未切长度 remaining"},
    {"type": "fill", "color": "blue", "text": "最终乘上的尾段（2/3/4）"},
]

GENERATOR_JS = r"""
const len = input.n;
const MOD = 1000000007;
const frames = [];

if (len <= 3) {
  frames.push({
    array: [{ v: len, cls: 'compare' }],
    arrayLabel: 'bamboo',
    line: 4,
    vars: { bamboo_len: len, ret: len - 1 },
    caption: `bamboo_len=${len} ≤ 3，题目要求至少切一刀，直接返回 ${len - 1}`,
    title: `边界：len = ${len}`,
    text: '长度为 2 切成 `1+1` 得 `1`；长度为 3 切成 `1+2` 得 `2`。'
  });
  frames.push({
    array: len === 2 ? [{ v: 1, cls: 'answer' }, { v: 1, cls: 'answer' }] : [{ v: 1, cls: 'answer' }, { v: 2, cls: 'answer' }],
    arrayLabel: 'pieces',
    line: 4,
    vars: { bamboo_len: len, ret: len - 1 },
    caption: `最优拆分乘积 = ${len - 1}`,
    title: `结束：返回 ${len - 1}`,
    text: '时间 O(1)，空间 O(1)。',
    tone: 'success'
  });
  return frames;
}

const pieces = [];
let remaining = len;
let product = 1;

const makeRow = (tailCls) => {
  const cells = pieces.map(v => ({ v, cls: 'answer' }));
  if (remaining > 0) cells.push({ v: remaining, cls: tailCls || 'compare' });
  return {
    label: 'pieces',
    cells,
    pointers: remaining > 0 ? [{ idx: cells.length - 1, label: `rem=${remaining}`, pos: 'top', color: tailCls === 'active' ? 'blue' : 'orange' }] : [],
    boxes: []
  };
};

frames.push({
  rows: [makeRow('compare')],
  lines: [6, 7],
  vars: { bamboo_len: len, product: 1, remaining },
  caption: `贪心法则：只要 remaining > 4，就持续切出长度为 3 的段（每次 ×3 并取模）`,
  title: '初始化贪心拆分',
  text: '为什么停在 `> 4` 而不是 `> 3`？因为剩下 `4` 时，`2×2 = 4 > 3×1 = 3`，不能再切出 `3+1`！'
});

while (remaining > 4) {
  product = (product * 3) % MOD;
  pieces.push(3);
  remaining -= 3;
  frames.push({
    rows: [makeRow('compare')],
    lines: [8, 9, 10],
    vars: { product, remaining, cutsOf3: pieces.length },
    caption: `切出一段 3：product = ${product}，remaining 减为 ${remaining}`,
    title: `切出 3 → 剩 ${remaining}`,
    text: `当前共切出 \`${pieces.length}\` 段 \`3\`，每次乘法立刻对 \`1000000007\` 取模防止溢出。`
  });
}

const ans = (product * remaining) % MOD;
frames.push({
  rows: [makeRow('active')],
  line: 12,
  vars: { product, remaining, ret: ans },
  caption: `remaining=${remaining} ≤ 4 停止循环，最后乘上 ${remaining}：${product} × ${remaining} % MOD = ${ans}`,
  title: `结束：返回 ${ans}`,
  text: remaining === 4
    ? '尾段 `4` 等价于 `2×2`，乘积最大，直接乘入结果。'
    : `尾段 \`${remaining}\` 直接乘入结果。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const n = Number(String(text).trim());
if (!Number.isInteger(n) || n < 2 || n > 30) {
  throw new Error('请输入 2~30 的整数 bamboo_len（如：12）');
}
return { n };
"""

SPEC = {
    "id": "LCR132",
    "title": "LCR 132 砍竹子 II（贪心切 3 取模）",
    "code": CODE,
    "input_label": "选长度：",
    "custom_placeholder": "输入竹子长度（2~30），如：12",
    "legend": LEGEND,
    "cases": [
        {"label": "len = 12（→ 81）", "input": {"n": 12}, "customText": "12"},
        {"label": "余 4：len = 10（→ 36）", "input": {"n": 10}, "customText": "10"},
        {"label": "边界 len = 3（→ 2）", "input": {"n": 3}, "customText": "3"},
        {"label": "边界 len = 2（→ 1）", "input": {"n": 2}, "customText": "2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
