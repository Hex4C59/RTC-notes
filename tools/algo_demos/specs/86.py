import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/86.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* partition(ListNode* head, int x) {\n        ListNode smallDummy(0), largeDummy(0);\n        ListNode* small = &smallDummy;\n        ListNode* large = &largeDummy;\n        while (head != nullptr) {\n            ListNode* next = head->next;\n            // 错法：漏掉 head->next = nullptr，不切断旧 next\n            if (head->val < x) {\n                small->next = head;\n                small = head;\n            } else {\n                large->next = head;\n                large = head;\n            }\n            head = next;\n        }\n        small->next = largeDummy.next;\n        return smallDummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "head（蓝）：待处理的当前节点；s / l 是两个 dummy"
    },
    {
        "type": "badge",
        "color": "green",
        "text": "small：小链（< x）当前尾节点；蓝框节点属于小链"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "large：大链（>= x）当前尾节点；橙框节点属于大链"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "红底警示：节点同时被两条链串到、或链接后成环"
    },
    {
        "type": "badge",
        "color": "green",
        "text": "small 尾指针（漏断旧 next 会把后续节点带进链里）"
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

const vals = input.vals.slice();
const valAt = id => vals[idxOf(id)];
const len = vals.length, x = input.x;
const nextMap = { dms: null, dml: null };
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < len ? nid(i + 1) : null; });
let head = len ? nid(0) : null, small = 'dms', large = 'dml', savedNext = null;
const frames = [];
const hasCycle = start => {
  const seen = new Set(); let c = start;
  while (c !== null && c !== undefined) { if (seen.has(c)) return true; seen.add(c); c = nextMap[c]; }
  return false;
};
const makeGraph = (hlFrom, extraCls) => {
  const inSmall = new Set(walkSeq(nextMap.dms, nextMap).filter(id => id !== 'dms' && id !== 'dml'));
  const inLarge = new Set(walkSeq(nextMap.dml, nextMap).filter(id => id !== 'dml'));
  const clsMap = {};
  for (let i = 0; i < len; i++) {
    const id = nid(i);
    if (inSmall.has(id) && inLarge.has(id)) clsMap[id] = 'warn';
    else if (inSmall.has(id)) clsMap[id] = 'active';
    else if (inLarge.has(id)) clsMap[id] = 'compare';
    else if (id === head) clsMap[id] = '';
  }
  Object.assign(clsMap, extraCls || {});
  const ptrs = [
    { id: head, text: 'head', color: 'blue' },
    { id: small, text: 'small', color: 'green' },
    { id: large, text: 'large', color: 'orange' }
  ];
  return linearGraph({
    vals, nextMap,
    dummies: [{ id: 'dms', x: 38, y: 140, label: 's', sub: 'smallD', cls: 'dim' }, { id: 'dml', x: 94, y: 140, label: 'l', sub: 'largeD', cls: 'dim' }],
    baseY: 140, startX: 168, dx: 92, ptrs, clsMap, straightMax: 96
  });
};
const pushF = (lines, opts) => {
  const seq = walkSeq(nextMap.dms, nextMap).filter(id => id !== 'dms');
  frames.push({
    rows: [{ label: '小链头', cells: seqCells(seq, vals), pointers: [], boxes: [] }],
    graph: makeGraph(),
    lines, vars: (opts && opts.vars) || {}, caption: (opts && opts.caption) || '',
    title: (opts && opts.title) || '', text: (opts && opts.text) || '', tone: (opts && opts.tone) || 'info'
  });
};

pushF([4, 5, 6], {
  vars: { x: x, head: nodeText(head, vals), 蓝框: '已挂进小链（< x）的节点', 橙框: '已挂进大链（>= x）的节点' },
  caption: `准备把节点分成 < ${x}（小链 smallDummy）和 >= ${x}（大链 largeDummy）两组，保持各自相对顺序`,
  title: '初始化两条临时链：小链表头与大链表头',
  text: 's 代表 smallDummy，l 代表 largeDummy。蓝框节点表示当前 small 链上挂着的节点，橙框表示 large 链上的节点。正解每次先存 next 再把当前节点 head->next 置空，防止新旧链粘连。',
  tone: 'info'
});

let round = 0;
while (head !== null) {
  round++;
  savedNext = nextMap[head];
  if (!buggy) nextMap[head] = null;
  const cur = head;
  const wasCut = nextMap[cur] === null;
  pushF([7, 8, 9], {
    vars: { 当前处理: nodeText(cur, vals), 暂存next: nodeText(savedNext, vals), 原next已切断: wasCut ? '是' : '否（错法没断！）', 当前next指向: nodeText(nextMap[cur], vals) },
    caption: buggy
      ? `错法第 9 行没切断 next：${nodeText(cur, vals)} 的 next 还指着 ${nodeText(nextMap[cur], vals)}，直接去接新链会把后面的旧链一起带过去！`
      : `暂存 next=${nodeText(savedNext, vals)}，并把 ${nodeText(cur, vals)} 的 next 置空（下面绿箭头不再拖尾巴）`,
    title: buggy ? '错法漏断 head->next：旧链箭头仍然连着' : `第 8–9 行先存 next 再断开：处理 ${nodeText(cur, vals)}`,
    text: buggy ? '节点下方还连着原来的 next 箭头。如果它马上被挂到某条链的末尾，它就会把原来排在它后面的节点也一并接进这条链，最后还可能形成环。' : '切断当前节点的旧 next 后，它就像一颗干净的珠子，只会由我们指定接到哪条链的尾部。',
    tone: buggy ? 'warn' : 'info'
  });
  if (valAt(cur) < x) {
    nextMap[small] = cur; small = cur;
    pushF([10, 11, 12], {
      vars: { 归属: '小链（值 < x）', small: nodeText(small, vals) },
      caption: `${nodeText(cur, vals)} 的值 ${valAt(cur)} < ${x}，挂到小链尾，small 移到 ${nodeText(small, vals)}`,
      title: `归入小链：${nodeText(cur, vals)}`,
      text: 'small->next = head 把当前节点接到小链末尾，然后 small 指针前移到该节点。',
      tone: 'info'
    });
  } else {
    nextMap[large] = cur; large = cur;
    pushF([13, 14, 15], {
      vars: { 归属: '大链（值 >= x）', large: nodeText(large, vals) },
      caption: `${nodeText(cur, vals)} 的值 ${valAt(cur)} >= ${x}，挂到大链尾，large 移到 ${nodeText(large, vals)}`,
      title: `归入大链：${nodeText(cur, vals)}`,
      text: 'large->next = head 把当前节点接到大链末尾，然后 large 指针前移到该节点。',
      tone: 'info'
    });
  }
  head = savedNext;
}

nextMap[small] = nextMap.dml;
const cyc = hasCycle(nextMap.dms);
const retHead = nextMap.dms;
pushF([19], {
  graph: makeGraph(null, cyc ? { [small]: 'warn' } : {}),
  lines: [19],
  vars: { 'small->next': nodeText(nextMap[small], vals), 'largeDummy.next': nodeText(nextMap.dml, vals), 出现环: cyc ? '是！沿 next 会无限绕圈' : '否' },
  caption: `第 19 行 small->next = largeDummy.next：小链尾 ${nodeText(small, vals)} 接上 ${nodeText(nextMap.dml, vals)}${cyc ? '，链接后出现了环！' : '，两条链接成一条'}`,
  title: buggy && cyc ? '错法拼接后成环！从返回头走会绕回前面的节点' : '第 19 行把小链尾部接到大链头部',
  text: cyc
    ? '因为某些节点的旧 next 没切断，接回大链后，链上后面的节点又指回了前面已经走过的节点，形成有向环。真实力扣判题遍历返回链表时会死循环或超时。'
    : '两条链各自的相对顺序都没有变，小链（< x）整体在大链（>= x）前面。',
  tone: cyc ? 'warn' : 'info'
});

const seqIds = walkSeq(retHead, nextMap);
const ansIdx = seqIds.map(idxOf);
const finalCyc = hasCycle(retHead);
pushF([20], {
  lines: [20],
  rows: [{ label: '返回', cells: seqCells(seqIds, vals, finalCyc ? 'warn' : 'answer'), pointers: [], boxes: [] }],
  vars: { 返回下标序列: '[' + ansIdx.join(',') + ']', 是否有环: finalCyc ? '有环（末尾重复下标即重复经过的节点）' : '无环' },
  caption: `return smallDummy.next：沿返回链依次经过原下标 [${ansIdx.join(',')}]${finalCyc ? '（末尾重复表示绕环一圈后又回到该节点）' : ''} · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: finalCyc ? `错法返回链表带环：下标序列出现闭环 [${ansIdx.join(',')}]` : `返回分隔后的链表：[${ansIdx.map(i => nameOf(i)).join('→') || '空'}]`,
  text: finalCyc
    ? '下方序列最后一个下标与前面某个下标相同，表示走到这里时遇到了已经访问过的节点（成环）。正解应是不含重复地址的原下标排列。'
    : '返回链上的每个绿框节点都是原节点地址。即使同值（例如多个 2），相对先后顺序也与原链表保持一致。',
  tone: finalCyc ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请写成「节点值序列 | x」，如 2 1 | 2（空链表写 [] | 2）');
const raw = parts[0].replace(/^\[|\]$/g, '').trim();
const vals = raw && raw !== '空' && raw !== '-' ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (vals.length > 8) throw new Error('节点数最多 8 个');
if (vals.some(v => !Number.isInteger(v) || v < -20 || v > 20)) throw new Error('节点数值需为 -20~20 的整数');
if (!/^-?\d+$/.test(parts[1])) throw new Error('x 必须是整数');
const x = Number(parts[1]);
if (x < -20 || x > 20) throw new Error('x 需在 -20~20 之间');
return { vals, x };
"""

SPEC = {
    "id": "86",
    "title": "力扣 86 分隔链表（双 dummy 分链 + 切断旧 next）",
    "modes": [
        {"key": "main", "label": "提交版：每次先切断 head->next", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：不切断原 next 直接往两条链挂", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "链表与分隔值：",
    "custom_placeholder": "0~8 个整数 | x，如 2 1 | 2",
    "cases": [
        {"label": "笔记成环例 2 1 | 2（正 [1,0] / 错 [1,0,1]）", "input": {"vals": [2, 1], "x": 2}, "customText": "2 1 | 2"},
        {"label": "笔记手算 4 1 3 2 5 2 | 3（正 [1,3,5,0,2,4] / 错 [1,3,5,0,2,4,5]）", "input": {"vals": [4, 1, 3, 2, 5, 2], "x": 3}, "customText": "4 1 3 2 5 2 | 3"},
        {"label": "空链碰巧同（碰巧同 []）", "input": {"vals": [], "x": 2}, "customText": "[] | 2"},
        {"label": "等于 x 归后组（碰巧同 [0]）", "input": {"vals": [3], "x": 3}, "customText": "3 | 3"},
        {"label": "全部小于 x（碰巧同 [0,1]）", "input": {"vals": [1, 2], "x": 4}, "customText": "1 2 | 4"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
