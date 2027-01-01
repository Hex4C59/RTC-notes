from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR154.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "原链表节点 old（上排）"},
    {"type": "fill", "color": "green", "text": "新链表拷贝节点 clone（下排）"},
    {"type": "badge", "color": "orange", "text": "random 随机指针连线"},
]

GENERATOR_JS = r"""
const nodesSpec = input.nodes; // [{v, rand: idx|-1}]
const n = nodesSpec.length;
const frames = [];

const makeGraph = (clonedCount, wiredCount, hiOld) => {
  if (!n) {
    return {
      width: 460, height: 150,
      nodes: [{ id: 'empty', x: 230, y: 75, w: 120, h: 38, label: 'nullptr', fontSize: 13, cls: 'placeholder' }],
      edges: []
    };
  }
  const gap = n <= 3 ? 130 : 108;
  const startX = 92;
  const nodes = [];
  const edges = [];

  nodesSpec.forEach((item, i) => {
    nodes.push({
      id: 'o' + i, x: startX + i * gap, y: 74, w: 48, h: 34, label: String(item.v), sub: `old[${i}]`,
      cls: i === hiOld ? 'active' : '',
      badges: i === hiOld ? [{ text: 'old', color: 'blue', pos: 'top' }] : []
    });
    if (i < n - 1) edges.push({ from: 'o' + i, to: 'o' + (i + 1), color: 'slate', width: 1.8 });
    if (item.rand >= 0) {
      edges.push({ from: 'o' + i, to: 'o' + item.rand, color: 'orange', dashed: true, curve: -26, width: 1.5, label: 'r' });
    }
  });

  for (let i = 0; i < clonedCount; i++) {
    nodes.push({
      id: 'c' + i, x: startX + i * gap, y: 186, w: 48, h: 34, label: String(nodesSpec[i].v), sub: `new[${i}]`,
      cls: i === hiOld ? 'written' : 'answer'
    });
    edges.push({ from: 'o' + i, to: 'c' + i, color: 'purple', dashed: true, width: 1.3 });
  }

  for (let i = 0; i < wiredCount; i++) {
    if (i < n - 1) edges.push({ from: 'c' + i, to: 'c' + (i + 1), color: 'green', width: 2.0 });
    const r = nodesSpec[i].rand;
    if (r >= 0) {
      edges.push({ from: 'c' + i, to: 'c' + r, color: 'orange', dashed: true, curve: 26, width: 1.6, label: 'r' });
    }
  }

  return { width: Math.max(520, startX * 2 + (n - 1) * gap), height: 265, nodes, edges };
};

if (n === 0) {
  frames.push({
    graph: makeGraph(0, 0, -1),
    line: 20,
    vars: { head: 'nullptr' },
    caption: '空链表两趟循环都不进入，translate(nullptr) 直接返回 nullptr',
    title: '边界：空链表',
    text: '返回 `nullptr`。',
    tone: 'warn'
  });
  frames.push({
    graph: makeGraph(0, 0, -1),
    line: 24,
    vars: { result: 'nullptr' },
    caption: '返回 nullptr',
    title: '结束',
    text: '时间 **O(1)**、空间 **O(1)**。',
    tone: 'success'
  });
  return frames;
}

frames.push({
  graph: makeGraph(0, 0, -1),
  line: 7,
  vars: { n, copiesSize: 0 },
  caption: '哈希表 copies 建立“原节点地址 → 新节点地址”的一一映射',
  title: '准备两趟深拷贝',
  text: '第一趟只创建独立新节点并登记映射表；第二趟再统一连接 `next` 和 `random`，避免目标节点尚未创建。'
});

for (let i = 0; i < n; i++) {
  frames.push({
    graph: makeGraph(i + 1, 0, i),
    lines: [8, 9],
    vars: { phase: '第 1 趟', 'old->val': nodesSpec[i].v, copiesSize: i + 1 },
    caption: `创建新节点 new[${i}] (值 ${nodesSpec[i].v})，记录 copies[old[${i}]] = new[${i}]`,
    title: `第 1 趟：克隆节点 ${nodesSpec[i].v}`,
    text: '紫色虚线表示哈希表 `copies` 的映射关系。'
  });
}

for (let i = 0; i < n; i++) {
  const r = nodesSpec[i].rand;
  const rStr = r >= 0 ? `new[${r}](${nodesSpec[r].v})` : 'nullptr';
  const nStr = i < n - 1 ? `new[${i + 1}](${nodesSpec[i + 1].v})` : 'nullptr';
  frames.push({
    graph: makeGraph(n, i + 1, i),
    lines: [16, 17, 18],
    vars: { phase: '第 2 趟', clone: `new[${i}]`, next: nStr, random: rStr },
    caption: `连接 new[${i}]：next → ${nStr}，random → ${rStr}`,
    title: `第 2 趟：翻译指针 new[${i}]`,
    text: '所有目标指针都经 `translate()` 查表映射，确保新链表不指向任何原节点。'
  });
}

frames.push({
  graph: makeGraph(n, n, -1),
  lines: [20, 22, 24],
  vars: { result: `new[0](${nodesSpec[0].v})`, released: n },
  caption: '取出新头节点并 release() unique_ptr 所有权，返回深拷贝链表',
  title: '结束：深拷贝完成',
  text: '全程两趟线性扫描，时间 **O(n)**、哈希表空间 **O(n)**。异常安全由 `unique_ptr` 保障。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw) return { nodes: [] };
const pairs = raw.split(/[\s,，]+/).filter(Boolean);
if (pairs.length > 5) throw new Error('为便于绘制指针连线，请输入 0~5 个“值:random下标”项');
const nodes = pairs.map(p => {
  const [vStr, rStr] = p.split(':');
  const v = Number(vStr);
  const rand = rStr === undefined || rStr === 'null' || rStr === '-' ? -1 : Number(rStr);
  if (!Number.isInteger(v) || !Number.isInteger(rand)) throw new Error('格式错误：' + p + '（如 7:- 13:0）');
  return { v, rand };
});
if (nodes.some(nd => nd.rand < -1 || nd.rand >= nodes.length)) {
  throw new Error(`random 下标需为 - 或 0 ~ ${nodes.length - 1}`);
}
return { nodes };
"""

SPEC = {
    "id": "LCR154",
    "title": "LCR154 复杂链表的复制（哈希表两趟映射）",
    "code": CODE,
    "input_label": "选链表：",
    "custom_placeholder": "值:random下标，如：7:- 13:0 11:2 10:1",
    "legend": LEGEND,
    "cases": [
        {"label": "含自环与回指", "input": {"nodes": [{"v": 7, "rand": -1}, {"v": 13, "rand": 0}, {"v": 11, "rand": 2}, {"v": 10, "rand": 1}]}, "customText": "7:- 13:0 11:2 10:1"},
        {"label": "双节点互指", "input": {"nodes": [{"v": 1, "rand": 1}, {"v": 2, "rand": 0}]}, "customText": "1:1 2:0"},
        {"label": "单节点自环", "input": {"nodes": [{"v": 9, "rand": 0}]}, "customText": "9:0"},
        {"label": "空链表 []", "input": {"nodes": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
