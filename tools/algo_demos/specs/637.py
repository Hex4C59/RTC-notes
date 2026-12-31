import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/637.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <queue>\n#include <vector>\n\nclass Solution {\npublic:\n    std::vector<double> averageOfLevels(TreeNode* root) {\n        std::vector<double> answer;\n        if (root == nullptr) return answer;\n        std::queue<TreeNode*> nodes;\n        nodes.push(root);\n\n        while (!nodes.empty()) {\n            int width = static_cast<int>(nodes.size());\n            long long sum = 0;\n            for (int index = 0; index < width; ++index) {\n                auto* current = nodes.front();\n                nodes.pop();\n                sum += current->val;\n                if (current->left != nullptr) nodes.push(current->left);\n                if (current->right != nullptr) nodes.push(current->right);\n            }\n            answer.push_back(static_cast<double>(sum / width));\n        }\n        return answer;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [{'type': 'fill', 'color': 'green', 'text': '绿底节点 / 上行绿格：已求出平均值的层；格子显示精确小数'}, {'type': 'fill', 'color': 'orange', 'text': '队列橙框「本层剩余」：当前这一层还没累加的节点范围'}, {'type': 'badge', 'color': 'blue', 'text': '蓝底节点：刚出队并加进 sum 的节点'}]

LEGEND_BUGGY = [{'type': 'badge', 'color': 'rose', 'text': '错法先算 sum/width（C++ 整数除法向零取整）再转 double，小数部分直接丢掉'}]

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
let qi = 0, curLevelRem = 0, lastPop = null, sum = 0, curWidth = 0, phaseDone = false;
const avgStrs = [], sumTexts = [];

const frames = [];
const draw = () => {
  if (!poolIds.length) return emptyGraph();
  const doneLevelsMax = avgStrs.length;
  // compute node set in completed levels via BFS depths
  const lvlOf = {}; if (root0) { lvlOf[root0] = 0; (function f(u){ [left0[u], right0[u]].forEach(c => { if (c && lvlOf[c] === undefined) { lvlOf[c] = lvlOf[u] + 1; f(c); } }); })(root0); }
  const nodes = poolIds.map(u => {
    let cls = '';
    if (phaseDone || (lvlOf[u] !== undefined && lvlOf[u] < doneLevelsMax)) cls = 'answer';
    else if (u === lastPop) cls = 'active';
    return { id: u, x: treePos.pos[u].x, y: treePos.pos[u].y, w: 56, h: 40, label: String(valOf[u]), sub: nameOf[u], cls, badges: [] };
  });
  return { width: treePos.width, height: treePos.bottomY + 64, nodes, edges: treeEdges('slate', 1.6) };
};
const pushF = (lines, opts) => {
  const remQ = q.slice(qi);
  const aCells = avgStrs.length ? avgStrs.map((s, i) => ({ v: s, cls: 'answer', hideIndex: true, title: sumTexts[i] })) : [placeholderCell()];
  const qCells = remQ.length ? remQ.map(u => ({ v: valOf[u], cls: '', hideIndex: true, title: nameOf[u] })) : [placeholderCell()];
  frames.push(Object.assign({
    graph: draw(), lines,
    rows: [
      { label: '层平均值 answer', sub: '精确小数', cells: aCells, pointers: [] },
      { label: '队列 nodes', sub: '左队头右队尾', cells: qCells, pointers: remQ.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : [], boxes: curLevelRem > 1 ? [{ from: 0, to: curLevelRem - 1, color: 'orange', label: '本层剩余' }] : [] }
    ]
  }, opts));
};

pushF([8, 10], {
  vars: { 根: root0 ? fmtVal(root0) : 'nullptr', 模式: buggy ? '错法：sum/width 整数除法' : '提交版：先转 double 再除' },
  caption: root0 === null ? '根为空，返回空数组' : '根入队，开始逐层统计节点个数 width 与总和 sum',
  title: '每层用 long long sum 累加，再除以该层节点数 width',
  text: 'C++ 里 sum 和 width 都是整数：先写 static_cast<double>(sum) / width 才做浮点除法；若写成 sum / width 会先按整数除法向零取整，再转成 double。',
  tone: 'info'
});

while (qi < q.length) {
  const width = q.length - qi;
  curWidth = width; sum = 0;
  for (let index = 0; index < width; index++) {
    const cur = q[qi++];
    sum += valOf[cur]; lastPop = cur; curLevelRem = width - 1 - index;
    if (left0[cur]) q.push(left0[cur]);
    if (right0[cur]) q.push(right0[cur]);
    pushF([16, 17, 18, 19, 20], {
      vars: { 本层width: width, 下标index: index, 当前累加sum: sum, 刚加节点: fmtVal(cur) },
      caption: `累加本层节点 ${fmtVal(cur)} 到 sum：当前 sum = ${sum}，width = ${width}（本层已处理 ${index + 1}/${width}）`,
      title: `第 ${avgStrs.length + 1} 层累加：sum 目前为 ${sum}`,
      text: '内层循环把本层 width 个节点的值全部加进 sum，同时把下一层非空孩子推进队列。',
      lines: [15, 16, 17, 18, 19]
    });
  }
  curLevelRem = 0;
  const trueAvg = sum / width;
  const avgVal = buggy ? truncDiv(sum, width) : trueAvg;
  const sStr = fmtDoublesArr([avgVal])[0];
  avgStrs.push(sStr);
  sumTexts.push(`sum=${sum}, width=${width}`);
  pushF([22], {
    tone: buggy && sum % width !== 0 ? 'warn' : 'info',
    vars: { 本层sum: sum, width: width, 整数除法商: truncDiv(sum, width), 本层结果: sStr, 精确小数: decimalOf(sNum(sum), width) },
    caption: `本层结束：sum=${sum}，width=${width}，${buggy ? `先算整数除法 sum/width = ${truncDiv(sum, width)} 再转 double` : '先转 double 再相除'} → 推入 ${sStr}`,
    title: buggy && sum % width !== 0 ? `错法截断小数：${sum}/${width} 只剩 ${truncDiv(sum, width)}` : `第 ${avgStrs.length} 层平均值 = ${sStr}`,
    text: buggy && sum % width !== 0
      ? `正确平均值是 ${decimalOf(sum, width)}（约分前为 ${sum}/${width}），但 C++ 整数除法直接把余数丢掉，结果精确等于整数 ${sStr}。`
      : (sum % width !== 0 ? `本层平均值不能整除，保留小数部分得到 ${sStr}（原分数 ${sum}/${width}）。` : '本层恰好整除，结果为整数平均值。'),
  });
}
function decimalOf(s, w) { return Number((s / w).toFixed(4)).toString(); }
function sNum(x) { return x; }

phaseDone = true; lastPop = null;
// recompute true averages from BFS for final tone accuracy
const trueAvgs = []; {
  const qq = root0 ? [root0] : []; let h = 0;
  while (h < qq.length) { const w = qq.length - h; let s = 0; for (let i = 0; i < w; i++) { const c = qq[h++]; s += valOf[c]; if (left0[c]) qq.push(left0[c]); if (right0[c]) qq.push(right0[c]); } trueAvgs.push(fmtDoublesArr([s / w])[0]); }
}
const anyDiff = avgStrs.some((s, i) => s !== trueAvgs[i]);
pushF([24], {
  tone: buggy && anyDiff ? 'warn' : 'success',
  vars: { 层数: avgStrs.length, 各层结果: avgStrs.join(', ') || '空' },
  caption: (buggy && anyDiff ? `错法各层结果 [${avgStrs.join(', ')}]，正确应为 [${trueAvgs.join(', ')}]` : `return answer：${avgStrs.length ? '各层平均值依次为 ' + avgStrs.join(', ') : '空树返回空数组'}`) + ` · 答案JSON：${JSON.stringify(avgStrs)}`,
  title: buggy ? '检查各层是否被整数除法截断' : '所有层平均值计算完毕',
  text: '答案JSON 把每层平均值转成规范小数字符串（去掉多余的 0），与 C++ vector<double> 的浮点结果一一对应。比较两个模式顶部按钮切换后看同一棵树的预设即可直接对比。',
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
    "id": "637",
    "title": '力扣 637 二叉树的层平均值（long long 累加再除 width）',
    "modes": [
        {"key": "main", "label": '提交版：static_cast<double>(sum) / width', "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": '常见错法：static_cast<double>(sum / width)', "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": '选树：',
    "custom_placeholder": '层序节点值（空位写 null），如 1 2 3 null 4',
    "cases": [
        {'label': '出现 .5 小数的层（正 [8,3.5,6] / 错 [8,3,6]）', 'input': {'vals': [8, 2, 5, None, 6]}, 'customText': '8 2 5 null 6'},
        {'label': '1,2.5,4.5 三层小数（正 [1,2.5,4.5] / 错 [1,2,4]）', 'input': {'vals': [1, 2, 3, 4, 5]}, 'customText': '1 2 3 4 5'},
        {'label': '负数向零截断 0,-1,-2（正 [0,-1.5] / 错 [0,-1]）', 'input': {'vals': [0, -1, -2]}, 'customText': '0 -1 -2'},
        {'label': '单节点 -6（碰巧同 [-6]）', 'input': {'vals': [-6]}, 'customText': '-6'},
        {'label': '空树（碰巧同 空）', 'input': {'vals': []}, 'customText': '[]'}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
