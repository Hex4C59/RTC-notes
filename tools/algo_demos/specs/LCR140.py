from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR140.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "ahead（先走 cnt 步的前指针）"},
    {"type": "badge", "color": "orange", "text": "behind（慢指针，最终停在答案）"},
    {"type": "fill", "color": "green", "text": "倒数第 cnt 个节点（返回结果）"},
]

GENERATOR_JS = r"""
const vals = input.vals.slice();
const cnt = input.cnt;
const n = vals.length;
const frames = [];

const makeGraph = (ahead, behind, done) => {
  const gap = n <= 4 ? 105 : 86;
  const startX = 72;
  const nodes = vals.map((v, i) => {
    let cls = '';
    if (done && i === behind) cls = 'answer';
    else if (i === ahead) cls = 'active';
    else if (i === behind) cls = 'compare';
    const badges = [];
    if (i === ahead && !done) badges.push({ text: 'ahead', color: 'blue', pos: 'top' });
    if (i === behind) badges.push({ text: done ? `倒数第${cnt}` : 'behind', color: done ? 'green' : 'orange', pos: 'bottom' });
    return { id: 'n' + i, x: startX + i * gap, y: 112, w: 50, h: 38, label: String(v), sub: `[${i}]`, cls, badges };
  });
  nodes.push({
    id: 'null',
    x: startX + n * gap,
    y: 112,
    w: 58,
    h: 34,
    label: 'null',
    fontSize: 12,
    cls: ahead === n ? 'active' : 'placeholder',
    badges: ahead === n && !done ? [{ text: 'ahead', color: 'blue', pos: 'top' }] : [],
  });
  const edges = [];
  for (let i = 0; i < n; i++) {
    const color = (!done && behind >= 0 && ahead >= 0 && i >= behind && i < ahead) ? 'orange' : 'slate';
    edges.push({ from: 'n' + i, to: i + 1 < n ? 'n' + (i + 1) : 'null', color, width: color === 'orange' ? 2.4 : 1.8 });
  }
  return { width: Math.max(540, startX * 2 + n * gap), height: 225, nodes, edges };
};

frames.push({
  graph: makeGraph(0, 0, false),
  lines: [4, 5],
  vars: { n, cnt, ahead: 0, behind: 0 },
  caption: `目标：找链表倒数第 ${cnt} 个节点。两指针都从 head 出发`,
  title: `初始化：ahead、behind 同指头节点`,
  text: `先让 \`ahead\` 提前走 \`${cnt}\` 步，拉开固定间距 \`${cnt}\`；再让两指针同步走，当 \`ahead\` 落到 \`nullptr\` 时，\`behind\` 恰好停在倒数第 \`${cnt}\` 个节点。`
});

let ahead = 0, behind = 0;
for (let step = 0; step < cnt; step++) {
  ahead++;
  frames.push({
    graph: makeGraph(ahead, behind, false),
    line: 7,
    vars: { step: `${step + 1}/${cnt}`, ahead: ahead === n ? 'nullptr' : vals[ahead], behind: vals[behind], gap: ahead - behind },
    caption: `领先阶段第 ${step + 1} 步：ahead 前移，当前间距 = ${ahead - behind}`,
    title: `ahead 先走（${step + 1}/${cnt}）`,
    text: `\`behind\` 原地等待，直到 \`ahead\` 比它多走 \`${cnt}\` 步。`
  });
}

while (ahead < n) {
  ahead++;
  behind++;
  frames.push({
    graph: makeGraph(ahead, behind, false),
    lines: [10, 11],
    vars: { ahead: ahead === n ? 'nullptr' : vals[ahead], behind: vals[behind], gap: ahead - behind },
    caption: `同步阶段：ahead 与 behind 各前进 1 步，间距始终保持 ${cnt}`,
    title: `同步推进（间距恒为 ${cnt}）`,
    text: ahead === n
      ? `\`ahead\` 刚刚到达 \`nullptr\`，循环即将退出，\`behind\` 正好停在节点 \`${vals[behind]}\`。`
      : `两指针同步移动，橙色边始终覆盖 \`${cnt}\` 条边。`
  });
}

frames.push({
  graph: makeGraph(ahead, behind, true),
  line: 13,
  vars: { result: vals[behind], index: behind, cnt },
  caption: `ahead == nullptr，返回 behind 指向的节点 ${vals[behind]}`,
  title: `结束：倒数第 ${cnt} 个节点是 ${vals[behind]}`,
  text: `全程只遍历一趟链表（时间 **O(n)**、空间 **O(1)**），不需要先数总长度。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按“节点值 | cnt”输入，如：2 4 7 8 | 1');
const vals = parts[0].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!vals.length || vals.length > 7 || vals.some(x => !Number.isInteger(x))) {
  throw new Error('链表需包含 1~7 个整数');
}
const cnt = Number(parts[1].trim());
if (!Number.isInteger(cnt) || cnt < 1 || cnt > vals.length) {
  throw new Error(`cnt 需在 1 ~ ${vals.length} 之间`);
}
return { vals, cnt };
"""

SPEC = {
    "id": "LCR140",
    "title": "LCR140 训练计划 II（链表倒数第 cnt 个节点）",
    "code": CODE,
    "input_label": "选链表：",
    "custom_placeholder": "节点值 | cnt，如：2 4 7 8 | 1",
    "legend": LEGEND,
    "cases": [
        {"label": "倒数第 1 个 [2,4,7,8] | 1", "input": {"vals": [2, 4, 7, 8], "cnt": 1}, "customText": "2 4 7 8 | 1"},
        {"label": "倒数第 2 个 [1,2,3,4,5] | 2", "input": {"vals": [1, 2, 3, 4, 5], "cnt": 2}, "customText": "1 2 3 4 5 | 2"},
        {"label": "倒数第 n 个（头节点）| 4", "input": {"vals": [2, 4, 7, 8], "cnt": 4}, "customText": "2 4 7 8 | 4"},
        {"label": "单节点 [9] | 1", "input": {"vals": [9], "cnt": 1}, "customText": "9 | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
