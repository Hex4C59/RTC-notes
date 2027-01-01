from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR141.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "head（当前反转段新头）"},
    {"type": "badge", "color": "orange", "text": "tail（固定原头节点，负责向后摘点）"},
    {"type": "fill", "color": "purple", "text": "moved（本轮摘出并头插的节点）"},
    {"type": "fill", "color": "green", "text": "已完成反转的前缀"},
]

GENERATOR_JS = r"""
const orig = input.vals.slice();
const n = orig.length;
const frames = [];

const makeGraph = (order, headIdx, tailIdx, movedIdx, revLen, done) => {
  if (!order.length) {
    return {
      width: 420,
      height: 150,
      nodes: [{ id: 'empty', x: 210, y: 75, w: 120, h: 40, label: 'nullptr', fontSize: 13, cls: 'placeholder', badges: [{ text: 'head', color: 'blue' }] }],
      edges: []
    };
  }
  const gap = order.length <= 4 ? 105 : 88;
  const startX = 76;
  const nodes = order.map((v, i) => {
    let cls = '';
    if (done) cls = 'answer';
    else if (i === movedIdx) cls = 'written';
    else if (i < revLen) cls = 'answer';
    const badges = [];
    if (i === headIdx) badges.push({ text: 'head', color: 'blue', pos: 'top' });
    if (i === tailIdx) badges.push({ text: 'tail', color: 'orange', pos: 'bottom' });
    if (i === movedIdx && !done) badges.push({ text: 'moved', color: 'purple', pos: 'top' });
    return { id: 'n' + i, x: startX + i * gap, y: 112, w: 50, h: 38, label: String(v), cls, badges };
  });
  nodes.push({ id: 'null', x: startX + order.length * gap, y: 112, w: 58, h: 34, label: 'null', fontSize: 12, cls: 'placeholder' });
  const edges = [];
  for (let i = 0; i < order.length; i++) {
    const color = (done || i < revLen - 1) ? 'green' : 'slate';
    edges.push({ from: 'n' + i, to: i + 1 < order.length ? 'n' + (i + 1) : 'null', color, width: color === 'green' ? 2.2 : 1.8 });
  }
  return { width: Math.max(540, startX * 2 + order.length * gap), height: 225, nodes, edges };
};

if (n === 0) {
  frames.push({
    graph: makeGraph([], 0, 0, -1, 0, false),
    line: 4,
    vars: { head: 'nullptr' },
    caption: '空链表直接返回 nullptr',
    title: '边界：head == nullptr',
    text: '第 4 行守卫直接返回 `nullptr`，不解引用 `tail->next`。',
    tone: 'warn'
  });
  frames.push({
    graph: makeGraph([], 0, 0, -1, 0, true),
    line: 4,
    vars: { result: 'nullptr' },
    caption: '返回空链表',
    title: '结束：无需翻转',
    text: '时间 **O(1)**，空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

const list = orig.slice();
let revLen = 1;
frames.push({
  graph: makeGraph(list, 0, 0, -1, revLen, false),
  line: 5,
  vars: { head: list[0], tail: list[0], '已反转长度': 1 },
  caption: '固定 tail 指向原头节点，每次把 tail->next 摘出来插到最前面 head 之前',
  title: `初始化：head = tail = ${list[0]}`,
  text: '头插法不变量：`[head ... tail]` 已经反转完毕，`tail->next` 是待头插的下一个节点。'
});

while (revLen < n) {
  const movedVal = list[revLen];
  frames.push({
    graph: makeGraph(list, 0, revLen - 1, revLen, revLen, false),
    line: 7,
    vars: { head: list[0], tail: list[revLen - 1], moved: movedVal },
    caption: `选中 moved = tail->next = ${movedVal}，准备摘除并插到 head (${list[0]}) 之前`,
    title: `选中待头插节点 ${movedVal}`,
    text: `接下来三步改链：① \`tail->next = moved->next\` 跳过 \`${movedVal}\`；② \`moved->next = head\` 接到表头；③ \`head = moved\`。`
  });

  list.splice(revLen, 1);
  list.unshift(movedVal);
  revLen++;
  frames.push({
    graph: makeGraph(list, 0, revLen - 1, 0, revLen, false),
    lines: [8, 9, 10],
    vars: { head: list[0], tail: list[revLen - 1], '已反转': `[${list.slice(0, revLen).join('→')}]` },
    caption: `头插完成：${movedVal} 成为新 head，tail 仍停在原头 ${list[revLen - 1]}`,
    title: `节点 ${movedVal} 头插到最前`,
    text: `已反转前缀扩为 \`[${list.slice(0, revLen).join(' → ')}]\`，\`tail->next\` 指向 ${revLen < n ? '`' + list[revLen] + '`' : '`nullptr`'}。`
  });
}

frames.push({
  graph: makeGraph(list, 0, n - 1, -1, n, true),
  line: 12,
  vars: { result: `[${list.join('→')}]` },
  caption: `tail->next == nullptr，循环结束，返回新头 ${list[0]}`,
  title: '结束：链表反转完成',
  text: `结果 \`[${list.join(' → ')}]\`。每个节点只被摘出并头插 1 次，时间 **O(n)**、空间 **O(1)**。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw) return { vals: [] };
const vals = raw.split(/[\s,，]+/).filter(Boolean).map(Number);
if (vals.length > 7 || vals.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 0~7 个整数，如：1 2 3 4 5');
}
return { vals };
"""

SPEC = {
    "id": "LCR141",
    "title": "LCR141 训练计划 III（反转链表·头插法）",
    "code": CODE,
    "input_label": "选链表：",
    "custom_placeholder": "空格分隔整数（0~7 个），如：1 2 3 4 5",
    "legend": LEGEND,
    "cases": [
        {"label": "常规 [1,2,3,4,5]", "input": {"vals": [1, 2, 3, 4, 5]}, "customText": "1 2 3 4 5"},
        {"label": "双节点 [10,20]", "input": {"vals": [10, 20]}, "customText": "10 20"},
        {"label": "单节点 [7]", "input": {"vals": [7]}, "customText": "7"},
        {"label": "空链表 []", "input": {"vals": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
