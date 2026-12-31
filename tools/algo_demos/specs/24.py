import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/24.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* swapPairs(ListNode* head) {\n        ListNode dummy(0, head);\n        ListNode* before = &dummy; int guard24 = 0;\n        while (before->next != nullptr && before->next->next != nullptr && guard24++ < 6) {\n            ListNode* first = before->next;\n            ListNode* second = first->next;\n            second->next = first;\n            first->next = second->next;\n            before->next = second;\n            before = first;\n        }\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "before：已处理段与待交换段之间的前驱节点"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "first（橙）：当前这一对的前一个节点"
    },
    {
        "type": "badge",
        "color": "purple",
        "text": "second（紫）：当前这一对的第二个节点；绿框按交换后顺序排列"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "红框节点：出现 next 自环（箭头指回自己），导致死循环"
    },
    {
        "type": "badge",
        "color": "blue",
        "text": "before：进入死循环后反复卡在同一节点"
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
const len = vals.length;
const nextMap = {};
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < len ? nid(i + 1) : null; });
nextMap.dm = len ? nid(0) : null;
let before = 'dm', first = null, second = null;
const frames = [];
let iters = 0, stoppedByGuard = false, lastLoopPair = [];
const expectedIdx = [];
for (let i = 0; i < len; i += 2) { if (i + 1 < len) expectedIdx.push(i + 1, i); else expectedIdx.push(i); }
const hasRepeat = ids => new Set(ids).size !== ids.length;
const makeGraph = (extraHl) => {
  const live = new Set(walkSeq(nextMap.dm, nextMap));
  const clsMap = {};
  for (let i = 0; i < len; i++) {
    const id = nid(i);
    if (!live.has(id)) clsMap[id] = 'dim';
    else clsMap[id] = 'answer';
  }
  if (first !== null) clsMap[first] = first === nextMap[first] ? 'warn' : 'compare';
  if (second !== null && second !== first) clsMap[second] = 'active';
  Object.assign(clsMap, extraHl || {});
  return linearGraph({
    vals, nextMap, dummies: [{ id: 'dm' }],
    ptrs: [{ id: before, text: 'before', color: 'blue' }, { id: first, text: 'first', color: 'orange' }, { id: second, text: 'second', color: 'purple' }],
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
  vars: { before: 'dummy', 原链下标: '[' + vals.map((_, i) => i).join(',') + ']' },
  caption: 'dummy 指向原头节点，before 指向 dummy，准备每次交换 before 后面的两个节点',
  title: '两两交换节点地址，不是交换数值',
  text: '用「交换 next 指向」的方式改变链表顺序。卡片下方的字母 A、B… 代表原节点地址（下标 0、1…），即便两个节点数值一样也能看出它们换了位置。',
  tone: 'info'
});

while (true) {
  const condNormal = nextMap[before] !== null && nextMap[nextMap[before]] !== null;
  if (!buggy) { if (!condNormal) break; }
  else if (!condNormal || iters >= 6) { stoppedByGuard = condNormal && iters >= 6; break; }
  iters++;
  first = nextMap[before];
  second = nextMap[first];
  pushF([6, 7, 8], {
    vars: { 轮次: iters, first: nodeText(first, vals), second: nodeText(second, vals) },
    caption: `第 ${iters} 轮：取出要交换的一对 ${nodeText(first, vals)} 与 ${nodeText(second, vals)}`,
    title: `第 ${iters} 对：准备交换 ${nameOf(idxOf(first))} 与 ${nameOf(idxOf(second))}`,
    text: '正确顺序是先写 first->next = second->next（把第一个节点先摘到 second 后面），再写 second->next = first。',
    tone: 'info'
  });
  if (!buggy) {
    nextMap[first] = nextMap[second];
    nextMap[second] = first;
  } else {
    nextMap[second] = first;
    nextMap[first] = nextMap[second];
  }
  lastLoopPair = [first, second];
  pushF([9, 10], {
    graph: makeGraph(),
    vars: {
      'first->next': nodeText(nextMap[first], vals),
      'second->next': nodeText(nextMap[second], vals),
      自环警告: nextMap[first] === first || nextMap[second] === second ? '出现自环 next 指向自己！' : '无'
    },
    caption: buggy
      ? `错法交换了第 9、10 行顺序：先 second->next = first，再 first->next = second->next，结果 first 的 next 指向它自己（${nodeText(first, vals)} 自环）！`
      : `完成两针交换：${nodeText(second, vals)} → ${nodeText(first, vals)}，且 ${nameOf(idxOf(first))} 后接 ${nodeText(nextMap[first], vals)}`,
    title: buggy ? `错法造成自环：节点 ${nameOf(idxOf(first))} 的 next 指向自己` : `交换两针完成：${nameOf(idxOf(second))} 在前，${nameOf(idxOf(first))} 在后`,
    text: buggy
      ? '第 9 行先把 second->next 改成 first；第 10 行再执行 first->next = second->next 时，second->next 已经变成了 first，于是 first->next 指向了 first 自身！链在这里打成了一个死结。'
      : '先改 first->next 不会丢掉 second（second 已由局部变量保存），后改 second->next = first 正好完成两节点互换。',
    tone: buggy ? 'warn' : 'info'
  });
  nextMap[before] = second;
  before = first;
  pushF([11, 12], {
    vars: { 'before->next': nodeText(nextMap[before === nextMap.dm ? before : before], vals), before: nodeText(before, vals), 已配对数: Math.min(iters, 10) },
    caption: `before->next = second 接回前一段；before 前移到 ${nodeText(before, vals)}，下一轮从它的 next 继续`,
    title: '前驱指针前进到本对末尾，继续处理下一对',
    text: 'before 移动到刚交换完的这一对的末尾（原 first），它的 next 在正确版里指向下一对的开头。',
    tone: 'info'
  });
}

if (stoppedByGuard) {
  pushF([6], {
    tone: 'warn',
    graph: makeGraph({ [lastLoopPair[0]]: 'warn' }),
    vars: { 已执行轮数: iters, 下一步条件: 'before->next 和 before->next->next 仍非空（会永远循环）', 护栏: '演示限制最多 6 轮后停止' },
    caption: `真实 C++ 此处死循环！before->next 指向自环节点，while 条件永远为真；动画用 6 轮护栏截停以便看结果`,
    title: '⚠ 真实错法已陷入死循环（力扣提交会超时），下方展示护栏截停状态',
    text: '错法产生自环后，每一轮 first = before->next、second = first->next 取到的都是同一个节点自己，循环条件永远满足，程序卡死在 while 里。为了让你能看到卡住时的链表结构，C++ 测试桩和动画都加了完全相同的 6 轮保护上限。',
  });
  frames[frames.length - 1].vars = {
    已执行轮数: iters,
    循环状态: '条件仍成立 → 真实 C++ 死循环，护栏截停',
    截停后before: nodeText(before, vals)
  };
}

const seqIds = walkSeq(nextMap.dm, nextMap);
const ansIdx = seqIds.map(idxOf);
const ansMatch = ansIdx.length === expectedIdx.length && ansIdx.every((v, i) => v === expectedIdx[i]);
pushF([14], {
  lines: [14],
  vars: { 返回下标: '[' + ansIdx.join(',') + ']', 正确交换下标: '[' + expectedIdx.join(',') + ']', 是否正确: ansMatch ? '是' : '否' },
  caption: `return dummy.next：下标序列 [${ansIdx.join(',')}]（正确应为 [${expectedIdx.join(',')}]） · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: buggy
    ? (stoppedByGuard ? '错法死循环被护栏截停：剩余节点未能正常交换' : (ansMatch ? '本例没有可交换对，错法碰巧结果正确' : '错法返回链表顺序错误'))
    : '两两交换完成，返回 dummy.next',
  text: buggy && stoppedByGuard
    ? '序列末尾出现重复的原节点下标（例如 …,A,B,A,A），说明沿 next 走时撞进了自环。正常正确结果应当是不含重复地址的两两交换序列。'
    : '绿框节点表示从 dummy.next 出发按顺序访问到的原节点；下标用原数组位置编号，方便核对相同数值的节点也正确交换了地址。',
  tone: buggy && !ansMatch ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t || t === '[]' || t === '空' || t === '-') return { vals: [] };
const arr = t.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean).map(Number);
if (arr.length > 8) throw new Error('节点数最多 8 个');
if (arr.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点数值需为 -50~50 的整数');
return { vals: arr };
"""

SPEC = {
    "id": "24",
    "title": "力扣 24 两两交换链表中的节点（dummy 三针改链顺序）",
    "modes": [
        {"key": "main", "label": "提交版：先 first->next，再 second->next", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：交换第 9、10 行顺序（会死循环）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "交换序列：",
    "custom_placeholder": "0~8 个整数（可空 []），如 1 2 3 4",
    "cases": [
        {"label": "1 2 3 4 两对自环死循环（正 [1,0,3,2] / 错 [1,0,0]）", "input": {"vals": [1, 2, 3, 4]}, "customText": "1 2 3 4"},
        {"label": "1 2 3 4 5 奇数尾（正 [1,0,3,2,4] / 错 [1,0,0]）", "input": {"vals": [1, 2, 3, 4, 5]}, "customText": "1 2 3 4 5"},
        {"label": "同值仍换地址 9 9（正 [1,0] / 错 [1,0,0]）", "input": {"vals": [9, 9]}, "customText": "9 9"},
        {"label": "单节点碰巧同（碰巧同 [0]）", "input": {"vals": [1]}, "customText": "1"},
        {"label": "空链碰巧同（碰巧同 []）", "input": {"vals": []}, "customText": "[]"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
