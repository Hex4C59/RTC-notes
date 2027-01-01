# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF08.hpp 等价（拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
struct ParentNode {
    int value;
    ParentNode *left, *right, *parent;
};
class Solution {
public:
    ParentNode* nextNode(ParentNode* node) {
        if (!node) return nullptr;
        if (node->right) {
            node = node->right;
            while (node->left) node = node->left;
            return node;
        }
        while (node->parent && node == node->parent->right)
            node = node->parent;
        return node->parent;
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "cur（当前所在节点）"},
    {"type": "fill", "color": "orange", "text": "正在沿左链/parent 走过的路径"},
    {"type": "fill", "color": "green", "text": "最终找到的中序后继节点"},
]

GENERATOR_JS = r"""
// 固定演示树（含 parent 指针）：
//        4
//      /   \
//     2     6
//    / \   / \
//   1   3 5   7
const NODES = {
  4: { v: 4, l: 2, r: 6, p: null, x: 275, y: 70 },
  2: { v: 2, l: 1, r: 3, p: 4,    x: 165, y: 155 },
  6: { v: 6, l: 5, r: 7, p: 4,    x: 385, y: 155 },
  1: { v: 1, l: null, r: null, p: 2, x: 110, y: 240 },
  3: { v: 3, l: null, r: null, p: 2, x: 220, y: 240 },
  5: { v: 5, l: null, r: null, p: 6, x: 330, y: 240 },
  7: { v: 7, l: null, r: null, p: 6, x: 440, y: 240 },
};
const INORDER = [1, 2, 3, 4, 5, 6, 7];
const start = input.start;
const visited = [];
const frames = [];

const draw = (cur, ans, startId) => {
  const nodes = Object.values(NODES).map(n => {
    let cls = '';
    if (visited.includes(n.v)) cls = 'compare';
    if (n.v === cur) cls = 'active';
    if (n.v === ans) cls = 'answer';
    const badges = [];
    if (n.v === startId) badges.push({ text: '起点', color: 'purple' });
    if (n.v === cur && !ans) badges.push({ text: 'cur', color: 'blue' });
    if (n.v === ans) badges.push({ text: '后继', color: 'green' });
    return { id: 'n' + n.v, x: n.x, y: n.y, w: 50, h: 38, label: String(n.v), cls, badges };
  });
  const edges = [];
  Object.values(NODES).forEach(n => {
    if (n.l) edges.push({ from: 'n' + n.v, to: 'n' + n.l, color: 'slate', width: 1.8 });
    if (n.r) edges.push({ from: 'n' + n.v, to: 'n' + n.r, color: 'slate', width: 1.8 });
  });
  return { width: 550, height: 300, nodes, edges };
};

if (start === null) {
  frames.push({
    graph: draw(null, null, null),
    line: 8,
    vars: { node: 'nullptr', next: 'nullptr' },
    caption: '输入为空指针，直接返回 nullptr',
    title: '边界：node 为空',
    text: '第 8 行守卫直接拦截空节点，避免空指针解引用。'
  });
  frames.push({
    graph: draw(null, null, null),
    line: 8,
    vars: { result: 'nullptr' },
    caption: '返回 nullptr',
    title: '结束：无后继',
    text: '空节点没有中序后继。',
    tone: 'success'
  });
  return frames;
}

let cur = start;
visited.push(cur);
frames.push({
  graph: draw(cur, null, start),
  rows: [{ label: '中序', cells: INORDER.map(v => ({ v, cls: v === start ? 'active' : '' })) }],
  line: 7,
  vars: { start, hasRight: NODES[cur].r !== null ? 'true' : 'false' },
  caption: `中序序列为 [1,2,3,4,5,6,7]；查找节点 ${start} 的下一个节点`,
  title: `从节点 ${start} 开始查找后继`,
  text: '只分两种情况：① 有右子树 → 右子树的最左节点；② 无右子树 → 沿 parent 上爬直到“当前节点是父亲的左孩子”。'
});

if (NODES[cur].r !== null) {
  cur = NODES[cur].r;
  visited.push(cur);
  frames.push({
    graph: draw(cur, null, start),
    rows: [{ label: '中序', cells: INORDER.map(v => ({ v, cls: v === cur ? 'compare' : (v === start ? 'dim' : '') })) }],
    lines: [9, 10],
    vars: { branch: '有右子树', cur },
    caption: `${start} 有右孩子，先进入 right=${cur}`,
    title: `情况 1：进入右子树 ${cur}`,
    text: '有右子树时，下一个被中序访问的一定是右子树里最左边的节点。'
  });
  while (NODES[cur].l !== null) {
    cur = NODES[cur].l;
    visited.push(cur);
    frames.push({
      graph: draw(cur, null, start),
      rows: [{ label: '中序', cells: INORDER.map(v => ({ v, cls: v === cur ? 'compare' : (v === start ? 'dim' : '') })) }],
      line: 11,
      vars: { cur, hasLeft: NODES[cur].l !== null ? 'true' : 'false' },
      caption: `继续向左走到 ${cur}`,
      title: `沿 left 指针走到 ${cur}`,
      text: `只要 \`node->left\` 非空就一直往左走。`
    });
  }
  frames.push({
    graph: draw(null, cur, start),
    rows: [{ label: '中序', cells: INORDER.map(v => ({ v, cls: v === cur ? 'answer' : (v === start ? 'dim' : '') })) }],
    line: 12,
    vars: { start, next: cur },
    caption: `已无左孩子，返回中序后继 ${cur}`,
    title: `结束：${start} 的后继是 ${cur}`,
    text: `节点 \`${cur}\` 是 \`${start}\` 右子树中最靠左的节点，正好紧跟在 \`${start}\` 之后访问。`,
    tone: 'success'
  });
} else {
  while (NODES[cur].p !== null && NODES[NODES[cur].p].r === cur) {
    const nxt = NODES[cur].p;
    frames.push({
      graph: draw(cur, null, start),
      rows: [{ label: '中序', cells: INORDER.map(v => ({ v, cls: v === cur ? 'compare' : (v === start ? 'dim' : '') })) }],
      lines: [14, 15],
      vars: { cur, parent: nxt, relation: '右孩子' },
      caption: `${cur} 是父亲 ${nxt} 的右孩子（${nxt} 早已访问），继续上爬`,
      title: `上爬：${cur} → parent ${nxt}`,
      text: `因为 \`node == node->parent->right\`，说明父亲 \`${nxt}\` 的左子树和根都已经遍历完了，必须再往上找。`
    });
    cur = nxt;
    visited.push(cur);
  }
  const ans = NODES[cur].p;
  frames.push({
    graph: draw(null, ans, start),
    rows: [{ label: '中序', cells: INORDER.map(v => ({ v, cls: v === ans ? 'answer' : (v === start ? 'dim' : '') })) }],
    line: 16,
    vars: { start, stoppedAt: cur, next: ans === null ? 'nullptr' : ans },
    caption: ans === null ? `爬到根节点 ${cur}（已无 parent），返回 nullptr` : `${cur} 是父亲 ${ans} 的左孩子，返回 ${ans}`,
    title: ans === null ? `结束：${start} 是最右节点，无后继` : `结束：${start} 的后继是 ${ans}`,
    text: ans === null
      ? `节点 \`${start}\` 位于整棵树的最右下角，中序序列中它已经是最后一个节点，返回 \`nullptr\`。`
      : `\`${cur}\` 是父亲 \`${ans}\` 的左孩子，接下来中序就会立刻访问父亲 \`${ans}\`。`,
    tone: 'success'
  });
}
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim().toLowerCase();
if (t === 'null' || t === '空' || t === 'none') return { start: null };
const v = Number(t);
if (!Number.isInteger(v) || v < 1 || v > 7) throw new Error('固定演示树节点为 1~7，请输入 1~7 的整数或 null');
return { start: v };
"""

SPEC = {
    "id": "OF08",
    "title": "OF08 二叉树中序遍历的下一个节点（含 parent）",
    "code": CODE,
    "input_label": "选起点：",
    "custom_placeholder": "输入演示树节点编号 1~7 或 null，如：3",
    "legend": LEGEND,
    "cases": [
        {"label": "有右子树（4 → 5）", "input": {"start": 4}, "customText": "4"},
        {"label": "右孩子上爬（3 → 4）", "input": {"start": 3}, "customText": "3"},
        {"label": "左孩子直返父（1 → 2）", "input": {"start": 1}, "customText": "1"},
        {"label": "最末节点（7 → null）", "input": {"start": 7}, "customText": "7"},
        {"label": "空节点边界（null）", "input": {"start": None}, "customText": "null"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
