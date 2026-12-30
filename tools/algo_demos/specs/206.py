from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/206.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "            ListNode* following = current->next;\n            current->next = previous;\n            previous = current;\n            current = following;",
    "            // 错法：没保存 next 下一位\n            current->next = previous;\n            previous = current;\n            current = current->next;"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LETTERS = "ABCDEFGH"

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "previous（已翻好一段的头）"},
    {"type": "badge", "color": "blue", "text": "current（当前要处理的节点）"},
    {"type": "badge", "color": "purple", "text": "following（先存下来的下一位）"},
    {"type": "fill", "color": "green", "text": "已在 previous 反转链里的节点"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "previous"},
    {"type": "badge", "color": "blue", "text": "current"},
    {"type": "fill", "color": "rose", "text": "断链后丢失、再也走不到的节点"},
    {"type": "fill", "color": "green", "text": "仍在 previous 链里的节点"},
]

GENERATOR_JS = r"""
const LETTERS = 'ABCDEFGH';
const vals = input.vals.slice();
const n = vals.length;
const buggy = modeKey === 'buggy';
const nameOf = i => LETTERS[i];
const idOf = i => 'n' + i;

const nextMap = {};
vals.forEach((v, i) => { nextMap[idOf(i)] = i + 1 < n ? idOf(i + 1) : null; });

const walk = (startId) => {
  const out = [], seen = new Set();
  let cur = startId;
  while (cur !== null && cur !== undefined && !seen.has(cur) && out.length <= n + 2) {
    seen.add(cur); out.push(cur);
    cur = nextMap[cur];
  }
  return out;
};
const idxOfId = id => Number(id.slice(1));

const buildGraph = (opts = {}) => {
  const done = opts.doneIds || walk(previous);
  const doneSet = new Set(done);
  const rest = [];
  for (let i = 0; i < n; i++) if (!doneSet.has(idOf(i))) rest.push(idOf(i));

  const row1 = done;
  const row2 = rest;
  const maxCount = Math.max(row1.length, row2.length, 3);
  const W = Math.max(580, 170 + maxCount * 96);
  const y1 = 106, y2 = 230;
  const nodes = [], edges = [];
  const posOf = {};

  row1.forEach((id, j) => { posOf[id] = { x: 76 + j * 96, y: y1, r: 1 }; });
  row2.forEach((id, j) => { posOf[id] = { x: 76 + j * 96, y: y2, r: 2 }; });

  const liveFromRem = new Set(current !== null ? walk(current) : []);
  nodes.push(...Object.keys(posOf).map(id => {
    const idx = idxOfId(id);
    const p = posOf[id];
    let cls = '';
    if (doneSet.has(id)) cls = 'answer';
    else if (!liveFromRem.has(id)) cls = 'warn';
    if (opts.hlId === id) cls = opts.hlCls || 'compare';
    const badges = [];
    if (previous === id) badges.push({ text: 'previous', color: 'orange' });
    if (current === id) badges.push({ text: 'current', color: 'blue' });
    if (following !== undefined && following !== null && following === id) badges.push({ text: 'following', color: 'purple' });
    return {
      id, x: p.x, y: p.y, w: 60, h: 46,
      label: String(vals[idx]), sub: '节点' + nameOf(idx), cls,
      badges
    };
  }));

  Object.keys(posOf).forEach(u => {
    const v = nextMap[u];
    if (v !== null && v !== undefined && posOf[v]) {
      const bothDone = doneSet.has(u) && doneSet.has(v);
      const isChanged = opts.changedFrom === u;
      edges.push({ from: u, to: v, color: isChanged ? 'orange' : (bothDone ? 'green' : 'slate'), width: isChanged ? 2.8 : 1.8 });
    } else if (u === row1[row1.length - 1] || (doneSet.has(u) && v === null)) {
      edges.push({ from: u, to: null, color: doneSet.has(u) ? 'green' : 'slate', label: '∅' });
    }
  });
  // current 所在剩余链的末端补一个 ∅，让链条尾部清楚
  const remIds = row2.filter(id => liveFromRem.has(id));
  if (remIds.length) {
    const lastRem = remIds[remIds.length - 1];
    if (nextMap[lastRem] === null) edges.push({ from: lastRem, to: null, color: 'slate', label: '∅' });
  }
  return { width: W, height: n === 0 ? 170 : (row2.length ? 290 : 185), nodes: nodes.length ? nodes : [{ id: 'empty', x: W / 2, y: 85, shape: 'circle', r: 18, label: '∅', cls: 'placeholder', sub: '' }], edges: nodes.length ? edges : [] };
};

const valsFromIds = ids => ids.map(id => vals[idxOfId(id)]);
const remValues = (remStart) => {
  const start = remStart !== undefined ? remStart : current;
  return start !== null && start !== undefined ? valsFromIds(walk(start)) : [];
};
const prevValues = () => valsFromIds(walk(previous));
const makeRows = (remStart) => [
  { label: '已翻链', cells: prevValues().length ? prevValues() : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] },
  { label: '剩余链', cells: remValues(remStart).length ? remValues(remStart) : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] }
];

const frames = [];
let previous = null;
let current = n > 0 ? idOf(0) : null;
let following;

const initialDone = walk(previous);
frames.push({
  rows: makeRows(),
  graph: buildGraph({ doneIds: initialDone }),
  lines: [5, 6],
  vars: { previous: 'nullptr', current: current ? '节点' + nameOf(0) : 'nullptr' },
  caption: 'previous = nullptr，current = head',
  title: '初始化：previous 为空，current 指向头节点',
  text: n > 0
    ? `第 5 行 previous 指向空；第 6 行 current 指向第一个节点 ${nameOf(0)}(${vals[0]})。注意下面节点卡片的字母代表不同节点的地址，就算数值相同也不是同一个节点。`
    : '输入是空链表（head = nullptr）：previous 和 current 都是空，while 循环一次也不进，最后返回 previous 即空链表。',
  tone: 'info'
});

if (n > 0) {
  while (current !== null) {
    if (!buggy) {
      following = nextMap[current];
      const cIdx = idxOfId(current);
      frames.push({
        rows: makeRows(),
        graph: buildGraph({ doneIds: walk(previous) }),
        line: 8,
        vars: { following: following ? '节点' + nameOf(idxOfId(following)) : 'nullptr', current: '节点' + nameOf(cIdx) },
        caption: `暂存 following = current->next = ${following ? '节点' + nameOf(idxOfId(following)) : '空'}`,
        title: `第 8 行：先把下一位地址抄给 following`,
        text: following
          ? `当前要改的是 ${nameOf(cIdx)}(${vals[cIdx]}) 的 next 箭头。一旦改掉就找不到原来的下一位了，所以先把 ${nameOf(idxOfId(following))} 的地址存进 following。`
          : `${nameOf(cIdx)} 已经是最后一个节点，它原来的 next 是空，所以 following = nullptr。`,
        tone: 'info'
      });
    } else {
      following = undefined;
      frames.push({
        rows: makeRows(),
        graph: buildGraph({ doneIds: walk(previous) }),
        line: 8,
        vars: { 错法: '不保存 following' },
        caption: '错法把第 8 行换成注释：没有暂存 current->next',
        title: '错法漏掉第 8 行：直接准备改箭头，不留下一位地址',
        text: '错法删掉了 `ListNode* following = current->next;`。马上第 9 行就会把 `current->next` 覆盖成 `previous`，等下再读 `current->next` 读到的就是刚写进去的新值，而不是原来的下一位。',
        tone: 'warn'
      });
    }

    const curIdx = idxOfId(current);
    const oldNext = nextMap[current];
    nextMap[current] = previous;
    frames.push({
      rows: makeRows(following),
      graph: buildGraph({ doneIds: walk(previous), changedFrom: current, hlId: current, hlCls: 'compare' }),
      line: 9,
      vars: { 改前: `${nameOf(curIdx)} → ${oldNext ? nameOf(idxOfId(oldNext)) : '∅'}`, 改后: `${nameOf(curIdx)} → ${previous ? nameOf(idxOfId(previous)) : '∅'}` },
      caption: `${nameOf(curIdx)}.next 改为指向 ${previous ? '节点' + nameOf(idxOfId(previous)) : '空'}（next 箭头在这一刻翻向）`,
      title: `第 9 行：把 ${nameOf(curIdx)} 的箭头反过来`,
      text: `执行 \`current->next = previous;\`：${nameOf(curIdx)} 的 next 从 ${oldNext ? nameOf(idxOfId(oldNext)) : '空'} 改成 ${previous ? nameOf(idxOfId(previous)) : '空'}。注意这一刻 current 徽章还在 ${nameOf(curIdx)} 上（第 10 行才移动 previous），下方「剩余链」按已存好的 following 列出还没处理的节点（${remValues(following).join('、') || '无'}），与图里的 following 徽章对应。` + (buggy ? `错法没有 following，原来的下一位 ${oldNext ? nameOf(idxOfId(oldNext)) : '无'} 只能靠图中剩余的箭头找！` : ''),
      tone: 'info'
    });

    previous = current;
    if (!buggy) current = following;
    else current = nextMap[current];
    const badAdvance = buggy && current === null && n > 1 && prevValues().length < n;
    frames.push({
      rows: makeRows(),
      graph: buildGraph({ doneIds: walk(previous), hlId: current, hlCls: badAdvance ? 'warn' : 'active' }),
      lines: [10, 11],
      vars: { previous: previous ? '节点' + nameOf(idxOfId(previous)) : 'nullptr', current: current ? '节点' + nameOf(idxOfId(current)) : 'nullptr' },
      caption: buggy
        ? `错法 current = current->next 读到刚改写的箭头，current 变为 ${current ? nameOf(idxOfId(current)) : '空'}`
        : `previous 移到 ${nameOf(idxOfId(previous))}，current 移到暂存的 following（${current ? nameOf(idxOfId(current)) : '空'}）`,
      title: badAdvance ? `错法第 11 行：current 变成空，循环马上结束` : `第 10–11 行：两个指针各前进一步`,
      text: badAdvance
        ? `错法写 \`current = current->next;\`，但 ${nameOf(curIdx)} 的 next 刚刚在第 9 行被改成了空。于是 current 直接变成 nullptr，下一轮的 while 条件不成立，后面 ${n - prevValues().length} 个节点再也找不到了。`
        : (buggy
          ? `错法这里读到的是被覆盖后的 next（指向上一轮翻转链，正好暂存到了 previous），current 暂时没为空，但链条已经被接乱。`
          : `previous 前移到刚处理完的 ${nameOf(idxOfId(previous))}，current 通过 following 走到 ${current ? nameOf(idxOfId(current)) : '空'}，回到第 7 行继续判断。`),
      tone: badAdvance ? 'warn' : 'info'
    });
  }
}

const outIds = previous !== null ? walk(previous) : [];
const outNames = outIds.map(id => nameOf(idxOfId(id)));
const outVals = outIds.map(id => vals[idxOfId(id)]);
const correctNames = vals.map((_, i) => nameOf(n - 1 - i));
const correctVals = vals.slice().reverse();
const lost = [];
for (let i = 0; i < n; i++) if (!outIds.includes(idOf(i))) lost.push(nameOf(i));
const wrong = buggy && JSON.stringify(outIds) !== JSON.stringify(correctNames.map((_, i) => idOf(n - 1 - i)));
const correctAns = buggy && !wrong;

frames.push({
  rows: [
    { label: 'previous 链', cells: prevValues().length ? prevValues() : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] },
    { label: '返回序列', cells: outNames.length ? outNames.map((s, i) => ({ v: s, cls: wrong ? 'warn' : 'answer' })) : [{ v: '空链表', cls: wrong ? 'warn' : 'answer' }], pointers: [], boxes: [] }
  ],
  graph: (() => {
    const g = buildGraph({ doneIds: outIds });
    if (wrong) g.nodes.forEach(nd => { if (nd.cls === 'warn') nd.cls = 'warn'; });
    return g;
  })(),
  lines: [13],
  vars: wrong ? { 错法结果: '[' + outVals.join(',') + ']', 正确答案: '[' + correctVals.join(',') + ']' } : { 结果: '[' + outVals.join(',') + ']' },
  caption: `返回 previous 链表 [${outVals.join(',')}] · 答案JSON：` + JSON.stringify({ names: outNames, vals: outVals }),
  title: wrong ? `错法结果：返回 [${outVals.join(',')}]，正确应为 [${correctVals.join(',')}]` : (buggy ? `本例返回 [${outVals.join(',')}]（碰巧与正确答案一致）` : `反转完成：返回 [${outVals.join(',')}]`),
  text: wrong
    ? `从 previous 出发沿 next 走，只走到 ${outNames.join('→')}，丢失了节点 ${lost.join('、')}。正确结果应该包含全部 ${n} 个节点，地址顺序为 ${correctNames.join('→')}（数值 ${correctVals.join('→')}）。切到「错法典型」以外的预设对比看看。`
    : (buggy
      ? (n <= 1
        ? `链表长度为 ${n}（不足 2 个节点），没有“后面下一位”可丢，错法碰巧也得到正确答案 [${outVals.join(',')}]，末帧显示碰巧一致。点「手算 [2,4,7]」或「示例2 [1,2]」看断链。`
        : `本例错法碰巧也得到 [${outVals.join(',')}]，结果一致。点「手算 [2,4,7]」或「示例2 [1,2]」能看到它第一轮就丢节点。`)
      : `current 已经走到空，循环结束，第 13 行返回 previous。沿 previous 链依次读到节点 ${outNames.length ? outNames.join('→') : '（空）'}，数值 ${outVals.join(',') || '（空）'}，恰好是原链表的逆序。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const t = String(text).trim();
if (!t || t === '[]' || t === '空' || t.toLowerCase() === 'none') return { vals: [] };
const parts = t.replace(/[\[\]]/g, '').split(/[\s,，]+/).filter(Boolean);
if (parts.length > 8) throw new Error('最多演示 8 个节点');
const vals = parts.map(Number);
if (vals.some(v => !Number.isInteger(v) || v < -5000 || v > 5000)) throw new Error('每个节点数值需为 -5000~5000 的整数');
return { vals };
"""

SPEC = {
    "id": "206",
    "title": "力扣 206 反转链表（previous / current / following 三指针）",
    "modes": [
        {"key": "main", "label": "与提交版一致（先存 following）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：不存 following，直接读 current->next", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选链表：",
    "custom_placeholder": "输入 0~8 个整数（空格分隔），空链表填 []，如 2 4 7",
    "cases": [
        {"label": "示例1 [1,2,3,4,5]", "input": {"vals": [1, 2, 3, 4, 5]}, "customText": "1 2 3 4 5"},
        {"label": "示例2 [1,2]（错法典型）", "input": {"vals": [1, 2]}, "customText": "1 2"},
        {"label": "手算 [2,4,7]", "input": {"vals": [2, 4, 7]}, "customText": "2 4 7"},
        {"label": "同值 [8,8] 节点不同", "input": {"vals": [8, 8]}, "customText": "8 8"},
        {"label": "空链表 []", "input": {"vals": []}, "customText": "[]"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
