# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF18.hpp 等价（拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
struct ListNode {
    int value;
    ListNode* next;
};
class Solution {
public:
    void deleteNode(ListNode* node) {
        if (node && node->next) {
            node->value = node->next->value;
            node->next = node->next->next;
        }
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "node（题目给的待删指针）"},
    {"type": "fill", "color": "orange", "text": "即将覆盖其值的 node / 被跳过的后继"},
    {"type": "fill", "color": "green", "text": "最终保留在链表中的节点"},
]

GENERATOR_JS = r"""
const vals = input.vals.slice();
const delIdx = input.delIdx;
const frames = [];

const makeGraph = (arr, hiIdx, skippedIdx, finalMode) => {
  const nodes = [];
  const edges = [];
  const gap = arr.length <= 4 ? 112 : 92;
  const startX = 275 - ((arr.length - 1) * gap) / 2;
  arr.forEach((v, i) => {
    let cls = '';
    if (finalMode) cls = i === skippedIdx ? 'dim' : 'answer';
    else if (i === hiIdx) cls = 'compare';
    else if (i === skippedIdx) cls = 'warn';
    const badges = [];
    if (i === delIdx && !finalMode) badges.push({ text: 'node', color: 'blue' });
    if (i === skippedIdx) badges.push({ text: finalMode ? '已摘除' : 'next', color: 'orange' });
    nodes.push({ id: 'n' + i, x: startX + i * gap, y: 120, w: 56, h: 40, label: String(v), cls, badges });
  });
  for (let i = 0; i < arr.length - 1; i++) {
    if (finalMode && skippedIdx >= 0 && i === delIdx) {
      if (i + 2 < arr.length) edges.push({ from: 'n' + i, to: 'n' + (i + 2), color: 'green', width: 2.5 });
      continue;
    }
    if (finalMode && i === skippedIdx) continue;
    edges.push({ from: 'n' + i, to: 'n' + (i + 1), color: 'slate', width: 2 });
  }
  return { width: 550, height: 220, nodes, edges };
};

frames.push({
  graph: makeGraph(vals, -1, -1, false),
  line: 7,
  vars: { nodeIdx: delIdx, targetVal: vals[delIdx], hasNext: delIdx < vals.length - 1 ? 'true' : 'false' },
  caption: `目标：只拿到 node 指针（值为 ${vals[delIdx]}），没有前驱 prev`,
  title: `O(1) 删除非尾节点 ${vals[delIdx]}`,
  text: '没有 `head` 和前驱指针时，不能改前驱的 `next`。技巧是：**把后继的值搬过来，再把后继摘掉**。'
});

if (delIdx >= vals.length - 1) {
  frames.push({
    graph: makeGraph(vals, delIdx, -1, false),
    line: 8,
    vars: { 'node->next': 'nullptr', action: '不修改' },
    caption: '第 8 行条件 node && node->next 为假，本实现不处理尾节点',
    title: '边界：尾节点无法用覆盖法删除',
    text: '尾节点没有后继可复制，因此 `if (node && node->next)` 守卫跳过，避免解引用空指针。',
    tone: 'warn'
  });
  frames.push({
    graph: makeGraph(vals, -1, -1, true),
    line: 11,
    vars: { result: `[${vals.join('→')}]` },
    caption: '链表保持不变（生产/完整题意需前驱指针才能删尾节点）',
    title: '结束：守卫保护无崩溃',
    text: '原链表未改动，这也是“覆盖后继法”必须写明的前提限制。',
    tone: 'success'
  });
  return frames;
}

const afterCopy = vals.slice();
afterCopy[delIdx] = vals[delIdx + 1];
frames.push({
  graph: makeGraph(afterCopy, delIdx, delIdx + 1, false),
  line: 9,
  vars: { oldVal: vals[delIdx], copiedVal: vals[delIdx + 1] },
  caption: `第 9 行：把后继的值 ${vals[delIdx + 1]} 复制到 node（原值 ${vals[delIdx]} 被覆盖）`,
  title: `覆盖值：node->value = ${vals[delIdx + 1]}`,
  text: `现在下标 \`${delIdx}\` 和 \`${delIdx + 1}\` 都存着 \`${vals[delIdx + 1]}\`，接下来只需跳过后者。`
});

const resultArr = vals.slice(0, delIdx).concat(vals.slice(delIdx + 1));
frames.push({
  graph: makeGraph(afterCopy, -1, delIdx + 1, true),
  line: 10,
  vars: { before: `[${vals.join('→')}]`, after: `[${resultArr.join('→')}]` },
  caption: `第 10 行：node->next 指向下下个节点，逻辑链表变为 [${resultArr.join('→')}]`,
  title: `结束：摘除后继，效果等价于删除 ${vals[delIdx]}`,
  text: `全程只做了 1 次赋值和 1 次改链，时间 **O(1)**、空间 **O(1)**。注意被摘除节点的原地址在外部若仍被持有则已失效。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按“链表值 | 删除下标”输入，如：4 5 1 9 | 1');
const vals = parts[0].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (vals.length < 2 || vals.length > 6 || vals.some(x => !Number.isInteger(x))) {
  throw new Error('链表需包含 2~6 个整数');
}
const delIdx = Number(parts[1].trim());
if (!Number.isInteger(delIdx) || delIdx < 0 || delIdx >= vals.length) {
  throw new Error('删除下标需在 0 ~ ' + (vals.length - 1) + ' 之间');
}
return { vals, delIdx };
"""

SPEC = {
    "id": "OF18",
    "title": "OF18 O(1) 删除链表节点（覆盖后继法）",
    "code": CODE,
    "input_label": "选链表：",
    "custom_placeholder": "节点值 | 待删下标，如：4 5 1 9 | 1",
    "legend": LEGEND,
    "cases": [
        {"label": "删中间节点（5）", "input": {"vals": [4, 5, 1, 9], "delIdx": 1}, "customText": "4 5 1 9 | 1"},
        {"label": "删头节点（4）", "input": {"vals": [4, 5, 1, 9], "delIdx": 0}, "customText": "4 5 1 9 | 0"},
        {"label": "删倒数第二个（1）", "input": {"vals": [4, 5, 1, 9], "delIdx": 2}, "customText": "4 5 1 9 | 2"},
        {"label": "尾节点守卫（9）", "input": {"vals": [4, 5, 1, 9], "delIdx": 3}, "customText": "4 5 1 9 | 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
