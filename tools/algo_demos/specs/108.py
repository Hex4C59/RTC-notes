# -*- coding: utf-8 -*-
"""力扣 108 将有序数组转换为二叉搜索树 —— 动画 spec（第 18 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SUBMIT = (ROOT / "labs/algorithms/leetcode-cpp/submit/108.hpp").read_text(encoding="utf-8").strip()
CODE_MAIN = SUBMIT

# 笔记复盘错法：右半段写成 build(values, middle, end)，与左半段 [begin, middle) 不再对称缩小 → 死递归
CODE_BUGGY = CODE_MAIN.replace(
    "node->right = build(values, middle + 1, end);",
    "node->right = build(values, middle, end);",
    1,
)
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底节点：刚 new 出来的根 values[middle]；节点副标是本层负责的区间 [begin, end)"},
    {"type": "fill", "color": "green", "text": "绿底节点：左右子树都已接好、已经交回给父节点的子树"},
    {"type": "fill", "color": "orange", "text": "橙底节点：还在调用栈里等左右孩子返回的祖先；下方 nums 蓝框是当前正在处理的区间"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底节点 / 红框格：错法把右半段写成 [middle, end)，单元素区间的右段永远等于自己"},
    {"type": "fill", "color": "orange", "text": "橙底节点：还在栈里等待返回的祖先；真实 C++ 程序会在这条右孩子链上无限递归直到栈溢出"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const vals = (input.nums || []).slice();
const n = vals.length;
const frames = [];
const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
let created = 0;
const nameOf = {};
const mkNode = () => { const id = String(created++); nameOf[id] = LETTERS[Number(id)] || ('N' + id); return id; };

const tree = { rootId: null, nodes: {} };
const ROW_H = 92, TOP_Y = 58;

const layout = () => {
  const pos = {}, rank = {};
  let counter = 0;
  (function walk(id, d) {
    if (!id || !tree.nodes[id]) return;
    walk(tree.nodes[id].left, d + 1);
    rank[id] = counter++; pos[id] = { rank: rank[id], d };
    walk(tree.nodes[id].right, d + 1);
  })(tree.rootId, 1);
  const m = counter;
  const W = Math.max(560, m <= 1 ? 560 : 120 + (m - 1) * 82);
  const out = {};
  Object.keys(pos).forEach(id => {
    out[id] = { x: m <= 1 ? W / 2 : 60 + pos[id].rank * ((W - 120) / (m - 1)), y: TOP_Y + (pos[id].d - 1) * ROW_H };
  });
  let maxD = 1;
  Object.values(pos).forEach(p => { if (p.d > maxD) maxD = p.d; });
  return { out, W, maxD, m };
};

const draw = (opt) => {
  const { activeId = null, warnId = null } = opt || {};
  const g = layout();
  const waiting = {};
  stack.forEach(f => { if (f.id) waiting[f.id] = true; });
  const nodes = [], edges = [];
  Object.keys(tree.nodes).forEach(id => {
    const nd = tree.nodes[id];
    if (!nd) return;
    let cls = 'answer';
    if (waiting[id]) cls = 'compare';
    if (id === activeId) cls = 'active';
    if (id === warnId) cls = 'warn';
    nodes.push({ id, x: g.out[id].x, y: g.out[id].y, w: 52, h: 40, label: String(nd.v), sub: `[${nd.b[0]},${nd.b[1]})`, cls, badges: [] });
    if (nd.left) edges.push({ from: id, to: nd.left, color: 'slate', width: 1.9 });
    if (nd.right) edges.push({ from: id, to: nd.right, color: 'slate', width: 1.9 });
  });
  if (!nodes.length) nodes.push({ id: 'empty', x: g.W / 2, y: 84, w: 210, h: 40, label: '空树：还没有节点', cls: 'placeholder', badges: [] });
  return { width: g.W, height: TOP_Y + (g.maxD - 1) * ROW_H + 46, nodes, edges };
};

const strip = (opt) => {
  const { begin = -1, end = -1, warn = null } = opt || {};
  const cells = vals.map((v, i) => {
    let cls = '';
    if (warn && i >= warn[0] && i < warn[1]) cls = 'warn';
    else if (begin >= 0 && i >= begin && i < end) cls = 'written';
    return { v, cls };
  });
  const boxes = [];
  if (begin >= 0 && end > begin) boxes.push({ from: begin, to: end - 1, color: 'blue' });
  if (warn && warn[1] > warn[0]) boxes.push({ from: warn[0], to: warn[1] - 1, color: 'rose', label: '右段不缩小' });
  return [{ label: 'nums', cells, pointers: [], boxes }];
};

const pushF = (lines, opts) => { frames.push(Object.assign({ lines }, opts)); };
const RIGHT_START = (m) => (buggy ? m : m + 1);

const stack = [{ b: 0, e: n, phase: 'enter', parent: null, side: null, depth: 1 }];
const doneIds = [];
let hitStop = false;

pushF([15, 16], {
  graph: draw({}),
  rows: strip({ begin: 0, end: n }),
  vars: { n, 目标: '中序等于 nums，每处左右子树高度差 ≤ 1' },
  caption: `sortedArrayToBST 调用 build(nums, 0, ${n})：整段数组是自己负责的 [begin, end)`,
  title: `把整段区间 [0, ${n}) 交给 build`,
  text: 'nums 严格递增，取中点做根：左段全部更小、右段全部更大，两段长度至多差 1。对左右两段重复同样做法，每处高度差自然 ≤ 1。',
  tone: 'info'
});

const popAndAdvance = (fr) => {
  stack.pop();
  if (stack.length) {
    const pf = stack[stack.length - 1];
    pf.phase = fr.side === 'L' ? 'goRight' : 'finish';
  }
};

let guard = 0;
while (stack.length && guard++ < 3000) {
  const fr = stack[stack.length - 1];
  if (fr.phase === 'enter') {
    if (fr.b >= fr.e) {
      pushF([6], {
        graph: draw({}),
        rows: strip({}),
        vars: { 区间: `[${fr.b}, ${fr.e})`, 动作: 'begin >= end → return nullptr' },
        caption: `build(${fr.b}, ${fr.e}) 是空区间，第 6 行返回 nullptr` + (fr.parent ? `，${nameOf[fr.parent]} 的${fr.side === 'L' ? '左' : '右'}孩子留空` : ''),
        title: `空区间 [${fr.b}, ${fr.e}) → 返回 nullptr`,
        text: '空段不建节点，也不消耗任何数组元素。每段长度不停减半，终会走到 begin >= end。',
        tone: 'info'
      });
      popAndAdvance(fr);
      continue;
    }
    const m = fr.b + Math.floor((fr.e - fr.b) / 2);
    const v = vals[m];
    const id = mkNode();
    fr.m = m; fr.v = v; fr.id = id;
    tree.nodes[id] = { v, left: null, right: null, b: [fr.b, fr.e], m };
    if (fr.parent === null) { tree.rootId = id; }
    else if (fr.side === 'L') tree.nodes[fr.parent].left = id;
    else tree.nodes[fr.parent].right = id;

    if (buggy && fr.e - fr.b === 1) {
      pushF([6, 7, 8, 9, 10], {
        graph: draw({ activeId: id, warnId: id }),
        rows: strip({ warn: [fr.b, fr.e] }),
        vars: { begin: fr.b, end: fr.e, middle: m, 左段: `[${fr.b}, ${m}) 空`, 右段错法: `[${m}, ${fr.e}) 就是本层` },
        caption: `第 ${fr.depth} 层 build(${fr.b}, ${fr.e})：middle = ${m}，左段 [${fr.b}, ${m}) 为空，但右段 build(values, ${m}, ${fr.e}) 还是 [${fr.b}, ${fr.e}) · 答案JSON：null`,
        title: `单元素区间 [${fr.b}, ${fr.e})：右段 [${m}, ${fr.e}) 与本层完全相同 → 无限递归`,
        text: `左段 [${fr.b}, ${fr.b}) 能返回 nullptr，但第 10 行对右段调用 build(values, ${m}, ${fr.e})，起点 middle 没有 +1：${m} 就等于 ${fr.b}，子问题和本层一模一样。真实 C++ 程序会沿右孩子链反复 new TreeNode(${v})，直到调用栈耗尽（栈溢出）崩溃，永远交不回任何树。`,
        tone: 'warn'
      });
      hitStop = true;
      break;
    }

    pushF([6, 7, 8, 9, 10], {
      graph: draw({ activeId: id }),
      rows: strip({ begin: fr.b, end: fr.e }),
      vars: { begin: fr.b, end: fr.e, middle: m, 新根: `${nameOf[id]} = values[${m}] = ${v}`, 左段: `[${fr.b}, ${m})`, 右段: `[${RIGHT_START(m)}, ${fr.e})` },
      caption: `区间 [${fr.b}, ${fr.e})：middle = ${fr.b} + (${fr.e}−${fr.b})/2 = ${m}；新建 ${nameOf[id]} = ${v}${fr.parent === null ? ' 作为根' : `，挂在 ${nameOf[fr.parent]} 的${fr.side === 'L' ? '左' : '右'}边`}；左段 [${fr.b}, ${m})，右段 [${RIGHT_START(m)}, ${fr.e})`,
      title: `新建 ${nameOf[id]} = values[${m}] = ${v}（左段 ${m - fr.b} 个，右段${buggy ? '错法算 ' + (fr.e - m) : ' ' + (fr.e - m - 1)} 个）`,
      text: `中点把区间分成左段 [${fr.b}, ${m}) 和右段 [${RIGHT_START(m)}, ${fr.e})。` + (buggy ? '错法右段起点写成了 middle，没有 +1，已经做根的这个数又被分进右段。' : '右段从 middle + 1 开始，因为 values[middle] 已经做成根了。'),
      tone: buggy ? 'warn' : 'info'
    });
    fr.phase = 'left';
    stack.push({ b: fr.b, e: m, phase: 'enter', parent: id, side: 'L', depth: fr.depth + 1 });
    continue;
  }
  if (fr.phase === 'goRight') {
    pushF([9, 10], {
      graph: draw({ activeId: fr.id }),
      rows: strip({ begin: RIGHT_START(fr.m), end: fr.e }),
      vars: { 已接左孩子: `${nameOf[fr.id]}->left`, 接下来: `右段 [${RIGHT_START(fr.m)}, ${fr.e})` },
      caption: `左段 [${fr.b}, ${fr.m}) 已返回并接到 ${nameOf[fr.id]}->left；第 10 行建右段 [${RIGHT_START(fr.m)}, ${fr.e})`,
      title: `${nameOf[fr.id]} 的左孩子接好了，接着处理右段 [${RIGHT_START(fr.m)}, ${fr.e})`,
      text: buggy
        ? `正确应传 [${fr.m + 1}, ${fr.e})。错法传 [${fr.m}, ${fr.e})：values[${fr.m}] = ${fr.v} 已经是 ${nameOf[fr.id]} 了，却又划给右孩子。`
        : `右段起点 middle + 1 = ${fr.m + 1}：位置 ${fr.m} 已经建成节点 ${nameOf[fr.id]}，不能再分给右孩子。`,
      tone: buggy ? 'warn' : 'info'
    });
    fr.phase = 'right';
    stack.push({ b: RIGHT_START(fr.m), e: fr.e, phase: 'enter', parent: fr.id, side: 'R', depth: fr.depth + 1 });
    continue;
  }
  if (fr.phase === 'finish') {
    const id = fr.id;
    pushF([10, 11], {
      graph: draw({}),
      rows: strip({}),
      vars: { 交回子树: `${nameOf[id]}(${fr.v})`, 区间: `[${fr.b}, ${fr.e})`, 剩余栈深: stack.length - 1 },
      caption: `build(${fr.b}, ${fr.e}) 建完，第 11 行返回根 ${nameOf[id]}（值 ${fr.v}）` + (stack.length > 1 ? `，由上层接到 ${nameOf[fr.parent]} 的${fr.side === 'L' ? '左' : '右'}边` : '，这就是整棵树的根'),
      title: `${nameOf[id]} 的左右孩子都已接好，把子树交回${stack.length > 1 ? ' ' + nameOf[fr.parent] : '调用方'}`,
      text: '递归返回只交回本子树的根地址。每个区间只 new 一个节点，左段用 [begin, middle)，右段用 [middle + 1, end)，下标绝不重叠。',
      tone: 'info'
    });
    doneIds.push(id);
    popAndAdvance(fr);
    continue;
  }
  /* 兜底：不应到达 */
  popAndAdvance(fr);
}

if (hitStop) return frames;

/* ---------- 末帧：独立中序遍历 + 平衡校验 ---------- */
const builtInorder = [];
(function walk(id) { if (!id || !tree.nodes[id]) return; walk(tree.nodes[id].left); builtInorder.push(tree.nodes[id].v); walk(tree.nodes[id].right); })(tree.rootId);
const allIds = Object.keys(tree.nodes);
const heightOf = (id) => id && tree.nodes[id] ? 1 + Math.max(heightOf(tree.nodes[id].left), heightOf(tree.nodes[id].right)) : 0;
const balanced = (function chk(id) {
  if (!id || !tree.nodes[id]) return true;
  return Math.abs(heightOf(tree.nodes[id].left) - heightOf(tree.nodes[id].right)) <= 1 && chk(tree.nodes[id].left) && chk(tree.nodes[id].right);
})(tree.rootId);
const hRoot = heightOf(tree.rootId);
pushF([11, 16], {
  graph: draw({}),
  rows: [{ label: '中序', cells: builtInorder.map(v => ({ v, cls: 'answer' })) }],
  vars: { 中序: builtInorder.join(' '), 与nums一致: JSON.stringify(builtInorder) === JSON.stringify(vals) ? '一致' : '不一致', 节点数: allIds.length, 树高: hRoot, 每处平衡: balanced ? '是' : '否' },
  caption: `sortedArrayToBST 返回根 ${nameOf[tree.rootId]}（值 ${tree.nodes[tree.rootId].v}）：中序 ${builtInorder.join(' ')} 与 nums 相同，树高 ${hRoot} · 答案JSON：${JSON.stringify(builtInorder)}`,
  title: `完成：中序 ${builtInorder.join(' ')}，树高 ${hRoot}，每处左右高度差 ≤ 1`,
  text: `题目接受任何合法外形：这里取向下取整的中点，偶数长度时左边少一个（如 [0, 1, 2, 3] 选 1 做根）。验收只看两条：中序等于原数组、每个节点左右子树高度差 ≤ 1。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const t = String(text || '').trim();
if (!t) throw new Error('请输入严格递增的整数数组，如 -10 -3 0 5 9');
if (t === '[]') throw new Error('数组不能为空（1 <= nums.length）');
const raw = (t.startsWith('[') && t.endsWith(']')) ? t.slice(1, -1).trim() : t;
if (!raw) throw new Error('数组不能为空（1 <= nums.length）');
const toks = raw.split(/[\s,，]+/).filter(Boolean);
if (toks.length > 15) throw new Error('动画最多演示 15 个数');
const nums = toks.map(tok => {
  if (!/^-?\d+$/.test(tok)) throw new Error('无法识别的项：' + tok + '（只收整数）');
  const v = Number(tok);
  if (!Number.isSafeInteger(v) || v < -9999 || v > 9999) throw new Error('数值需在 -9999 ~ 9999 之间');
  return v;
});
for (let i = 1; i < nums.length; i++) {
  if (nums[i] <= nums[i - 1]) throw new Error('108 要求严格递增（每个值互不相同且升序）：' + nums[i - 1] + ' 后面出现了 ' + nums[i]);
}
return { nums };
"""

SPEC = {
    "id": "108",
    "title": "力扣 108 将有序数组转换为二叉搜索树（取中点建根、递归左右段）",
    "input_label": "选数组：",
    "custom_placeholder": "自定义：严格递增整数，空格/逗号分隔，如 -10 -3 0 5 9（最多 15 个）",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：右段 build(values, middle + 1, end)", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：右段写成 build(values, middle, end) → 死递归", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记例 [-10,-3,0,5,9]（正 中序同数组 / 错 栈溢出）", "input": {"nums": [-10, -3, 0, 5, 9]}, "customText": "-10 -3 0 5 9"},
        {"label": "题面 [1,2,3]（正 中序1 2 3 / 错 栈溢出）", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "偶数个 [-2,1,4,8]（正 左中点1做根 / 错 栈溢出）", "input": {"nums": [-2, 1, 4, 8]}, "customText": "-2 1 4 8"},
        {"label": "单元素 [7]（正 根7 / 错 第1步就死递归）", "input": {"nums": [7]}, "customText": "7"},
        {"label": "两元素 [0,1]（正 根0右1 / 错 右链死递归）", "input": {"nums": [0, 1]}, "customText": "0 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
