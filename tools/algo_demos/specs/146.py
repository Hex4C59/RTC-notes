from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/146.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "\n        recent.splice(recent.begin(), recent, found->second);\n        return found->second->second;",
    "\n        // 错法：get 命中后不移到头部\n        return found->second->second;"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "本次 get 命中的键"},
    {"type": "badge", "color": "purple", "text": "刚插入或刚更新"},
    {"type": "badge", "color": "orange", "text": "即将被淘汰的尾部最久项"},
    {"type": "fill", "color": "rose", "text": "本帧被从尾部淘汰的节点"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "get 命中却留在原位的节点"},
    {"type": "fill", "color": "green", "text": "已正确移到链表头的最近使用项"},
    {"type": "fill", "color": "rose", "text": "被错法误淘汰 / 提前淘汰后果的节点"},
]

GENERATOR_JS = r"""
const cap = input.capacity;
const ops = input.ops.map(o => ({ t: o.t, k: o.k, v: o.v }));
const buggy = modeKey === 'buggy';

let recent = []; // [{key, value}]，下标 0 是头部（最近使用）
const locMap = {}; // key -> true（表示哈希表里有这个键）
const results = [];
const evictAtOp = [];

// 独立正确参考实现，用来末帧对照与计算“被误淘汰的键”
const runRef = () => {
  let arr = [];
  const res = [], ev = [];
  ops.forEach(o => {
    let evicted = null;
    const idx = arr.findIndex(e => e.key === o.k);
    if (o.t === 'get') {
      if (idx === -1) res.push(-1);
      else { const e = arr[idx]; arr.splice(idx, 1); arr.unshift(e); res.push(e.value); }
    } else {
      if (idx !== -1) { const e = arr[idx]; e.value = o.v; arr.splice(idx, 1); arr.unshift(e); }
      else {
        arr.unshift({ key: o.k, value: o.v });
        if (arr.length > cap) { evicted = arr[arr.length - 1].key; arr.pop(); }
      }
    }
    ev.push(evicted);
  });
  return { res, ev };
};
const ref = runRef();

const buildGraph = (opts = {}) => {
  const y = 92;
  const nodes = [], edges = [];
  const headId = 'HEAD', tailId = 'TAIL';
  const ids = [headId];
  recent.forEach(e => ids.push('k' + e.key));
  ids.push(tailId);
  const pos = {};
  pos[headId] = 50;
  recent.forEach((e, i) => { pos['k' + e.key] = 134 + i * 128; });
  pos[tailId] = 134 + recent.length * 128;

  nodes.push({ id: headId, x: pos[headId], y, w: 52, h: 40, label: '头', sub: '', cls: 'placeholder', fontSize: 14 });
  recent.forEach((e, i) => {
    const id = 'k' + e.key;
    const badges = [];
    let cls = 'answer';
    if (opts.hitKey === e.key) { badges.push({ text: opts.badgeText || '命中', color: opts.badgeColor || 'blue' }); cls = opts.nodeCls || 'compare'; }
    if (opts.evictKey === e.key) { badges.push({ text: '淘汰尾部', color: 'orange' }); cls = 'warn'; }
    nodes.push({ id, x: pos[id], y, w: 96, h: 52, label: String(e.key), sub: 'v=' + e.value, cls, badges });
  });
  nodes.push({ id: tailId, x: pos[tailId], y, w: 52, h: 40, label: '尾', sub: '', cls: 'placeholder', fontSize: 14 });
  for (let i = 0; i < ids.length - 1; i++) {
    edges.push({ from: ids[i], to: ids[i + 1], both: true, color: 'slate' });
  }
  const W = Math.max(600, pos[tailId] + 90);
  return { width: W, height: 168, nodes, edges };
};

const makeRows = (hlKey, hlCls) => {
  const sortedKeys = recent.map(e => e.key).sort((a, b) => a - b);
  return [
    { label: 'recent 头→尾', cells: recent.length ? recent.map(e => ({ v: e.key, text: `${e.key}`, cls: e.key === hlKey ? (hlCls || 'compare') : (e === recent[0] ? 'active' : '') })) : [{ v: '空表', cls: 'placeholder' }], pointers: [], boxes: [] },
    { label: 'location 键', cells: sortedKeys.length ? sortedKeys.map(k => ({ v: k, cls: k === hlKey ? (hlCls || 'compare') : '' })) : [{ v: '空表', cls: 'placeholder' }], pointers: [], boxes: [] },
    { label: 'get 返回记录', cells: results.length ? results.map(r => ({ v: r, cls: r === -1 ? 'dim' : 'answer' })) : [{ v: '无', cls: 'placeholder' }], pointers: [], boxes: [] }
  ];
};

const frames = [];
frames.push({
  rows: makeRows(),
  graph: buildGraph({}),
  lines: [12],
  vars: { limit: cap, 容量: cap },
  caption: `构造 LRUCache(${cap})：limit = ${cap}，recent 空，location 空`,
  title: `初始化容量上限 limit = ${cap}`,
  text: '把双向链表 `recent` 的左边当“最近使用”（头部），右边当“最久未使用”（尾部）。`location` 哈希表存的是每个键对应链表节点的迭代器。下面每次执行一条 `put` 或 `get`。',
  tone: 'info'
});

ops.forEach((op, oi) => {
  if (op.t === 'get') {
    const idx = recent.findIndex(e => e.key === op.k);
    frames.push({
      rows: makeRows(op.k, idx === -1 ? 'dim' : 'compare'),
      graph: buildGraph(idx !== -1 ? { hitKey: op.k, badgeText: 'get 查找', badgeColor: 'blue' } : {}),
      lines: [16, 17],
      vars: { key: op.k, 找到: idx !== -1 ? '是' : '否' },
      caption: `location.find(${op.k}) ${idx !== -1 ? '命中了链表节点' : '返回 location.end()（没找到）'}`,
      title: `get(${op.k})：第 17 行在 location 哈希表里查键`,
      text: idx !== -1
        ? `哈希表里有键 ${op.k}，对应的值是 ${recent[idx].value}。接下来不会只返回值就走——按 LRU 规则，“刚被访问过”意味着它变成了最近使用的一项。`
        : `哈希表里找不到键 ${op.k}（返回 ` + '`location.end()`' + `），第 18 行直接返回 -1，recent 链表不动。`,
      tone: 'info'
    });
    if (idx === -1) {
      results.push(-1);
      frames.push({
        rows: makeRows(),
        graph: buildGraph({}),
        line: 18,
        vars: { get返回: -1 },
        caption: `get(${op.k}) 返回 -1`,
        title: `第 18 行：未命中，返回 -1`,
        text: `把 -1 记入 get 返回序列（目前序列：${results.join(', ')}）。未命中的键不会被放进缓存。`,
        tone: 'info'
      });
    } else {
      if (!buggy) {
        const entry = recent[idx];
        recent.splice(idx, 1);
        recent.unshift(entry);
        results.push(entry.value);
        frames.push({
          rows: makeRows(op.k, 'answer'),
          graph: buildGraph({ hitKey: op.k, badgeText: '已移到头部', badgeColor: 'blue', nodeCls: 'answer' }),
          lines: [19, 20],
          vars: { get返回: entry.value },
          caption: `splice 把 key=${op.k} 移到表头，返回 ${entry.value}（结果序列：${results.join(', ')}）`,
          title: `第 19–20 行：把 key=${op.k} 移到最前并返回值 ${entry.value}`,
          text: `\`recent.splice(recent.begin(), recent, found->second)\` 把这个已有节点原样挪到双向链表开头，不新建也不删除节点，所以 ` + '`location` 里存的迭代器依然有效，不需要改哈希表' + `。返回值 ${entry.value}（记录：${results.join(', ')}）。`,
          tone: 'info'
        });
      } else {
        const entry = recent[idx];
        results.push(entry.value);
        frames.push({
          rows: makeRows(op.k, 'warn'),
          graph: buildGraph({ hitKey: op.k, badgeText: '错法未移动', badgeColor: 'orange', nodeCls: 'warn' }),
          line: 19,
          vars: { 错法: '停在原位', 本次返回: entry.value },
          caption: `错法跳过 splice：key=${op.k} 仍留在第 ${idx} 位（从头数）`,
          title: `错法第 19 行：get 命中后没把 key=${op.k} 移到头部`,
          text: `本次返回值 ${entry.value} 是对的（所以错法更隐蔽！），但 key=${op.k} 明明刚被使用过，却没有移到链表头，位置还是从头数第 ${idx} 位。后面再 ` + '`put`' + ` 新键导致超容量时，尾部淘汰的可能就是它这个“刚用过”的键。`,
          tone: 'warn'
        });
        frames.push({
          rows: makeRows(),
          graph: buildGraph({}),
          line: 20,
          vars: { get返回: entry.value },
          caption: `错法返回 ${entry.value}（记录：${results.join(', ')}）`,
          title: `第 20 行：错法也返回 ${entry.value}，但链表顺序没刷新`,
          text: `当前 recent 顺序（头→尾）是 [${recent.map(e => e.key).join(', ')}]，注意 key=${op.k} 的位置和 get 之前一模一样。`,
          tone: 'info'
        });
      }
    }
  } else {
    const idx = recent.findIndex(e => e.key === op.k);
    if (idx !== -1) {
      const entry = recent[idx];
      entry.value = op.v;
      recent.splice(idx, 1);
      recent.unshift(entry);
      frames.push({
        rows: makeRows(op.k, 'written'),
        graph: buildGraph({ hitKey: op.k, badgeText: '改值+置头', badgeColor: 'purple', nodeCls: 'written' }),
        lines: [25, 26, 27],
        vars: { key: op.k, 新值: op.v },
        caption: `put(${op.k}, ${op.v})：已存在该键，更新值并 splice 到头部`,
        title: `put(${op.k}, ${op.v}) 命中已有键：改值并移到最前`,
        text: `第 25 行发现键 ${op.k} 已存在，第 26 行把它的值改成 ${op.v}，第 27 行照常执行 splice 移到头部（错法只漏了 get 里的移动，put 里这行还在）。容量没变，直接 return。`,
        tone: 'info'
      });
      evictAtOp.push(null);
    } else {
      recent.unshift({ key: op.k, value: op.v });
      locMap[op.k] = true;
      frames.push({
        rows: makeRows(op.k, 'written'),
        graph: buildGraph({ hitKey: op.k, badgeText: '新插入', badgeColor: 'purple', nodeCls: 'written' }),
        lines: [30, 31],
        vars: { 插入键: op.k, recent大小: recent.length },
        caption: `emplace_front(${op.k}, ${op.v}) 插到表头，location[${op.k}] 指向它`,
        title: `新键 put(${op.k}, ${op.v})：先插到链表头部`,
        text: `第 30 行在链表最前面新建节点（key=${op.k}, value=${op.v}），第 31 行把它的迭代器记进 \`location[${op.k}]\`。现在链表长度是 ${recent.length}，上限是 ${cap}。`,
        tone: 'info'
      });
      if (recent.length > cap) {
        const oldest = recent[recent.length - 1].key;
        frames.push({
          rows: makeRows(oldest, 'warn'),
          graph: buildGraph({ evictKey: oldest }),
          line: 32,
          vars: { recent大小: recent.length, limit: cap, oldest },
          caption: `recent.size() = ${recent.length} > limit = ${cap}，准备淘汰尾部 key=${oldest}`,
          title: `第 32–33 行：超出容量，选中尾部最久未用的 key=${oldest}`,
          text: `链表现在 ${recent.length} 个节点，超过上限 ${cap}。第 33 行取 ` + '`recent.back().first`' + `，也就是链表最右边（最久没被 put/get 刷新到前面）的键 ${oldest}。`,
          tone: 'warn'
        });
        recent.pop();
        delete locMap[oldest];
        evictAtOp.push(oldest);
        frames.push({
          rows: makeRows(),
          graph: buildGraph({}),
          lines: [34, 35],
          vars: { 淘汰键: oldest },
          caption: `location.erase(${oldest}) 并 recent.pop_back()，当前顺序 [${recent.map(e => e.key).join(', ')}]`,
          title: `第 34–35 行：从哈希表和链表两头一起删掉 ${oldest}`,
          text: `先 \`location.erase(${oldest})\` 再 \`recent.pop_back()\`，两处同步删除，否则哈希表会留下指向已删节点的失效迭代器。现在缓存里剩 [${recent.map(e => e.key).join(', ')}]。`,
          tone: 'info'
        });
      } else {
        evictAtOp.push(null);
      }
    }
  }
});

const wrong = buggy && JSON.stringify(results) !== JSON.stringify(ref.res);
let diffIdx = -1;
if (wrong) diffIdx = results.findIndex((r, i) => r !== ref.res[i]);

// 找出第一次淘汰不一致的键，给具体解释
let badEvictInfo = '';
for (let i = 0; i < ops.length; i++) {
  const myEv = evictAtOp[i] === undefined ? null : evictAtOp[i];
  const refEv = ref.ev[i];
  if (myEv !== refEv) {
    badEvictInfo = `第 ${i + 1} 条操作 \`put\` 后发生分歧：错法淘汰了 key=${myEv}，而正确版淘汰的是 key=${refEv}（或不需要淘汰）。`;
    break;
  }
}

const lastGetLine = (() => {
  for (let i = ops.length - 1; i >= 0; i--) if (ops[i].t === 'get') return 20;
  return 23;
})();

frames.push({
  rows: [
    { label: '本次 get 序列', cells: results.length ? results.map(r => ({ v: r, cls: wrong ? 'warn' : 'answer' })) : [{ v: '无 get', cls: 'placeholder' }], pointers: [], boxes: [] },
    { label: '正确 get 序列', cells: ref.res.length ? ref.res.map(r => ({ v: r, cls: wrong ? 'answer' : 'dim' })) : [{ v: '无 get', cls: 'placeholder' }], pointers: [], boxes: [] },
    { label: '最终 recent', cells: recent.length ? recent.map(e => e.key) : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] }
  ],
  graph: buildGraph({}),
  line: lastGetLine,
  vars: wrong ? { 错法结果: '[' + results.join(',') + ']', 正确答案: '[' + ref.res.join(',') + ']' } : { 结果: '[' + results.join(',') + ']' },
  caption: `全部操作结束，get 返回值依次是 [${results.join(', ')}] · 答案JSON：` + JSON.stringify(results),
  title: wrong ? `错法结果：get 序列 [${results.join(',')}]，正确应为 [${ref.res.join(',')}]` : (buggy ? `本例 get 序列 [${results.join(',')}]（碰巧与正确答案一致）` : `所有操作完成：get 返回序列 [${results.join(',')}]`),
  text: wrong
    ? `${badEvictInfo}因此第一次出错出现在第 ${diffIdx + 1} 个 get 返回值上：错法给出 ${results[diffIdx]}，正确应为 ${ref.res[diffIdx]}。根因就是 get 命中后没把键挪到最近位置，导致淘汰顺序失真。`
    : (buggy
      ? '这组操作里，要么没有“get 命中后再因 put 超容淘汰”的组合，要么被影响的键后来没被查到，所以错法 get 返回值碰巧全部一致。点「手算 cap=2」或「官方示例」看具体哪一步被淘汰错。'
      : '每个 get 命中后都把节点 splice 到头部，保证链表尾部永远是最久未使用的项；put 超容时淘汰尾部一项，get 返回值序列如上所示。'),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔容量和操作序列，例如 2 | put 1 1; put 2 2; get 1');
const capacity = Number(parts[0].trim());
if (!Number.isInteger(capacity) || capacity < 1 || capacity > 4) throw new Error('容量 capacity 需为 1~4 的整数（方便观察淘汰）');
const rawOps = parts[1].split(/[;\n]+/).map(s => s.trim()).filter(Boolean);
if (!rawOps.length || rawOps.length > 10) throw new Error('请给 1~10 条操作（用英文分号 ; 分隔）');
const ops = rawOps.map(s => {
  const m = s.match(/^(put|get)\s+(-?\d+)(?:\s+(-?\d+))?$/i);
  if (!m) throw new Error(`看不懂操作「${s}」，请写成 put 1 10 或 get 1`);
  const t = m[1].toLowerCase(), k = Number(m[2]), v = m[3] === undefined ? null : Number(m[3]);
  if (k < -5 || k > 99) throw new Error('键 key 请取 -5~99 的整数，画面更清楚');
  if (t === 'put' && v === null) throw new Error(`put 需要值，例如 put ${k} 10`);
  if (t === 'put' && (v < -99999 || v > 999999)) throw new Error('值 value 请在 -99999~999999 之间');
  if (t === 'get' && v !== null) throw new Error(`get 只需要键，例如 get ${k}`);
  return t === 'put' ? { t: 'put', k, v } : { t: 'get', k, v: null };
});
return { capacity, ops };
"""

SPEC = {
    "id": "146",
    "title": "力扣 146 LRU 缓存（list 双向链表 + unordered_map 迭代器）",
    "modes": [
        {"key": "main", "label": "与提交版一致（get 命中移到头部）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：get 命中后不 splice 到头部", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选操作序列：",
    "custom_placeholder": "格式：容量 | 操作; 操作，如 2 | put 1 1; put 2 2; get 1",
    "cases": [
        {"label": "手算 cap=2 淘汰分歧", "input": {"capacity": 2, "ops": [
            {"t": "put", "k": 4, "v": 40}, {"t": "put", "k": 7, "v": 70}, {"t": "get", "k": 4, "v": None},
            {"t": "put", "k": 8, "v": 80}, {"t": "get", "k": 7, "v": None}, {"t": "get", "k": 4, "v": None}
        ]}, "customText": "2 | put 4 40; put 7 70; get 4; put 8 80; get 7; get 4"},
        {"label": "官方示例 cap=2", "input": {"capacity": 2, "ops": [
            {"t": "put", "k": 1, "v": 1}, {"t": "put", "k": 2, "v": 2}, {"t": "get", "k": 1, "v": None},
            {"t": "put", "k": 3, "v": 3}, {"t": "get", "k": 2, "v": None}, {"t": "put", "k": 4, "v": 4},
            {"t": "get", "k": 1, "v": None}, {"t": "get", "k": 3, "v": None}, {"t": "get", "k": 4, "v": None}
        ]}, "customText": "2 | put 1 1; put 2 2; get 1; put 3 3; get 2; put 4 4; get 1; get 3; get 4"},
        {"label": "容量1 覆盖同键", "input": {"capacity": 1, "ops": [
            {"t": "put", "k": 0, "v": 0}, {"t": "put", "k": 0, "v": 100000}, {"t": "get", "k": 0, "v": None}
        ]}, "customText": "1 | put 0 0; put 0 100000; get 0"},
        {"label": "put 旧键也刷新顺序", "input": {"capacity": 2, "ops": [
            {"t": "put", "k": 1, "v": 1}, {"t": "put", "k": 2, "v": 2}, {"t": "put", "k": 1, "v": 10},
            {"t": "put", "k": 3, "v": 3}, {"t": "get", "k": 2, "v": None}
        ]}, "customText": "2 | put 1 1; put 2 2; put 1 10; put 3 3; get 2"},
        {"label": "错法典型 cap=3 误淘汰", "input": {"capacity": 3, "ops": [
            {"t": "put", "k": 1, "v": 10}, {"t": "put", "k": 2, "v": 20}, {"t": "put", "k": 3, "v": 30},
            {"t": "get", "k": 1, "v": None}, {"t": "get", "k": 4, "v": None}, {"t": "put", "k": 4, "v": 40},
            {"t": "get", "k": 2, "v": None}
        ]}, "customText": "3 | put 1 10; put 2 20; put 3 30; get 1; get 4; put 4 40; get 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
