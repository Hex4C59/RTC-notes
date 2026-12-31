import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/61.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* rotateRight(ListNode* head, int k) {\n        if (head == nullptr || head->next == nullptr) return head;\n        int length = 1;\n        ListNode* tail = head;\n        while (tail->next != nullptr) {\n            tail = tail->next;\n            ++length;\n        }\n        int shift = k % length;\n        if (shift == 0) return head;\n        ListNode* newTail = head;\n        for (int step = 1; step < length - shift; ++step) {\n            newTail = newTail->next;\n        }\n        newTail->next = nullptr;\n        tail->next = head;\n        ListNode* newHead = newTail->next;\n        return newHead;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "tail：原链尾节点（蓝）"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "newTail：旋转后的新尾节点（橙），它的下一个就是新头"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "紫徽章 newHead：保存的新头地址；绿框节点为最终返回链可达节点"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "红框节点：不在最终返回链上的原节点（返回链为空时全部标红）"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "错法顺序：先断 newTail->next，最后才读 newHead"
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
const headId = len ? nid(0) : null;
let tail = headId, length = len ? 1 : 0, newTail = headId, newHead = null;
const frames = [];
const graphNow = (retHead) => {
  const liveFromHead = new Set(walkSeq(headId, nextMap));
  const ansLive = new Set(retHead !== undefined ? walkSeq(retHead, nextMap) : []);
  const clsMap = {};
  for (let i = 0; i < len; i++) {
    const id = nid(i);
    if (retHead !== undefined) clsMap[id] = ansLive.has(id) ? 'answer' : 'warn';
    else if (!liveFromHead.has(id)) clsMap[id] = 'dim';
  }
  return linearGraph({
    vals, nextMap, ptrs: [
      { id: tail, text: 'tail', color: 'blue' },
      { id: newTail, text: 'newTail', color: 'orange' },
      { id: newHead, text: 'newHead', color: 'purple' }
    ], clsMap, straightMax: 96
  });
};
const pushF = (lines, opts, retHead) => {
  const seq = retHead !== undefined ? walkSeq(retHead, nextMap) : walkSeq(headId, nextMap);
  frames.push({
    rows: [{ label: retHead !== undefined ? '返回' : '当前链', cells: seqCells(seq, vals), pointers: [], boxes: [] }],
    graph: graphNow(retHead),
    lines, vars: (opts && opts.vars) || {}, caption: (opts && opts.caption) || '',
    title: (opts && opts.title) || '', text: (opts && opts.text) || '', tone: (opts && opts.tone) || 'info'
  });
};

pushF([4], {
  vars: { 长度len: len, k: k, 原链: '[' + vals.join(',') + ']' },
  caption: `head = ${nodeText(headId, vals)}，k = ${k}（右旋 k 位相当于移动后 k 个节点到最前面）`,
  title: len === 0 ? '空链表直接返回 head' : (len === 1 ? '只有一个节点，直接返回 head' : '先测量链表长度'),
  text: '节点卡片始终放在原位置不动，旋转只改变 next 箭头指向。最后下方「返回」行展示从返回指针出发依次能走到的原节点下标。',
  tone: 'info'
});

if (headId === null || nextMap[headId] === null) {
  const ans = len === 1 ? [0] : [];
  pushF([4], {
    vars: { 返回下标: '[' + ans.join(',') + ']' },
    caption: `第 4 行命中 head == nullptr || head->next == nullptr，直接返回 head（[${ans.join(',')}]） · 答案JSON：${JSON.stringify(ans)}`,
    title: '边界情况：空链或单节点无需旋转',
    text: '长度小于 2 时右旋任意整数位都还是原来的链表。',
    tone: 'success'
  }, headId);
  return frames;
}

tail = headId; length = 1;
while (nextMap[tail] !== null) {
  tail = nextMap[tail];
  length++;
}
pushF([5, 6, 7, 8, 9, 10], {
  vars: { length: length, tail: nodeText(tail, vals) },
  caption: `tail 走到原链尾 ${nodeText(tail, vals)}，测得 length = ${length}`,
  title: `测得链表长度 length = ${length}`,
  text: 'tail 接下来会被用来接成环：tail->next = head，使整条链表首尾相连。',
  tone: 'info'
});

const shift = k % length;
pushF([11, 12], {
  vars: { k: k, length: length, shift: shift },
  caption: `shift = k % length = ${k} % ${length} = ${shift}${shift === 0 ? '，旋转 0 位直接返回原 head' : ''}`,
  title: shift === 0 ? 'shift == 0：旋转后完全不变' : `只需右旋 shift = ${shift} 位`,
  text: '超过一圈的 k 取模后就只剩余数圈内的移动。shift=0 时连断链都不用做，所以错法这种输入也会碰巧正确。',
  tone: 'info'
});

if (shift === 0) {
  const ans = Array.from({ length: len }, (_, i) => i);
  pushF([12], {
    vars: { 返回下标: '[' + ans.join(',') + ']' },
    caption: `if (shift == 0) return head → [${ans.join(',')}] · 答案JSON：${JSON.stringify(ans)}`,
    title: 'shift 为 0，直接返回原 head',
    text: '右旋整数圈不改变链表结构，正错两版都在第 12 行直接返回。',
    tone: 'success'
  }, headId);
  return frames;
}

newTail = headId;
for (let step = 1; step < length - shift; step++) newTail = nextMap[newTail];
pushF([13, 14, 15, 16], {
  vars: { newTail: nodeText(newTail, vals), 断点后继: nodeText(nextMap[newTail], vals), 目标步数: length - shift - 1 },
  caption: `newTail 从头走 ${length - shift - 1} 步到 ${nodeText(newTail, vals)}，它的 next 就是新头`,
  title: `定位新尾 newTail = ${nodeText(newTail, vals)}`,
  text: `右旋 ${shift} 位后，新的第一段长度是 ${length - shift}。newTail 是新第一段的最后一个节点，断开后 newTail->next 将成为新头。`,
  tone: 'info'
});

if (!buggy) {
  newHead = nextMap[newTail];
  pushF([17], { vars: { newHead: nodeText(newHead, vals), newTail: nodeText(newTail, vals) }, caption: `第 17 行先读 newTail->next 存入 newHead = ${nodeText(newHead, vals)}（此时还没断链！）`, title: '正确顺序：先保存新头地址 newHead', text: '趁 newTail->next 还指着后半段开头时，先把这个地址存进 newHead。', tone: 'info' });
  nextMap[tail] = headId;
  pushF([18], { vars: { 操作: 'tail->next = head' }, caption: `tail（${nodeText(tail, vals)}）的 next 接到原 head（${nodeText(headId, vals)}），暂时闭合成一个环`, title: '第 18 行接环：tail->next = head', text: '现在所有节点在一个大环里，只差把新尾 newTail 的 next 切断。', tone: 'info' });
  nextMap[newTail] = null;
  pushF([19], { vars: { 操作: 'newTail->next = nullptr' }, caption: `断开 newTail（${nodeText(newTail, vals)}）的 next，环在正确位置断开成新链`, title: '第 19 行断环：newTail->next = nullptr', text: '此时从 newHead 出发恰好走完整条旋转后的链，并在 newTail 处结束为 nullptr。', tone: 'info' });
} else {
  nextMap[newTail] = null;
  pushF([17], { vars: { 错法操作: '先把 newTail->next 置空（新头地址丢失！）' }, caption: `错法第 17 行先执行 newTail->next = nullptr，把新头 ${nodeText(nextMap[headId], vals)} 与新尾断开，还没存它的地址！`, title: '错法第一步就切断新头，指针地址丢失', text: '正确版这一行是 ListNode* newHead = newTail->next;，错法把它和断链换到了后面。一旦先置空，新头的地址就再也读不到了。', tone: 'warn' });
  nextMap[tail] = headId;
  pushF([18], { vars: { 错法操作: 'tail->next = head' }, caption: `错法第 18 行再把原尾 ${nodeText(tail, vals)} 接到原 head，但此时两段链已经不是原来的接法`, title: '错法第二步接链 tail->next = head', text: '观察图中的新箭头走向：后半段与前半段已经被刚才的断链打乱了拓扑关系。', tone: 'warn' });
  newHead = nextMap[newTail];
  pushF([19], { vars: { newHead读到的值: nodeText(newHead, vals), 原因: 'newTail->next 在第 17 行已经被置成 nullptr' }, caption: `错法第 19 行才读 ListNode* newHead = newTail->next，读到 ${nodeText(newHead, vals)}（空指针）`, title: '错法读到的 newHead 是 nullptr！', text: 'newTail->next 早已是空，所以 newHead 被赋值为 nullptr。虽然后面还能连成别的链，但返回时用的是这个空 newHead。', tone: 'warn' });
}

const retId = newHead;
const seqIds = walkSeq(retId, nextMap);
const ansIdx = seqIds.map(idxOf);
pushF([20], {
  lines: [20],
  vars: { newHead: nodeText(newHead, vals), 返回下标: '[' + ansIdx.join(',') + ']' },
  caption: `return newHead → ${nodeText(newHead, vals)}，沿返回指针走到下标 [${ansIdx.join(',')}] · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: buggy ? (newHead === null ? '错法返回 nullptr，结果变成空链表！' : `错法返回 ${nodeText(newHead, vals)}`) : `返回新头 ${nodeText(newHead, vals)}，右旋 ${shift} 位完成`,
  text: buggy
    ? '图中灰/红底节点表示它们不在「返回」链上（原链被错法扭成了别的连接，只有返回链上的绿框节点才是函数真正交出的结果）。'
    : '从返回的新头出发沿 next 走，得到的原节点下标序列恰好是把原下标最后 shift 个移到最前面。',
  tone: buggy ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请写成「节点值序列 | k」，如 1 2 3 4 5 | 2（空链表写 [] | 9）');
const raw = parts[0].replace(/^\[|\]$/g, '').trim();
const vals = raw && raw !== '空' && raw !== '-' ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (vals.length > 8) throw new Error('节点数最多 8 个');
if (vals.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点数值需为 -50~50 的整数');
if (!/^\d+$/.test(parts[1])) throw new Error('k 必须是非负整数');
const k = Number(parts[1]);
if (k > 1000000000) throw new Error('k 最大 1000000000');
return { vals, k };
"""

SPEC = {
    "id": "61",
    "title": "力扣 61 旋转链表（先存新头再成环断环）",
    "modes": [
        {"key": "main", "label": "提交版：先读 newHead，再接环断环", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：把 newTail->next = nullptr 提到最前", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "链表与旋转量：",
    "custom_placeholder": "0~8 个整数 | k（0~10^9），如 1 2 3 4 5 | 2",
    "cases": [
        {"label": "笔记错法 1 2 3 k=1（正 [2,0,1] / 错 []）", "input": {"vals": [1, 2, 3], "k": 1}, "customText": "1 2 3 | 1"},
        {"label": "1 2 3 4 5 k=2（正 [3,4,0,1,2] / 错 []）", "input": {"vals": [1, 2, 3, 4, 5], "k": 2}, "customText": "1 2 3 4 5 | 2"},
        {"label": "空链 k=9（碰巧同 []）", "input": {"vals": [], "k": 9}, "customText": "[] | 9"},
        {"label": "单节点超大 k（碰巧同 [0]）", "input": {"vals": [2], "k": 1000000000}, "customText": "2 | 1000000000"},
        {"label": "shift=0 碰巧同（碰巧同 [0,1]）", "input": {"vals": [2, 3], "k": 2}, "customText": "2 3 | 2"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
