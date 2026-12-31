import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/101.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <queue>\n#include <utility>\n\nclass Solution {\n    bool mirror(TreeNode* a, TreeNode* b) {\n        if (a == nullptr || b == nullptr) return a == b;\n        if (a->val != b->val) return false;\n        if (!mirror(a->left, b->left)) return false;\n        return mirror(a->right, b->right);\n    }\n\npublic:\n    bool isSymmetric(TreeNode* root) {\n        return root == nullptr || mirror(root->left, root->right);\n    }\n    bool iterative(TreeNode* root) {\n        if (root == nullptr) return true;\n        std::queue<std::pair<TreeNode*, TreeNode*>> pending;\n        pending.emplace(root->left, root->right);\n        while (!pending.empty()) {\n            auto [a, b] = pending.front();\n            pending.pop();\n            if (a == nullptr && b == nullptr) continue;\n            if (a == nullptr || b == nullptr || a->val != b->val) return false;\n            pending.emplace(a->left, b->right);\n            pending.emplace(a->right, b->left);\n        }\n        return true;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'badge', 'color': 'blue', 'text': '蓝底带 a 徽章：镜像函数参数 a（来自左子树一侧）'}, {'type': 'badge', 'color': 'orange', 'text': '橙底带 b 徽章：镜像函数参数 b（来自右子树一侧）'}, {'type': 'badge', 'color': 'purple', 'text': '紫虚线弧线：当前配对的 a 与 b；绿底 = 已确认镜像匹配'}]

LEGEND_BUGGY = [{'type': 'fill', 'color': 'rose', 'text': '红底节点：导致不对称判断失败的参数对'}, {'type': 'badge', 'color': 'orange', 'text': '错法 L8/L9 左对左、右对右：内侧偏移能被查出一部分，但外侧错位会漏判'}]

GENERATOR_JS = r"""
const LETTERS_T = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const buggy = modeKey === 'buggy';
const rawVals = (input.vals || []).slice();
while (rawVals.length && rawVals[rawVals.length - 1] === null) rawVals.pop();
const vals = rawVals;
const valOf = {}, left0 = {}, right0 = {}, poolIds = [], poolIdx = {}, nameOf = {};
const makeNode = v => {
  const id = 't' + poolIds.length;
  poolIds.push(id); poolIdx[id] = poolIds.length - 1;
  nameOf[id] = LETTERS_T[poolIds.length - 1];
  valOf[id] = v; left0[id] = null; right0[id] = null;
  return id;
};
const root0 = (vals.length && vals[0] !== null && vals[0] !== undefined) ? makeNode(vals[0]) : null;
(function buildCompact() {
  if (!root0) return;
  const q = [root0];
  let qi = 0, i = 1;
  while (qi < q.length && i < vals.length) {
    const u = q[qi++];
    if (i < vals.length) { const v = vals[i++]; if (v !== null && v !== undefined) { left0[u] = makeNode(v); q.push(left0[u]); } }
    if (i < vals.length) { const v = vals[i++]; if (v !== null && v !== undefined) { right0[u] = makeNode(v); q.push(right0[u]); } }
  }
})();
const inRank = {}, depthOf = {};
(function fillD(u, d) { if (!u) return; depthOf[u] = d; fillD(left0[u], d + 1); fillD(right0[u], d + 1); })(root0, 0);
(function assignRanks() {
  const order = [];
  (function walk(u) { if (!u) return; walk(left0[u]); order.push(u); walk(right0[u]); })(root0);
  order.forEach((id, i) => { inRank[id] = i; });
})();
const emptyGraph = () => ({
  width: 560, height: 172,
  nodes: [{ id: 'emptyTree', x: 280, y: 84, w: 196, h: 42, label: '空树 root = nullptr', cls: 'placeholder', badges: [] }],
  edges: []
});
const fmtVal = id => id === null || id === undefined ? '空' : (nameOf[id] + '(' + valOf[id] + ')');
const truncDiv = (s, w) => { const q = Math.abs(s) / Math.abs(w); const iq = Math.floor(q); return (s < 0) !== (w < 0) ? -iq : iq; };
const fmtDoublesArr = arr => arr.map(v => {
  let s = v.toFixed(6).replace(/(\.\d*?[1-9])0+$/, '$1').replace(/\.0+$/, '');
  return s === '-0' ? '0' : s;
});
const treePos = (() => {
  const m = poolIds.length;
  const dx = m <= 1 ? 84 : Math.min(84, Math.max(48, Math.floor(460 / (m - 1))));
  const pos = {};
  poolIds.forEach(id => { pos[id] = { x: 275 + (inRank[id] - (m - 1) / 2) * dx, y: 78 + depthOf[id] * 90 }; });
  const maxD = poolIds.reduce((mx, id) => Math.max(mx, depthOf[id]), 0);
  return { pos, width: 560, bottomY: 78 + maxD * 90 };
})();
const treeEdges = (color = 'slate', width = 1.8) => {
  const edges = [];
  poolIds.forEach(u => {
    if (left0[u]) edges.push({ from: u, to: left0[u], color, width, label: '' });
    if (right0[u]) edges.push({ from: u, to: right0[u], color, width, label: '' });
  });
  return edges;
};
const placeholderCell = () => ({ v: '空', cls: 'placeholder', hideIndex: true });

const mirrorL = buggy ? (a => left0[a]) : (a => left0[a]); // placeholder helper kept simple below
const pairL = a => (buggy ? left0[a] : left0[a]);
const okNodes = new Set();
const callStack = [];
let cur = null, badPair = null, done = false;

const refMirror = (a, b) => {
  if (!a || !b) return a === b;
  return valOf[a] === valOf[b] && refMirror(left0[a], right0[b]) && refMirror(right0[a], left0[b]);
};
const correctBool = (root0 === null) || refMirror(left0[root0], right0[root0]);

const draw = () => {
  const nodes = poolIds.map(id => {
    let cls = okNodes.has(id) ? 'answer' : '';
    const badges = [];
    if (cur && cur.a === id) { cls = 'active'; badges.push({ text: 'a', color: 'blue' }); }
    if (cur && cur.b === id) { cls = cur.a === id ? cls : 'compare'; badges.push({ text: 'b', color: 'orange' }); }
    if (badPair && (badPair[0] === id || badPair[1] === id)) cls = 'warn';
    if (done && correctBool && !buggy) cls = 'answer';
    return { id, x: treePos.pos[id].x, y: treePos.pos[id].y, w: 52, h: 38, label: String(valOf[id]), sub: nameOf[id], cls, badges };
  });
  const edges = treeEdges('slate', 1.6);
  if (cur && cur.a && cur.b && cur.a !== cur.b) {
    const dx = treePos.pos[cur.b].x - treePos.pos[cur.a].x;
    edges.push({ from: cur.a, to: cur.b, color: badPair ? 'rose' : 'purple', width: 2.2, dashed: true, curve: dx >= 0 ? -96 : 96, label: '' });
  }
  if (!poolIds.length) return emptyGraph();
  return { width: treePos.width, height: treePos.bottomY + 64, nodes, edges };
};
const frames = [];
const pushF = (lines, opts) => {
  const cells = callStack.length
    ? callStack.map((pr, i) => ({ v: (pr.a ? nameOf[pr.a] : '∅') + '↔' + (pr.b ? nameOf[pr.b] : '∅'), cls: i === callStack.length - 1 ? 'active' : '', hideIndex: true }))
    : [placeholderCell()];
  frames.push(Object.assign({
    graph: draw(), lines,
    rows: [{ label: 'mirror 调用栈', sub: '参数 a↔b', cells, pointers: callStack.length ? [{ idx: callStack.length - 1, label: '当前', pos: 'top', color: 'purple' }] : [] }]
  }, opts));
};

const mirror = (a, b, callerLine) => {
  callStack.push({ a, b });
  cur = { a, b }; badPair = null;
  const tag = `${a ? nameOf[a] : '∅'} ↔ ${b ? nameOf[b] : '∅'}`;
  if (!a || !b) {
    const ans = a === b;
    if (!ans) badPair = [a, b].filter(Boolean);
    pushF([callerLine, 6], {
      tone: ans ? 'info' : 'warn',
      vars: { 参数对: tag, a: a ? fmtVal(a) : 'nullptr', b: b ? fmtVal(b) : 'nullptr', 返回: ans ? 'true' : 'false' },
      caption: ans ? `mirror(${tag})：两个位置都是空，配对称职，返回 true` : `mirror(${tag})：一空一不空，返回 false`,
      title: ans ? `${tag}：两侧都空，外侧/内侧空位对称` : `${tag}：一侧为空一侧有节点，不对称`,
      text: ans ? 'a 和 b 都是 nullptr，这一对位置不需要节点也能对称。' : '对称要求镜像位置的节点同时存在或同时为空；一空一非空说明外轮廓不对称。',
      tone: ans ? 'info' : 'info'
    });
    callStack.pop();
    return ans;
  }
  if (valOf[a] !== valOf[b]) {
    badPair = [a, b];
    pushF([callerLine, 7], {
      tone: 'info',
      vars: { 参数对: tag, a值: valOf[a], b值: valOf[b], 返回: 'false' },
      caption: `mirror(${tag})：a 的值 ${valOf[a]} ≠ b 的值 ${valOf[b]}，第 7 行返回 false`,
      title: `${tag}：镜像位置数值不同`,
      text: '镜像对称不仅要求位置对称，还要求配对节点的数值相同。值不等立即返回 false。',
    });
    callStack.pop();
    return false;
  }
  const la = left0[a], rb = right0[b], ra = right0[a], lb = left0[b];
  pushF([callerLine, 6, 7], {
    vars: {
      参数对: tag, 值: valOf[a],
      本层左对: (buggy ? fmtVal(la) : fmtVal(la)) + ' 与 ' + fmtVal(buggy ? lb : rb),
      配对方式: buggy ? '错法：同方向（左对左、右对右）' : '正确：交叉（a左对b右、a右对b左）'
    },
    caption: buggy
      ? `${tag}：值相等，但错法第 8/9 行配成左对左、右对右`
      : `${tag}：值相等，接下来交叉配对「a左 ${fmtVal(la)} ↔ b右 ${fmtVal(rb)}」`,
    title: buggy ? `${tag} 值相等：错法用同方向配对` : `${tag} 值相等：交叉配对下一层`,
    text: buggy
      ? `正确对称要把 a 的左孩子跟 b 的右孩子比、a 的右孩子跟 b 的左孩子比；错法两边都沿同方向往下走（左配左、右配右），变成在比两棵同向子树。`
      : `交叉配对本层的两个镜像槽位：外层外侧对（${a ? nameOf[a] : '∅'}的左, ${b ? nameOf[b] : '∅'}的右）和外层内侧对（${a ? nameOf[a] : '∅'}的右, ${b ? nameOf[b] : '∅'}的左）。`,
    lines: [6, 7, 8]
  });
  const leftOk = mirror(la, buggy ? lb : rb, 8);
  if (!leftOk) {
    cur = { a, b }; badPair = badPair || [a, b];
    pushF([callerLine, 8], {
      tone: 'info',
      vars: { 参数对: tag, 第一对子节点结果: 'false' },
      caption: `${tag}：第一对子节点（${buggy ? '左对左' : '外对外'}）返回 false，第 8 行短路返回 false`,
      title: `${tag}：外侧/左对镜像不一致，整对失败`,
      text: '第 8 行使用 !mirror(...) 短路判断，第一对镜像孩子失败就不再比较第二对。',
    });
    callStack.pop();
    return false;
  }
  const rightOk = mirror(ra, buggy ? rb : lb, 9);
  if (rightOk) { okNodes.add(a); okNodes.add(b); }
  else { cur = { a, b }; }
  if (rightOk) cur = null;
  callStack.pop();
  return rightOk;
};

pushF([13, 14], {
  vars: { root: root0 === null ? 'nullptr' : fmtVal(root0), 初始配对: root0 ? `${fmtVal(left0[root0])} ↔ ${fmtVal(right0[root0])}` : '空树' },
  caption: root0 === null ? 'root 为空：第 14 行直接返回 true' : `root 非空：比较 root->left 与 root->right（${left0[root0] ? fmtVal(left0[root0]) : '空'} ↔ ${right0[root0] ? fmtVal(right0[root0]) : '空'}）`,
  title: root0 === null ? '空树按题意是对称的' : '把整棵树的对称转化为左右子树的镜像比较',
  text: root0 === null ? '第 14 行 root == nullptr || mirror(...)：根为空短路返回 true。' : `isSymmetric 调用 mirror(root->left, root->right)，即从根的两个孩子开始成对做镜像检查。`,
  tone: 'info'
});
const rootOk = root0 === null ? true : mirror(left0[root0], right0[root0], 14);
done = true; cur = null;
const got = rootOk ? 1 : 0;
const wrong = buggy && (got !== (correctBool ? 1 : 0));
pushF([14], {
  tone: wrong ? 'warn' : (rootOk ? 'success' : 'info'),
  vars: { 返回值: got, 正确结果: correctBool ? 1 : 0 },
  caption: (wrong ? `错法返回 ${got}，正确应为 ${correctBool ? 1 : 0}` : `isSymmetric 返回 ${got}（${rootOk ? '对称' : '不对称'}）`) + ` · 答案JSON：${got}`,
  title: wrong ? (buggy && got === 1 ? '错法把不对称的树误判为对称' : '错法把对称的树误判为不对称') : (rootOk ? '结论：这棵树对称' : '结论：这棵树不对称'),
  text: buggy
    ? (wrong
        ? (got === 1
          ? '错法同方向往下比（左对左、右对右），没有真正按镜像交叉比较，遇到单边偏移或外侧错位时就漏掉了不对称。'
          : '正确交叉配对能匹配的内侧/外侧节点，被错法按同方向去比不对应的空位或孩子，导致本来对称的树报 false。')
        : '本例错法结果碰巧与正确一致：同方向比较恰好在这些配对上也给出相同答案，换一组外侧偏移节点就会露馅。')
    : '对称二叉树的定义等价于：左子树与右子树互为镜像。绿底节点表示已确认镜像匹配的位置对。',
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (t === '[]' || t === '空' || t === '-' || t.toLowerCase() === 'null') return { vals: [] };
if (!t) throw new Error('请输入层序节点值（力扣紧凑层序），空位写 null，如 1 null 2 3；空树写 []');
const raw = (t.startsWith('[') && t.endsWith(']')) ? t.slice(1, -1).trim() : t;
if (!raw) return { vals: [] };
if (/[\[\]]/.test(raw)) throw new Error('方括号只能包在最外层，内层请直接写数值或 null');
const toks = raw.split(/[\s,，]+/).filter(Boolean);
if (toks.length > 16) throw new Error('层序项最多 16 个（含 null）');
const arr = toks.map(tok => {
  if (['null', 'NULL', 'Null', '#', 'N', 'nil', '空'].includes(tok)) return null;
  if (!/^-?\d+$/.test(tok)) throw new Error('无法识别的 token：' + tok);
  const v = Number(tok);
  if (!Number.isInteger(v) || v < -50 || v > 50) throw new Error('节点值需为 -50~50 的整数或 null（当前 ' + tok + '）');
  return v;
});
while (arr.length && arr[arr.length - 1] === null) arr.pop();
if (arr.length && arr[0] === null) throw new Error('根节点不能为 null（空树请写 []）');
// Validate non-null count and max depth via LeetCode compact BFS consumption
let nonNull = 0;
if (arr.length && arr[0] !== null) {
  nonNull = 1;
  const q = [{ d: 0 }]; let qi = 0, i = 1, maxD = 0;
  while (qi < q.length && i < arr.length) {
    const u = q[qi++];
    for (let k = 0; k < 2 && i < arr.length; k++, i++) {
      if (arr[i] !== null) {
        nonNull++;
        const d = u.d + 1;
        if (d > maxD) maxD = d;
        if (d > 5) throw new Error('演示树深度最多 5（根为第 1 层），当前超出');
        q.push({ d });
      }
    }
  }
}
if (nonNull > 9) throw new Error('演示最多 9 个非空节点');
return { vals: arr };
"""

SPEC = {
    "id": "101",
    "title": '力扣 101 对称二叉树（交叉镜像递归）',
    "modes": [
        {"key": "main", "label": '提交版：交叉镜像配对（a左↔b右、a右↔b左）', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：同方向配对（左配左、右配右）', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '选树：',
    "custom_placeholder": '层序节点值（空位写 null），如 1 2 3 null 4',
    "cases": [
        {'label': '内侧4镜像（正 1 / 错 0）', 'input': {'vals': [8, 2, 2, None, 4, 4]}, 'customText': '8 2 2 null 4 4'},
        {'label': '右侧单边4伪对称（正 0 / 错 1）', 'input': {'vals': [8, 2, 2, None, 4, None, 4]}, 'customText': '8 2 2 null 4 null 4'},
        {'label': '题面标准对称树（正 1 / 错 0）', 'input': {'vals': [1, 2, 2, 3, 4, 4, 3]}, 'customText': '1 2 2 3 4 4 3'},
        {'label': '题面不对称 1-2-3（碰巧同 0）', 'input': {'vals': [1, 2, 3]}, 'customText': '1 2 3'},
        {'label': '空树（碰巧同 1）', 'input': {'vals': []}, 'customText': '[]'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
