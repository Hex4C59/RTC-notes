from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR186.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "未知朝代 0（可补缺口的大小王）"},
    {"type": "fill", "color": "orange", "text": "正在比较的相邻非零编号"},
    {"type": "fill", "color": "green", "text": "满足顺子条件（无重复且跨度 < n）"},
    {"type": "fill", "color": "warn", "text": "非零重复或跨度过大，无法组成顺子"},
]

GENERATOR_JS = r"""
const orig = input.places.slice();
const n = orig.length;
const frames = [];

frames.push({
  array: orig.map(v => ({ v, cls: v === 0 ? 'active' : '' })),
  arrayLabel: 'places',
  line: 4,
  vars: { n },
  caption: '原始 5 个朝代编号（0 可替代任意缺失编号）',
  title: '读取输入数组 places',
  text: '组成连续 `5` 个数只需满足两个条件：① 非零编号没有重复；② `max - minNonZero < 5`。'
});

const arr = orig.slice().sort((a, b) => a - b);
frames.push({
  array: arr.map(v => ({ v, cls: v === 0 ? 'active' : '' })),
  arrayLabel: 'places',
  line: 5,
  vars: { '排序后': `[${arr.join(', ')}]` },
  caption: 'sort 后所有 0 集中到最前面，非零编号按升序排列',
  title: '从小到大排序 places',
  text: '排序后相邻位置就能直接查重复，并且 `places[zeros]` 就是最小非零值、`places.back()` 就是最大值。'
});

let zeros = 0;
while (zeros < n && arr[zeros] === 0) zeros++;
frames.push({
  array: arr.map((v, i) => ({ v, cls: i < zeros ? 'active' : '' })),
  arrayLabel: 'places',
  boxes: zeros > 0 ? [{ from: 0, to: zeros - 1, color: 'blue', style: 'dashed', label: `zeros=${zeros}` }] : [],
  pointers: zeros < n ? [{ idx: zeros, label: `min=${arr[zeros]}`, pos: 'top', color: 'green' }] : [],
  line: 6,
  vars: { zeros, '最小非零': arr[zeros], '最大': arr[n - 1] },
  caption: `数出 ${zeros} 个未知编号 0；非零区间为 [${zeros}, ${n - 1}]`,
  title: `统计前导 0：zeros = ${zeros}`,
  text: `非零部分从下标 \`${zeros}\` 开始：最小值 \`${arr[zeros]}\`，最大值 \`${arr[n - 1]}\`。`
});

for (let i = zeros + 1; i < n; i++) {
  const dup = arr[i] === arr[i - 1];
  frames.push({
    array: arr.map((v, k) => ({
      v,
      cls: (k === i || k === i - 1) ? (dup ? 'warn' : 'compare') : (k < zeros ? 'active' : '')
    })),
    arrayLabel: 'places',
    pointers: [
      { idx: i - 1, label: `${arr[i - 1]}`, pos: 'top', color: dup ? 'rose' : 'orange' },
      { idx: i, label: `${arr[i]}`, pos: 'bottom', color: dup ? 'rose' : 'orange' }
    ],
    line: 7,
    vars: { i, 'prev': arr[i - 1], 'cur': arr[i], '重复?': dup ? '是 → false' : '否' },
    caption: dup ? `发现非零重复 ${arr[i]} == ${arr[i - 1]}，立刻返回 false` : `比较 ${arr[i - 1]} 与 ${arr[i]}，不重复`,
    title: dup ? `重复编号 ${arr[i]} → 不能成顺子` : `检查 places[${i - 1}] 与 places[${i}]`,
    text: dup
      ? `两个真实朝代 \`${arr[i]}\` 重复了，即使有 \`0\` 也无法拆成连续编号，直接返回 \`false\`。`
      : `相邻非零编号不相同，继续向后检查。`,
    tone: dup ? 'warn' : 'info'
  });
  if (dup) return frames;
}

const span = arr[n - 1] - arr[zeros];
const ok = span < n;
frames.push({
  array: arr.map((v, k) => ({ v, cls: ok ? 'answer' : 'warn' })),
  arrayLabel: 'places',
  boxes: [{ from: zeros, to: n - 1, color: ok ? 'green' : 'rose', style: 'solid', label: `跨度=${span}` }],
  line: 8,
  vars: { max: arr[n - 1], minNonZero: arr[zeros], span, n, '返回': ok ? 'true' : 'false' },
  caption: `跨度 = ${arr[n - 1]} - ${arr[zeros]} = ${span} ${ok ? '<' : '>='} ${n} → 返回 ${ok}`,
  title: ok ? `结束：返回 true（可构成顺子）` : `结束：返回 false（跨度超出 ${n}）`,
  text: ok
    ? `最小非零 \`${arr[zeros]}\` 到最大 \`${arr[n - 1]}\` 跨度为 \`${span} < ${n}\`，中间缺口可由 \`${zeros}\` 个 \`0\` 全部补齐。`
    : `跨度 \`${span} >= ${n}\`，即使把所有 \`${zeros}\` 个 \`0\` 都拿去填补，也无法放进连续 \`${n}\` 个编号内。`,
  tone: ok ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length !== 5 || nums.some(x => !Number.isInteger(x) || x < 0 || x > 13)) {
  throw new Error('请输入 5 个 0~13 的整数，如：0 6 9 0 7');
}
if (nums.every(x => x === 0)) {
  throw new Error('提交版代码会读取 places[zeros]，请至少保留 1 个非零编号');
}
return { places: nums };
"""

SPEC = {
    "id": "LCR186",
    "title": "LCR 186 文物朝代判断（排序 + 跨度判断）",
    "code": CODE,
    "input_label": "选编号：",
    "custom_placeholder": "5 个 0~13 整数，如：0 6 9 0 7",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 [0,6,9,0,7]", "input": {"places": [0, 6, 9, 0, 7]}, "customText": "0 6 9 0 7"},
        {"label": "示例 2 [7,8,9,10,11]", "input": {"places": [7, 8, 9, 10, 11]}, "customText": "7 8 9 10 11"},
        {"label": "手算例 [0,0,1,2,5]", "input": {"places": [0, 0, 1, 2, 5]}, "customText": "0 0 1 2 5"},
        {"label": "非零重复 [0,2,2,4,5]", "input": {"places": [0, 2, 2, 4, 5]}, "customText": "0 2 2 4 5"},
        {"label": "跨度过大 [0,1,3,4,7]", "input": {"places": [0, 1, 3, 4, 7]}, "customText": "0 1 3 4 7"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
