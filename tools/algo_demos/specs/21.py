from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/21.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("            tail = tail->next;", "            // 错法：tail 不前进")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "tail（已接好链的末尾）"},
    {"type": "badge", "color": "blue", "text": "list1 当前候选"},
    {"type": "badge", "color": "green", "text": "list2 当前候选"},
    {"type": "fill", "color": "green", "text": "已接在哨兵 S 后面的节点"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "tail（错法让它一直停在 S）"},
    {"type": "badge", "color": "blue", "text": "list1 当前候选"},
    {"type": "badge", "color": "green", "text": "list2 当前候选"},
    {"type": "fill", "color": "rose", "text": "被覆盖后脱离主链的节点"},
]

GENERATOR_JS = r"""
const A = input.a.slice(), B = input.b.slice();
const na = A.length, nb = B.length;
const buggy = modeKey === 'buggy';

const nextMap = { S: null };
const meta = { S: { val: 'S', sub: '哨兵' } };
const allIds = ['S'];
for (let i = 0; i < na; i++) {
  const id = 'A' + i;
  nextMap[id] = i + 1 < na ? 'A' + (i + 1) : null;
  meta[id] = { val: A[i], sub: '节点' + id };
  allIds.push(id);
}
for (let i = 0; i < nb; i++) {
  const id = 'B' + i;
  nextMap[id] = i + 1 < nb ? 'B' + (i + 1) : null;
  meta[id] = { val: B[i], sub: '节点' + id };
  allIds.push(id);
}

const valOf = id => id === 'S' ? '哨兵' : meta[id].val;
const walkAfter = (startId) => {
  const out = [], seen = new Set([startId]);
  let cur = nextMap[startId];
  while (cur !== null && cur !== undefined && !seen.has(cur) && out.length <= na + nb + 3) {
    seen.add(cur); out.push(cur);
    cur = nextMap[cur];
  }
  return out;
};
const reachSet = (starts) => {
  const s = new Set(starts.filter(Boolean));
  s.forEach(st => { walkAfter(st).forEach(id => s.add(id)); });
  return s;
};

let l1 = na ? 'A0' : null;
let l2 = nb ? 'B0' : null;
let tail = 'S';

const maxSpan = Math.max(na + nb + 1, 5);
const W = Math.max(640, 170 + maxSpan * 92);

const buildGraph = (opts = {}) => {
  const chain = walkAfter('S');
  const row1 = ['S'].concat(chain);
  const inRow1 = new Set(row1);
  const row2 = allIds.filter(id => id !== 'S' && !inRow1.has(id));
  const y1 = 106, y2 = 232;
  const pos = {};
  row1.forEach((id, j) => { pos[id] = { x: 72 + j * 94, y: y1 }; });
  row2.forEach((id, j) => { pos[id] = { x: 72 + j * 94, y: y2 }; });

  const live = reachSet(['S', l1, l2]);
  const nodes = Object.keys(pos).map(id => {
    const p = pos[id];
    let cls = '';
    if (id === 'S') cls = opts.tailOnS ? 'compare' : 'written';
    else if (chain.includes(id)) cls = 'answer';
    else if (!live.has(id)) cls = 'dim';
    if (opts.hlId === id) cls = opts.hlCls || 'compare';
    const badges = [];
    if (tail === id) badges.push({ text: 'tail', color: 'orange' });
    if (l1 === id) badges.push({ text: 'list1', color: 'blue' });
    if (l2 === id) badges.push({ text: 'list2', color: 'green' });
    return { id, x: p.x, y: p.y, w: id === 'S' ? 54 : 58, h: 46, label: String(meta[id].val), sub: meta[id].sub, cls, badges };
  });

  const chainSet = new Set(chain);
  const edges = [];
  Object.keys(pos).forEach(u => {
    const v = nextMap[u];
    if (v !== null && v !== undefined && pos[v]) {
      const isChanged = opts.changedFrom === u;
      const inMerged = u === 'S' || (chain.includes(u) && chain.includes(v) && (u === 'S' || row1.indexOf(v) === row1.indexOf(u) + 1));
      edges.push({
        from: u, to: v,
        color: isChanged ? 'orange' : (inMerged ? 'green' : 'slate'),
        width: isChanged ? 2.8 : (inMerged ? 2 : 1.5),
        dashed: !(u === 'S' || chain.includes(u))
      });
    } else if (u === row1[row1.length - 1] && u !== 'S') {
      edges.push({ from: u, to: null, color: 'green', label: '∅' });
    }
  });
  return { width: W, height: row2.length ? 288 : 190, nodes, edges };
};

const chainVals = () => walkAfter('S').map(id => meta[id].val);
const makeRows = () => [
  { label: 'S 后的链', cells: chainVals().length ? chainVals() : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] },
  { label: 'list1 余下', cells: (l1 !== null ? (function() { const ids = [l1].concat(walkAfter(l1)); return ids.map(id => ({ v: meta[id].val, cls: 'active' })); })() : [{ v: '空', cls: 'placeholder' }]), pointers: [], boxes: [] },
  { label: 'list2 余下', cells: (l2 !== null ? (function() { const ids = [l2].concat(walkAfter(l2)); return ids.map(id => ({ v: meta[id].val, cls: 'answer' })); })() : [{ v: '空', cls: 'placeholder' }]), pointers: [], boxes: [] }
];

const frames = [];
frames.push({
  rows: makeRows(),
  graph: buildGraph({ tailOnS: true }),
  lines: [5, 6],
  vars: { tail: '&dummy（S）', list1: l1 ? `${l1}(${meta[l1].val})` : '空', list2: l2 ? `${l2}(${meta[l2].val})` : '空' },
  caption: 'ListNode dummy; tail = &dummy（上排是 S 后已接好的链，下排是还没接完的节点）',
  title: '第 5–6 行：造一个哨兵节点 S，tail 先指着它',
  text: '哨兵 S 本身不存答案数值，作用是让我们对“第一个接进来的节点”和“后面接进来的节点”用同一句话 `tail->next = ...` 处理。最后第 22 行返回的是 `S.next`。',
  tone: 'info'
});

while (l1 !== null && l2 !== null) {
  const takeLeft = meta[l1].val <= meta[l2].val;
  frames.push({
    rows: makeRows(),
    graph: buildGraph({ hlId: takeLeft ? l1 : l2, hlCls: 'compare' }),
    lines: [7, 8],
    vars: { 'list1->val': meta[l1].val, 'list2->val': meta[l2].val, 选择: takeLeft ? 'list1' : 'list2' },
    caption: `比较 ${meta[l1].val} <= ${meta[l2].val}：${takeLeft ? '成立' : '不成立'}`,
    title: `第 8 行：${meta[l1].val} ${takeLeft ? '≤' : '>'} ${meta[l2].val}，本轮接 ${takeLeft ? l1 : l2}`,
    text: takeLeft
      ? `list1 当前节点 ${l1} 的值 ${meta[l1].val} 小于等于 list2 当前节点 ${l2} 的值 ${meta[l2].val}，走第 9–10 行（相等时优先接 list1，保持稳定）。`
      : `list1 当前值 ${meta[l1].val} 大于 list2 当前值 ${meta[l2].val}，条件不成立，走第 12–13 行 else 分支接 list2。`,
    tone: 'info'
  });

  const chosen = takeLeft ? l1 : l2;
  const oldTail = tail;
  nextMap[tail] = chosen;
  if (takeLeft) l1 = nextMap[chosen];
  else l2 = nextMap[chosen];
  frames.push({
    rows: makeRows(),
    graph: buildGraph({ changedFrom: oldTail }),
    lines: takeLeft ? [9, 10] : [12, 13],
    vars: { 'tail->next': chosen, 被覆盖: buggy && oldTail === 'S' ? '上一轮的 S.next' : '无（接在末尾）' },
    caption: `把 ${chosen} 接到 tail(${oldTail === 'S' ? '哨兵S' : meta[oldTail].val}) 后面`,
    title: `写入 tail->next = ${chosen}，${takeLeft ? 'list1' : 'list2'} 指针后移`,
    text: `第 ${takeLeft ? 9 : 12} 行把 ${chosen}(${meta[chosen].val}) 接在 ${oldTail === 'S' ? '哨兵 S' : oldTail} 后面，橙色箭头就是刚写的那根。随后第 ${takeLeft ? 10 : 13} 行把 ${takeLeft ? 'list1' : 'list2'} 移到它的 next（现在指向 ${(takeLeft ? l1 : l2) || '空'}）。` + (buggy ? '注意：tail 没有动，还停在哨兵 S 上！' : ''),
    tone: buggy && oldTail === 'S' ? 'warn' : 'info'
  });

  if (!buggy) {
    tail = nextMap[tail];
    frames.push({
      rows: makeRows(),
      graph: buildGraph({}),
      line: 15,
      vars: { tail: tail },
      caption: `tail 前进到刚接上的节点 ${tail}`,
      title: '第 15 行：tail 前进一步，指向刚接好的末尾',
      text: `执行 \`tail = tail->next;\`，tail 从 ${oldTail} 移到 ${tail}。这样下一轮 ` + '`tail->next`' + ` 写的就是新末尾的 next，不会覆盖前面的链接。`,
      tone: 'info'
    });
  } else {
    frames.push({
      rows: makeRows(),
      graph: buildGraph({ tailOnS: true }),
      line: 15,
      vars: { tail: '仍是 S（不动）' },
      caption: '错法把第 15 行换成注释：tail 永远停在哨兵 S',
      title: '错法第 15 行：tail 不前进，下一轮还会写 S.next',
      text: '错法删掉了 `tail = tail->next;`。`tail` 一直等于 `&dummy`（哨兵 S），所以下一轮不管选 list1 还是 list2，都执行 `S.next = ...`，把刚才写进 `S.next` 的节点地址直接覆盖掉。',
      tone: 'warn'
    });
  }
}

const rest = l1 !== null ? l1 : l2;
nextMap[tail] = rest;
frames.push({
  rows: makeRows(),
  graph: buildGraph({ changedFrom: rest !== null ? tail : null }),
  lines: l1 !== null ? [17, 18] : [20],
  vars: { 接上剩余: rest !== null ? (rest[0] === 'A' ? 'list1' : 'list2') : '两边都空' },
  caption: rest !== null ? `循环结束，把剩余的一整段接到 tail(${tail}) 后面` : '循环结束，两条链都已用完（或本来就都为空）',
  title: rest !== null ? `第 ${l1 !== null ? 18 : 20} 行：把剩下的链表整段接上去` : '第 20 行：剩下的一边是空，tail->next 写空',
  text: rest !== null
    ? `while 条件 ` + '`list1 != nullptr && list2 != nullptr`' + ` 不再成立，说明其中一条已经用完。把还没用完的整条链直接挂在 tail 后面即可，不用逐个节点搬。`
    : '两条链都已经没有剩余节点（或者输入一开始就是空的），给 tail->next 写上空指针。',
  tone: 'info'
});

const outIds = walkAfter('S');
const outVals = outIds.map(id => meta[id].val);
let c1 = 0, c2 = 0;
const correctVals = [];
while (c1 < na && c2 < nb) {
  if (A[c1] <= B[c2]) correctVals.push(A[c1++]);
  else correctVals.push(B[c2++]);
}
while (c1 < na) correctVals.push(A[c1++]);
while (c2 < nb) correctVals.push(B[c2++]);
const uniqueIdsOk = new Set(outIds).size === na + nb;
const wrong = buggy && (JSON.stringify(outVals) !== JSON.stringify(correctVals) || !uniqueIdsOk);

frames.push({
  rows: [
    { label: '合并结果', cells: outVals.length ? outVals.map(v => ({ v, cls: wrong ? 'warn' : 'answer' })) : [{ v: '空', cls: wrong ? 'warn' : 'answer' }], pointers: [], boxes: [] },
    { label: '正确答案', cells: correctVals.length ? correctVals.map(v => ({ v, cls: wrong ? 'answer' : 'dim' })) : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] }
  ],
  graph: buildGraph({}),
  line: 22,
  vars: wrong ? { 错法结果: '[' + outVals.join(',') + ']', 正确答案: '[' + correctVals.join(',') + ']' } : { 结果: '[' + outVals.join(',') + ']' },
  caption: `return dummy.next → [${outVals.join(',')}] · 答案JSON：` + JSON.stringify({ vals: outVals }),
  title: wrong ? `错法结果：返回 [${outVals.join(',')}]，正确应为 [${correctVals.join(',')}]` : (buggy ? `本例返回 [${outVals.join(',')}]（碰巧与正确答案一致）` : `返回 dummy.next：[${outVals.join(',')}]`),
  text: wrong
    ? `返回的链里只有 ${outVals.length} 个节点（输入共有 ${na + nb} 个）。因为 tail 一直停在哨兵 S，前面每轮写好的 S.next 都被后一轮覆盖，只剩最后覆盖留下的那一段还能从 S 走到。`
    : (buggy
      ? '本例两边的循环和收尾恰好没有发生有效覆盖（例如一边为空，或只进了一轮），错法碰巧与正确结果一致。点「示例1」或「错法典型 [1]|[2]」看覆盖过程。'
      : `从哨兵 S 的 next 出发依次走到底，得到 [${outVals.join(',')}]，共 ${outVals.length} 个节点，有序且一个不少。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔两条链表，例如 1 2 4 | 1 3 4，空写 []');
const parseSide = s => {
  const t = s.replace(/[\[\]]/g, '').trim();
  if (!t) return [];
  return t.split(/[\s,，]+/).filter(Boolean).map(Number);
};
const a = parseSide(parts[0]), b = parseSide(parts[1]);
if (a.length > 6 || b.length > 6) throw new Error('每条链表最多演示 6 个节点');
const all = a.concat(b);
if (all.some(v => !Number.isInteger(v) || v < -100 || v > 100)) throw new Error('节点数值需为 -100~100 的整数');
const sorted = arr => arr.every((v, i) => i === 0 || arr[i - 1] <= v);
if (!sorted(a) || !sorted(b)) throw new Error('两条输入链表都必须按从小到大排好序（题目要求）');
return { a, b };
"""

SPEC = {
    "id": "21",
    "title": "力扣 21 合并两个有序链表（哨兵 dummy 与 tail 指针）",
    "modes": [
        {"key": "main", "label": "与提交版一致（tail 随末尾前进）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：省掉 tail = tail->next", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选两条链：",
    "custom_placeholder": "格式：1 2 4 | 1 3 4（升序，空写 []）",
    "cases": [
        {"label": "示例1 [1,2,4]|[1,3,4]", "input": {"a": [1, 2, 4], "b": [1, 3, 4]}, "customText": "1 2 4 | 1 3 4"},
        {"label": "示例2 []|[]", "input": {"a": [], "b": []}, "customText": "[] | []"},
        {"label": "示例3 []|[0]", "input": {"a": [], "b": [0]}, "customText": "[] | [0]"},
        {"label": "手算 [1,4]|[1,3] 两个1不同节点", "input": {"a": [1, 4], "b": [1, 3]}, "customText": "1 4 | 1 3"},
        {"label": "错法典型 [1]|[2]", "input": {"a": [1], "b": [2]}, "customText": "1 | 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
