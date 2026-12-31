import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/23.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = '#include <queue>\n#include <vector>\n\nclass Solution {\npublic:\n    ListNode* mergeKLists(std::vector<ListNode*>& lists) {\n        auto later = [](ListNode* a, ListNode* b) { return a->val > b->val; };\n        std::priority_queue<ListNode*, std::vector<ListNode*>, decltype(later)> pending(\n            later);\n        for (auto* head : lists) {\n            if (head != nullptr) pending.push(head);\n        }\n        ListNode dummy(0);\n        ListNode* tail = &dummy;\n        while (!pending.empty()) {\n            ListNode* first = pending.top();\n            pending.pop();\n            first->next = nullptr;\n            if (first->next != nullptr) pending.push(first->next);\n            tail->next = first;\n            tail = first;\n        }\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "fill",
        "color": "orange",
        "text": "橙底节点/格子：当前在小顶堆 pending 里的候选（每链至多一个）"
    },
    {
        "type": "badge",
        "color": "blue",
        "text": "top 徽章：堆顶最小候选；蓝底节点：本轮刚弹出的 first"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "下方底部节点行 / 「合并链」绿格：已接入 dummy.next 的结果链"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "slate",
        "text": "灰底原位置节点：后继未入堆而滞留在原链上的丢失节点"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "底部绿链：错法只能接上最初进堆的那几个链头"
    }
]

GENERATOR_JS = r"""
const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const buggy = modeKey === 'buggy';
const nid = i => 'n' + i;
const idxOf = id => (/^n\d+$/.test(id || '') ? Number(id.slice(1)) : -1);
const nameOf = i => LETTERS[i] || ('N' + i);
const nodeText = (id, vals) => {
  if (id === null || id === undefined) return 'nullptr';
  if (!/^n\d+$/.test(id)) return 'dummy';
  return nameOf(idxOf(id)) + '(' + vals[idxOf(id)] + ')';
};
// Walk next chain; on cycle append the repeated node once and stop (matches C++ walkIdx).
const walkSeq = (start, map) => {
  const out = [], seen = new Set();
  let cur = start;
  const lim = Object.keys(map).length + 5;
  while (cur !== null && cur !== undefined && out.length < lim) {
    out.push(cur);
    if (seen.has(cur)) break;
    seen.add(cur);
    cur = map[cur] !== undefined ? map[cur] : null;
  }
  return out;
};
const seqCells = (ids, vals, clsName) => ids.length
  ? ids.map((id, i) => ({ v: vals[idxOf(id)], cls: (clsName || 'answer'), title: '节点' + nameOf(idxOf(id)), hideIndex: true }))
  : [{ v: '空', cls: 'placeholder', hideIndex: true }];
const linearGraph = cfg => {
  const baseY = cfg.baseY || 130;
  const startX = cfg.startX || 140;
  const dx = cfg.dx || 94;
  const pos = {};
  cfg.vals.forEach((v, i) => { pos[nid(i)] = { x: startX + i * dx, y: baseY }; });
  (cfg.dummies || []).forEach(d => { pos[d.id] = { x: d.x !== undefined ? d.x : 52, y: d.y !== undefined ? d.y : baseY, dummy: d }; });
  if (cfg.posMap) Object.keys(cfg.posMap).forEach(k => { pos[k] = Object.assign({}, pos[k] || {}, cfg.posMap[k]); });

  const colorOf = (u, v) => cfg.colorFn ? cfg.colorFn(u, v) : 'slate';
  const clsMap = cfg.clsMap || {};
  const nodes = Object.keys(pos).map(id => {
    const p = pos[id];
    const badges = [];
    (cfg.ptrs || []).forEach(pt => {
      if (pt.id === id && pt.id !== null && pt.id !== undefined) {
        badges.push({ text: pt.text, color: pt.color || 'blue', pos: pt.pos || 'top' });
      }
    });
    if (p.dummy) {
      return { id, x: p.x, y: p.y, w: 46, h: 38, label: p.dummy.label || 'd', sub: p.dummy.sub || 'dummy', cls: p.dummy.cls || 'dim', badges };
    }
    const i = idxOf(id);
    let cls = clsMap[id] || '';
    return { id, x: p.x, y: p.y, w: 52, h: 42, label: String(cfg.vals[i]), sub: nameOf(i), cls, badges, fontSize: 18 };
  });

  const straight = [], nonAdj = [];
  Object.keys(pos).forEach(u => {
    if (!(u in cfg.nextMap)) return;
    const v = cfg.nextMap[u] === undefined ? null : cfg.nextMap[u];
    if (v === null) {
      straight.push({ from: u, to: null, fromPort: 'right', label: '', color: 'slate', width: 1.3 });
      return;
    }
    if (!(v in pos)) return;
    const col = colorOf(u, v);
    const w = cfg.widthFn ? cfg.widthFn(u, v) : 1.9;
    if (u === v) {
      straight.push({ from: u, to: v, color: col, width: Math.max(2.4, w) });
      return;
    }
    const du = Math.hypot(pos[u].x - pos[v].x, pos[u].y - pos[v].y);
    if (du <= (cfg.straightMax || 98) && pos[v].x >= pos[u].x - 2 && !cfg.forceVia) {
      straight.push({ from: u, to: v, color: col, width: w });
    } else {
      nonAdj.push({ u, v, col, w, l: Math.min(pos[u].x, pos[v].x) + 6, r: Math.max(pos[u].x, pos[v].x) - 6, span: Math.abs(pos[u].x - pos[v].x) });
    }
  });

  nonAdj.sort((a, b) => a.span - b.span || a.u.localeCompare(b.u));
  const tracks = [];
  nonAdj.forEach(it => {
    let t = tracks.findIndex(list => list.every(o => it.r <= o.l || it.l >= o.r));
    if (t < 0) { t = tracks.length; tracks.push([]); }
    tracks[t].push(it);
    const yy = baseY + 46 + t * 21;
    straight.push({
      from: it.u, to: it.v, fromPort: 'bottom', toPort: 'bottom',
      via: [{ x: pos[it.u].x, y: yy }, { x: pos[it.v].x, y: yy }],
      color: it.col, width: it.w, label: (cfg.viaLabels && cfg.viaLabels[it.u]) || ''
    });
  });

  if (!nodes.length) nodes.push({ id: 'emptyNil', x: 90, y: baseY, shape: 'circle', r: 20, label: '∅', sub: '空链', cls: 'placeholder', badges: [] });
  const maxX = Math.max(550, ...nodes.map(n => n.x + (n.w || 40) / 2 + 70));
  const H = Math.max(235, baseY + 130 + tracks.length * 21);
  return { width: maxX, height: H, nodes, edges: straight };
};

const lists = input.lists.map(row => row.slice());
const k = lists.length;
const LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const allIds = [], valById = {}, subOf = {}, listOf = {}, origSlot = {};
let gid = 0;
for (let r = 0; r < k; r++) {
  for (let j = 0; j < lists[r].length; j++) {
    const id = nid(gid++);
    allIds.push(id); valById[id] = lists[r][j]; subOf[id] = LET[r] + (j + 1); listOf[id] = r;
    origSlot[id] = { x: 130 + j * 88, y: 96 + r * 88 };
  }
}
const nextMap = { dm: null };
allIds.forEach(id => {
  const r = listOf[id], j = Number(subOf[id].slice(1));
  const rowFirstGid = (() => { let s = 0; for (let q = 0; q < r; q++) s += lists[q].length; return s; })();
  const idxInRow = allIds.indexOf(id) - rowFirstGid;
  nextMap[id] = idxInRow + 1 < lists[r].length ? allIds[allIds.indexOf(id) + 1] : null;
});
const listHead = [];
for (let r = 0; r < k; r++) {
  const firstId = allIds.find(id => listOf[id] === r) || null;
  listHead[r] = firstId;
}
const heap = [];
allIds.forEach(id => { if (nextMap[id] !== null || true) {} });
for (let r = 0; r < k; r++) if (listHead[r] !== null) heap.push(listHead[r]);
let tail = 'dm';
const resIds = [];
let lastPopped = null, phase = 'init';
const frames = [];

const minInHeap = () => {
  if (!heap.length) return null;
  let best = heap[0];
  for (const id of heap) if (valById[id] < valById[best]) best = id;
  return best;
};
const fmtHeap = () => {
  if (!heap.length) return '空';
  return heap.slice().sort((a, b) => valById[a] - valById[b]).map(id => `${subOf[id]}(${valById[id]})`).join(', ');
};
const buildGraph = () => {
  const nodes = [], edges = [];
  const yRes = 96 + k * 88 + 64;
  for (let r = 0; r < k; r++) {
    nodes.push({ id: 'tag' + r, x: 50, y: 96 + r * 88, w: 34, h: 28, label: LET[r], sub: '', cls: 'placeholder', badges: [] });
    if (listHead[r] !== null) {
      edges.push({ from: 'tag' + r, to: listHead[r], color: 'slate', width: 1.3, dashed: true, label: '' });
    }
  }
  allIds.forEach(id => {
    const inRes = resIds.includes(id);
    const ri = inRes ? resIds.indexOf(id) : -1;
    const pos = inRes ? { x: 130 + ri * 72, y: yRes } : origSlot[id];
    let cls = '';
    if (id === lastPopped) cls = 'active';
    else if (heap.includes(id)) cls = 'compare';
    else if (inRes) cls = 'answer';
    const badges = [];
    const topId = minInHeap();
    if (id === topId && phase !== 'done' && id !== lastPopped) badges.push({ text: 'top', color: 'blue' });
    if (id === tail && tail !== 'dm' && phase !== 'done') badges.push({ text: 'tail', color: 'green', pos: 'bottom' });
    nodes.push({ id, x: pos.x, y: pos.y, w: 48, h: 36, label: String(valById[id]), sub: subOf[id], cls, badges, fontSize: 16 });
  });
  allIds.forEach(u => {
    const v = nextMap[u];
    if (v !== null && v !== undefined && v !== 'dm') {
      const uRes = resIds.includes(u);
      edges.push({ from: u, to: v, color: uRes ? 'green' : 'slate', width: uRes ? 2.3 : 1.7, label: '' });
    }
  });
  if (resIds.length) {
    const lastId = resIds[resIds.length - 1];
    edges.push({ from: lastId, to: null, fromPort: 'right', label: '', color: 'green', width: 1.4 });
  }
  if (!nodes.length) nodes.push({ id: 'nil23', x: 110, y: 80, shape: 'circle', r: 22, label: '∅', sub: '无输入链表', cls: 'placeholder', badges: [] });
  const maxListLen = k ? Math.max(...lists.map(r => r.length)) : 0;
  const maxX = Math.max(550, 130 + maxListLen * 88 + 40, 130 + Math.max(1, resIds.length) * 72 + 50);
  const height = k ? yRes + 100 : 230;
  return { width: maxX, height, nodes, edges };
};
const buildRows = () => {
  const rows = [];
  for (let r = 0; r < k; r++) {
    const idsInRow = allIds.filter(id => listOf[id] === r);
    const cells = lists[r].map((v, j) => {
      const id = idsInRow[j];
      const cls = resIds.includes(id) ? 'answer' : (id === lastPopped ? 'active' : (heap.includes(id) ? 'compare' : 'dim'));
      return { v, cls, title: subOf[id] };
    });
    const ptrs = [];
    if (listHead[r] !== null) ptrs.push({ idx: idsInRow.indexOf(listHead[r]), label: '头', pos: 'top', color: 'blue' });
    if (!rows.length || true) rows.push({ label: LET[r] + '链', cells, pointers: ptrs, boxes: [] });
  }
  rows.push({
    label: '合并链',
    cells: resIds.length ? resIds.map((id, i) => ({ v: valById[id], cls: i === resIds.length - 1 && id === lastPopped ? 'active' : 'answer', hideIndex: true })) : [{ v: '空', cls: 'placeholder', hideIndex: true }],
    pointers: (tail !== 'dm' && resIds.length) ? [{ idx: resIds.length - 1, label: 'tail', pos: 'bottom', color: 'green' }] : [],
    boxes: []
  });
  return rows;
};
const pushF = (lines, opts) => frames.push(Object.assign({
  rows: buildRows(), graph: buildGraph(), lines, vars: { 堆内候选: fmtHeap(), 已合并节点数: resIds.length }
}, opts));

const totalN = allIds.length;
const expectedVals = allIds.map(id => valById[id]).sort((a, b) => a - b);

pushF([7, 8, 9], {
  vars: { 链表条数: k, 节点总数: totalN },
  caption: `later(a,b) 返回 a->val > b->val，因此 priority_queue 是小顶堆（堆顶值最小）`,
  title: '先定义「值大优先级低」的比较器和小顶堆',
  text: '堆里存的是节点地址而不是数值；比较器负责按节点 val 排序，弹出地址后仍能访问这个节点和它的 next。',
  tone: 'info'
});
phase = 'heap';
pushF([10, 11, 12], {
  vars: { 初始候选: fmtHeap(), 非空链头数: heap.length },
  caption: k ? `把每条非空链的头节点放进堆里，空链跳过：初始候选 ${fmtHeap()}` : '输入没有任何链表，堆为空',
  title: '初始入堆：每条非空链只放一个当前链头',
  text: '每条链本身升序，所以当前还没被取走的最小值只可能是它的链头。其他链的候选继续留在堆里不动。',
  tone: 'info'
});

if (!heap.length) {
  pushF([15], {
    caption: 'pending 为空，while 循环一次也不执行',
    title: '没有候选节点：直接跳到返回',
    text: '无论是 k = 0 还是每条链都是空链表，dummy.next 都保持 nullptr，返回空链表。',
    tone: 'info'
  });
} else {
  let guard = 0;
  while (heap.length && guard++ < 80) {
    // Frame A: top + pop + (main push successor | buggy cut first)
    const first = minInHeap();
    const fi = heap.indexOf(first);
    heap.splice(fi, 1);
    const origNext = nextMap[first];
    const myList = listOf[first];
    lastPopped = first;
    let pushedId = null;
    if (!buggy) {
      if (origNext !== null) { heap.push(origNext); pushedId = origNext; }
      pushF([16, 17, 18], {
        tone: 'info',
        vars: { 弹出节点: `${subOf[first]}(${valById[first]})`, 补入堆后继: pushedId === null ? 'nullptr（本链已取完）' : `${subOf[pushedId]}(${valById[pushedId]})` },
        caption: `top+pop 弹出最小的 ${subOf[first]}(${valById[first]})，先把它在原链的后继放入堆`,
        title: pushedId !== null
          ? `弹出 ${subOf[first]}(${valById[first]})，把它的后继 ${subOf[pushedId]}(${valById[pushedId]}) 补进堆`
          : `弹出 ${subOf[first]}(${valById[first]})，它已是所在链的最后一个节点`,
        text: pushedId !== null
          ? `后继 ${subOf[pushedId]}(${valById[pushedId]}) 现在成为这条链的新候选（橙底格），下一轮就能和其他链的候选一起比较；其余链的候选没有动。`
          : `这条链的所有节点都已进入堆或已被取走，不需要再补新候选，其他链的候选保持不变。`,
      });
    } else {
      nextMap[first] = null; // L18 buggy cut BEFORE testing first->next
      if (nextMap[first] !== null) { heap.push(nextMap[first]); pushedId = nextMap[first]; }
      listHead[myList] = origNext; // logical remaining head tracker
      pushF([16, 17, 18, 19], {
        tone: origNext !== null ? 'warn' : 'info',
        vars: { 弹出节点: `${subOf[first]}(${valById[first]})`, 原后继: origNext === null ? 'nullptr' : `${subOf[origNext]}(${valById[origNext]})`, 实际补入堆: '无（first->next 已是空）' },
        caption: `错法先 first->next = nullptr（第 18 行），再判断 first->next 永假，后继${origNext !== null ? ' ' + subOf[origNext] + ' 被丢下' : '为空'} `,
        title: origNext !== null
          ? `错法切断了通往 ${subOf[origNext]}(${valById[origNext]}) 的边，后继进不了堆`
          : `弹出 ${subOf[first]}(${valById[first]})：本例它恰好是链尾，暂时没有多丢节点`,
        text: origNext !== null
          ? `正确做法先读 first->next 压入堆、再断开；错法顺序反过来后 first->next 已经是 nullptr，第 19 行 if 条件永远为假，后面的 ${subOf[origNext]} 等节点（灰底留在原处）再也没有机会进堆。`
          : `虽然顺序写反了，但这个节点后面本来就没有节点（next 为 nullptr），所以这一次没有额外丢失后继。`,
      });
    }

    // Frame B: detach (main L19) + attach tail->next + advance tail
    if (!buggy) nextMap[first] = null; // main L19 detach
    nextMap[tail] = first;
    tail = first;
    resIds.push(first);
    listHead[myList] = origNext;
    lastPopped = first;
    pushF(buggy ? [20, 21, 22] : [19, 20, 21, 22], {
      tone: 'info',
      vars: { 结果链长度: resIds.length, 当前结果尾: `${subOf[first]}(${valById[first]})` },
      caption: `把 ${subOf[first]}(${valById[first]}) 接到结果链末尾（tail->next = first），再让 tail 后移`,
      title: `结果链接入第 ${resIds.length} 个节点：${valById[first]}`,
      text: `下方「合并链」绿格就是当前从 dummy.next 出发能依次走到的节点。因为每次接的都是堆顶最小值，合并链始终保持升序。`,
    });
  }
}

phase = 'done'; lastPopped = null;
const ansVals = resIds.map(id => valById[id]);
const ansMatch = ansVals.length === expectedVals.length && ansVals.every((v, i) => v === expectedVals[i]);
pushF([23], {
  tone: buggy && !ansMatch ? 'warn' : (buggy ? 'info' : 'success'),
  vars: { 错法或提交返回: '[' + ansVals.join(',') + ']', 正确结果: '[' + expectedVals.join(',') + ']', 节点保留: `${ansVals.length}/${totalN}` },
  caption: `return dummy.next：返回数值序列 [${ansVals.join(',')}] · 答案JSON：${JSON.stringify(ansVals)}`,
  title: buggy
    ? (ansMatch ? `本例错法结果 [${ansVals.join(',')}] 碰巧与正确一致` : `错法只返回 [${ansVals.join(',')}]（${ansVals.length} 个），正确应为 [${expectedVals.join(',')}]（${totalN} 个）`)
    : `全部合并完成，返回升序链表 [${ansVals.join(',')}]`,
  text: buggy && !ansMatch
    ? `错法只把最初进堆的各链头弹出来接上了，每条链后面被切断的后继全部留在原地没进结果。答案JSON 比较结果链的数值序列，不受相等值先后次序影响。`
    : '答案JSON 为返回链表的升序数值数组；节点地址都直接复用原链表节点，没有 new 新节点。',
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t) throw new Error('请按「值序列 ; 值序列」格式输入各升序链；全部为空写 无，单条空链写 []');
if (t === '无' || t === '{}') return { lists: [] };
const segs = t.split(';').map(s => s.trim());
if (segs.length > 4) throw new Error('演示最多 4 条链表，请减少条数');
const lists = [];
let total = 0;
for (const seg0 of segs) {
  let seg = seg0;
  if (seg.startsWith('[') && seg.endsWith(']')) seg = seg.slice(1, -1).trim();
  let arr;
  if (!seg || seg === '空' || seg === '-') arr = [];
  else arr = seg.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (arr.length > 4) throw new Error('演示每条链最多 4 个节点');
  if (arr.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点值需为 -50~50 的整数');
  for (let i = 1; i < arr.length; i++) {
    if (arr[i] < arr[i - 1]) throw new Error('每条输入链表必须按升序排列（' + arr[i] + ' 小于前面的 ' + arr[i - 1] + '）');
  }
  total += arr.length;
  lists.push(arr);
}
if (total > 12) throw new Error('节点总数最多 12 个，当前 ' + total + ' 个');
return { lists };
"""

SPEC = {
    "id": "23",
    "title": "力扣 23 合并 K 个升序链表（按值小顶堆逐链补后继）",
    "modes": [
        {"key": "main", "label": "提交版：先补后继入堆，再断开接到结果尾", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：先断 first->next，再把它放回堆", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "各升序链表：",
    "custom_placeholder": "分号分隔各链，如 1 4 5 ; 1 3 4 ; 2 6（空链 []，全空写 无）",
    "cases": [
        {"label": "题面三链例（正 [1,1,2,3,4,4,5,6] / 错 [1,1,2]）", "input": {"lists": [[1, 4, 5], [1, 3, 4], [2, 6]]}, "customText": "1 4 5 ; 1 3 4 ; 2 6"},
        {"label": "笔记手算三链（正 [1,2,3,4,5] / 错 [1,2,3]）", "input": {"lists": [[1, 4], [2, 5], [3]]}, "customText": "1 4 ; 2 5 ; 3"},
        {"label": "重复含空链（正 [2,2,2] / 错 [2,2]）", "input": {"lists": [[2, 2], [], [2]]}, "customText": "2 2 ; [] ; 2"},
        {"label": "无链表 []（碰巧同 []）", "input": {"lists": []}, "customText": "无"},
        {"label": "单条空链 [[]]（碰巧同 []）", "input": {"lists": [[]]}, "customText": "[]"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
