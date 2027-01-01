from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR184.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "items 普通队列（按结算先后保存全部商品）"},
    {"type": "fill", "color": "green", "text": "candidates 队首（当前最高价）"},
    {"type": "fill", "color": "orange", "text": "刚入队/刚出队或返回的值"},
]

GENERATOR_JS = r"""
const ops = input.ops;
const items = [];
const candidates = [];
const outputs = [];
const frames = [];

const makeRows = (hiCand, lastOutWarn) => [
  {
    label: 'items',
    cells: items.map((v, i) => ({ v, hideIndex: true, cls: i === items.length - 1 && hiCand === 'add' ? 'compare' : 'active' })),
    pointers: items.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'candidates',
    cells: candidates.map((v, i) => ({ v, hideIndex: true, cls: i === 0 ? 'answer' : '' })),
    pointers: candidates.length ? [{ idx: 0, label: 'max', pos: 'top', color: 'green' }] : []
  },
  {
    label: 'output',
    cells: outputs.map((v, i) => ({ v, hideIndex: true, cls: i === outputs.length - 1 ? (lastOutWarn ? 'warn' : 'compare') : 'dim' }))
  }
];

frames.push({
  rows: makeRows(null, false),
  line: 9,
  vars: { '操作数': ops.length, items: '[]', candidates: '[]' },
  caption: 'items 维护真实结算顺序；candidates 维护从前到后不升的最高价候选',
  title: '初始化 Checkout 系统',
  text: '为什么用两个结构？`items` 不能丢掉便宜商品（否则 `remove` 顺序错乱），`candidates` 则通过弹出严格更低的旧值让 `get_max()` 保持 O(1)。'
});

for (let i = 0; i < ops.length; i++) {
  const op = ops[i];
  if (op.type === 'add') {
    items.push(op.v);
    const popped = [];
    while (candidates.length && candidates[candidates.length - 1] < op.v) {
      popped.push(candidates.pop());
    }
    candidates.push(op.v);
    frames.push({
      rows: makeRows('add', false),
      lines: popped.length ? [15, 16, 17, 19] : [15, 19],
      vars: { '操作': `add(${op.v})`, '清掉候选': popped.length ? `[${popped.join(',')}]` : '无', items: `[${items.join(',')}]`, candidates: `[${candidates.join(',')}]` },
      caption: `add(${op.v})：入队 items${popped.length ? `；从 candidates 尾弹出 [${popped.join(', ')}]` : ''}，尾插 ${op.v}`,
      title: `第 ${i + 1} 步：add(${op.v})`,
      text: popped.length
        ? `\`${op.v}\` 比排在前面且价格更低的 \`${popped.join(', ')}\` 更晚结算，它们永远不可能再是最高价，所以只从 \`candidates\` 删掉（\`items\` 里仍保留！）。`
        : `将 \`${op.v}\` 追加到 \`items\` 和 \`candidates\` 末尾；注意相同价格不会互相弹出。`
    });
  } else if (op.type === 'max') {
    const empty = candidates.length === 0;
    const ans = empty ? -1 : candidates[0];
    outputs.push(ans);
    frames.push({
      rows: makeRows(null, empty),
      lines: empty ? [11] : [12],
      vars: { '操作': 'get_max()', '返回': ans },
      caption: empty ? '队列为空，get_max() 返回 -1' : `直接读 candidates.front() = ${ans}（不移除商品）`,
      title: `第 ${i + 1} 步：get_max() → ${ans}`,
      text: empty ? '`candidates` 为空，返回 `-1`。' : `\`candidates\` 始终从大到小排列，队首 \`${ans}\` 就是当前最高价。`,
      tone: empty ? 'warn' : 'info'
    });
  } else if (op.type === 'rem') {
    if (!items.length) {
      outputs.push(-1);
      frames.push({
        rows: makeRows(null, true),
        line: 22,
        vars: { '操作': 'remove()', '返回': -1 },
        caption: 'items 为空，remove() 返回 -1',
        title: `第 ${i + 1} 步：remove() → -1`,
        text: '没有待结算商品，返回 `-1`。',
        tone: 'warn'
      });
    } else {
      const first = items.shift();
      const alsoPop = candidates.length > 0 && candidates[0] === first;
      if (alsoPop) candidates.shift();
      outputs.push(first);
      frames.push({
        rows: makeRows(null, false),
        lines: [23, 24, 25, 26],
        vars: { '操作': 'remove()', first, '同步弹候选': alsoPop ? '是' : '否', '返回': first },
        caption: `结算队首 ${first}${alsoPop ? '；与 candidates 队首相同 → 同步弹出 1 份' : '；candidates 队首不变'}`,
        title: `第 ${i + 1} 步：remove() → ${first}`,
        text: alsoPop
          ? `取走 \`${first}\`，它正好是 \`candidates\` 队首，因此弹出 1 份（重复同价的另一份仍留在后面）。`
          : `取走 \`${first}\`，它不是当前最高价 \`${candidates[0]}\`，所以 \`candidates\` 不用动。`
      });
    }
  }
}

frames.push({
  rows: makeRows(null, false),
  line: 28,
  vars: { '输出序列': `[${outputs.join(', ')}]`, '剩余 items': `[${items.join(',')}]` },
  caption: `全部操作完成，查询/出队返回序列：[${outputs.join(', ')}]`,
  title: '结束：三种操作均摊 O(1)',
  text: '每个商品在 `items` 和 `candidates` 中各最多进出 1 次，均摊时间复杂度为 O(1)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const tokens = String(text).split(/[,，;\n]+/).map(s => s.trim()).filter(Boolean);
if (!tokens.length || tokens.length > 14) throw new Error('请输入 1~14 条操作，逗号分隔，如：add 4, add 7, max, rem, max');
const ops = [];
for (const tk of tokens) {
  const m = tk.match(/^(add)\s+(-?\d+)$/i);
  if (m) {
    ops.push({ type: 'add', v: Number(m[2]) });
  } else if (/^(max|get_max)$/i.test(tk)) {
    ops.push({ type: 'max' });
  } else if (/^(rem|remove)$/i.test(tk)) {
    ops.push({ type: 'rem' });
  } else {
    throw new Error(`无法识别操作 "${tk}"，支持：add 整数 / max / rem`);
  }
}
return { ops };
"""

SPEC = {
    "id": "LCR184",
    "title": "LCR 184 设计自助结算系统（单调队列）",
    "code": CODE,
    "input_label": "选操作序列：",
    "custom_placeholder": "逗号分隔操作：add X, max, rem",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1", "input": {"ops": [{"type": "add", "v": 4}, {"type": "add", "v": 7}, {"type": "max"}, {"type": "rem"}, {"type": "max"}]}, "customText": "add 4, add 7, max, rem, max"},
        {"label": "示例 2 空队列", "input": {"ops": [{"type": "rem"}, {"type": "max"}]}, "customText": "rem, max"},
        {"label": "同价副本 4,8,8,3", "input": {"ops": [{"type": "add", "v": 4}, {"type": "add", "v": 8}, {"type": "add", "v": 8}, {"type": "add", "v": 3}, {"type": "max"}, {"type": "rem"}, {"type": "rem"}, {"type": "max"}, {"type": "rem"}, {"type": "max"}]}, "customText": "add 4, add 8, add 8, add 3, max, rem, rem, max, rem, max"},
        {"label": "递减序列 5,2,1", "input": {"ops": [{"type": "add", "v": 5}, {"type": "add", "v": 2}, {"type": "add", "v": 1}, {"type": "max"}, {"type": "rem"}, {"type": "max"}]}, "customText": "add 5, add 2, add 1, max, rem, max"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
