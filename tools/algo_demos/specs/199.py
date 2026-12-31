import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/199.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <queue>\n#include <vector>\n\nclass Solution {\npublic:\n    std::vector<int> rightSideView(TreeNode* root) {\n        std::vector<int> answer;\n        if (root == nullptr) return answer;\n        for (auto* current = root; current != nullptr; current = current->right) {\n            answer.push_back(current->val);\n        }\n        // 常见错法：只沿 root->right 贪心向右走\n        // 不再按层展开队列，也看不到左侧伸出的节点\n        // 左侧子树若挂在右边之外的位置，整层视野都会丢失\n        // 下面保留注释行以与提交版行号一一对应\n        // 1\n        // 2\n        // 3\n        // 4\n        // 5\n        // 6\n        // 7\n        return answer;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'badge', 'color': 'blue', 'text': '蓝底节点：本次循环刚出队的 current；队列行 front 指针在左'}, {'type': 'fill', 'color': 'orange', 'text': '队列橙底格子 / 橙框「本层剩余」：本层还没弹完的 width 个节点'}, {'type': 'fill', 'color': 'green', 'text': '绿底：已写入右视图 answer 的节点'}]

LEGEND_BUGGY = [{'type': 'fill', 'color': 'rose', 'text': '末帧红底节点：正确右视图里有、但沿右链贪心走漏掉的节点'}, {'type': 'badge', 'color': 'orange', 'text': '错法完全不使用队列，只沿右侧指针一链走到底'}]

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

const q = root0 ? [root0] : [];
let qi = 0, curLevelRem = 0, lastPop = null, phaseDone = false;
const answerIds = [], poppedSet = new Set();

// Reference right view to know correct result & missed nodes
const refRight = () => {
  const out = [], ids = [];
  const qq = root0 ? [root0] : []; let h = 0;
  while (h < qq.length) {
    const w = qq.length - h;
    for (let i = 0; i < w; i++) {
      const c = qq[h++];
      if (i === w - 1) { out.push(valOf[c]); ids.push(c); }
      if (left0[c]) qq.push(left0[c]);
      if (right0[c]) qq.push(right0[c]);
    }
  }
  return { out, ids };
};
const ref = refRight();

const frames = [];
const draw = () => {
  if (!poolIds.length) return emptyGraph();
  const ansSet = new Set(answerIds);
  const remCur = new Set(q.slice(qi, qi + curLevelRem));
  const nodes = poolIds.map(u => {
    let cls = '';
    if (phaseDone && buggy) {
      if (ansSet.has(u)) cls = 'answer';
      else if (ref.ids.includes(u) && !ansSet.has(u)) cls = 'warn';
      else cls = 'dim';
    } else if (u === lastPop) cls = 'active';
    else if (ansSet.has(u)) cls = 'answer';
    else if (remCur.has(u)) cls = 'compare';
    else if (poppedSet.has(u)) cls = 'dim';
    const badges = [];
    if (ansSet.has(u) && (phaseDone || !buggy)) badges.push({ text: '已入右视图', color: 'green', pos: 'bottom' });
    return { id: u, x: treePos.pos[u].x, y: treePos.pos[u].y, w: 56, h: 40, label: String(valOf[u]), sub: nameOf[u], cls, badges };
  });
  return { width: treePos.width, height: treePos.bottomY + 66, nodes, edges: treeEdges('slate', 1.6) };
};
const pushF = (lines, opts) => {
  const remQ = q.slice(qi);
  const qCells = buggy
    ? [{ v: '未使用队列', cls: 'placeholder', hideIndex: true }]
    : (remQ.length ? remQ.map(v => ({ v: valOf[v], cls: 'compare', hideIndex: true, title: nameOf[v] })) : [placeholderCell()]);
  const pointers = (!buggy && remQ.length) ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : [];
  const boxes = (!buggy && curLevelRem > 1) ? [{ from: 0, to: curLevelRem - 1, color: 'orange', label: '本层剩余' }] : [];
  const aCells = answerIds.length ? answerIds.map(v => ({ v: valOf[v], cls: 'answer', hideIndex: true })) : [placeholderCell()];
  frames.push(Object.assign({
    graph: draw(), lines,
    rows: [
      { label: '右视图 answer', sub: '从上到下', cells: aCells, pointers: [] },
      { label: '队列 nodes', sub: '左队头右队尾', cells: qCells, pointers, boxes }
    ]
  }, opts));
};

pushF(buggy ? [8, 9] : [8, 10], {
  vars: { 模式: buggy ? '错法：只沿右指针链走' : '提交版：按层队列遍历', 初始根: root0 ? fmtVal(root0) : 'nullptr' },
  caption: root0 === null ? '根为空，右视图直接是空数组' : (buggy ? `错法从根 ${fmtVal(root0)} 出发，准备一路 current = current->right` : `根节点 ${fmtVal(root0)} 入队，准备按层遍历`),
  title: buggy ? '错法思路：从根开始每次都往右走，把沿路节点当右视图' : '正确思路：BFS 每层最后一个出队的节点就是右视图',
  text: buggy
    ? '沿着右链走只能看到「根及其历代右孩子」。如果某一层的真正最右节点是从某个左孩子往右伸出来的，它不在根的右链上，贪心右走就会漏掉它。'
    : '每轮开始先记录 width = nodes.size()（本层节点数固定），内层只弹 width 个节点，其中下标 index == width-1 的最后一个节点写入 answer。',
  tone: 'info'
});

if (!buggy) {
  while (qi < q.length) {
    const width = q.length - qi;
    for (let index = 0; index < width; index++) {
      const cur = q[qi++];
      poppedSet.add(cur);
      lastPop = cur;
      curLevelRem = width - 1 - index;
      const isLast = index === width - 1;
      if (isLast) answerIds.push(cur);
      if (left0[cur]) q.push(left0[cur]);
      if (right0[cur]) q.push(right0[cur]);
      pushF([15, 16, 17, 18, 19, 20], {
        vars: { 本层width: width, 下标index: index, 弹出节点: fmtVal(cur), 是否本层最后: isLast ? '是' : '否', 剩余本层数: curLevelRem },
        caption: `第 ${width ? '本层' : ''} 宽度 width=${width}：弹出 ${fmtVal(cur)}（index=${index}）${isLast ? '是最后一个 → 写入右视图' : '不是最后 → 不写入'}，并把非空孩子入队`,
        title: isLast ? `${fmtVal(cur)} 是本层最后一个出队的 → 加入右视图` : `弹出 ${fmtVal(cur)}：为更深层补充孩子`,
        text: isLast
          ? '本层前 width-1 个节点都已经弹完了，这一个就是站在最右边能看到的节点。'
          : '当前节点虽然不在最右，但它的左右孩子可能延伸到更下层的最右侧，所以仍要正常入队。',
        lines: isLast ? [16, 17, 18] : [16, 17, 19, 20]
      });
    }
  }
} else {
  let cur = root0;
  while (cur !== null) {
    answerIds.push(cur);
    lastPop = cur;
    pushF([9, 10], {
      tone: cur && (left0[cur] !== null) ? 'info' : 'info',
      vars: { current: fmtVal(cur), 下一步right: right0[cur] ? fmtVal(right0[cur]) : 'nullptr', 已收集: answerIds.length },
      caption: `错法沿右链：记录 current->val = ${valOf[cur]}，然后 current 移到 right = ${right0[cur] ? fmtVal(right0[cur]) : '空'}`,
      title: `错法把 ${nameOf[cur]}(${valOf[cur]}) 加入结果`,
      text: `只检查 current 的右指针，从不看左子树里有没有更靠外（或同层更靠右）的节点。`,
    });
    cur = right0[cur];
  }
}

phaseDone = true; lastPop = null;
const ans = answerIds.map(u => valOf[u]);
const wrong = JSON.stringify(ans) !== JSON.stringify(ref.out);
pushF([23], {
  tone: wrong ? 'warn' : 'success',
  vars: { 返回结果: '[' + ans.join(',') + ']', 正确右视图: '[' + ref.out.join(',') + ']', 模式: buggy ? '错法 buggy' : '提交版 main' },
  caption: (wrong
    ? `错法只沿右链返回 [${ans.join(',')}]，正确右视图应为 [${ref.out.join(',')}]`
    : `return answer：右视图结果为 [${ans.join(',')}]`) + ` · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? '错法漏掉了不在右链上的「每层最右节点」' : '右视图结果正确',
  text: wrong
    ? '红色节点是正确右视图里应该有、但错法沿右链走时被漏掉的节点（绿底是错法也拿到的节点）。这些节点往往挂在某个左孩子再往右的位置。'
    : '每层 width 固定为进入内层循环前的队列大小，保证新入队的下一层节点不会混进本层计数。',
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
    "id": "199",
    "title": '力扣 199 二叉树的右视图（按固定宽度逐层队列）',
    "modes": [
        {"key": "main", "label": '提交版：BFS 固定每层 width，取每层最后一个', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：只沿 root->right 链贪心向下走', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '选树：',
    "custom_placeholder": '层序节点值（空位写 null），如 1 2 3 null 4',
    "cases": [
        {'label': '根1仅左9右空（正 [1,9] / 错 [1]）', 'input': {'vals': [1, 9]}, 'customText': '1 9'},
        {'label': '左深链挂出最右6（正 [8,5,6] / 错 [8,5]）', 'input': {'vals': [8, 2, 5, None, 6]}, 'customText': '8 2 5 null 6'},
        {'label': '题面类例 2-3-4（正 [2,4,6] / 错 [2,4]）', 'input': {'vals': [2, 3, 4, None, 5, 6]}, 'customText': '2 3 4 null 5 6'},
        {'label': '纯右斜链1到2到3（碰巧同 [1,2,3]）', 'input': {'vals': [1, None, 2, None, 3]}, 'customText': '1 null 2 null 3'},
        {'label': '空树（碰巧同 空）', 'input': {'vals': []}, 'customText': '[]'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
