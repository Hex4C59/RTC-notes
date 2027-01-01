"""力扣 133 克隆图 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/133.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "                if (copy.count(neighbor) == 0) {\n"
    "                    copy[neighbor] = new Node(neighbor->val);\n"
    "                    pending.push(neighbor);\n"
    "                }\n"
    "                copy.at(current)->neighbors.push_back(copy.at(neighbor));",
    "                if (copy.count(neighbor) == 0) {\n"
    "                    copy[neighbor] = new Node(neighbor->val);\n"
    "                    pending.push(neighbor);\n"
    "                    copy.at(current)->neighbors.push_back(copy.at(neighbor));\n"
    "                }"
)
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "上排原件：当前出队/检查邻居的原图节点"},
    {"type": "fill", "color": "green", "text": "下排副本：new 出来的新节点（下标即邻居表内容）"},
    {"type": "outline", "color": "orange", "text": "橙边 = 本次刚接上的副本邻居边"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "已创建的副本节点"},
    {"type": "outline", "color": "rose", "text": "副本间缺失的反向边会在下方邻接表行暴露"},
]

CASES = [
    {"label": '官方四方格（正 [[2,4],[1,3],[2,4],[1,3]] / 错 [[2,4],[3],[],[]]）', "input": {"adj": [[2, 4], [1, 3], [2, 4], [1, 3]]}, "customText": "1:2,4; 2:1,3; 3:2,4; 4:1,3"},
    {"label": '两节点双向 1↔2（正 [[2],[1]] / 错 [[2],[]]）', "input": {"adj": [[2], [1]]}, "customText": "1:2; 2:1"},
    {"label": '单节点 1 无邻居（正 [[]] / 错 [[]]，需另查地址独立）', "input": {"adj": [[]]}, "customText": "1:"},
    {"label": '三角形 1-2-3（正 [[2,3],[1,3],[1,2]] / 错 [[2,3],[],[]]）', "input": {"adj": [[2, 3], [1, 3], [1, 2]]}, "customText": "1:2,3; 2:1,3; 3:1,2"},
    {"label": '五元环 1..5（正完整无向环 / 错丢回边如节点3变[]）', "input": {"adj": [[2, 5], [1, 3], [2, 4], [3, 5], [1, 4]]}, "customText": "1:2,5; 2:1,3; 3:2,4; 4:3,5; 5:1,4"},
]

GENERATOR_JS = r"""
const n = input.adj.length;
const buggy = modeKey === 'buggy';
const adj = input.adj.map(row => row.slice());
const neighborsOfCopy = {};
const copied = {};
const pending = [];
const frames = [];

const buildGraph = (opts = {}) => {
  const nodes = [], edges = [];
  if (!n) {
    nodes.push({ id: 'nil133', x: 340, y: 110, shape: 'circle', r: 24, label: '∅', sub: '入口为 nullptr', cls: 'placeholder' });
    return { width: 680, height: 200, nodes, edges };
  }
  const cx = 340, origCy = 100, copyCy = 335;
  const rad = n <= 2 ? 0 : Math.min(72, 40 + n * 4);
  const posO = {}, posC = {};
  for (let v = 1; v <= n; v++) {
    if (n === 1) {
      posO[v] = { x: cx, y: origCy };
      posC[v] = { x: cx, y: copyCy };
    } else if (n === 2) {
      posO[v] = { x: cx - 95 + (v - 1) * 190, y: origCy };
      posC[v] = { x: cx - 95 + (v - 1) * 190, y: copyCy };
    } else {
      const ang = -Math.PI / 2 + (2 * Math.PI * (v - 1)) / n;
      posO[v] = { x: cx + rad * 1.35 * Math.cos(ang), y: origCy + rad * 0.72 * Math.sin(ang) };
      posC[v] = { x: cx + rad * 1.35 * Math.cos(ang), y: copyCy + rad * 0.78 * Math.sin(ang) };
    }
  }
  const drawn = new Set();
  for (let u = 1; u <= n; u++) {
    for (const v of adj[u - 1]) {
      const key = u < v ? u + '-' + v : v + '-' + u;
      if (drawn.has(key)) continue;
      drawn.add(key);
      edges.push({
        from: 'o' + u, to: 'o' + v, both: true, curve: 12,
        color: (opts.curOrig === u && opts.curNb === v) || (opts.curOrig === v && opts.curNb === u) ? 'orange' : 'slate',
        width: (opts.curOrig === u && opts.curNb === v) ? 2.6 : 1.3,
        label: ''
      });
    }
  }
  for (let v = 1; v <= n; v++) {
    nodes.push({
      id: 'o' + v, x: posO[v].x, y: posO[v].y, shape: 'circle', r: 19,
      label: v, fontSize: 14,
      cls: opts.curOrig === v ? 'active' : (opts.curNb === v ? 'compare' : 'placeholder'),
      badges: [{ text: v === 1 ? '原件1(入口)' : '原件' + v, color: 'slate', pos: 'top' }]
    });
  }
  for (const key of Object.keys(copied)) {
    const u = Number(key);
    nodes.push({
      id: 'c' + u, x: posC[u].x, y: posC[u].y, shape: 'circle', r: 19,
      label: u + "'", fontSize: 13,
      cls: opts.curCopy === u ? 'active' : (opts.newCopy === u ? 'written' : 'answer'),
      badges: [{ text: "副本" + u, color: opts.newCopy === u ? 'purple' : 'green', pos: 'bottom' }]
    });
  }
  for (const key of Object.keys(neighborsOfCopy)) {
    const u = Number(key);
    const list = neighborsOfCopy[key];
    list.forEach((v, idx) => {
      const hl = opts.justEdge && opts.justEdge[0] === u && opts.justEdge[1] === v && opts.justEdge[2] === idx;
      edges.push({
        from: 'c' + u, to: 'c' + v,
        curve: u === v ? 25 : (v > u ? -20 : 20),
        color: hl ? 'orange' : 'green', width: hl ? 3 : 1.8, label: ''
      });
    });
  }
  return { width: 680, height: 455, nodes, edges };
};

const makeRows = (opts = {}) => {
  const keys = Object.keys(copied).map(Number).sort((a, b) => a - b);
  const mapCells = keys.length ? keys.map(v => ({
    v: v + "→" + v + "'", text: v + "→" + v + "'",
    cls: opts.mapHl && opts.mapHl.includes(v) ? 'active' : 'answer', hideIndex: true
  })) : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  const rows = [{ label: '副本表', cells: mapCells, pointers: [], boxes: [] }];
  if (n) {
    for (let v = 1; v <= n; v++) {
      if (!copied[v]) continue;
      const list = neighborsOfCopy[v];
      rows.push({
        label: "副" + v,
        cells: list.length ? list.map(x => ({ v: x + "'", cls: opts.rowV === v ? 'active' : 'answer', hideIndex: true })) : [{ v: '无', cls: 'placeholder', hideIndex: true }],
        pointers: [], boxes: []
      });
    }
  }
  return rows;
};

const pushF = (lines, gopts, extra) => {
  frames.push({
    graph: buildGraph(gopts || {}),
    rows: makeRows(gopts || {}),
    lines,
    vars: extra.vars || {},
    caption: extra.caption,
    title: extra.title,
    text: extra.text,
    tone: extra.tone || 'info'
  });
};

if (!n) {
  pushF([7], {}, {
    vars: { node: 'nullptr' },
    caption: '入口 node 为 nullptr，第 7 行直接 return nullptr，不分配任何内存 · 答案JSON：[]',
    title: '空入口返回空指针',
    text: '空图不分配节点也不建队列，对应邻接列表 []。',
    tone: 'success'
  });
  return frames;
}

pushF([6, 7, 8, 9], {}, {
  vars: { 原图节点数: n, 入口: '节点 1', 对应表copy: '空映射' },
  caption: `原图共 ${n} 个节点（上排圆，双向灰箭头表示无向边），入口是节点 1。下排还没有任何副本`,
  title: '先备知识：深拷贝要求每个副本都是新对象，副本邻居也只能指向副本',
  text: '直接用原邻居指针会把两张图粘在一起；不记录原节点与副本的对应关系，遇到环会无限递归或重复 new。下面用 BFS 队列 + 对应表 copy 解决。',
  tone: 'info'
});

copied[1] = true;
neighborsOfCopy[1] = [];
pending.push(1);
pushF([10, 11], { newCopy: 1, mapHl: [1] }, {
  vars: { 对应表新增: "1 → 1'", 队列: '[1]' },
  caption: "先为入口建副本 copy[1] = new Node(1)（下排出现 1'），再把原节点 1 放入 pending 队列",
  title: '第 10–11 行：入口副本先登记，防重复创建',
  text: "下方「副本表」行显示 原编号→副本编号 的映射（下排圆圈里 1' 代表某个新地址对象，不是复用原件地址）。",
  tone: 'info'
});

while (pending.length) {
  const current = pending.shift();
  pushF([12, 13, 14, 15], { curOrig: current, curCopy: current }, {
    vars: { 出队current: current, 邻居列表: '[' + adj[current - 1].join(', ') + ']', 队列剩余: pending.length },
    caption: `原节点 ${current} 出队：遍历它的邻居 [${adj[current - 1].join(', ')}]，把对应副本边接到 ${current}' 上`,
    title: `取出 current = ${current}，准备遍历 ${adj[current - 1].length} 个原邻居`,
    text: `注意队列里存的是原节点指针；每轮拿 current 去查原邻居表，用 copy.at(current) 找到对应的副本。`,
    tone: 'info'
  });
  for (let ni = 0; ni < adj[current - 1].length; ni++) {
    const nb = adj[current - 1][ni];
    const existed = !!copied[nb];
    if (!existed) {
      copied[nb] = true;
      neighborsOfCopy[nb] = [];
      pending.push(nb);
      pushF([16, 17, 18, 19], { curOrig: current, curNb: nb, newCopy: nb, mapHl: [nb] }, {
        vars: { neighbor: nb, 是否已建副本: '否 → 新建', 入队: nb, 新副本: nb + "'" },
        caption: `原邻居 ${nb} 第一次遇到：new 副本 ${nb}'，登记进对应表并把 ${nb} push 进队列`,
        title: `第 16–18 行：创建 ${nb}' 并排队等它稍后出队`,
        text: `注意这里只 new 了一个空邻居列表的 Node(${nb})，还没给它连边——它的边等它自己出队（或别人指向它）时再补。`,
        tone: 'info'
      });
    } else {
      pushF([16], { curOrig: current, curNb: nb, mapHl: [nb] }, {
        vars: { neighbor: nb, 是否已建副本: '是（copy.count != 0）', 跳过: '不再 new、不再 push' },
        caption: `原邻居 ${nb} 在对应表里已存在：跳过 if 块（不重复建点、不重复入队）` + (buggy ? '——错法连建边也一起跳过了！' : ''),
        title: buggy ? `错法把第 20 行连边也写进 if：遇到已建副本的邻居 ${nb} 就整段跳过` : `第 16 行判断为假：${nb} 已建过副本，只跳过 new 块`,
        text: buggy ? '问题正在这里：${nb} 虽然建好了，但它和 ${current} 之间这条副本边却没人去连！' .replace('${nb}', nb) : '「要不要创建节点」和「要不要接这条边」是两件事，拆开后已存在的节点照样能接边。',
        tone: buggy ? 'warn' : 'info'
      });
    }
    if (buggy && existed) {
      pushF([20], { curOrig: current, curNb: nb }, {
        vars: { 本应连边: `${current}' → ${nb}'`, 实际: '未执行（在 if 里面）', 结果: `副本 ${current}' 少了邻居 ${nb}'` },
        caption: `漏边！${current}' 没有连向 ${nb}'：因为 ${nb} 早已建过副本，错法缩进在 if 里的 push_back 没执行`,
        title: `红色警报：副本 ${current}' 邻居表仍是 [${neighborsOfCopy[current].join(', ')}]，漏了 ${nb}'`,
        text: `无向图里原边 ${current}—${nb} 要在副本里形成双向连接。错法只在「第一次见到对方」的那一侧连了一条单向边，回边全部丢失。`,
        tone: 'warn'
      });
    } else {
      neighborsOfCopy[current].push(nb);
      const idx = neighborsOfCopy[current].length - 1;
      pushF([20], { curCopy: current, curOrig: current, curNb: nb, justEdge: [current, nb, idx], rowV: current }, {
        vars: { 执行push_back: `${current}'.neighbors ← ${nb}'`, 副本邻居现况: '[' + neighborsOfCopy[current].join(', ') + ']' },
        caption: `第 20 行 push_back：副本 ${current}' 接上邻居 ${nb}'，它的邻居表变为 [${neighborsOfCopy[current].join(', ')}]`,
        title: `副本边 ${current}' → ${nb}' 已建立（下排橙边）`,
        text: `下方「副${current}」行展示的是副本 ${current}' 当前 neighbors 列表里的值。`,
        tone: 'info'
      });
    }
  }
}

const ans = [];
for (let v = 1; v <= n; v++) ans.push(neighborsOfCopy[v].slice().sort((a, b) => a - b));
const expected = adj.map(r => r.slice().sort((a, b) => a - b));
let same = true;
for (let i = 0; i < n; i++) if (ans[i].join(',') !== expected[i].join(',')) same = false;

pushF([23], {}, {
  vars: { 返回: "copy.at(1)（节点 1' 指针）", 结果核对: same ? '邻接表与原图一致且全为新副本' : '邻接表缺边，不是有效无向克隆' },
  caption: buggy
    ? `错法结束：副本邻接表 ${JSON.stringify(ans)}${same ? '（本图碰巧完整）' : '，正确应为 ' + JSON.stringify(expected)} · 答案JSON：${JSON.stringify(ans)}`
    : `队列清空，返回 copy.at(node)（1' 的地址）：各副本邻居表 ${JSON.stringify(ans)} 与原图完全一致 · 答案JSON：${JSON.stringify(ans)}`,
  title: buggy ? (same ? '错法在这组输入下碰巧没漏边' : '错法得到的副本图不是无向原图的深拷贝') : '深拷贝完成：图结构一致、地址全部独立',
  text: `验证深拷贝要同时看两点：① 每个副本都不是原节点对象本身；② 从 1' 沿邻居指针能走遍且仅走遍正确的副本节点。输出 JSON 为按节点 1..n 排列的排序后邻居表。`,
  tone: buggy ? (same ? 'info' : 'warn') : 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('请用「编号:邻居1,邻居2; ...」描述图，如 1:2,4; 2:1,3; 3:2,4; 4:1,3；单节点无邻居写 1:');
if (s.toLowerCase() === 'null' || s === '空') return { adj: [] };
const parts = s.split(/[;\n]+/).map(x => x.trim()).filter(Boolean);
const map = new Map();
for (const p of parts) {
  const m = p.match(/^(\d+)\s*[:：]\s*(.*)$/);
  if (!m) throw new Error('无法解析条目「' + p + '」，格式应为 1:2,3');
  const u = Number(m[1]);
  if (u < 1 || u > 20) throw new Error('节点编号需在 1..20 之间：' + u);
  if (map.has(u)) throw new Error('节点编号重复：' + u);
  const rest = m[2].trim();
  const toks = rest ? rest.split(/[\s,，]+/).filter(Boolean) : [];
  const nb = toks.map(t => {
    if (!/^\d+$/.test(t)) throw new Error('邻居必须是正整数编号：' + t);
    return Number(t);
  });
  map.set(u, nb);
}
const keys = Array.from(map.keys()).sort((a, b) => a - b);
if (keys.length > 8) throw new Error('动画最多演示 8 个节点');
for (let i = 0; i < keys.length; i++) {
  if (keys[i] !== i + 1) throw new Error('节点编号需从 1 连续编到 ' + keys.length + '（力扣测试约定），缺少节点 ' + (i + 1));
}
const adj = [];
for (let u = 1; u <= keys.length; u++) {
  const row = map.get(u);
  const seen = new Set();
  for (const v of row) {
    if (v < 1 || v > keys.length) throw new Error(`节点 ${u} 的邻居 ${v} 超出范围 1..${keys.length}`);
    if (v === u) throw new Error(`节点 ${u} 存在自环（本题保证无自环）`);
    if (seen.has(v)) throw new Error(`节点 ${u} 的邻居 ${v} 重复出现`);
    seen.add(v);
  }
  adj.push(row.slice());
}
for (let u = 1; u <= adj.length; u++) {
  for (const v of adj[u - 1]) {
    if (!adj[v - 1].includes(u)) throw new Error(`无向图要求对称：${u} 列了 ${v}，但 ${v} 没列 ${u}`);
  }
}
if (adj.length) {
  const vis = new Set([1]);
  const q = [1];
  while (q.length) {
    const u = q.shift();
    for (const v of adj[u - 1]) if (!vis.has(v)) { vis.add(v); q.push(v); }
  }
  if (vis.size !== adj.length) throw new Error('图必须从节点 1 连通到所有节点');
}
return { adj };
"""

SPEC = {
    "id": "133",
    "title": "力扣 133 克隆图（BFS + 原节点到副本节点映射表）",
    "input_label": "选邻接表：",
    "custom_placeholder": "自定义：1:2,4; 2:1,3; 3:2,4; 4:1,3",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：建副本与连邻居边分开处理", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：push_back 邻居写进 if 里", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
