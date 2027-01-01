from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR123.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "node / left（当前节点或左指针）"},
    {"type": "badge", "color": "orange", "text": "right（右指针）"},
    {"type": "fill", "color": "green", "text": "已完成反转定位的元素"},
]

GENERATOR_JS = r"""
const vals = input.vals.slice();
const n = vals.length;
const frames = [];

const makeGraph = (curIdx) => {
  if (!n) return { width: 420, height: 110, nodes: [{ id: 'empty', x: 210, y: 55, w: 96, h: 38, label: 'nullptr', cls: 'placeholder' }], edges: [] };
  const gap = Math.min(108, Math.max(76, 520 / n));
  const startX = 70;
  const nodes = vals.map((v, i) => ({
    id: 'n' + i,
    x: startX + i * gap,
    y: 55,
    w: 50,
    h: 36,
    label: String(v),
    cls: i === curIdx ? 'active' : (i < curIdx ? 'answer' : ''),
    badges: i === curIdx ? [{ text: 'node', color: 'blue' }] : []
  }));
  const edges = vals.map((_, i) => ({
    from: 'n' + i,
    to: i + 1 < n ? 'n' + (i + 1) : null,
    color: i < curIdx ? 'green' : 'slate',
    width: 1.8
  }));
  return { width: Math.max(420, startX * 2 + (n - 1) * gap + 60), height: 115, nodes, edges };
};

if (!n) {
  frames.push({
    graph: makeGraph(-1),
    array: [{ v: '∅', cls: 'placeholder' }],
    arrayLabel: 'books',
    line: 7,
    vars: { size: 0 },
    caption: '链表为空（head == nullptr），for 循环不执行',
    title: '边界：空链表',
    text: '`books` 保持为空，`left=0, right=-1`，不进入反转循环。'
  });
  frames.push({
    graph: makeGraph(-1),
    array: [{ v: '[]', cls: 'answer' }],
    arrayLabel: 'return',
    line: 19,
    vars: { ret: '[]' },
    caption: '返回空数组 []',
    title: '结束：返回 []',
    text: '空链表直接返回空 vector。',
    tone: 'success'
  });
  return frames;
}

const books = [];
frames.push({
  graph: makeGraph(-1),
  array: [{ v: '空', cls: 'placeholder' }],
  arrayLabel: 'books',
  line: 6,
  vars: { size: 0 },
  caption: '阶段 1：顺着链表收集节点值到 vector<int> books',
  title: '初始化：准备 books 数组',
  text: '单向链表无法直接从尾向前走，先顺序读进数组，再用双指针原地反转。'
});

for (let i = 0; i < n; i++) {
  books.push(vals[i]);
  frames.push({
    graph: makeGraph(i),
    array: books.map((v, k) => ({ v, cls: k === i ? 'active' : 'dim' })),
    arrayLabel: 'books',
    pointers: [{ idx: i, label: 'push', pos: 'bottom', color: 'blue' }],
    lines: [7, 8],
    vars: { nodeVal: vals[i], size: books.length },
    caption: `读取节点 ${vals[i]} 并 push_back 到 books[${i}]`,
    title: `收集节点 ${vals[i]}`,
    text: `当前链表进度 \`${i + 1}/${n}\`，\`books\` 存有 \`[${books.join(', ')}]\`。`
  });
}

let left = 0, right = n - 1;
const done = new Set();
const makeBooksCells = (l, r, hiSwap) =>
  books.map((v, k) => {
    if (hiSwap && (k === l || k === r)) return { v, cls: 'compare' };
    if (done.has(k)) return { v, cls: 'answer' };
    return { v, cls: '' };
  });

frames.push({
  graph: makeGraph(n),
  array: makeBooksCells(left, right, false),
  arrayLabel: 'books',
  pointers: [
    { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
    { idx: right, label: `right=${right}`, pos: 'bottom', color: 'orange' }
  ],
  lines: [10, 11],
  vars: { left, right },
  caption: `阶段 2：双指针反转 books，初始 left=${left}, right=${right}`,
  title: '开始双指针反转',
  text: '只要 `left < right`，就交换两端的书号并同时向中间收缩。'
});

while (left < right) {
  const a = books[left], b = books[right];
  books[left] = b;
  books[right] = a;
  done.add(left);
  done.add(right);
  frames.push({
    graph: makeGraph(n),
    array: makeBooksCells(left, right, true),
    arrayLabel: 'books',
    pointers: [
      { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
      { idx: right, label: `right=${right}`, pos: 'bottom', color: 'orange' }
    ],
    lines: [13, 14, 15, 16, 17],
    vars: { left, right, saved: a, swapped: `${a} ↔ ${b}` },
    caption: `交换 books[${left}]=${a} 与 books[${right}]=${b}，随后 ++left, --right`,
    title: `交换两端：${a} ↔ ${b}`,
    text: `两端 \`${left}\` 与 \`${right}\` 位置已确定，指针向中间移动。`
  });
  left++;
  right--;
}

frames.push({
  graph: makeGraph(n),
  array: books.map(v => ({ v, cls: 'answer' })),
  arrayLabel: 'return',
  line: 19,
  vars: { left, right, ret: `[${books.join(', ')}]` },
  caption: `left=${left} >= right=${right} 结束反转，返回 [${books.join(', ')}]`,
  title: '结束：返回倒序结果',
  text: '遍历收集 O(n) + 反转 O(n)，总时间 O(n)，返回数组占 O(n) 空间。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!s || s === '[]' || s === 'empty') return { vals: [] };
const arr = s.split(/[\s,，]+/).filter(Boolean).map(Number);
if (arr.length > 8 || arr.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 0~8 个整数（留空表示空链表），如：3 6 4 1');
}
return { vals: arr };
"""

SPEC = {
    "id": "LCR123",
    "title": "LCR 123 图书整理 I（收集后双指针反转）",
    "code": CODE,
    "input_label": "选链表：",
    "custom_placeholder": "空格分隔整数（0~8个，空表示空链），如：3 6 4 1",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 [3,6,4,1]", "input": {"vals": [3, 6, 4, 1]}, "customText": "3 6 4 1"},
        {"label": "奇数长度 [1,2,3,4,5]", "input": {"vals": [1, 2, 3, 4, 5]}, "customText": "1 2 3 4 5"},
        {"label": "单节点 [9]", "input": {"vals": [9]}, "customText": "9"},
        {"label": "空链表 []", "input": {"vals": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
