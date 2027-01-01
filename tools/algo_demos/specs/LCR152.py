from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR152.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "it（从右向左倒序扫描指针）"},
    {"type": "fill", "color": "orange", "text": "ancestors（单调递增栈，栈顶在右侧）"},
    {"type": "fill", "color": "rose", "text": "违反 upper 上界（value ≥ upper）"},
    {"type": "fill", "color": "green", "text": "已校验合法的节点"},
]

GENERATOR_JS = r"""
const post = input.postorder.slice();
const n = post.length;
const frames = [];
const ancestors = [];
let upper = null;

const makeRows = (idx, badIdx) => [
  {
    label: 'postorder',
    cells: post.map((v, i) => ({
      v,
      cls: i === badIdx ? 'warn' : (i === idx ? 'active' : (i > idx && idx >= 0 ? 'answer' : ''))
    })),
    pointers: idx >= 0 && idx < n ? [{ idx, label: '倒序扫', pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'ancestors',
    cells: ancestors.map((v, i) => ({ v, cls: i === ancestors.length - 1 ? 'compare' : '' })),
    pointers: ancestors.length ? [{ idx: ancestors.length - 1, label: 'top', pos: 'bottom', color: 'orange' }] : []
  }
];

frames.push({
  rows: makeRows(n ? n - 1 : -1, -1),
  lines: [8, 9],
  vars: { upper: '+∞ (无)', stackSize: 0 },
  caption: '后序序列倒过来读就是“根 → 右 → 左”；单调递增栈维护当前路径的祖先，upper 记录已进入左子树时的上界',
  title: `倒序验证 [${post.join(', ')}]`,
  text: '只要出现 `value < ancestors.top()`，说明我们向左拐进了某个祖先的左子树；持续弹栈找到最小的大于 `value` 的祖先作为新上界 `upper`。'
});

let failed = false;
for (let i = n - 1; i >= 0; i--) {
  const val = post[i];
  if (upper !== null && val >= upper) {
    frames.push({
      rows: makeRows(i, i),
      line: 12,
      vars: { value: val, upper, result: 'false' },
      caption: `冲突：value(${val}) ≥ upper(${upper})，违反 BST 左子树全部小于父节点的约束`,
      title: `验证失败：${val} ≥ ${upper}`,
      text: `当前处于上界为 \`${upper}\` 的左子树中，不允许出现大于等于 \`${upper}\` 的节点，立即返回 \`false\`。`,
      tone: 'warn'
    });
    failed = true;
    break;
  }
  const popped = [];
  while (ancestors.length && val < ancestors[ancestors.length - 1]) {
    const p = ancestors.pop();
    upper = p;
    popped.push(p);
  }
  ancestors.push(val);
  frames.push({
    rows: makeRows(i, -1),
    lines: popped.length ? [14, 15, 17] : [17],
    vars: { value: val, popped: popped.length ? popped.join(',') : '无', upper: upper === null ? '+∞' : upper },
    caption: popped.length
      ? `${val} 小于栈顶，弹出 [${popped.join(',')}]，上界 upper 更新为 ${upper}，再将 ${val} 压栈`
      : `${val} 大于栈顶（或栈空），视为当前节点右孩子，直接压栈`,
    title: popped.length ? `向左拐：更新 upper = ${upper}` : `向右走：压入 ${val}`,
    text: popped.length
      ? `后续所有节点都必须严格小于 \`${upper}\`。`
      : `\`ancestors\` 维持单调递增，当前栈顶为 \`${val}\`。`
  });
}

if (!failed) {
  frames.push({
    rows: makeRows(-1, -1),
    line: 19,
    vars: { upper: upper === null ? '+∞' : upper, result: 'true' },
    caption: '倒序遍历全部通过，没有违反 BST 上界约束，返回 true',
    title: '结束：是合法 BST 后序序列',
    text: '每个节点最多入栈出栈各 1 次，时间 **O(n)**、空间 **O(n)**。',
    tone: 'success'
  });
}
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw) return { postorder: [] };
const postorder = raw.split(/[\s,，]+/).filter(Boolean).map(Number);
if (postorder.length > 9 || postorder.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 0~9 个整数（空格或逗号分隔），如：4 6 5 9 8');
}
return { postorder };
"""

SPEC = {
    "id": "LCR152",
    "title": "LCR152 验证二叉搜索树的后序遍历序列（倒序单调栈）",
    "code": CODE,
    "input_label": "选序列：",
    "custom_placeholder": "后序整数序列（0~9 个），如：4 6 5 9 8",
    "legend": LEGEND,
    "cases": [
        {"label": "合法 [4,6,5,9,8]", "input": {"postorder": [4, 6, 5, 9, 8]}, "customText": "4 6 5 9 8"},
        {"label": "非法 [4,9,6,5,8]", "input": {"postorder": [4, 9, 6, 5, 8]}, "customText": "4 9 6 5 8"},
        {"label": "单节点 [5]", "input": {"postorder": [5]}, "customText": "5"},
        {"label": "空序列 []", "input": {"postorder": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
