import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/25.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* reverseKGroup(ListNode* head, int k) {\n        ListNode dummy(0, head);\n        ListNode* before = &dummy;\n        while (true) {\n            ListNode* last = before;\n            for (int step = 0; step < k && last != nullptr; ++step) {\n                last = last->next;\n            }\n            if (last == nullptr) break;\n            ListNode* after = last->next;\n            ListNode* first = before->next;\n            ListNode* current = first;\n            ListNode* previous = nullptr;\n            while (current != after) {\n                ListNode* next = current->next;\n                current->next = previous;\n                previous = current;\n                current = next;\n            }\n            before->next = previous;\n            before = first;\n        }\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "before：上一组末尾（本组翻转前的前驱）"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "last：本组第 k 个节点；after = last->next 是组后边界"
    },
    {
        "type": "fill",
        "color": "purple",
        "text": "prev（紫）：已翻转部分的当前头节点；下方绿格为返回链"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "slate",
        "text": "灰底节点：组尾接到 nullptr 后从 dummy.next 走不到的丢失后半段"
    },
    {
        "type": "badge",
        "color": "purple",
        "text": "错法 prev 从 nullptr 起步，每组尾部与后一组断开"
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
const len = vals.length, k = input.k;
const nextMap = {};
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < len ? nid(i + 1) : null; });
nextMap.dm = len ? nid(0) : null;
let before = 'dm', last = null, after = null, first = null, current = null, previous = null;
const frames = [];
const expectedIdx = [];
for (let s = 0; s + k <= len; s += k) {
  for (let j = s + k - 1; j >= s; j--) expectedIdx.push(j);
}
for (let s = Math.floor(len / k) * k; s < len; s++) expectedIdx.push(s);
const makeGraph = () => {
  const live = new Set(walkSeq(nextMap.dm, nextMap));
  const clsMap = {};
  for (let i = 0; i < len; i++) {
    const id = nid(i);
    if (!live.has(id)) clsMap[id] = 'dim';
    else clsMap[id] = 'answer';
  }
  if (first !== null) clsMap[first] = 'compare';
  return linearGraph({
    vals, nextMap, dummies: [{ id: 'dm' }],
    ptrs: [
      { id: before, text: 'before', color: 'blue' },
      { id: last, text: 'last', color: 'orange' },
      { id: current, text: 'cur', color: 'green' },
      { id: previous, text: 'prev', color: 'purple' }
    ], clsMap, straightMax: 96
  });
};
const pushF = (lines, opts) => {
  const seq = walkSeq(nextMap.dm, nextMap);
  frames.push(Object.assign({
    rows: [{ label: '返回链', cells: seqCells(seq, vals), pointers: [], boxes: [] }],
    graph: makeGraph(), lines
  }, opts));
};

pushF([4, 5, 6], {
  vars: { k: k, 长度: len, before: 'dummy' },
  caption: `每组满 ${k} 个节点就整组反转并接回主链，剩下不足 ${k} 个的尾段保持不动`,
  title: `K 个一组翻转：k = ${k}`,
  text: '用原节点字母（下标 0=A、1=B…）区分地址。每轮用 last 先探满 k 个节点，找到 after = last->next 作为本组右边界，再把这 k 个节点依次头插式翻转。',
  tone: 'info'
});

let round = 0;
while (true) {
  round++;
  last = before;
  for (let step = 0; step < k && last !== null; step++) last = nextMap[last];
  pushF([7, 8, 9, 10], {
    vars: { 轮次: round, last: nodeText(last, vals), before: nodeText(before, vals) },
    caption: `从 before（${nodeText(before, vals)}）出发走 ${k} 步探边界：last = ${nodeText(last, vals)}`,
    title: last === null ? 'last 提前到达 nullptr：剩余不足 k 个' : `探满一组：last 落在第 ${k} 个节点 ${nodeText(last, vals)}`,
    text: 'last 从 before 走 k 步后恰好落在本组第 k 个节点上；若中途变成空，说明后面剩下的节点不足 k 个。',
    tone: 'info'
  });
  if (last === null) {
    pushF([11], {
      vars: { 剩余未动节点: walkSeq(nextMap[before], nextMap).map(id => nameOf(idxOf(id))).join('→') || '无' },
      caption: '第 11 行 if (last == nullptr) break：剩余不足 k 个，保持原样不再翻转',
      title: '剩余不足 k 个，跳出外层循环',
      text: '注意判断是 last 本身为空（不是 last->next），所以恰好满 k 个的最后一组也会被正常翻转。',
      tone: 'info'
    });
    break;
  }
  after = nextMap[last];
  first = nextMap[before];
  current = first;
  previous = buggy ? null : after;
  pushF([12, 13, 14, 15], {
    vars: { first: nodeText(first, vals), after: nodeText(after, vals), previous初值: nodeText(previous, vals) },
    caption: buggy
      ? `错法把 previous 初始化为 nullptr（正确应为 after=${nodeText(after, vals)}）：本组翻完后尾部接的是 nullptr，后面的 ${nodeText(after, vals)} 链丢了！`
      : `准备翻转本组 [${nodeText(first, vals)} … ${nodeText(last, vals)}]：previous 从 after=${nodeText(after, vals)} 起步，正好能把新链尾部接回后半段`,
    title: buggy ? '错法让 previous 从 nullptr 开始：组尾会断开后面的链' : `翻转边界：current 从 first 走到 after 为止`,
    text: '内层循环每次把 current->next 指向 previous。因为 previous 初值是 after，翻完之后原组最后一个节点（现在的组尾）的 next 自然指向 after，无缝接回后半段。错法把初值改成 nullptr，组尾就会指向空。',
    tone: buggy ? 'warn' : 'info'
  });
  let innerGuard = 0;
  while (current !== after && innerGuard++ < 12) {
    const nextId = nextMap[current];
    nextMap[current] = previous;
    previous = current;
    current = nextId;
    pushF([16, 17, 18, 19, 20], {
      vars: { previous: nodeText(previous, vals), current: nodeText(current, vals), next: nodeText(nextId, vals) },
      caption: `翻转一步：${nodeText(previous, vals)} 的 next 改为 ${nodeText(nextMap[previous], vals)}；previous 移到该节点，current 前进到 ${nodeText(current, vals)}`,
      title: `组内反转：${nodeText(previous, vals)} 成为新的已翻部分头`,
      text: '观察紫色 prev 徽章沿本组节点逐个移动，下方「返回链」绿框或底部连回主链的箭头同步变化。',
      tone: 'info'
    });
  }

  const groupHeadNode = previous;
  nextMap[before] = previous;
  before = first;
  pushF([22, 23], {
    vars: { 本组新头: nodeText(groupHeadNode, vals), 新before组尾: nodeText(before, vals), 组尾next指向: nodeText(nextMap[first], vals) },
    caption: `前驱 next 接到本组反转后的组头 ${nodeText(groupHeadNode, vals)}；原组首 ${nodeText(first, vals)} 成为新组尾（next=${nodeText(nextMap[first], vals)}），before 移到它上面`,
    title: buggy && nextMap[first] === null ? '组尾 next 是 nullptr：主链和后半段断开！' : '本组接回主链，before 移到本组组尾',
    text: buggy && nextMap[first] === null
      ? `灰底的后半段节点（${vals.map((v, i) => (!walkSeq(nextMap.dm, nextMap).includes(nid(i)) ? nameOf(i) : null)).filter(Boolean).join('、') || '无'}）已经从 dummy 链上走不到了，下一轮 last 很快也会撞到空指针退出。`
      : 'before 更新为 first（原组第一个节点，翻转后它已变成组尾），下一轮从它的后面接着探 k 个节点。',
    tone: buggy && nextMap[first] === null ? 'warn' : 'info'
  });
}

const seqIds = walkSeq(nextMap.dm, nextMap);
const ansIdx = seqIds.map(idxOf);
const ansMatch = ansIdx.length === expectedIdx.length && ansIdx.every((v, i) => v === expectedIdx[i]);
pushF([25], {
  lines: [25],
  vars: { 返回下标: '[' + ansIdx.join(',') + ']', 正确下标: '[' + expectedIdx.join(',') + ']', 返回节点数: seqIds.length },
  caption: `return dummy.next：返回链下标 [${ansIdx.join(',')}]（正确 [${expectedIdx.join(',')}]） · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: buggy ? (ansMatch ? '错法本例结果碰巧完整正确' : `错法只返回了 [${ansIdx.map(i => nameOf(i)).join(',') || '空'}]，丢失后半段节点`) : '分组翻转完成，链表完整',
  text: buggy && !ansMatch
    ? '灰底节点还留在内存里，但从返回指针 dummy.next 出发已经走不到它们了。原因是每一组翻完后组尾都接了 nullptr 而不是下一组的开头，第一轮后链就断了。'
    : '下方绿格和图中绿框节点都是从返回指针依次能到达的原节点，顺序应与按 k 分组反转后的原下标序列完全一致。',
  tone: buggy && !ansMatch ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请写成「节点值序列 | k」，如 1 2 3 4 5 | 3（空链写 [] | 3）');
const raw = parts[0].replace(/^\[|\]$/g, '').trim();
const vals = raw && raw !== '空' && raw !== '-' ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (vals.length > 8) throw new Error('节点数最多 8 个');
if (vals.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点数值需为 -50~50 的整数');
if (!/^\d+$/.test(parts[1])) throw new Error('k 必须是正整数');
const k = Number(parts[1]);
if (k < 1 || k > 8) throw new Error('k 需在 1~8 之间');
return { vals, k };
"""

SPEC = {
    "id": "25",
    "title": "力扣 25 K 个一组翻转链表（先探组尾再接回）",
    "modes": [
        {"key": "main", "label": "提交版：previous 初值 = after", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：previous 初值写成 nullptr", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "链表与组大小：",
    "custom_placeholder": "0~8 个整数 | k（1~8），如 1 2 3 4 5 | 3",
    "cases": [
        {"label": "笔记例 1 2 3 4 5 k=3（正 [2,1,0,3,4] / 错 [2,1,0]）", "input": {"vals": [1, 2, 3, 4, 5], "k": 3}, "customText": "1 2 3 4 5 | 3"},
        {"label": "单节点 k=1（碰巧同 [0]）", "input": {"vals": [1], "k": 1}, "customText": "1 | 1"},
        {"label": "恰好一组 after空（碰巧同 [2,1,0]）", "input": {"vals": [1, 2, 3], "k": 3}, "customText": "1 2 3 | 3"},
        {"label": "同值分组 2 2 2 2（正 [1,0,3,2] / 错 [1,0]）", "input": {"vals": [2, 2, 2, 2], "k": 2}, "customText": "2 2 2 2 | 2"},
        {"label": "k=1 逐个点也会断（正 [0,1] / 错 [0]）", "input": {"vals": [3, 4], "k": 1}, "customText": "3 4 | 1"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
