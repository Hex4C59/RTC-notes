import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/138.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = 'class Solution {\npublic:\n    Node* copyRandomList(Node* head) {\n        for (Node* original = head; original != nullptr;) {\n            Node* next = original->next;\n            Node* copy = new Node(original->val);\n            original->next = copy;\n            copy->next = next;\n            original = next;\n        }\n        for (Node* original = head; original != nullptr; original = original->next->next) {\n            if (original->random != nullptr) {\n                original->next->random = original->random;\n            }\n        }\n        Node* result = head == nullptr ? nullptr : head->next;\n        for (Node* original = head; original != nullptr;) {\n            Node* copy = original->next;\n            Node* next = copy->next;\n            original->next = next;\n            copy->next = next == nullptr ? nullptr : next->next;\n            original = next;\n        }\n        return result;\n    }\n};'
assert CODE_BUGGY != CODE_MAIN
assert len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {
        "type": "outline",
        "color": "purple",
        "text": "紫虚线（下排弧线）：副本 random 指向副本链上的目标节点（C 编号）"
    },
    {
        "type": "fill",
        "color": "purple",
        "text": "下排紫底节点：新创建的副本 C0、C1…，下方紫虚线是它的 random"
    },
    {
        "type": "fill",
        "color": "green",
        "text": "绿底节点 / 绿箭头：拆分后返回的独立副本链"
    }
]

LEGEND_BUGGY = [
    {
        "type": "outline",
        "color": "rose",
        "text": "红虚线：副本 random 错指到上排原件 O 节点（跨链错指）"
    },
    {
        "type": "fill",
        "color": "rose",
        "text": "下方结果行红格：该副本的 random 指向了原件而非副本"
    }
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const vals = input.vals.slice();
const rnd = input.random.slice();
const n = vals.length;
const valById = {}, origIndexById = {}, nextMap = {}, randMap = {};
const posOf = {};
for (let i = 0; i < n; i++) {
  const oid = 'o' + i;
  valById[oid] = vals[i]; origIndexById[oid] = i;
  nextMap[oid] = i + 1 < n ? ('o' + (i + 1)) : null;
  randMap[oid] = rnd[i] >= 0 ? ('o' + rnd[i]) : null;
  posOf[oid] = { x: 105 + i * 94, y: 122, kind: 'o' };
  posOf['c' + i] = { x: 105 + i * 94, y: 278, kind: 'c' };
}
const createdCopies = new Set();
const resultIdRef = { id: n > 0 ? 'o0' : null };
let resultId = null;
const headId = n > 0 ? 'o0' : null;

const nodeName = id => {
  if (id === null || id === undefined) return 'nullptr';
  return (id[0] === 'o' ? '原件' : '副本') + (id[0] === 'o' ? Number(id.slice(1)) : 'C' + Number(id.slice(1))) + '(' + valById[id] + ')';
};
const copyOfOrig = oid => 'c' + origIndexById[oid];
const origOfCopy = cid => 'o' + Number(cid.slice(1));

const walkCopyChain = start => {
  const out = [], seen = new Set();
  let cur = start;
  while (cur !== null && !seen.has(cur) && out.length < 30) {
    out.push(cur); seen.add(cur); cur = nextMap[cur];
  }
  return out;
};
const tokenOf = (id, chainIds) => {
  const t = randMap[id];
  if (t === null || t === undefined) return 'N';
  if (t[0] === 'o') return 'O' + origIndexById[t];
  const pos = chainIds.indexOf(t);
  return pos >= 0 ? ('C' + pos) : ('C' + pos);
};
const clsOf = extra => {
  const m = {};
  (extra || []).forEach(id => { m[id] = 'active'; });
  return m;
};
const buildGraph = (opts) => {
  const o = opts || {};
  const ids = [];
  for (let i = 0; i < n; i++) ids.push('o' + i);
  createdCopies.forEach(cid => ids.push(cid));
  // Draw copy nodes in chain order left-to-right if already split, else aligned under their original index
  const pos = {};
  ids.forEach(id => { pos[id] = { x: posOf[id].x, y: posOf[id].y }; });
  const nodes = ids.map(id => {
    const badges = [];
    if (o.curOriginal === id) badges.push({ text: 'orig', color: 'blue' });
    if (o.curCopy === id) badges.push({ text: 'copy', color: 'green' });
    let cls = 'o' === id[0] ? '' : 'written';
    if (o.finalMode) cls = id[0] === 'c' ? 'answer' : 'dim';
    else if (id === o.curOriginal || id === o.curCopy) cls = 'active';
    if (o.hlNodes && o.hlNodes.includes(id) && cls !== 'active') cls = 'compare';
    return {
      id, x: pos[id].x, y: pos[id].y, w: 54, h: 40,
      label: String(valById[id]),
      sub: id[0] === 'o' ? ('O' + origIndexById[id]) : ('C' + Number(id.slice(1))),
      cls, badges, fontSize: 17
    };
  });
  const edges = [];
  ids.forEach(u => {
    const v = nextMap[u];
    if (v !== null && pos[v]) {
      const hl = o.hlNext && o.hlNext[0] === u && o.hlNext[1] === v;
      const bothCopy = u[0] === 'c' && v[0] === 'c';
      edges.push({ from: u, to: v, color: hl ? 'orange' : (bothCopy ? 'green' : (u[0] === 'o' && v[0] === 'o' ? 'slate' : 'blue')), width: hl ? 3 : (bothCopy ? 2.2 : 1.7), label: hl ? 'next' : '' });
    }
  });
  ids.forEach(u => {
    const r = randMap[u];
    if (r === null || r === undefined || !pos[r]) return;
    const hl = o.hlRandom && o.hlRandom[0] === u && o.hlRandom[1] === r;
    const isWrongTarget = r[0] === 'o';
    const col = hl ? 'rose' : (isWrongTarget ? 'rose' : 'purple');
    const dx = pos[r].x - pos[u].x;
    const arcH = 46 + Math.min(54, Math.abs(dx) * 0.16);
    const up = u[0] === 'o';
    const curve = up ? (dx >= 0 ? -arcH : arcH) : (dx >= 0 ? arcH : -arcH);
    edges.push({
      from: u, to: r, color: col, dashed: true, width: hl ? 3 : 2,
      fromPort: up ? 'top' : 'bottom', toPort: up ? 'top' : 'bottom',
      curve, label: ''
    });
  });
  if (!nodes.length) nodes.push({ id: 'nil138', x: 110, y: 130, shape: 'circle', r: 22, label: '∅', sub: '空链表', cls: 'placeholder', badges: [] });
  const maxX = Math.max(550, ...nodes.map(nd => nd.x + 95));
  return { width: maxX, height: n ? 365 : 220, nodes, edges };
};
const makeRows = (hlList) => {
  const chain = walkCopyChain(resultId);
  const hasO = chain.some(id => { const t = randMap[id]; return t && t[0] === 'o'; });
  return [{
    label: '副本链',
    cells: chain.length ? chain.map(id => ({ v: valById[id], cls: hlList && hlList.includes(id) ? 'warn' : 'answer', title: id, hideIndex: true })) : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  }];
};
const frames = [];
const pushF = (lines, opts) => {
  const chain = walkCopyChain(resultId);
  frames.push(Object.assign({
    rows: makeRows(), graph: buildGraph(), lines, vars: {}
  }, opts));
};

pushF([3], {
  vars: { 原件数: n, 随机指针规则: 'random[i] 数字表示原件下标，-1 表示空' },
  caption: n ? `原件 O0…O${n - 1} 排在上排（紫色虚线是本阶段还没处理的原件 random）；副本 C0… 将插入到各原件正后方` : '输入是空链表，直接走后续分支',
  title: '三步复制带随机指针的链表：穿插 → 接 random → 拆分',
  text: '上排 O0、O1… 是原件，下排 C0、C1… 是后面 new 出来的副本（位置对齐到对应原件正下方）。紫色虚线是 random 指针：原件画在上方弧线，副本画在下方弧线。random 指向原件时会用红虚线标出，那是错的！',
  tone: 'info'
});

// Phase 1 interleave
let original = headId;
while (original !== null) {
  const idx = origIndexById[original];
  const nextOrig = nextMap[original];
  const copyId = 'c' + idx;
  valById[copyId] = valById[original];
  createdCopies.add(copyId);
  nextMap[original] = copyId;
  nextMap[copyId] = nextOrig;
  original = nextOrig;
  pushF([4, 5, 6, 7, 8, 9], {
    graph: buildGraph({ curOriginal: copyId, curCopy: copyId, hlNext: [origOfCopy(copyId), copyId] }),
    vars: { 新副本: nodeName(copyId), 插在: nodeName(origOfCopy(copyId)), 副本next: nodeTextShort(nextMap[copyId]) },
    caption: `第 1 阶段穿插：在原件 O${idx} 后插入副本 ${nodeName(copyId)}，副本 next 暂接下一个原件`,
    title: `第 1 阶段：为原件 O${idx} 创建副本 C${idx}`,
    text: '把每个副本插到对应原件紧后面，形成 O0 → C0 → O1 → C1… 的交错链。这样后面只需要用「某个节点的 next」就能立刻找到它对应的副本！',
    tone: 'info'
  });
}

function nodeTextShort(id) { return id === null ? '空' : nodeName(id); }

// Phase 2 random pointers
original = headId;
while (original !== null) {
  const copyId = nextMap[original];
  const r = randMap[original];
  if (r !== null) {
    if (!buggy) {
      randMap[copyId] = nextMap[r]; // copy of original->random is original->random->next
    } else {
      randMap[copyId] = r; // buggy: copy random points to the original node itself
    }
    pushF([11, 12, 13], {
      graph: buildGraph({ curOriginal: original, curCopy: copyId, hlRandom: [copyId, randMap[copyId]], hlNodes: [r, nextMap[r]] }),
      vars: {
        原件random: nodeName(r),
        副本random指向: nodeName(randMap[copyId]),
        正确应指向: nodeName(nextMap[r]),
        指向了原件还是副本: randMap[copyId] && randMap[copyId][0] === 'o' ? '错！指回了原件' : '正确，指向副本'
      },
      caption: buggy
        ? `错法把副本 C${origIndexById[original]} 的 random 设为 ${nodeName(r)}（原件！），而不是副本 ${nodeName(nextMap[r])}！下方红虚线连到了上排原件`
        : `副本 ${nodeName(copyId)} 的 random → ${nodeName(randMap[copyId])}：原件 random 指向 ${nodeName(r)}，而下一个节点正好就是它的副本，所以取 original->random->next`,
      title: buggy ? '错法少写了 ->next：副本 random 指到了原件身上' : `接副本 C${origIndexById[original]} 的 random 指针`,
      text: buggy
        ? '副本必须组成一棵完全独立的链表，random 也应该指向另一个副本。一旦指向原件，拆分后原件释放或修改，副本里的 random 就成了指向别人甚至悬空的地址（图中下方红虚线连到上排 O 节点）。'
        : '因为第 1 阶段已经穿插完成，original->random->next 恰好就是 random 目标原件旁边的那个副本。直接从交错链取 next 就拿到了目标副本地址。',
      tone: buggy ? 'warn' : 'info'
    });
  } else {
    pushF([11, 12], {
      graph: buildGraph({ curOriginal: original, curCopy: copyId }),
      vars: { 原件random: 'nullptr', 副本random: 'nullptr（默认已是空）' },
      caption: `原件 ${nodeName(original)} 的 random 为空，跳过 if 块，副本 random 保持默认 nullptr`,
      title: 'random 为空的原件直接跳过',
      text: 'new Node(original->val) 默认把 random 初始化为 nullptr，所以只有原件 random 非空时才需要赋值。',
      tone: 'info'
    });
  }
  original = nextMap[nextMap[original]];
}

resultId = headId === null ? null : nextMap[headId];
pushF([16], {
  graph: buildGraph({}),
  vars: { result: nodeName(resultId), 交错链头: nodeName(headId) },
  caption: `拆分前先保存副本链头 result = head->next = ${nodeName(resultId)}`,
  title: '第 16 行先记下副本链表头节点 result',
  text: '交错链是从原件开始的 O0 → C0 → O1 → C1…，所以从 head->next 出发沿 next 走会看到 C0 → O1 → C1…，下一步拆分时把原节点和副本各自拆成两条干净链。',
  tone: 'info'
});

// Phase 3 split
original = headId;
while (original !== null) {
  const copy = nextMap[original];
  const next = nextMap[copy];
  nextMap[original] = next;
  nextMap[copy] = next === null ? null : nextMap[next];
  original = next;
  pushF([17, 18, 19, 20, 21, 22], {
    graph: buildGraph({ curOriginal: next, curCopy: next ? nextMap[next] : null }),
    vars: { 已拆原件: nodeName(original ? origOfCopy(original) : null), 副本链头保持: nodeName(resultId) },
    caption: `第 3 阶段拆分：原件 ${nodeName(copy ? origOfCopy(copy) : next)} 接回下一个原件，副本接回下一个副本`,
    title: '拆分 next 指针：还原原件链，串起独立副本链',
    text: 'original->next = next 把原件链接回原顺序；copy->next = next ? next->next 把副本链直接连到下一个副本。注意只改了 next，没有动任何 random！',
    tone: 'info'
  });
}

const chainIds = walkCopyChain(resultId);
const tokens = chainIds.map(id => tokenOf(id, chainIds));
const valsSeq = chainIds.map(id => valById[id]);
const ansStr = valsSeq.join(',') + '|' + tokens.join(';');
const wrongNodes = chainIds.filter(id => { const t = randMap[id]; return t && t[0] === 'o'; });
pushF([24], {
  rows: [{
    label: '副本链',
    cells: chainIds.length ? chainIds.map(id => ({ v: valById[id] + (randMap[id] === null ? '' : '→' + tokenOf(id, chainIds)), cls: wrongNodes.includes(id) ? 'warn' : 'answer', hideIndex: true })) : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  }],
  graph: buildGraph({ finalMode: true }),
  lines: [24],
  vars: {
    副本个数: chainIds.length,
    random指向原件的副本数: wrongNodes.length,
    结果规范串: ansStr
  },
  caption: `返回副本链：值 ${valsSeq.join(',')}，random 目标 ${tokens.join(', ')} · 答案JSON：${JSON.stringify(ansStr)}`,
  title: buggy
    ? (wrongNodes.length ? `错法拆分后仍有 ${wrongNodes.length} 个副本的 random 指向原件（红虚线跨行连到 O）` : '本例错法 random 碰巧全落在副本或为空')
    : '返回完整独立的深拷贝链表：值、next、random 都指向副本自己这一侧',
  text: '下方格子里「值→random目标」中，C编号表示副本链第几个节点（从 0 开始），N 表示 nullptr；若出现 O编号则表示 random 错误地指向了原件 O编号！答案JSON 格式为「副本值列表|各节点random目标分号串」。',
  tone: wrongNodes.length ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|').map(s => s.trim());
if (parts.length !== 2) throw new Error('请写成「节点值列表 | random下标列表」，如 7 7 2 | 2 0 2（空链 [] | []）');
const seg = (s) => {
  const t = s.trim();
  if (!t || t === '[]' || t === '空' || t === '-') return [];
  return t.replace(/^\[|\]$/g, '').split(/[\s,，]+/).filter(Boolean).map(Number);
};
const vals = seg(parts[0]), random = seg(parts[1]);
if (vals.length !== random.length) throw new Error('random 列表长度必须和节点值列表长度一致（每项对应一个节点的 random）');
if (vals.length > 8) throw new Error('节点数最多 8 个');
if (vals.some(v => !Number.isInteger(v) || v < -50 || v > 50)) throw new Error('节点值需为 -50~50 的整数');
if (random.some(r => !Number.isInteger(r) || r < -1 || r >= vals.length)) throw new Error('random 每项必须是 -1（空）或 0~' + Math.max(0, vals.length - 1) + ' 的原节点下标');
return { vals, random };
"""

SPEC = {
    "id": "138",
    "title": "力扣 138 随机链表的复制（穿插副本 + 接 random + 拆分）",
    "modes": [
        {"key": "main", "label": "提交版：random 接 original->random->next", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：副本 random 直接等于原件 random", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "值与 random 下标：",
    "custom_placeholder": "节点值 | random下标(-1为空)，如 7 7 2 | 2 0 2",
    "cases": [
        {"label": "笔记自测（正 7,7,2·C2;C0;C2 / 错 7,7,2·O2;O0;O2）", "input": {"vals": [7, 7, 2], "random": [2, 0, 2]}, "customText": "7 7 2 | 2 0 2"},
        {"label": "自指 random=0（正 5·C0 / 错 5·O0）", "input": {"vals": [5], "random": [0]}, "customText": "5 | 0"},
        {"label": "random 全空（碰巧同 5·N）", "input": {"vals": [5], "random": [-1]}, "customText": "5 | -1"},
        {"label": "互指两节点（正 1,2·C1;C0 / 错 1,2·O1;O0）", "input": {"vals": [1, 2], "random": [1, 0]}, "customText": "1 2 | 1 0"},
        {"label": "空链（碰巧同 空链）", "input": {"vals": [], "random": []}, "customText": "[] | []"}
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
