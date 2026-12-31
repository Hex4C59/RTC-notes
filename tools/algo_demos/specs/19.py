import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/19.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* removeNthFromEnd(ListNode* head, int n) {\n        ListNode dummy(0, head);\n        ListNode* front = &dummy;\n        ListNode* before = &dummy;\n        for (int step = 0; step < n; ++step) {\n            front = front->next;\n        }\n        while (front != nullptr) {\n            front = front->next;\n            before = before->next;\n        }\n        before->next = before->next ? before->next->next : nullptr; // 演示护栏：防 UB\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "front（蓝）：先走 n 步，正解停在最后一个节点"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "before（橙）：要删节点的前一位（正解）"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "下方结果行绿格：当前 dummy 链上保留的原节点（字母地址见图中卡片）"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "红底节点：被错法错误摘除（或触发空指针 UB）的节点"
    },
    {
        "type": "fill",
        "color": "slate",
        "text": "灰底节点：已不在 dummy.next 主链上的节点"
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
const len = vals.length, k = input.n;
const nextMap = {};
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < len ? nid(i + 1) : null; });
nextMap.dm = nid(0);
let front = 'dm', before = 'dm';
const frames = [];
const deletedIds = new Set();
const graphNow = (extraHl, hlLines) => {
  const live = new Set(walkSeq(nextMap.dm, nextMap));
  const clsMap = {};
  for (let i = 0; i < len; i++) {
    const id = nid(i);
    if (deletedIds.has(id)) clsMap[id] = 'warn';
    else if (!live.has(id)) clsMap[id] = 'dim';
  }
  Object.assign(clsMap, extraHl || {});
  const ptrs = [{ id: front, text: 'front', color: 'blue' }, { id: before, text: 'before', color: 'orange' }];
  return linearGraph({ vals, nextMap, dummies: [{ id: 'dm' }], ptrs, clsMap });
};
const resRow = () => ({ label: '结果', cells: seqCells(walkSeq(nextMap.dm, nextMap), vals), pointers: [], boxes: [] });
const pushF = (lines, opts) => frames.push(Object.assign({
  rows: [resRow()], graph: graphNow(), lines, vars: { front: nodeText(front, vals), before: nodeText(before, vals) }
}, opts));

pushF([4, 5, 6], {
  vars: { front: 'dummy', before: 'dummy', 删除倒数第: k, 长度: len },
  caption: `dummy 指向原头节点；front 与 before 都从 dummy 出发，要删的是倒数第 ${k} 个（正数第 ${len - k + 1} 个）`,
  title: '初始化：dummy 兜底删头节点，front / before 双指针',
  text: '节点下方的字母 A、B… 表示原节点地址（下标 0、1…），即便数值相同也能分清删的是哪一个。正解中 front 先走 n 步，之后与 before 一起走，直到 front->next 为空。',
  tone: 'info'
});

for (let step = 0; step < k; step++) {
  front = nextMap[front];
  pushF([7, 8], {
    vars: { step: step + 1, front: nodeText(front, vals), before: nodeText(before, vals) },
    caption: `第 8 行先走第 ${step + 1}/${k} 步：front → ${nodeText(front, vals)}`,
    title: '让 front 先领先 n 步',
    text: 'front 领先 before 共 n 步，之后两者同步前进，front 到链尾时 before 恰好停在待删节点的前一位。',
    tone: 'info'
  });
}

let guard = 0;
while (buggy ? (front !== null) : (front !== null && nextMap[front] !== null)) {
  front = nextMap[front];
  before = nextMap[before];
  guard++;
  pushF([10, 11, 12], {
    vars: { front: nodeText(front, vals), before: nodeText(before, vals), 轮次: guard },
    caption: `同步前进一轮：front → ${nodeText(front, vals)}，before → ${nodeText(before, vals)}`,
    title: buggy && front === null ? `错法把 front 推进到了 nullptr（第 ${guard} 轮）` : `同步前进第 ${guard} 轮`,
    text: buggy
      ? '错法把循环条件改成 while (front != nullptr)，于是多走了一轮，before 越过待删节点的前一位，直接走到了待删节点自己身上！'
      : '正解判断的是 front->next，所以 front 停在最后一个节点，before 停在待删节点的前一个节点。',
    tone: buggy ? 'warn' : 'info'
  });
  if (guard > len + 2) break;
}

const targetBeforeDel = before !== null ? nextMap[before] : null;
const ubHit = targetBeforeDel === null;
if (ubHit) {
  pushF([14], {
    rows: [{ label: '结果', cells: seqCells(walkSeq(nextMap.dm, nextMap), vals), pointers: [], boxes: [] }],
    graph: graphNow({ [before]: 'warn' }),
    vars: { UB警告: 'before->next 已经是 nullptr', before: nodeText(before, vals), 正确删的是: nodeText(k === 1 ? nid(len - 1) : null, vals) },
    caption: `错法 before 多走了一步：before=${nodeText(before, vals)}，before->next 已是空，读 before->next->next 会空指针崩溃（演示已用安全护栏置空跳过）`,
    title: '错法触发空指针解引用 UB（C++ 中直接崩溃）',
    text: `要删倒数第 ${k} 个节点（即尾节点 ${nameOf(len - 1)}）时，before 正好落在尾节点上。原提交版的错法执行 before->next = before->next->next 会对 nullptr 再取 ->next。动画在相同语义的安全护栏下把这一步当作接到 nullptr 继续展示。`,
    tone: 'warn'
  });
}

nextMap[before] = ubHit ? null : nextMap[targetBeforeDel];
if (targetBeforeDel !== null) deletedIds.add(targetBeforeDel);
pushF([14], {
  graph: graphNow({ [targetBeforeDel || before]: ubHit ? 'warn' : 'dim' }),
  vars: { 被摘除节点: nodeText(targetBeforeDel, vals), before之后指向: nodeText(nextMap[before], vals), UB警告: ubHit ? '发生了空指针解引用（已加护栏）' : '无' },
  caption: `第 14 行 before->next = before->next->next：从 dummy 链上摘掉 ${nodeText(targetBeforeDel, vals)}`,
  title: buggy ? `错法实际删掉了 ${nodeText(targetBeforeDel, vals)}（红框节点）` : `正确删除倒数第 ${k} 个节点 ${nodeText(targetBeforeDel, vals)}`,
  text: '红底节点是刚刚从主链上摘下来的原节点（下方「结果」行不再包含它）；想看清它去了哪里，可以对比节点字母和原位置。',
  tone: buggy ? 'warn' : 'info'
});

const seqIds = walkSeq(nextMap.dm, nextMap);
const ansIdx = seqIds.map(idxOf);
const expectedIdx = vals.map((_, i) => i).filter(i => i !== len - k);
const wrong19 = buggy && JSON.stringify(ansIdx) !== JSON.stringify(expectedIdx);
pushF([15], {
  lines: [15],
  vars: { 返回序列下标: '[' + ansIdx.join(',') + ']', 正确下标: '[' + expectedIdx.join(',') + ']' },
  caption: `return dummy.next：剩余原节点下标 [${ansIdx.join(',')}] · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: wrong19 ? `错法返回 [${ansIdx.join(',')}]，正确应为 [${expectedIdx.join(',')}]` : (buggy ? `本例错法返回 [${ansIdx.join(',')}]（碰巧与正确一致）` : `返回链表：原下标序列 [${ansIdx.join(',')}]`),
  text: wrong19
    ? `错法循环条件多看了一轮（front 走到 nullptr 才停），导致 before 少前进或目标错位；正确答案的剩余下标是 [${expectedIdx.join(',')}]。`
    : '答案JSON 用原节点在输入数组中的下标列表表示结果，这样能区分「删的是第一个 2 还是第二个 2」这种数值相同但地址不同的情况。',
  tone: wrong19 ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请写成「节点值序列 | n」，如 4 6 8 9 | 2');
const raw = parts[0].replace(/^\[|\]$/g, '').trim();
const vals = raw && raw !== '空' && raw !== '-' ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (!vals.length || vals.length > 8) throw new Error('链表节点数需为 1~8 个');
if (vals.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点数值需为 -50~50 的整数');
if (!/^\d+$/.test(parts[1])) throw new Error('n 必须是正整数');
const n = Number(parts[1]);
if (n < 1 || n > vals.length) throw new Error('n 需在 1~' + vals.length + ' 之间（倒数第 n 个必须存在）');
return { vals, n };
"""

SPEC = {
    "id": "19",
    "title": "力扣 19 删除链表的倒数第 N 个结点（dummy + 前后指针）",
    "modes": [
        {"key": "main", "label": "提交版：while (front->next != nullptr)", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：while (front != nullptr) 多走一步", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "链表与 n：",
    "custom_placeholder": "1~8 个整数 | n（1~长度），如 4 6 8 9 | 2",
    "cases": [
        {"label": "删 4 6 8 9 倒数 2（正 [0,1,3] / 错 [0,1,2]）", "input": {"vals": [4, 6, 8, 9], "n": 2}, "customText": "4 6 8 9 | 2"},
        {"label": "单节点删唯一 空指针UB（正 [] / 错 [0]）", "input": {"vals": [3], "n": 1}, "customText": "3 | 1"},
        {"label": "删头地址 2 2 3 n=3（正 [1,2] / 错 [0,2]）", "input": {"vals": [2, 2, 3], "n": 3}, "customText": "2 2 3 | 3"},
        {"label": "删尾触发UB 1 2 n=1（正 [0] / 错 [0,1]）", "input": {"vals": [1, 2], "n": 1}, "customText": "1 2 | 1"},
        {"label": "删中间 1 2 3 4 5 n=3（正 [0,1,3,4] / 错 [0,1,2,4]）", "input": {"vals": [1, 2, 3, 4, 5], "n": 3}, "customText": "1 2 3 4 5 | 3"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
