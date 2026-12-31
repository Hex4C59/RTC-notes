import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/142.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* detectCycle(ListNode* head) {\n        ListNode* slow = head;\n        ListNode* fast = head;\n        while (fast != nullptr && fast->next != nullptr) {\n            slow = slow->next;\n            fast = fast->next->next;\n            if (slow == fast) {\n        ListNode* finder = slow;\n                while (finder != slow) {\n                    finder = finder->next;\n                    slow = slow->next;\n                }\n            return slow;\n            }\n        }\n        return nullptr;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "slow（蓝框节点）：每次走 1 步"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "fast（橙框节点）：每次走 2 步"
    },
    {
        "type": "fill",
        "color": "purple",
        "text": "紫色节点 / 紫徽章 finder：第二阶段从头出发的指针"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "错法直接返回的相遇点（红底节点 slow），它不是环入口"
    },
    {
        "type": "badge",
        "color": "purple",
        "text": "finder 被错法直接设为 slow，第二阶段循环不执行"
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
const n = vals.length, pos = input.pos;
const nextMap = {};
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < n ? nid(i + 1) : (pos >= 0 ? nid(pos) : null); });
let slow = n > 0 ? nid(0) : null, fast = n > 0 ? nid(0) : null, finder = null;
const clsFor = (extra) => {
  const m = {};
  if (pos >= 0 && slow === null) m[nid(pos)] = 'answer';
  if (finder !== null) m[finder] = 'written';
  if (fast !== null) m[fast] = 'compare';
  if (slow !== null) m[slow] = (finder !== null ? (finder === slow ? 'answer' : 'warn') : 'active');
  Object.keys(extra || {}).forEach(k => { m[k] = extra[k]; });
  return m;
};
const ptrs = () => {
  const p = [];
  if (slow !== null) p.push({ id: slow, text: 'slow', color: 'blue' });
  if (fast !== null && fast !== slow) p.push({ id: fast, text: 'fast', color: 'orange' });
  else if (fast !== null && slow !== null) p.push({ id: fast, text: 'fast', color: 'orange' });
  if (finder !== null) p.push({ id: finder, text: 'finder', color: 'purple' });
  return p;
};
const makeGraph = (hl) => linearGraph({
  vals, nextMap, ptrs: ptrs(), clsMap: clsFor(hl),
  viaLabels: {}
});
const nodeRow = () => ({
  label: '节点',
  cells: vals.length ? vals.map((v, i) => ({ v, cls: clsFor()[nid(i)] || '', title: '节点' + nameOf(i) })) : [{ v: '空', cls: 'placeholder' }],
  pointers: [], boxes: []
});
const frames = [];
const pushF = (opts) => frames.push(Object.assign({ rows: [nodeRow()], graph: makeGraph() }, opts));

pushF({
  lines: [4, 5],
  vars: { slow: nodeText(slow, vals), fast: nodeText(fast, vals), 入口pos: pos },
  caption: `slow 和 fast 都从头节点出发（${pos >= 0 ? '尾节点 D 将指回下标 ' + pos + ' 的节点' : '这条链没有环'}）`,
  title: '初始化快慢指针：都指向 head',
  text: '所有节点卡片的位置固定不动，尾部那条绕回下方的箭头表示 next 指向更早的节点。阶段一用快慢指针判断是否相遇，阶段二再用 finder 找环入口地址。',
  tone: 'info'
});

let met = false;
while (fast !== null && nextMap[fast] !== null) {
  slow = nextMap[slow];
  fast = nextMap[nextMap[fast]];
  pushF({
    lines: [6, 7, 8],
    vars: { slow: nodeText(slow, vals), fast: nodeText(fast, vals) },
    caption: `slow 走 1 步到 ${nodeText(slow, vals)}，fast 走 2 步到 ${nodeText(fast, vals)}`,
    title: slow === fast ? '这一步后 slow == fast：在环内相遇！' : '快慢指针各走一步 / 两步',
    text: '只要 fast 和 fast->next 都非空就继续前进。如果链表无环，fast 会先走到末尾退出循环；如果有环，两指针最终会进入环并在环内相遇。',
    tone: slow === fast ? 'success' : 'info'
  });
  if (slow === fast) { met = true; break; }
}

if (!met) {
  pushF({
    lines: [17, 18],
    vars: { slow: nodeText(slow, vals), fast: nodeText(fast, vals), 返回: 'nullptr' },
    caption: 'fast 走到链尾，while 条件不成立，return nullptr · 答案JSON：-1',
    title: '没有环：返回空指针 nullptr',
    text: 'fast 每次跨两格，若没有环，它（或它的 next）必然先到达 nullptr。即使链上有重复数值，比较的是节点地址，也不会误判。',
    tone: 'success'
  });
  return frames;
}

pushF({
  lines: [9, 10],
  vars: { 相遇点: nodeText(slow, vals), 正确入口pos: pos, finder: nodeText(buggy ? slow : nid(0), vals) },
  caption: `第 9 行发现 slow == fast（都在相遇点 ${nodeText(slow, vals)}），进入第二阶段`,
  title: `相遇点不等于环入口！相遇在 ${nodeText(slow, vals)}`,
  text: '错法在一发现 slow==fast 时就直接把相遇点当成答案。相遇点只是「快指针追上慢指针的位置」，通常离环入口还有一段距离，必须再用 finder 从头和 slow 同步各走一步。',
  tone: buggy ? 'warn' : 'info'
});

finder = buggy ? slow : nid(0);
pushF({
  lines: [10],
  vars: { finder: nodeText(finder, vals), slow: nodeText(slow, vals) },
  caption: buggy ? `错法把 finder 直接设成 slow（${nodeText(slow, vals)}），下一步 while (finder != slow) 一次都不执行` : `正确版 finder = head（${nodeText(finder, vals)}），slow 停在相遇点`,
  title: buggy ? '错法跳过第二阶段查找，直接保留相遇点' : '第二阶段：finder 从头出发，slow 从相遇点出发',
  text: '数学性质：从头节点到环入口的距离，等于从相遇点沿环走到环入口的距离。因此两指针同速前进，第一次相等时的位置就是环入口。',
  tone: buggy ? 'warn' : 'info'
});

while (finder !== slow) {
  finder = nextMap[finder];
  slow = nextMap[slow];
  pushF({
    lines: [11, 12, 13],
    vars: { finder: nodeText(finder, vals), slow: nodeText(slow, vals) },
    caption: `finder 与 slow 同步前进一步：finder=${nodeText(finder, vals)}，slow=${nodeText(slow, vals)}`,
    title: finder === slow ? `finder 与 slow 在环入口 ${nodeText(finder, vals)} 汇合` : 'finder 与 slow 继续靠近',
    text: '两个指针都每次只走一个节点，指向同一地址时循环结束。',
    tone: finder === slow ? 'success' : 'info'
  });
}

const ret = buggy ? slow : finder;
pushF({
  lines: [15],
  vars: { 返回节点: nodeText(ret, vals), 返回池下标: idxOf(ret), 真正环入口: '下标 ' + pos },
  caption: `返回 ${nodeText(ret, vals)}（原下标 ${idxOf(ret)}） · 答案JSON：${JSON.stringify(idxOf(ret))}`,
  title: buggy
    ? (idxOf(ret) === pos ? `返回 ${nodeText(ret, vals)}（碰巧就是入口）` : `错法返回相遇点 ${nodeText(ret, vals)}，真正的环入口是 ${nameOf(pos)}`)
    : `找到环入口 ${nodeText(ret, vals)}`,
  text: buggy
    ? (idxOf(ret) === pos ? '本例相遇点恰好就是环入口，所以返回相遇点也碰巧正确；换「笔记例 A→B→C→D→B」就能看到返回 D 而非入口 B。' : `错法返回的是快慢指针的相遇点 ${nameOf(idxOf(ret))}（原下标 ${idxOf(ret)}），而题目要求返回环的入口节点 ${nameOf(pos)}。`)
    : '由于第二阶段在 finder == slow 处停止，finder 和 slow 都指向环入口节点。返回它的地址（用原下标记录）即正确答案。',
  tone: buggy && idxOf(ret) !== pos ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
const parts = t.split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请写成「节点值序列 | 入口下标」，如 6,4,8,2 | 1');
const raw = parts[0].replace(/^\[|\]$/g, '').trim();
const vals = raw && raw !== '空' && raw !== '-' ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (vals.length > 8) throw new Error('链表最多 8 个节点');
if (vals.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点数值需为 -50~50 的整数');
if (!/^-?\d+$/.test(parts[1])) throw new Error('环入口下标必须是整数（-1 表示无环，0~n-1 表示入口下标）');
const pos = Number(parts[1]);
if (pos < -1 || pos >= vals.length) throw new Error('pos 只能是 -1（无环）或 0~' + Math.max(0, vals.length - 1) + '（当前 n=' + vals.length + '）');
return { vals, pos };
"""

SPEC = {
    "id": "142",
    "title": "力扣 142 环形链表 II（快慢指针 + 双指针找环入口）",
    "modes": [
        {"key": "main", "label": "提交版：相遇后再用 finder 找入口", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：slow==fast 相遇后直接返回相遇点", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "链表与环入口：",
    "custom_placeholder": "值序列 | pos（-1 无环），如 6,4,8,2 | 1",
    "cases": [
        {"label": "A→B→C→D→B（正 1 / 错 3）", "input": {"vals": [6, 4, 8, 2], "pos": 1}, "customText": "6,4,8,2 | 1"},
        {"label": "长链入口 2（正 2 / 错 4）", "input": {"vals": [1, 2, 3, 4, 5, 6], "pos": 2}, "customText": "1,2,3,4,5,6 | 2"},
        {"label": "7 节点入口 3（正 3 / 错 4）", "input": {"vals": [3, 7, 9, 1, 4, 8, 5], "pos": 3}, "customText": "3,7,9,1,4,8,5 | 3"},
        {"label": "空链无环（碰巧同 -1）", "input": {"vals": [], "pos": -1}, "customText": "[] | -1"},
        {"label": "同值无环（碰巧同 -1）", "input": {"vals": [7, 7, 7], "pos": -1}, "customText": "7,7,7 | -1"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
