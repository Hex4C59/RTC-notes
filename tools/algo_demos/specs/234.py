import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/234.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    bool isPalindrome(ListNode* head) {\n        auto reverse = [](ListNode* first) {\n            ListNode* previous = nullptr;\n            while (first != nullptr) {\n                ListNode* next = first->next;\n                first->next = previous;\n                previous = first;\n                first = next;\n            }\n            return previous;\n        };\n        ListNode* middle = head;\n        ListNode* fast = head;\n        while (fast->next != nullptr && fast->next->next != nullptr) {\n            middle = middle->next;\n            fast = fast->next->next;\n        }\n        ListNode* second = reverse(middle->next);\n        ListNode* left = head;\n        ListNode* right = second;\n        bool same = true;\n        while (right != nullptr) {\n            if (left->val != right->val) {\n                same = false;\n                break;\n            }\n            left = left->next;\n            right = right->next;\n        }\n        middle->next = reverse(right);\n        return same;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "badge",
        "color": "blue",
        "text": "L / left：从头向后比较；fast（蓝）找中点"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "R / right：从反转后半段头 second 向前比较"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "mid 中点位置；下方「从头走」显示从原 head 可达的原节点下标顺序"
    }
]

LEGEND_BUGGY = [
    {
        "type": "fill",
        "color": "rose",
        "text": "恢复后从原 head 出发走不全 / 顺序改变的原节点位置"
    },
    {
        "type": "badge",
        "color": "orange",
        "text": "R 停在哪：break 时 right 指着的节点被错法当成恢复起点"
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
const head = nid(0);
const nextMap = {};
vals.forEach((v, i) => { nextMap[nid(i)] = i + 1 < n ? nid(i + 1) : null; });
let middle = head, fast = head, second = null, left = null, right = null, same = true;
const frames = [];
const ptrsNow = () => {
  const p = [];
  if (middle !== null) p.push({ id: middle, text: 'mid', color: 'green' });
  if (fast !== null) p.push({ id: fast, text: 'fast', color: 'blue' });
  if (left !== null) p.push({ id: left, text: 'L', color: 'blue' });
  if (right !== null) p.push({ id: right, text: 'R', color: 'orange' });
  return p;
};
const clsNow = (extra) => {
  const m = {};
  if (middle !== null) m[middle] = 'answer';
  if (left !== null) m[left] = 'active';
  if (right !== null) m[right] = 'compare';
  Object.assign(m, extra || {});
  return m;
};
const curSeq = () => walkSeq(head, nextMap);
const pushF = (lines, opts) => {
  const seq = curSeq();
  frames.push({
    rows: [{ label: '从头走', cells: seqCells(seq, vals), pointers: [], boxes: [] }],
    graph: linearGraph({ vals, nextMap, ptrs: ptrsNow(), clsMap: clsNow(opts && opts.hl) }),
    lines,
    vars: (opts && opts.vars) || {},
    caption: (opts && opts.caption) || '',
    title: (opts && opts.title) || '',
    text: (opts && opts.text) || '',
    tone: (opts && opts.tone) || 'info'
  });
};
const valAt = id => vals[idxOf(id)];

pushF([14, 15], {
  vars: { middle: nodeText(middle, vals), fast: nodeText(fast, vals) },
  caption: `middle = head（${nodeText(middle, vals)}），fast = head`,
  title: '快慢指针找中点，准备反转后半段',
  text: '本题提交版会把链表恢复原状后再返回布尔值。所以下方「从头走」一行展示当前从原头节点 head 出发能依次走到哪些节点（字母区分原节点地址）。',
  tone: 'info'
});

while (nextMap[fast] !== null && nextMap[nextMap[fast]] !== null) {
  middle = nextMap[middle];
  fast = nextMap[nextMap[fast]];
  pushF([16, 17, 18], {
    vars: { middle: nodeText(middle, vals), fast: nodeText(fast, vals) },
    caption: `middle 前进到 ${nodeText(middle, vals)}，fast 前进到 ${nodeText(fast, vals)}`,
    title: '定位后半段起点',
    text: '循环结束时 middle 左边是不比后半段短的左半部分，后半段从 middle->next 开始。',
    tone: 'info'
  });
}

const reverseList = (startId, note) => {
  let previous = null, current = startId;
  while (current !== null) {
    const nx = nextMap[current];
    nextMap[current] = previous;
    previous = current;
    current = nx;
    pushF([7, 8, 9, 10], {
      vars: { previous: nodeText(previous, vals), current: nodeText(current, vals), 阶段: note },
      caption: `reverse（${note}）：刚反转 ${nodeText(previous, vals)}，previous=${nodeText(previous, vals)}`,
      title: `反转链表内部：正在处理 ${note}`,
      text: 'lambda reverse 每次把 current->next 改成 previous，然后 previous 与 current 同步前移。注意原链表 middle->next 还指着原后半段第一个节点（反转后它成了尾部）。',
      tone: 'info'
    });
  }
  return previous;
};

second = reverseList(nextMap[middle], 'middle->next');
pushF([20], {
  vars: { second: nodeText(second, vals), 'middle->next': nodeText(nextMap[middle], vals) },
  caption: `第 20 行 second = reverse(middle->next) = ${nodeText(second, vals)}`,
  title: `后半段已反转：second 指向 ${nodeText(second, vals)}`,
  text: '此时 head 链中段仍然连着原 middle->next（它现在是后半段反转后的最后一个节点），后半段其余节点通过新 next 链在 second 这一侧。下面用 left 从头、right 从 second 对比。',
  tone: 'info'
});

left = head; right = second;
while (right !== null) {
  if (valAt(left) !== valAt(right)) {
    same = false;
    pushF([24, 25, 26, 27], {
      vars: { left: nodeText(left, vals), right: nodeText(right, vals), same: 'false' },
      caption: `left 值 ${valAt(left)} ≠ right 值 ${valAt(right)}，same = false，break！right 停在 ${nodeText(right, vals)}`,
      title: '发现不对称：提前 break，right 没有走到空！',
      text: '错法恢复时写的是 reverse(right)。因为提前 break，right 还指着后半段中间的某个节点，用它做反转只会把后半段剩余的一小段接回去，丢掉另一部分节点。',
      tone: 'warn'
    });
    break;
  }
  left = nextMap[left];
  right = nextMap[right];
  pushF([29, 30], {
    vars: { left: nodeText(left, vals), right: nodeText(right, vals), same: 'true（暂时）' },
    caption: `一对相等，left 前进到 ${nodeText(left, vals)}，right 前进到 ${nodeText(right, vals)}`,
    title: right === null ? 'right 已走到 nullptr，后半段全部比较完毕' : '当前对称位置数值相等，继续比较下一对',
    text: right === null ? '如果恢复时写 reverse(right)，reverse(nullptr) 只会返回 nullptr，后半段就从 middle->next 处被切掉了。' : '继续比较左右对应位置的值。',
    tone: 'info'
  });
}

const revTarget = buggy ? right : second;
const restoredHead = reverseList(revTarget, buggy ? '错法 reverse(right)' : '正确 reverse(second)');
nextMap[middle] = restoredHead;
pushF([32], {
  vars: { 恢复参数: nodeText(revTarget, vals), same: String(same) },
  caption: `第 32 行 middle->next = reverse(${buggy ? 'right' : 'second'})，恢复目标起点为 ${nodeText(restoredHead, vals)}`,
  title: buggy ? '错法用 reverse(right) 恢复链表' : '正确版用 second 恢复后半段',
  text: buggy
    ? (right === null ? 'right 此刻是 nullptr，reverse(nullptr) 返回 nullptr，middle->next 被直接改成空，后半段链全部从 head 上消失！' : '从 right 开始反转只能拼回后半段的一部分节点，中间断开处之后的节点从 head 出发再也走不到。')
    : 'second 保存的是反转后后半段的真正头节点，无论比较过程走到哪里，把 second 翻回来都能完整复原整条链表。',
  tone: buggy ? 'warn' : 'info'
});

const finalSeq = walkSeq(head, nextMap).map(idxOf);
const ansStr = (same ? '1|' : '0|') + finalSeq.join(',');
const fullChain = finalSeq.length === n && finalSeq.every((v, i) => v === i);
pushF([33], {
  rows: [{ label: '返回链', cells: seqCells(walkSeq(head, nextMap), vals, fullChain ? 'answer' : 'warn'), pointers: [], boxes: [] }],
  graph: linearGraph({ vals, nextMap, ptrs: [], clsMap: Object.fromEntries(walkSeq(head, nextMap).map(id => [id, fullChain ? 'answer' : 'warn'])) }),
  lines: [33],
  vars: { 布尔结果: same ? 'true' : 'false', 原序完整恢复: fullChain ? '是（0..n-1）' : '否（实际下标序列 ' + finalSeq.join(',') + '）' },
  caption: `isPalindrome 返回 ${same}，head 链下标顺序 [${finalSeq.join(',')}] · 答案JSON：${JSON.stringify(ansStr)}`,
  title: buggy
    ? (fullChain ? `错法返回 ${same} 且链碰巧完整恢复` : `错法返回 ${same}，但链表被破坏：只剩 ${finalSeq.length}/${n} 个节点`)
    : `正确版返回 ${same}，且 ${n} 个原节点按原顺序完整恢复`,
  text: '不仅要看布尔值 true/false，还要看调用后从原 head 出发能不能按 0,1,…,n-1 的原下标顺序走回全部节点。答案JSON 中 1/0 表示布尔结果，竖线后是实际节点下标顺序。',
  tone: fullChain ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t || t === '[]' || t === '空') throw new Error('234 主程序第 16 行直接读 fast->next，空链表会空指针崩溃，请至少输入 1 个节点');
const arr = t.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.length > 8) throw new Error('节点个数需为 1~8 个');
if (arr.some(v => !Number.isInteger(v) || v < -9 || v > 9)) throw new Error('节点数值需为 -9~9 的整数');
return { vals: arr };
"""

SPEC = {
    "id": "234",
    "title": "力扣 234 回文链表（反转后半段对比 + 恢复原链）",
    "modes": [
        {"key": "main", "label": "提交版：恢复时反转 second", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：恢复时写成 reverse(right)", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "回文序列：",
    "custom_placeholder": "1~8 个整数（-9~9，不可为空），如 1 2 2 1",
    "cases": [
        {"label": "偶数回文（正 1·0,1,2,3 / 错 1·0,1）", "input": {"vals": [1, 2, 2, 1]}, "customText": "1 2 2 1"},
        {"label": "奇数回文（正 1·0,1,2,3,4 / 错 1·0,1,2）", "input": {"vals": [1, 2, 3, 2, 1]}, "customText": "1 2 3 2 1"},
        {"label": "次对不等（正 0·0,1,2,3 / 错 0·0,1,2）", "input": {"vals": [1, 2, 3, 1]}, "customText": "1 2 3 1"},
        {"label": "首对即不等（碰巧同 0·0,1）", "input": {"vals": [1, 2]}, "customText": "1 2"},
        {"label": "单节点（碰巧同 1·0）", "input": {"vals": [0]}, "customText": "0"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
