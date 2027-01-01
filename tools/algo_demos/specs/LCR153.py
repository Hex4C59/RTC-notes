from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR153.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "当前 DFS 访问节点"},
    {"type": "fill", "color": "orange", "text": "当前回溯路径 path 上的节点"},
    {"type": "fill", "color": "green", "text": "叶子且 remaining == 0（命中答案）"},
]

GENERATOR_JS = r"""
// 固定演示树：
//        5
//       / \
//      4   8
//     /   / \
//    11  13  4
//   /  \      \
//  7    2      1
const TREE = {
  n0: { v: 5, l: 'n1', r: 'n2', x: 275, y: 52 },
  n1: { v: 4, l: 'n3', r: null, x: 155, y: 122 },
  n2: { v: 8, l: 'n4', r: 'n5', x: 395, y: 122 },
  n3: { v: 11, l: 'n6', r: 'n7', x: 105, y: 194 },
  n4: { v: 13, l: null, r: null, x: 340, y: 194 },
  n5: { v: 4, l: null, r: 'n8', x: 455, y: 194 },
  n6: { v: 7, l: null, r: null, x: 60, y: 266 },
  n7: { v: 2, l: null, r: null, x: 150, y: 266 },
  n8: { v: 1, l: null, r: null, x: 495, y: 266 },
};
const target = input.target;
const frames = [];
const path = [];
const pathIds = [];
const answers = [];
const hitIds = new Set();

const draw = (curId) => {
  const nodes = Object.entries(TREE).map(([id, n]) => {
    let cls = '';
    if (pathIds.includes(id)) cls = 'compare';
    if (hitIds.has(id) && pathIds.includes(id)) cls = 'answer';
    if (id === curId) cls = hitIds.has(id) ? 'answer' : 'active';
    return {
      id, x: n.x, y: n.y, w: 42, h: 32, label: String(n.v), cls,
      badges: id === curId ? [{ text: 'visit', color: 'blue' }] : []
    };
  });
  const edges = [];
  Object.entries(TREE).forEach(([id, n]) => {
    const onPath = pathIds.includes(id);
    if (n.l) edges.push({ from: id, to: n.l, color: onPath && pathIds.includes(n.l) ? 'orange' : 'slate', width: onPath && pathIds.includes(n.l) ? 2.5 : 1.6 });
    if (n.r) edges.push({ from: id, to: n.r, color: onPath && pathIds.includes(n.r) ? 'orange' : 'slate', width: onPath && pathIds.includes(n.r) ? 2.5 : 1.6 });
  });
  return { width: 550, height: 308, nodes, edges };
};

const makeRows = () => [
  { label: 'path', cells: path.map(v => ({ v, cls: 'compare' })), pointers: [] },
  { label: 'answers', cells: answers.map(a => ({ v: `[${a.join(',')}]`, cls: 'answer' })), pointers: [] }
];

frames.push({
  graph: draw(null),
  rows: makeRows(),
  line: 24,
  vars: { target, remaining: target },
  caption: `从根 5 出发，找所有“根 → 叶子”节点之和等于 ${target} 的路径`,
  title: `开始回溯搜索 target = ${target}`,
  text: '进入节点时压入 `path` 并扣减 `remaining`；仅在**叶子节点**判断 `remaining == 0`；离开节点时必须 `path.pop_back()` 回溯。'
});

function visit(id, rem) {
  if (!id) return;
  const n = TREE[id];
  path.push(n.v);
  pathIds.push(id);
  rem -= n.v;
  const isLeaf = !n.l && !n.r;
  if (isLeaf && rem === 0) {
    answers.push(path.slice());
    hitIds.add(id);
    frames.push({
      graph: draw(id),
      rows: makeRows(),
      line: 11,
      vars: { node: n.v, remaining: rem, hit: `[${path.join(',')}]` },
      caption: `叶子节点 ${n.v} 且 remaining == 0，收录路径 [${path.join(' → ')}]`,
      title: `命中路径 [${path.join(' → ')}]`,
      text: `满足从根到叶子且总和恰好等于 \`${target}\`，加入 \`answers\`。`,
      tone: 'success'
    });
  } else {
    frames.push({
      graph: draw(id),
      rows: makeRows(),
      lines: isLeaf ? [8, 9, 10] : [8, 9, 13],
      vars: { node: n.v, remaining: rem, isLeaf: isLeaf ? '是' : '否' },
      caption: isLeaf
        ? `到达叶子 ${n.v}，remaining = ${rem} ≠ 0，不收集`
        : `访问 ${n.v}，压入 path=[${path.join(',')}]，剩余目标 remaining = ${rem}`,
      title: isLeaf ? `叶子 ${n.v} 未命中（剩 ${rem}）` : `前进到节点 ${n.v}`,
      text: isLeaf ? '准备回溯弹出叶子节点。' : '继续递归检查左右子树。'
    });
  }
  if (!isLeaf) {
    visit(n.l, rem);
    visit(n.r, rem);
  }
  path.pop();
  pathIds.pop();
}

visit('n0', target);

frames.push({
  graph: draw(null),
  rows: makeRows(),
  line: 25,
  vars: { found: answers.length, target },
  caption: `搜索完成：共找到 ${answers.length} 条和为 ${target} 的根到叶路径`,
  title: `结束：共 ${answers.length} 条路径`,
  text: answers.length ? `答案：\`${JSON.stringify(answers)}\`。` : `没有任何根到叶子路径之和等于 \`${target}\`。`,
  tone: answers.length ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const t = Number(String(text).trim());
if (!Number.isInteger(t) || t < -20 || t > 50) throw new Error('固定演示树建议输入 target ∈ [-20, 50]，如：22 或 18');
return { target: t };
"""

SPEC = {
    "id": "LCR153",
    "title": "LCR153 二叉树中和为目标值的路径（DFS 回溯）",
    "code": CODE,
    "input_label": "选目标和：",
    "custom_placeholder": "输入 target 整数（演示树推荐 22 / 18 / 27），如：22",
    "legend": LEGEND,
    "cases": [
        {"label": "命中 1 条（target=22）", "input": {"target": 22}, "customText": "22"},
        {"label": "命中 1 条（target=18）", "input": {"target": 18}, "customText": "18"},
        {"label": "命中 1 条（target=26）", "input": {"target": 26}, "customText": "26"},
        {"label": "无解边界（target=10）", "input": {"target": 10}, "customText": "10"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
