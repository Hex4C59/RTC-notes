import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/82.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* deleteDuplicates(ListNode* head) {\n        ListNode dummy(0, head);\n        ListNode* before = &dummy;\n        while (before != nullptr && before->next != nullptr) {\n            ListNode* first = before->next;\n            ListNode* after = first->next;\n            while (after != nullptr && after->val == first->val) {\n                after = after->next;\n            }\n            if (first->next == after) {\n                before = first;\n            } else {\n        before->next = after; before = after;\n            }\n        }\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "before：上一个确定保留的位置（删组后仍停在这里复查下一组）"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "first / after（橙/紫）：当前组首节点与组后第一个不同节点"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "下方「保留」绿格：当前从 dummy.next 能走到的原节点"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "红底节点：刚被摘除的重复组（已不在下方「保留」行中）"
    },
    {
        "type": "badge",
        "color": "blue",
        "text": "错法的 before：删组后被错误推进到 after"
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
const len = vals.length;
const nextMap = {};
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < len ? nid(i + 1) : null; });
nextMap.dm = len ? nid(0) : null;
let before = 'dm', first = null, after = null;
const frames = [];
const justCut = new Set();
const graphNow = () => {
  const live = new Set(walkSeq(nextMap.dm, nextMap));
  const clsMap = {};
  for (let i = 0; i < len; i++) {
    const id = nid(i);
    if (justCut.has(id)) clsMap[id] = 'warn';
    else if (!live.has(id)) clsMap[id] = 'dim';
  }
  if (first !== null && live.has(first)) clsMap[first] = clsMap[first] || 'active';
  if (after !== null) clsMap[after] = clsMap[after] || 'compare';
  return linearGraph({
    vals, nextMap, dummies: [{ id: 'dm' }],
    ptrs: [{ id: before, text: 'before', color: 'blue' }, { id: first, text: 'first', color: 'orange' }, { id: after, text: 'after', color: 'purple' }],
    clsMap
  });
};
const pushF = (lines, opts) => frames.push(Object.assign({
  rows: [{ label: '保留', cells: seqCells(walkSeq(nextMap.dm, nextMap), vals), pointers: [], boxes: [] }],
  graph: graphNow(), lines, vars: { before: nodeText(before, vals), first: nodeText(first, vals), after: nodeText(after, vals) }
}, opts));

pushF([4, 5], {
  vars: { before: 'dummy', 规则: '只保留只出现一次的数值节点' },
  caption: `dummy 指向原链表 [${vals.join(',')}]，before 从 dummy 开始，整组跳过重复值`,
  title: '初始化：before 指向上一个已确认保留的节点',
  text: '输入按非递减排序。每一段相同数值只出现一次的组直接让 before 走过它；若一组出现 ≥2 次，就把 before->next 整组跨过去接到 after。',
  tone: 'info'
});

let guard = 0;
while (buggy ? (before !== null && nextMap[before] !== null) : (nextMap[before] !== null)) {
  justCut.clear();
  first = nextMap[before];
  after = nextMap[first];
  pushF([7, 8], {
    vars: { 当前组数值: valAt(first), before: nodeText(before, vals), first: nodeText(first, vals), after: nodeText(after, vals) },
    caption: `检查一组：first=${nodeText(first, vals)}（值 ${valAt(first)}），after 先指到它的下一位`,
    title: `开始检查组「值 = ${valAt(first)}」`,
    text: '用 after 向右扫描所有与 first 数值相等的节点，after 最终会停在这一组之后第一个不同的节点（或 nullptr）。',
    tone: 'info'
  });
  while (after !== null && valAt(after) === valAt(first)) {
    after = nextMap[after];
  }
  const groupCount = [];
  for (let cur = first; cur !== after; cur = nextMap[cur]) groupCount.push(cur);
  pushF([9, 10, 11], {
    vars: { 组内节点数: groupCount.length, 组内节点: groupCount.map(id => nameOf(idxOf(id))).join('→'), after落点: nodeText(after, vals) },
    caption: `after 扫描结束：值 ${valAt(first)} 共出现 ${groupCount.length} 次，after=${nodeText(after, vals)}`,
    title: groupCount.length > 1 ? `这一组重复了 ${groupCount.length} 次，需要整组删除` : '这一组只出现 1 次，可以保留',
    text: '判断条件用 first->next == after 来检测组内是否只有一个节点：组内只有 1 个时 after 恰好就是 first->next。',
    tone: groupCount.length > 1 ? 'warn' : 'info'
  });
  if (nextMap[first] === after) {
    before = first;
    pushF([12, 13], {
      vars: { before: nodeText(before, vals), 结果预览: '[' + walkSeq(nextMap.dm, nextMap).map(id => vals[idxOf(id)]).join(',') + ']' },
      caption: `first->next == after（只出现一次），before 前进到 ${nodeText(before, vals)}`,
      title: '保留这个唯一节点，before 前移一格',
      text: 'before 指向该节点后，下一轮会从它的 next 继续检查后面的组。',
      tone: 'info'
    });
  } else {
    nextMap[before] = after;
    groupCount.forEach(id => justCut.add(id));
    const afterBefore = after;
    if (buggy) before = after;
    pushF([12, 14, 15], {
      vars: {
        跳过组: groupCount.map(id => nameOf(idxOf(id)) + '(' + valAt(id) + ')').join('→'),
        执行后before: nodeText(before, vals),
        after节点: nodeText(afterBefore, vals)
      },
      caption: buggy
        ? `跳过重复组，且错法写 before = after：before 前移到 ${nodeText(afterBefore, vals)}（它已经是下一组的首节点）`
        : `before->next = ${nodeText(after, vals)}，整组跨过；before 保持不动`,
      title: buggy ? '错法多写 before = after：下一组的首节点会被当成「已保留」而漏检' : '整组跳过：before->next 直接接到 after',
      text: 'before 的含义是「上一个已经确认保留的节点」。错法把 before 也推到 after（下一组的首节点），下一轮 first = before->next 就跳到下一组的第二个节点，把首节点当成了已保留节点，漏检了首节点是否也在重复组里。红框是刚摘除的重复组节点。',
      tone: buggy ? 'warn' : 'info'
    });
  }
  guard++;
  if (guard > len + 2) break;
}

if (buggy && before === null) {
  pushF([6, 17], {
    vars: { 循环退出原因: 'before 变成了 nullptr（after 为尾组末尾空指针），安全护栏阻止读空 before->next' },
    caption: 'before = after 让 before 变成了 nullptr，真实错法下一轮读 before->next 会空指针崩溃（已加护栏退出循环）',
    title: '错法把 before 推到空指针：发生 UB 风险',
    text: '当尾部一整组都是重复值被删掉时 after 为 nullptr，错法执行 before = after 后 before 变空。演示版在循环条件中加了 before != nullptr 保护以便观察返回链，原错法在 C++ 中此处会解引用空指针。',
    tone: 'warn'
  });
}

const seqIds = walkSeq(nextMap.dm, nextMap);
const ansIdx = seqIds.map(idxOf);
const freq82 = {};
vals.forEach(v => { freq82[v] = (freq82[v] || 0) + 1; });
const expectedIdx = vals.map((v, i) => freq82[v] === 1 ? i : -1).filter(i => i >= 0);
const wrong82 = buggy && JSON.stringify(ansIdx) !== JSON.stringify(expectedIdx);
pushF([18], {
  lines: [18],
  vars: { 保留原下标: '[' + ansIdx.join(',') + ']', 正确下标: '[' + expectedIdx.join(',') + ']' },
  caption: `return dummy.next：保留原节点下标 [${ansIdx.join(',')}]，数值 [${seqIds.map(id => valAt(id)).join(',')}] · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: wrong82 ? `错法保留 [${ansIdx.join(',')}]，正确应为 [${expectedIdx.join(',')}]` : (buggy ? `本例错法保留 [${ansIdx.join(',')}]（碰巧与正确一致）` : `返回保留链表：原下标 [${ansIdx.join(',')}]`),
  text: wrong82
    ? `错法多写了 before = after，使 before 落到下一组首节点上，导致下一组的首节点被当成「组前驱」而漏检，所以多保留了 [${ansIdx.filter(i => !expectedIdx.includes(i)).join(',')}] 等位置。`
    : '用原节点下标作为答案JSON，可以精确核对到底保留了哪几个节点地址，而不只看数值。',
  tone: wrong82 ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t || t === '[]' || t === '空' || t === '-') return { vals: [] };
const arr = t.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean).map(Number);
if (arr.length > 8) throw new Error('节点数最多 8 个');
if (arr.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点数值需为 -50~50 的整数');
for (let i = 1; i < arr.length; i++) if (arr[i] < arr[i - 1]) throw new Error('82 是排序链表题，输入必须按非递减顺序排列（前面数字不能比后面大）');
return { vals: arr };
"""

SPEC = {
    "id": "82",
    "title": "力扣 82 删除排序链表中的重复元素 II（dummy 整组跳过）",
    "modes": [
        {"key": "main", "label": "提交版：删组后 before 不动", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：删组后多写 before = after", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "有序链表：",
    "custom_placeholder": "非递减整数序列（可空），如 1 1 2 2 3",
    "cases": [
        {"label": "两组重复漏一组（正 [4] / 错 [2,3,4]）", "input": {"vals": [1, 1, 2, 2, 3]}, "customText": "1 1 2 2 3"},
        {"label": "中间双组重复（正 [0] / 错 [0,3,4]）", "input": {"vals": [1, 2, 2, 3, 3]}, "customText": "1 2 2 3 3"},
        {"label": "三组全重复（正 [] / 错 [2,3]）", "input": {"vals": [1, 1, 2, 2, 3, 3]}, "customText": "1 1 2 2 3 3"},
        {"label": "空链 []（碰巧同 []）", "input": {"vals": []}, "customText": "[]"},
        {"label": "整链重复 2 2（碰巧同 []）", "input": {"vals": [2, 2]}, "customText": "2 2"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
