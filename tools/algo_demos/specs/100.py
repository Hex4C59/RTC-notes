import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/100.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    bool isSameTree(TreeNode* p, TreeNode* q) {\n        if (p == nullptr || q == nullptr) return true;\n        if (p->val != q->val) return false;\n        if (!isSameTree(p->left, q->left)) return false;\n        return isSameTree(p->right, q->right);\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'badge', 'color': 'blue', 'text': '上排蓝底 P 节点 + 下排橙底 Q 节点：当前正在比较的 (p, q) 配对'}, {'type': 'badge', 'color': 'purple', 'text': '紫虚线：当前配对连线；递归调用栈顶格为当前帧'}, {'type': 'fill', 'color': 'green', 'text': '绿底节点：已确认匹配通过的子树位置'}]

LEGEND_BUGGY = [{'type': 'fill', 'color': 'rose', 'text': '红底节点/连线：导致整棵树判为不相等的失败配对'}, {'type': 'badge', 'color': 'rose', 'text': '错法把「一空一不空」也返回 true，后续右侧子树继续比甚至整棵误判为 true'}]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const mkTree = (arr, tag) => {
  const valOf = {}, L = {}, R = {}, ids = [], label = {};
  const makeOne = v => { const id = tag + ids.length; ids.push(id); label[id] = id; valOf[id] = v; L[id] = null; R[id] = null; return id; };
  const root = (arr.length && arr[0] !== null && arr[0] !== undefined) ? makeOne(arr[0]) : null;
  if (root) {
    const q = [root]; let qi = 0, i = 1;
    while (qi < q.length && i < arr.length) {
      const u = q[qi++];
      if (i < arr.length) { const v = arr[i++]; if (v !== null && v !== undefined) { L[u] = makeOne(v); q.push(L[u]); } }
      if (i < arr.length) { const v = arr[i++]; if (v !== null && v !== undefined) { R[u] = makeOne(v); q.push(R[u]); } }
    }
  }
  const order = [];
  (function walk(u) { if (!u) return; walk(L[u]); order.push(u); walk(R[u]); })(root);
  const depth = {};
  (function fillD(u, d) { if (!u) return; depth[u] = d; fillD(L[u], d + 1); fillD(R[u], d + 1); })(root, 0);
  const rank = {};
  order.forEach((u, i) => { rank[u] = i; });
  return { ids, valOf, L, R, label, rank, depth, root, count: order.length };
};
const P = mkTree(input.a || [], 'P'), Q = mkTree(input.b || [], 'Q');
const valOf = Object.assign({}, P.valOf, Q.valOf), L = Object.assign({}, P.L, Q.L), R = Object.assign({}, P.R, Q.R);
const label = Object.assign({}, P.label, Q.label);
const maxDP = Math.max(0, ...P.ids.map(u => P.depth[u]));
const maxDQ = Math.max(0, ...Q.ids.map(u => Q.depth[u]));
const yP = 78, yQ = yP + (maxDP + 1) * 88 + 58;
const spanN = Math.max(1, P.count - 1, Q.count - 1);
const dxPair = Math.min(78, Math.max(48, Math.floor(460 / spanN)));
const pos = {};
P.ids.forEach(u => { pos[u] = { x: 275 + (P.rank[u] - (P.count - 1) / 2) * dxPair, y: yP + P.depth[u] * 88 }; });
Q.ids.forEach(u => { pos[u] = { x: 275 + (Q.rank[u] - (Q.count - 1) / 2) * dxPair, y: yQ + Q.depth[u] * 88 }; });

const refSame = (a, b) => {
  if (!a || !b) return a === b;
  return valOf[a] === valOf[b] && refSame(L[a], L[b]) && refSame(R[a], R[b]);
};
const correctBool = refSame(P.root, Q.root);

const callStack = [], okNodes = new Set();
let curPair = null, badPair = null;
const frames = [];
const ptxt = (p, q) => (p ? label[p] : '∅') + '↔' + (q ? label[q] : '∅');

const draw = () => {
  const nodes = [];
  [P, Q].forEach(T => {
    T.ids.forEach(u => {
      let cls = okNodes.has(u) ? 'answer' : '';
      const badges = [];
      if (curPair && ((T === P && curPair.p === u) || (T === Q && curPair.q === u))) {
        cls = T === P ? 'active' : 'compare';
        badges.push({ text: T === P ? 'p' : 'q', color: T === P ? 'blue' : 'orange' });
      }
      if (badPair && (badPair[0] === u || badPair[1] === u)) cls = 'warn';
      nodes.push({ id: u, x: pos[u].x, y: pos[u].y, w: 50, h: 38, label: String(valOf[u]), sub: label[u], cls, badges });
    });
  });
  const edges = [];
  [P, Q].forEach(T => T.ids.forEach(u => {
    if (L[u]) edges.push({ from: u, to: L[u], color: 'slate', width: 1.7, label: '' });
    if (R[u]) edges.push({ from: u, to: R[u], color: 'slate', width: 1.7, label: '' });
  }));
  if (!nodes.length) nodes.push({ id: 'bothEmpty', x: 280, y: 150, w: 220, h: 42, label: '两棵树均为空', cls: 'placeholder', badges: [] });
  if (curPair && curPair.p && curPair.q) {
    edges.push({ from: curPair.p, to: curPair.q, color: badPair ? 'rose' : 'purple', width: 2.2, dashed: true, label: '' });
  }
  return { width: 560, height: yQ + maxDQ * 88 + 66, nodes, edges };
};
const pushF = (lines, opts) => {
  const cells = callStack.length
    ? callStack.map((pr, i) => ({ v: ptxt(pr.p, pr.q), cls: i === callStack.length - 1 ? 'active' : '', hideIndex: true }))
    : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  frames.push(Object.assign({
    graph: draw(), lines,
    rows: [{ label: '递归调用栈', sub: '下底上顶', cells, pointers: callStack.length ? [{ idx: callStack.length - 1, label: '当前', pos: 'top', color: 'blue' }] : [] }]
  }, opts));
};

const solve = (p, q, callerLine) => {
  callStack.push({ p, q });
  curPair = { p, q }; badPair = null;
  const tag = ptxt(p, q);
  if (!p || !q) {
    const ans = buggy ? true : (p === q);
    if (!ans) badPair = [p, q].filter(Boolean);
    pushF([callerLine, 4], {
      tone: (buggy && p !== q) ? 'warn' : 'info',
      vars: { 当前配对: tag, p: p ? `${label[p]}(${valOf[p]})` : 'nullptr', q: q ? `${label[q]}(${valOf[q]})` : 'nullptr', 本对返回值: ans ? 'true' : 'false' },
      caption: p === q
        ? `配对 ${tag}：两边都是 nullptr，相等返回 true`
        : (buggy ? `配对 ${tag}：一侧已是 nullptr，错法第 4 行直接 return true` : `配对 ${tag}：只有一侧是 nullptr，结构不同返回 false`),
      title: p === q ? `${tag}：双空配对通过` : (buggy && p !== q ? '错法把「一空一不空」误判为相等' : `${tag}：一空一不空，位置不一致`),
      text: buggy && p !== q
        ? '错法写成 if (p == nullptr || q == nullptr) return true;：只要任意一边走到空就返回真，另一边的剩余子树被直接忽略。'
        : '只有 p 和 q 同时为空才相等；一边空一边有节点，说明这处孩子位置不一样。',
    });
    callStack.pop();
    return ans;
  }
  if (valOf[p] !== valOf[q]) {
    badPair = [p, q];
    pushF([callerLine, 5], {
      tone: 'info',
      vars: { 当前配对: tag, p值: valOf[p], q值: valOf[q], 本对返回值: 'false' },
      caption: `配对 ${tag}：值 ${valOf[p]} ≠ ${valOf[q]}，第 5 行返回 false`,
      title: `${tag}：对应位置值不同（${valOf[p]} vs ${valOf[q]}）`,
      text: '两棵树的形状和对应值都必须相同；值不等立即返回 false，不再递归它的孩子。',
    });
    callStack.pop();
    return false;
  }
  pushF([callerLine, 4, 5], {
    vars: { 当前配对: tag, 节点值: valOf[p], 下一步: '递归左孩子配对' },
    caption: `配对 ${tag}：均非空且值都是 ${valOf[p]}，继续比较左孩子一对`,
    title: `${tag}：值相同（${valOf[p]}），进入左子树比较`,
    text: '值相等还不够，还要分别核对左右两棵子树。先看 (p->left, q->left) 这一对内层调用。',
    tone: 'info'
  });
  const lOk = solve(L[p], L[q], 6);
  if (!lOk) {
    curPair = { p, q }; badPair = badPair || [p, q];
    pushF([callerLine, 6], {
      tone: 'info',
      vars: { 当前配对: tag, 左子树对结果: 'false' },
      caption: `${tag}：左孩子配对返回 false，第 6 行提前 return false`,
      title: `${tag}：左子树不一致，本层直接判否`,
      text: '第 6 行 if (!isSameTree(p->left, q->left)) return false; 一旦左子树对返回 false，整棵树立即判 false，不再看右边。',
    });
    callStack.pop();
    return false;
  }
  const rOk = solve(R[p], R[q], 7);
  if (rOk) { okNodes.add(p); okNodes.add(q); curPair = null; }
  callStack.pop();
  return rOk;
};

const rootOk = solve(P.root, Q.root, 3);
curPair = null;
if (rootOk) { P.ids.forEach(u => okNodes.add(u)); Q.ids.forEach(u => okNodes.add(u)); }
const got = rootOk ? 1 : 0, want = correctBool ? 1 : 0;
const wrong = got !== want;
pushF([rootOk ? 7 : 6, 3], {
  tone: wrong ? 'warn' : (rootOk ? 'success' : 'info'),
  vars: { 返回值: got, 正确答案: want, 模式: buggy ? '错法 buggy' : '提交版 main' },
  caption: (wrong
    ? `错法返回 ${got}，正确应为 ${want}`
    : `isSameTree 比较结束：${rootOk ? '两棵树相同，返回 1' : '两棵树不同，返回 0'}`) + ` · 答案JSON：${got}`,
  title: wrong ? (got === 1 ? '错法把两棵不同的树判成了相同' : '结果异常') : (rootOk ? '结论：两棵树完全相同' : '结论：两棵树不相同'),
  text: buggy
    ? (wrong
      ? '错法第 4 行 if (p == nullptr || q == nullptr) return true; 只要有一边遇到空节点就判真，把根左挂 5 与根右挂 5 这类位置差异掩盖成了相同。'
      : '本例错法结果与正确一致：这棵树在错法的配对顺序下没有触发「一空一不空却返回 true」的误判路径。')
    : '比较规则：两边都空才算一对空位置相等；一空一非空直接 false；都非空则值相等且左右子树分别相等。',
});
return frames;
"""

PARSE_JS = r"""
const parseOne = seg => {
  const s0 = String(seg).trim();
  if (s0 === '[]' || s0 === '空' || s0 === '-' || s0.toLowerCase() === 'null') return [];
  if (!s0) throw new Error('两侧都必须填写树（空树写 []）');
  const raw = (s0.startsWith('[') && s0.endsWith(']')) ? s0.slice(1, -1).trim() : s0;
  if (!raw) return [];
  if (/[\[\]]/.test(raw)) throw new Error('方括号只能包在单侧最外层');
  const toks = raw.split(/[\s,，]+/).filter(Boolean);
  if (toks.length > 16) throw new Error('单侧层序项最多 16 个');
  const arr = toks.map(tok => {
    if (['null', 'NULL', 'Null', '#', 'N', 'nil', '空'].includes(tok)) return null;
    if (!/^-?\d+$/.test(tok)) throw new Error('无法识别的 token：' + tok);
    const v = Number(tok);
    if (!Number.isInteger(v) || v < -50 || v > 50) throw new Error('节点值需为 -50~50 的整数或 null');
    return v;
  });
  while (arr.length && arr[arr.length - 1] === null) arr.pop();
  if (arr.length && arr[0] === null) throw new Error('根节点不能为 null（空树请写 []）');
  let nonNull = 0;
  if (arr.length && arr[0] !== null) {
    nonNull = 1;
    const q = [{ d: 0 }]; let qi = 0, i = 1;
    while (qi < q.length && i < arr.length) {
      const u = q[qi++];
      for (let k = 0; k < 2 && i < arr.length; k++, i++) {
        if (arr[i] !== null) {
          nonNull++;
          const d = u.d + 1;
          if (d > 5) throw new Error('演示树深度最多 5');
          q.push({ d });
        }
      }
    }
  }
  if (nonNull > 9) throw new Error('每棵树最多 9 个非空节点');
  return arr;
};
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔两棵树，如 2 5 | 2 null 5（空树写 []）');
return { a: parseOne(parts[0]), b: parseOne(parts[1]) };
"""

SPEC = {
    "id": "100",
    "title": '力扣 100 相同的树（递归成对比较）',
    "modes": [
        {"key": "main", "label": '提交版：双空才相等，一空一非空返回 false', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：只要有一边为 nullptr 就返回 true', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '两棵树：',
    "custom_placeholder": '如 2 5 | 2 null 5（两棵都空写 [] | []）',
    "cases": [
        {'label': '左孩子5 vs 右孩子5（正 0 / 错 1）', 'input': {'a': [2, 5], 'b': [2, None, 5]}, 'customText': '2 5 | 2 null 5'},
        {'label': '左挂1右挂2 vs 右侧同挂2（正 0 / 错 1）', 'input': {'a': [1, 2], 'b': [1, None, 2]}, 'customText': '1 2 | 1 null 2'},
        {'label': '空树对单节点2（正 0 / 错 1）', 'input': {'a': [], 'b': [2]}, 'customText': '[] | 2'},
        {'label': '同构两棵 2-5-6（碰巧同 1）', 'input': {'a': [2, 5, 6], 'b': [2, 5, 6]}, 'customText': '2 5 6 | 2 5 6'},
        {'label': '双空树（碰巧同 1）', 'input': {'a': [], 'b': []}, 'customText': '[] | []'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
