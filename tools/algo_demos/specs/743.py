from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/743.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "刚从最小堆弹出/刚被松弛更新的节点"},
    {"type": "fill", "color": "green", "text": "已确定最短到达时间的节点"},
]

GENERATOR_JS = r"""
const n = input.n, k = input.k, times = input.times;
const INF = 1000000;
const adj = Array.from({ length: n + 1 }, () => []);
for (const [u, v, w] of times) adj[u].push([v, w]);
const dist = new Array(n + 1).fill(INF);
dist[k] = 0;
const pq = [[0, k]];
const settled = new Set();
const frames = [];

const makeRow = hi => ({
  label: 'earliest',
  cells: dist.slice(1).map((d, i) => ({
    v: d >= INF ? '∞' : d,
    cls: (i + 1) === hi ? 'compare' : (settled.has(i + 1) ? 'answer' : '')
  }))
});

frames.push({
  rows: [makeRow(k)],
  lines: [16, 17, 19],
  vars: { n, start: k, pqSize: 1 },
  caption: `Dijkstra 初始化：源点 ${k} 到达时间=0，其余=∞（展示节点 1..${n}）`,
  title: `从节点 ${k} 开始传播信号`,
  text: '每次从最小堆取出当前最早到达的节点 `node`，用它的边松弛邻居；若弹出的是过期旧记录（`time != earliest[node]`），直接跳过。'
});

while (pq.length > 0) {
  pq.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const [t, u] = pq.shift();
  if (t !== dist[u]) {
    frames.push({
      rows: [makeRow(u)],
      line: 23,
      vars: { popped: `(${t},${u})`, best: dist[u] },
      caption: `跳过过期记录 (${t}, ${u})，已知更早时间 ${dist[u]}`,
      title: `跳过过期堆元素 (${t}, ${u})`,
      text: '第 23 行懒惰去重：无需从堆中删除旧记录，弹出时发现已过期直接 `continue`。'
    });
    continue;
  }
  settled.add(u);
  const relaxed = [];
  for (const [v, w] of adj[u]) {
    if (t + w < dist[v]) {
      dist[v] = t + w;
      pq.push([dist[v], v]);
      relaxed.push(`${v}:${dist[v]}`);
    }
  }
  frames.push({
    rows: [makeRow(u)],
    lines: [21, 26, 27, 28],
    vars: { settled: u, time: t, relaxed: relaxed.length ? relaxed.join(',') : '无' },
    caption: `确定节点 ${u} 最早时刻=${t}，松弛更新：${relaxed.length ? relaxed.join('、') : '无'}`,
    title: `弹出节点 ${u}（t=${t}）`,
    text: relaxed.length
      ? `通过 \`${u}\` 的出边找到更短路径，更新并压堆：\`${relaxed.join(', ')}\`。`
      : `\`${u}\` 没有带来更短的新路径。`
  });
}

let finish = 0;
let unreach = false;
for (let i = 1; i <= n; i++) {
  if (dist[i] >= INF) { unreach = true; break; }
  if (dist[i] > finish) finish = dist[i];
}
frames.push({
  rows: [makeRow(-1)],
  line: unreach ? 34 : 37,
  vars: { answer: unreach ? -1 : finish },
  caption: unreach ? '存在不可达节点（∞），返回 -1' : `所有节点可达，最大到达时间 = ${finish}`,
  title: unreach ? '结束：有节点不可达 → -1' : `结束：网络延迟时间 = ${finish}`,
  text: unreach ? '至少有一个节点无法从源点收到信号。' : '全部节点收到信号的时刻等于所有最短路中的最大值。',
  tone: unreach ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 3) throw new Error('格式：n | k | u,v,w;... ，如：4 | 2 | 2,1,1; 2,3,1; 3,4,1');
const n = Number(parts[0].trim()), k = Number(parts[1].trim());
if (!Number.isInteger(n) || n < 1 || n > 6 || !Number.isInteger(k) || k < 1 || k > n) throw new Error('请满足 1 <= k <= n <= 6');
const raw = parts[2].trim();
const times = raw ? raw.split(/\s*;\s*/).filter(Boolean).map(seg => {
  const arr = seg.split(/[\s,]+/).filter(Boolean).map(Number);
  if (arr.length !== 3 || arr[0] < 1 || arr[0] > n || arr[1] < 1 || arr[1] > n || arr[2] < 0) throw new Error('边格式错误：' + seg);
  return arr;
}) : [];
return { n, k, times };
"""

SPEC = {
    "id": "743",
    "title": "力扣 743 网络延迟时间（Dijkstra 最短路径）",
    "code": CODE,
    "input_label": "选图：",
    "custom_placeholder": "n | k | u,v,w;... ，如：4 | 2 | 2,1,1; 2,3,1; 3,4,1",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 4 节点 → 2", "input": {"n": 4, "k": 2, "times": [[2, 1, 1], [2, 3, 1], [3, 4, 1]]}, "customText": "4 | 2 | 2,1,1; 2,3,1; 3,4,1"},
        {"label": "不可达边界 → -1", "input": {"n": 3, "k": 1, "times": [[1, 2, 1]]}, "customText": "3 | 1 | 1,2,1"},
        {"label": "多路径取更短 → 3", "input": {"n": 3, "k": 1, "times": [[1, 2, 5], [1, 3, 1], [3, 2, 2]]}, "customText": "3 | 1 | 1,2,5; 1,3,1; 3,2,2"},
        {"label": "单节点边界 → 0", "input": {"n": 1, "k": 1, "times": []}, "customText": "1 | 1 | "},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
