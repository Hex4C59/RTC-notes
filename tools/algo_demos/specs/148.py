import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/148.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    ListNode* sortList(ListNode* head) {\n        int length = 0;\n        for (ListNode* node = head; node != nullptr; node = node->next)\n            ++length;\n        auto cut = [](ListNode* first, int width) -> ListNode* {\n            if (first == nullptr) return nullptr;\n            for (int step = 1; step < width && first->next != nullptr; ++step) {\n                first = first->next;\n            }\n            ListNode* rest = first->next; (void)rest;\n            first->next = nullptr;\n            return first->next;\n        };\n        ListNode dummy(0, head);\n        for (int width = 1; width < length; width *= 2) {\n            ListNode* rest = dummy.next;\n            ListNode* tail = &dummy;\n            while (rest != nullptr) {\n                ListNode* left = rest;\n                ListNode* right = cut(left, width);\n                rest = cut(right, width);\n                while (left != nullptr || right != nullptr) {\n                    if (right == nullptr || (left != nullptr && left->val <= right->val)) {\n                        tail->next = left;\n                        left = left->next;\n                    } else {\n                        tail->next = right;\n                        right = right->next;\n                    }\n                    tail = tail->next;\n                }\n            }\n        }\n        return dummy.next;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "left（蓝徽章/浅蓝底）：当前左有序段，段内蓝箭头"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "right（橙徽章/橙底）：当前右有序段"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "下方 dummy 所在绿链：已从 dummy.next 接好的有序节点（与「结果链」行一致）"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "红底节点：cut 断链后地址丢失、再也无法接入结果的右段节点"
    },
    {
        "type": "badge",
        "color": "purple",
        "text": "紫 rest：下一组起点 rest；错法 cut 返回 nullptr 后，rest 很快也变成空"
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
const n = vals.length;
const nextMap = { dm: n ? nid(0) : null };
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < n ? nid(i + 1) : null; });
const frames = [];
let width = 1, outerRest = null, tail = 'dm', left = null, right = null;
let cutEnd = null, lostIds = [], phase = 'init', lastAttached = null;

const chainFrom = start => {
  const out = [], seen = new Set();
  let cur = start;
  while (cur !== null && cur !== undefined && cur !== 'dm' && !seen.has(cur) && out.length <= n) {
    seen.add(cur); out.push(cur); cur = nextMap[cur];
  }
  return out;
};
const graphNow = () => {
  const resIds = chainFrom(nextMap.dm);
  const inRes = new Set(resIds);
  const leftSet = new Set(chainFrom(left));
  const rightSet = new Set(chainFrom(right));
  const clsMap = {};
  resIds.forEach(id => { clsMap[id] = 'answer'; });
  leftSet.forEach(id => { clsMap[id] = 'active'; });
  rightSet.forEach(id => { clsMap[id] = 'compare'; });
  lostIds.forEach(id => { clsMap[id] = 'warn'; });

  const yTop = 104, yRes = n ? 244 : 120;
  const posOf = {};
  for (let i = 0; i < n; i++) {
    const id = nid(i);
    if (inRes.has(id)) posOf[id] = { x: 140 + resIds.indexOf(id) * 80, y: yRes };
    else posOf[id] = { x: 140 + i * 88, y: yTop };
  }
  const nodes = [{
    id: 'dm', x: 54, y: yRes, w: 44, h: 36, label: 'd', sub: 'dummy', cls: 'dim',
    badges: (phase === 'merge' && tail === 'dm') ? [{ text: 'tail', color: 'green', pos: 'bottom' }] : []
  }];
  if (!n) nodes.push({ id: 'nil148', x: 170, y: 120, shape: 'circle', r: 20, label: '∅', sub: '空链', cls: 'placeholder', badges: [] });
  for (let i = 0; i < n; i++) {
    const id = nid(i);
    const badges = [];
    if (phase !== 'done') {
      if (left === id) badges.push({ text: 'left', color: 'blue', pos: 'top' });
      if (right === id) badges.push({ text: 'right', color: 'orange', pos: 'top' });
      if (outerRest === id && phase !== 'cut') badges.push({ text: 'rest', color: 'purple', pos: 'bottom' });
      if (tail === id) badges.push({ text: 'tail', color: 'green', pos: 'bottom' });
    }
    nodes.push({ id, x: posOf[id].x, y: posOf[id].y, w: 50, h: 38, label: String(vals[i]), sub: nameOf(i), cls: clsMap[id] || '', badges, fontSize: 18 });
  }
  const edges = [];
  if (resIds.length) edges.push({ from: 'dm', to: resIds[0], color: 'green', width: 2.2, label: '' });
  for (let k2 = 0; k2 + 1 < resIds.length; k2++) {
    edges.push({ from: resIds[k2], to: resIds[k2 + 1], color: 'green', width: 2.2, label: '' });
  }
  for (let i = 0; i < n; i++) {
    const u = nid(i);
    if (inRes.has(u)) continue;
    const v = nextMap[u];
    if (v !== null && v !== undefined && !inRes.has(v)) {
      const col = leftSet.has(u) ? 'blue' : (rightSet.has(u) ? 'orange' : 'slate');
      edges.push({ from: u, to: v, color: col, width: 1.9, label: '' });
    }
  }
  const maxTopX = 140 + Math.max(1, n) * 88;
  const maxResX = 140 + Math.max(1, resIds.length) * 80 + 60;
  return { width: Math.max(550, maxTopX, maxResX), height: n ? yRes + 86 : 225, nodes, edges };
};
const rowsNow = () => {
  const seq = chainFrom(nextMap.dm);
  const r1 = {
    label: '结果链',
    cells: seq.length
      ? seq.map(id => ({ v: vals[idxOf(id)], cls: id === lastAttached ? 'active' : 'answer', hideIndex: true, title: '原节点 ' + nameOf(idxOf(id)) }))
      : [{ v: '空', cls: 'placeholder', hideIndex: true }],
    pointers: [],
    boxes: []
  };
  const clsSet = {};
  chainFrom(left).forEach(id => { clsSet[id] = 'active'; });
  chainFrom(right).forEach(id => { if (!clsSet[id]) clsSet[id] = 'compare'; });
  lostIds.forEach(id => { clsSet[id] = 'warn'; });
  const ptr2 = [];
  if (left !== null) ptr2.push({ idx: idxOf(left), label: 'left', pos: 'top', color: 'blue' });
  if (right !== null) ptr2.push({ idx: idxOf(right), label: 'right', pos: 'top', color: 'orange' });
  if (tail !== 'dm' && tail !== null) ptr2.push({ idx: idxOf(tail), label: 'tail', pos: 'bottom', color: 'green' });
  const r2 = {
    label: '原下标',
    cells: vals.map((v, i) => ({ v, cls: clsSet[nid(i)] || '', hideIndex: false })),
    pointers: ptr2,
    boxes: []
  };
  return [r1, r2];
};
const pushF = (lines, opts) => frames.push(Object.assign({
  rows: rowsNow(), graph: graphNow(), lines, vars: {}
}, opts));

const fmtSeq = ids => ids.length ? ids.map(id => nameOf(idxOf(id)) + '(' + vals[idxOf(id)] + ')').join('→') : '空';
const expectedIdx = vals.map((_, i) => i).sort((a, b) => vals[a] - vals[b]);

pushF([4, 5, 6], {
  vars: { 节点总数: n, length: n },
  caption: `先遍历一遍链表数出 length = ${n}`,
  title: `第 1 步：统计链表长度 length = ${n}`,
  text: '自底向上归并不需要递归栈：先知道总节点数 length，段长 width 从 1 开始每次翻倍，直到 width ≥ length。',
  tone: 'info'
});
phase = 'setup';
pushF([16], {
  vars: { length: n, dummy: n ? ('指向 ' + nameOf(0)) : 'dummy.next = nullptr' },
  caption: '临时头节点 dummy 先指向原链表头，后面每一趟都从头开始接结果',
  title: '准备临时头 dummy 和切分工具 cut',
  text: 'cut(first, width) 负责把 first 开始的最多 width 个节点截成独立一段并断开段尾 next，返回切口后面的第一个节点地址。',
  tone: 'info'
});

if (n <= 1) {
  pushF([17], {
    vars: { width: 1, length: n },
    caption: `width = 1 已经不小于 length = ${n}，不需要切段归并`,
    title: '节点数不超过 1：直接是有序链表',
    text: '空链表或单节点本身已经升序，外层 for 循环条件 width < length 一开始就不成立。',
    tone: 'info'
  });
} else {
  for (let w = 1; w < n; w *= 2) {
    width = w; phase = 'merge';
    outerRest = nextMap.dm; tail = 'dm'; left = null; right = null;
    cutEnd = null; lostIds = []; lastAttached = null;
    let firstGroupOfPass = true;

    let groupGuard = 0;
    while (outerRest !== null && groupGuard++ < 20) {
      left = outerRest; right = null;
      // cut(left, width)
      phase = 'cut';
      const c1First = left;
      let c1Cur = c1First, c1Steps = 1;
      while (c1Steps < w && nextMap[c1Cur] !== null) { c1Cur = nextMap[c1Cur]; c1Steps++; }
      const c1RestOrig = nextMap[c1Cur];
      nextMap[c1Cur] = null;
      cutEnd = c1Cur;
      const lost1 = buggy && c1RestOrig !== null ? chainFrom(c1RestOrig) : [];
      right = buggy ? nextMap[c1Cur] : c1RestOrig; // buggy returns first->next after setting it to nullptr
      const rightBeforeC2 = right;
      outerRest = right === null ? null : (() => {
        let rc = right, rs = 1;
        while (rs < w && nextMap[rc] !== null) { rc = nextMap[rc]; rs++; }
        const rrest = nextMap[rc];
        nextMap[rc] = null;
        return buggy ? nextMap[rc] : rrest;
      })();
      lostIds = lost1;
      phase = 'cut';
      const wrongCut = buggy && c1RestOrig !== null;
      pushF([22, 23], {
        lines: rightBeforeC2 === null ? [22, 8, 23] : [22, 23],
        tone: wrongCut ? 'warn' : 'info',
        vars: {
          段长width: w,
          left左段: fmtSeq(chainFrom(left)),
          right右段: right === null ? 'nullptr' : fmtSeq(chainFrom(right)),
          下一组rest: outerRest === null ? 'nullptr' : nodeText(outerRest, vals)
        },
        caption: `width=${w}：cut 截出左、右两段，并把 rest 更新为下一组开头`,
        title: wrongCut
          ? `错法 cut(left) 丢了右段 ${nodeText(c1RestOrig, vals)}，right 和 rest 都变成 nullptr`
          : (firstGroupOfPass
              ? `width=${w} 这一趟第一组：切出左段与右段，下一组起点 rest = ${outerRest === null ? '空' : nameOf(idxOf(outerRest))}`
              : `切出本组左、右段，下一组起点 rest = ${outerRest === null ? '空' : nameOf(idxOf(outerRest))}`),
        text: wrongCut
          ? `正确 cut 会先存下 rest 再断开；错法先 first->next = nullptr 再 return first->next，永远返回 nullptr。第一次 cut 返回后 right 就是空（红色节点为丢失段），第二次 cut(right) 在第 8 行直接返回空，导致 rest 也变成 nullptr，后面所有节点都进不了本趟合并。`
          : (rightBeforeC2 === null
              ? '剩余节点不足两段时，right 为空导致第二次 cut 在第 8 行直接返回 nullptr，表示本趟后面没有更多组了。'
              : '两次 cut 都先记边界再断开 next：左、右两段各自独立且尾指针指向空，rest 已经提前存好下一组的起点，不会被本组接边改写影响。'),
      });
      firstGroupOfPass = false;

      phase = 'merge'; cutEnd = null; lostIds = [];
      let innerGuard = 0;
      while ((left !== null || right !== null) && innerGuard++ < 40) {
        if (left !== null && right !== null) {
          const vl = vals[idxOf(left)], vr = vals[idxOf(right)];
          const takeLeft = vl <= vr;
          const pick = takeLeft ? left : right;
          const nxt = nextMap[pick];
          nextMap[tail] = pick; tail = pick; lastAttached = pick;
          if (takeLeft) left = nxt; else right = nxt;
          pushF(takeLeft ? [25, 26, 27, 32] : [28, 29, 30, 32], {
            tone: 'info',
            vars: { 比较: `${vl} vs ${vr}`, 本轮接入: `${takeLeft ? '左段' : '右段'} ${nodeText(pick, vals)}` },
            caption: `比较左右段头：${vl} 与 ${vr}，取${takeLeft ? '左' : '右'}段的 ${nodeText(pick, vals)} 接到 tail 后面`,
            title: takeLeft
              ? `${vl} ≤ ${vr}：取左段头 ${nodeText(pick, vals)}（相等也优先取左，保持稳定）`
              : `${vr} < ${vl}：取右段头 ${nodeText(pick, vals)}`,
            text: `tail->next 指向选中的节点后，tail 移到该节点，被取走那一段的头指针前进一格。两个短段各自有序，每次只比两个段头就能保证接出顺序。`,
          });
        } else {
          const fromLeft = left !== null;
          const rem = chainFrom(fromLeft ? left : right);
          for (const id of rem) { nextMap[tail] = id; tail = id; lastAttached = id; }
          left = null; right = null;
          pushF(fromLeft ? [24, 25, 26, 27] : [24, 28, 29, 30], {
            tone: 'info',
            vars: { 顺接段: fromLeft ? '剩余左段' : '剩余右段', 顺接节点数: rem.length },
            caption: `一侧已取完，把${fromLeft ? '左' : '右'}侧剩余的 ${rem.length} 个节点按原顺序接在结果后面`,
            title: `一侧耗尽：顺接剩余 ${rem.length} 个节点（${rem.map(id => vals[idxOf(id)]).join('→')}）`,
            text: '段尾之前已经被 cut 置成 nullptr，所以顺接完最后一段后末尾自然指向 nullptr，不会连到别的段上。',
          });
        }
      }
    }
  }
}

phase = 'done'; cutEnd = null; lostIds = [];
const finalSeq = chainFrom(nextMap.dm);
const ansIdx = finalSeq.map(idxOf);
const valsSeq = finalSeq.map(id => vals[idxOf(id)]);
const expectedVals = vals.slice().sort((a, b) => a - b);
const ansMatch = ansIdx.length === expectedIdx.length && ansIdx.every((v, i) => v === expectedIdx[i]);
pushF([36], {
  tone: buggy && !ansMatch ? 'warn' : (buggy ? 'info' : 'success'),
  vars: { 返回数值序列: '[' + valsSeq.join(',') + ']', 正确数值序列: '[' + expectedVals.join(',') + ']', 剩余节点数: valsSeq.length + '/' + n },
  caption: `return dummy.next：数值 [${valsSeq.join(',')}]，原下标顺序 [${ansIdx.join(',')}] · 答案JSON：${JSON.stringify(ansIdx)}`,
  title: buggy
    ? (ansMatch ? `本例错法返回 [${valsSeq.join(',')}]（碰巧与正确一致）` : `错法只返回了 [${valsSeq.join(',')}]，正确应为 [${expectedVals.join(',')}]`)
    : `归并完成，返回升序链表 [${valsSeq.join(',')}]`,
  text: buggy && !ansMatch
    ? '错法在 cut 里先断开再读 first->next，导致右段和后续组地址全部丢失，结果只剩第一小段。下方「原下标」行里未接入结果的节点显示为普通/暗色位置。'
    : '答案JSON 用原节点在输入数组中的下标顺序表示返回链表，既核对数值升序，也核对每个原节点都被保留且只出现一次。',
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t || t === '[]' || t === '空' || t === '-') return { vals: [] };
const raw = t.replace(/^\[|\]$/g, '').trim();
if (!raw) return { vals: [] };
const arr = raw.split(/[\s,，]+/).filter(Boolean).map(Number);
if (arr.length > 8) throw new Error('演示最多 8 个节点，请缩短输入');
if (arr.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点值需为 -50~50 的整数');
return { vals: arr };
"""

SPEC = {
    "id": "148",
    "title": "力扣 148 排序链表（自底向上按段长归并）",
    "modes": [
        {"key": "main", "label": "提交版：cut 先存 rest 再断链，返回 rest", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：cut 先断 first->next 再返回它", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "链表序列：",
    "custom_placeholder": "0~8 个整数（可空 []），如 4 2 1 3",
    "cases": [
        {"label": "题面例 4 2 1 3（正 [2,1,3,0] / 错 [0]）", "input": {"vals": [4, 2, 1, 3]}, "customText": "4 2 1 3"},
        {"label": "笔记手算 4 1 3 2 0（正 [4,1,3,2,0] / 错 [0]）", "input": {"vals": [4, 1, 3, 2, 0]}, "customText": "4 1 3 2 0"},
        {"label": "负数混排 -1 5 3 4 0（正 [0,4,2,3,1] / 错 [0]）", "input": {"vals": [-1, 5, 3, 4, 0]}, "customText": "-1 5 3 4 0"},
        {"label": "最短两节点 2 1（正 [1,0] / 错 [0]）", "input": {"vals": [2, 1]}, "customText": "2 1"},
        {"label": "空链（碰巧同 []）", "input": {"vals": []}, "customText": "[]"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
