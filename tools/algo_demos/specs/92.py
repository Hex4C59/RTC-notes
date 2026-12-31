import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/92.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* reverseBetween(ListNode* head, int left, int right) {\n        ListNode dummy(0, head);\n        ListNode* before = &dummy;\n        for (int pos = 1; pos < left; ++pos) {\n            before = before->next;\n        }\n        ListNode* tail = before->next;\n        for (int step = 0; step < right - left; ++step) {\n            ListNode* moved = tail->next;\n            tail->next = moved->next;\n            before->next = moved;\n            moved->next = before->next;\n        }\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "before：区间左边的前驱，始终不动"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "tail：当前已反转段的尾节点，位置不动"
    },
    {
        "type": "badge",
        "color": "purple",
        "text": "moved：本轮摘下要头插到区间最前的节点；下方结果绿格为当前返回链"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "红框节点：moved->next 指向自身形成自环"
    },
    {
        "type": "fill",
        "color": "slate",
        "text": "灰底节点：从返回链表出发已经走不到的丢失节点"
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
const len = vals.length, L = input.left, R = input.right;
const nextMap = {};
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < len ? nid(i + 1) : null; });
nextMap.dm = nid(0);
let before = 'dm', tail = null, moved = null;
const frames = [];
const expectedIdx = Array.from({ length: len }, (_, i) => i);
const seg = expectedIdx.slice(L - 1, R).reverse();
for (let i = L - 1; i < R; i++) expectedIdx[i] = seg[i - (L - 1)];
const hasRepeat = ids => new Set(ids).size !== ids.length;
const makeGraph = () => {
  const live = new Set(walkSeq(nextMap.dm, nextMap));
  const clsMap = {};
  for (let i = 0; i < len; i++) {
    const id = nid(i);
    if (!live.has(id)) clsMap[id] = 'dim';
    else if (nextMap[id] === id) clsMap[id] = 'warn';
    else clsMap[id] = 'answer';
  }
  if (moved !== null && nextMap[moved] === moved) clsMap[moved] = 'warn';
  return linearGraph({
    vals, nextMap, dummies: [{ id: 'dm' }],
    ptrs: [{ id: before, text: 'before', color: 'blue' }, { id: tail, text: 'tail', color: 'orange' }, { id: moved, text: 'moved', color: 'purple' }],
    clsMap, straightMax: 96
  });
};
const pushF = (lines, opts) => {
  const seq = walkSeq(nextMap.dm, nextMap);
  frames.push(Object.assign({
    rows: [{ label: '结果', cells: seqCells(seq, vals, hasRepeat(seq) ? 'warn' : 'answer'), pointers: [], boxes: [] }],
    graph: makeGraph(), lines
  }, opts));
};

pushF([4, 5], {
  vars: { 区间: `[${L}, ${R}]`, 待反转下标: expectedIdx.slice(L - 1, R).map((v, i) => L - 1 + i).join(',') },
  caption: `区间 [${L}, ${R}]（第 ${L}~${R} 个节点，对应原下标 ${L - 1}~${R - 1}）原地反转`,
  title: '头插法反转子区间：每次把 tail 的下一个节点搬到区间最前面',
  text: 'before 停在区间左边的前一个节点，tail 固定在区间原首节点（它始终是「已反转部分」的尾节点，新搬来的节点插在它后面）。',
  tone: 'info'
});

for (let pos = 1; pos < L; pos++) {
  before = nextMap[before];
}
pushF([5, 6, 7, 8], {
  vars: { before: nodeText(before, vals), pos移动: L - 1 },
  caption: `before 从 dummy 前进 ${L - 1} 步，落在区间前一位 ${nodeText(before, vals)}`,
  title: `定位区间前驱 before = ${nodeText(before, vals)}`,
  text: 'before 的 next 指向当前区间的第一个节点；每次反转完一部分，before 始终不动，新区间头总是接在 before 后面。',
  tone: 'info'
});

tail = nextMap[before];
pushF([9], {
  vars: { tail: nodeText(tail, vals), before: nodeText(before, vals) },
  caption: `tail = before->next = ${nodeText(tail, vals)}（它始终停在区间未反转部分的尾部）`,
  title: `固定 tail 指针在 ${nodeText(tail, vals)}`,
  text: '接下来循环 right - left 次，每次把 tail->next（区间里下一个还没反转的节点）摘出来插到 before->next 的位置。',
  tone: 'info'
});

for (let step = 0; step < R - L; step++) {
  moved = nextMap[tail];
  const movedBefore = moved, tailNextBefore = nextMap[moved];
  nextMap[tail] = nextMap[moved]; // L12 common
  if (!buggy) {
    nextMap[moved] = nextMap[before]; // L13
    nextMap[before] = moved;          // L14
  } else {
    nextMap[before] = moved;          // buggy L13
    nextMap[moved] = nextMap[before]; // buggy L14: before->next is already moved -> self loop
  }
  const selfLoop = nextMap[moved] === moved;
  pushF([10, 11, 12, 13, 14], {
    graph: makeGraph(),
    vars: {
      step: step + 1,
      摘下节点moved: nodeText(moved, vals),
      'tail->next': nodeText(nextMap[tail], vals),
      'moved->next': nodeText(nextMap[moved], vals),
      自环: selfLoop ? 'moved->next 指向 moved 自己！' : '无'
    },
    caption: buggy
      ? `错法先 before->next = moved，再 moved->next = before->next：右边读到的 before->next 已经是 moved，于是 moved 自环！`
      : `第 ${step + 1}/${R - L} 次头插：把 ${nodeText(moved, vals)} 搬到 before 后面，区间头变为 ${nodeText(moved, vals)}`,
    title: selfLoop
      ? `出现自环：${nameOf(idxOf(moved))} 的 next 指向它自己`
      : `头插完成：区间头部新增 ${nameOf(idxOf(moved))}`,
    text: buggy
      ? '两行赋值顺序颠倒时，L13 已经把 before->next 更新为 moved，L14 再读 before->next 得到的就是 moved 本身，结果给 moved 打了一个自环，而 tail 后面的链也被截断了。'
      : '先 tail->next = moved->next 跳过 moved；再 moved->next = before->next 让 moved 指向旧区间头；最后 before->next = moved 接到前驱后面。',
    tone: selfLoop ? 'warn' : 'info'
  });
}

const seqIds = walkSeq(nextMap.dm, nextMap);
const ansIdx = seqIds.map(idxOf);
const ansMatch = ansIdx.length === expectedIdx.length && ansIdx.every((v, i) => v === expectedIdx[i]);
pushF([16], {
  lines: [16],
  vars: { 返回下标: '[' + ansIdx.join(',') + ']', 正确下标: '[' + expectedIdx.join(',') + ']', 正确: ansMatch ? '是' : '否' },
  caption: `return dummy.next：原节点下标 [${ansIdx.join(',')}]（正确 [${expectedIdx.join(',')}]） · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: buggy
    ? (ansMatch ? '本例区间长度为 1（零次搬动），错法碰巧也正确' : `错法结果异常：[${ansIdx.join(',')}]（出现自环或节点丢失）`)
    : `反转区间 [${L}, ${R}] 完成：[${ansIdx.join(',')}]`,
  text: buggy
    ? '红框节点 next 指向自身形成环；下方序列末尾重复的下标表示沿 next 走又回到已访问节点。灰底节点则是从返回链上已经走不到的节点。'
    : '用原节点下标序列作为答案JSON，即使值有重复也能验证节点地址顺序完全正确。',
  tone: buggy && !ansMatch ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请写成「节点值序列 | left right」，如 1 2 3 4 5 | 2 4');
const raw = parts[0].replace(/^\[|\]$/g, '').trim();
const vals = raw && raw !== '空' && raw !== '-' ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (!vals.length || vals.length > 8) throw new Error('链表节点数需为 1~8 个');
if (vals.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点数值需为 -50~50 的整数');
const lr = parts[1].split(/[\s,，]+/).filter(Boolean).map(Number);
if (lr.length !== 2 || lr.some(v => !Number.isInteger(v))) throw new Error('left 和 right 需写成两个整数，如 2 4');
const [left, right] = lr;
if (left < 1 || right < left || right > vals.length) throw new Error(`需满足 1 <= left <= right <= ${vals.length}`);
return { vals, left, right };
"""

SPEC = {
    "id": "92",
    "title": "力扣 92 反转链表 II（区间头插法）",
    "modes": [
        {"key": "main", "label": "提交版：先 moved->next 再 before->next", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：交换第 13、14 行赋值顺序", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "链表与区间：",
    "custom_placeholder": "1~8 个整数 | left right，如 1 2 3 4 5 | 2 4",
    "cases": [
        {"label": "1 2 3 4 5 反转 2..4（正 [0,3,2,1,4] / 错 [0,3,3]）", "input": {"vals": [1, 2, 3, 4, 5], "left": 2, "right": 4}, "customText": "1 2 3 4 5 | 2 4"},
        {"label": "笔记错法 1 2 3 反转 2..3（正 [0,2,1] / 错 [0,2,2]）", "input": {"vals": [1, 2, 3], "left": 2, "right": 3}, "customText": "1 2 3 | 2 3"},
        {"label": "左端从 1 开始 1 2 | 1 2（正 [1,0] / 错 [1,1]）", "input": {"vals": [1, 2], "left": 1, "right": 2}, "customText": "1 2 | 1 2"},
        {"label": "同值搬地址 3 3 3 1（正 [2,1,0,3] / 错 [2,2]）", "input": {"vals": [3, 3, 3, 1], "left": 1, "right": 3}, "customText": "3 3 3 1 | 1 3"},
        {"label": "区间长度 1 碰巧同（碰巧同 [0]）", "input": {"vals": [7], "left": 1, "right": 1}, "customText": "7 | 1 1"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
