"""力扣 433 最小基因变化 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/433.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        pending.emplace(startGene, 0);",
    "        { int hd = 0; for (std::size_t j = 0; j < startGene.size(); ++j) if (startGene[j] != endGene[j]) ++hd; return hd; }"
)
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "bank 中已被使用（入队过）的基因串"},
    {"type": "outline", "color": "orange", "text": "橙圈 = 刚发现与当前串差 1 个字符并入队"},
    {"type": "fill", "color": "purple", "text": "紫色节点 = 刚进入下一层的基因串"},
    {"type": "fill", "color": "blue", "text": "蓝色节点 = 当前出队正在扩展的基因"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "warn", "text": "错法：不看 bank 里有没有一步一位的中间串，直接返回首尾不同位数"},
]

CASES = [
    {"label": '官方例1 差1位（正 1 / 错 1）', "input": {"startGene": "AACCGGTT", "endGene": "AACCGGTA", "bank": ["AACCGGTA"]}, "customText": "AACCGGTT | AACCGGTA | AACCGGTA"},
    {"label": '官方例2 差2位需中转（正 2 / 错 2：有垫脚石碰巧对）', "input": {"startGene": "AACCGGTT", "endGene": "AAACGGTA", "bank": ["AACCGGTA", "AACCGCTA", "AAACGGTA"]}, "customText": "AACCGGTT | AAACGGTA | AACCGGTA, AACCGCTA, AAACGGTA"},
    {"label": '复盘例 差2位但库只有终点（正 -1 / 错 2！）', "input": {"startGene": "AAAAAAAA", "endGene": "CCAAAAAA", "bank": ["CCAAAAAA"]}, "customText": "AAAAAAAA | CCAAAAAA | CCAAAAAA"},
    {"label": '起点等于终点（正 0 / 错 0）', "input": {"startGene": "ACGTACGT", "endGene": "ACGTACGT", "bank": []}, "customText": "ACGTACGT | ACGTACGT | []"},
    {"label": '需要绕路：首尾差2位但要走4步（正 4 / 错 2，既多算又少算）', "input": {'startGene': 'AAAAAAAA', 'endGene': 'CCAAAAAA', 'bank': ['AAGAAAAA', 'CAGAAAAA', 'CCGAAAAA', 'CCAAAAAA']}, "customText": 'AAAAAAAA | CCAAAAAA | AAGAAAAA, CAGAAAAA, CCGAAAAA, CCAAAAAA'},
]

GENERATOR_JS = r"""
const startGene = input.startGene, endGene = input.endGene;
const bank = input.bank.slice();
const buggy = modeKey === 'buggy';
const used = new Array(bank.length).fill(false);
const pending = []; // [gene, steps]
const levelOfGene = {}; // gene -> 入队时的 steps
levelOfGene[startGene] = 0;
const frames = [];

const hamming = (a, b) => {
  let d = 0;
  for (let j = 0; j < a.length; j++) if (a[j] !== b[j]) d++;
  return d;
};
const diffPositions = (a, b) => {
  const pos = [];
  for (let j = 0; j < a.length; j++) if (a[j] !== b[j]) pos.push(j);
  return pos;
};

const buildGraph = (opts = {}) => {
  const nodes = [], edges = [];
  nodes.push({
    id: 'start', x: 170, y: 62, w: 140, h: 34, rx: 9,
    label: startGene, fontSize: 12.5, cls: opts.cur === startGene ? 'active' : 'placeholder',
    badges: [{ text: '起点', color: 'blue', pos: 'top' }]
  });
  nodes.push({
    id: 'end', x: 510, y: 62, w: 140, h: 34, rx: 9,
    label: endGene, fontSize: 12.5, cls: opts.done ? 'answer' : (opts.cur === endGene ? 'compare' : 'placeholder'),
    badges: [{ text: '目标', color: 'rose', pos: 'top' }]
  });
  // 已入队的 bank 基因按步数分层画在下方，步数相同的横排
  const byLevel = {};
  for (const b of bank) {
    if (!(b in levelOfGene) || levelOfGene[b] <= 0) continue;
    const lv = levelOfGene[b];
    if (!byLevel[lv]) byLevel[lv] = [];
    byLevel[lv].push(b);
  }
  let maxLv = 0;
  for (const k of Object.keys(byLevel)) {
    const lv = Number(k);
    maxLv = Math.max(maxLv, lv);
    const arr = byLevel[k];
    arr.forEach((gene, idx) => {
      const y = 140 + (lv - 1) * 80;
      const spacing = Math.min(175, 610 / Math.max(arr.length, 1));
      const x = 340 + (idx - (arr.length - 1) / 2) * spacing;
      const isCur = opts.cur === gene;
      nodes.push({
        id: 'g' + gene + '_' + idx, x, y, w: 136, h: 32, rx: 9, label: gene, fontSize: 12,
        cls: isCur ? 'active' : ((opts.fresh && opts.fresh.includes(gene)) ? 'written' : 'answer'),
        badges: [{ text: lv + '步', color: isCur ? 'orange' : 'green', pos: 'bottom' }]
      });
    });
  }
  return { width: 680, height: Math.max(235, 180 + maxLv * 80), nodes, edges };
};

const makeRows = (opts = {}) => {
  const bankCells = bank.map((b, i) => ({
    v: b,
    cls: (opts.hlBank && opts.hlBank[i] !== undefined) ? opts.hlBank[i] : (used[i] ? 'answer' : ''),
    ring: (opts.ringBank && opts.ringBank[i]) || '',
    hideIndex: true
  }));
  const rows = [{
    label: 'bank',
    cells: bankCells.length ? bankCells : [{ v: '空', cls: 'placeholder', hideIndex: true }],
    pointers: [], boxes: []
  }];
  const qCells = pending.length ? pending.map(([w, st]) => ({ v: `${w.slice(0, 4)}…`, cls: st === (opts.curSteps ?? -1) ? 'compare' : 'placeholder', hideIndex: true, title: w })) : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  rows.push({ label: '队列', cells: qCells, pointers: [], boxes: [] });
  return rows;
};

const pushF = (lines, extra, opts = {}) => {
  frames.push({
    graph: buildGraph(opts),
    rows: makeRows(opts),
    lines,
    vars: extra.vars || {},
    caption: extra.caption || opts.caption || '',
    title: extra.title || opts.title || '',
    text: extra.text || opts.text || '',
    tone: extra.tone || opts.tone || 'info'
  });
};

if (buggy) {
  let hd = 0;
  for (let j = 0; j < startGene.length; j++) if (startGene[j] !== endGene[j]) hd++;
  pushF([10, 12], {
    vars: { startGene, endGene, 不同位数: hd, bank合法串数: bank.length, 错法答案: hd },
    caption: `错法在入队起点前直接计算 start 与 end 的不同字符数 = ${hd}，return ${hd}（完全没看 bank 里有没有合法中间串！）`,
    title: `错法：把「首尾差异位数 ${hd}」当成「最少合法变化次数」`,
    text: hd === 0 ? '这组输入首尾相同，错法碰巧答对（0 次）。' : (bank.includes(endGene) ? `终点虽然在 bank 里，但一次只能改 1 位！中间若没有只差 1 位的垫脚石就过不去。` : `终点甚至不在 bank 里，一步都动不了；首尾差 ${hd} 位完全不等于要 ${hd} 步。`),
    tone: hd === 0 ? 'success' : 'warn'
  });
  pushF([12], {
    vars: { 最终返回: hd }
  }, {
    vars: { 返回: hd },
    caption: `错法最终返回 ${hd} · 答案JSON：${JSON.stringify(hd)}`,
    title: `错法结果：${hd}`,
    text: '切回提交版可以看到按 bank 允许的一步一位约束逐层搜索的真实过程。',
    tone: hd === 0 ? 'success' : 'warn'
  });
  return frames;
}

pending.push([startGene, 0]);
pushF([10, 11, 12], {
  vars: { startGene, endGene, bank长度: bank.length, 初始队列: `[(${startGene}, 0)]` },
  caption: `BFS 初始化：起点 ${startGene} 以步数 0 入队，used 全为 false。起点本身不要求在 bank 里`,
  title: `起点步数从 0 开始：start = ${startGene}，end = ${endGene}`,
  text: `下方 bank 行展示基因库候选（共 ${bank.length} 个），队列行用前 4 个字符缩写展示待扩展基因。橙圈标出本轮新入队项。`,
  tone: 'info'
});

while (pending.length) {
  const [current, steps] = pending.shift();
  const isEnd = current === endGene;
  pushF([13, 14, 15, 16], {
    vars: { 出队current: current, 当前步数steps: steps, 目标end: endGene, 队列剩余: pending.length }
  }, {
    cur: current,
    caption: `从队列取出 (${current}, steps=${steps})，先检查是否等于目标 endGene`,
    title: `出队 (${current}, 步数 ${steps})`,
    text: isEnd ? 'current 就是目标基因！由于 BFS 按步数分层推进，steps 就是最少变化次数。' : `还不等于目标 ${endGene}，开始扫描整个 bank 找出与 ${current} 恰好相差 1 个字符、且尚未 used 的基因。`,
    tone: isEnd ? 'success' : 'info'
  });
  if (isEnd) {
    pushF([16], {
      vars: { 最少变化次数: steps, 返回: steps },
      caption: `current == endGene 成立，第 16 行 return steps = ${steps} · 答案JSON：${JSON.stringify(steps)}`,
      title: `最少需要变化 ${steps} 次`,
      text: '每次从队列取出的都是当前最小步数的基因，第一次遇到 endGene 时的 steps 就是全局最短路径长度。',
      tone: 'success'
    }, { done: true, cur: current });
    return frames;
  }

  const ringBank = {}, hlBank = {};
  const freshList = [];
  const diffsSummary = [];
  for (let i = 0; i < bank.length; i++) {
    const b = bank[i];
    if (used[i] || b === startGene) {
      continue;
    }
    const d = hamming(current, b);
    const diffPos = diffPositions(current, b);
    if (d !== 1) {
      diffsSummary.push(`${b.slice(0, 3)}…(差${d}位)`);
      continue;
    }
    used[i] = true;
    pending.push([b, steps + 1]);
    levelOfGene[b] = steps + 1;
    freshList.push(b);
    ringBank[i] = 'orange-solid';
    hlBank[i] = 'active';
    const ci = diffPos[0];
    pushF([17, 18, 19, 20, 21, 22, 23, 24, 25, 26], {
      vars: { bank下标i: i, bank串: b, 差异位数: 1, 不同位置: `第 ${ci} 位（${current[ci]}→${b[ci]}）`, 入队步数: steps + 1 }
    }, {
      cur: current, fresh: freshList, hlBank, ringBank, curSteps: steps,
      caption: `bank[${i}] = ${b} 与 ${current} 只差 1 个字符（第 ${ci} 位 ${current[ci]}→${b[ci]}）：used[${i}]=true 并以步数 ${steps + 1} 入队`,
      title: `发现合法一步邻居 ${b}（差异恰好 1 位）`,
      text: `两个 8 字符基因只有第 ${ci} 个字符不同，其余 7 位一致。立即标记 used[${i}] = true 防止其他分支重复入队。下方 bank 行橙圈和上方紫色新节点同步标出它。`,
      tone: b === endGene ? 'success' : 'info'
    });
  }
  pushF([17, 23, 27], {
    vars: { 本轮新入队数: freshList.length, 新入队邻居: freshList.join(', ') || '无', 当前剩余队列: pending.length }
  }, {
    cur: current, fresh: freshList, hlBank, ringBank,
    caption: `从 ${current} 扫描 bank 完毕：新入队 ${freshList.length} 个合法一步邻居 [${freshList.join(', ')}]`,
    title: `${current} 扩展结束`,
    text: freshList.length ? `下一批待处理队列长度为 ${pending.length}，继续按先进先出顺序取出。` : '没有找到任何新的 1 位差异邻居，若队列里也没有其他分支，就会耗尽返回 -1。',
    tone: 'info'
  });
}

pushF([28], {
  vars: { 队列状态: '空', 返回: -1 }
}, {
  caption: `队列已空仍未遇到目标 ${endGene}，返回 -1 · 答案JSON：${JSON.stringify(-1)}`,
  title: `无法从 ${startGene} 合法变到 ${endGene}，返回 -1`,
  text: 'BFS 把所有能经 bank 一步一位到达的基因都试遍了，终点依然没有出现。注意返回的是 -1 而不是首尾差异位数。',
  tone: 'warn'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text || '').split('|');
if (parts.length !== 3) throw new Error('请用两个 | 分隔起点、终点和基因库，如 AACCGGTT | AACCGGTA | AACCGGTA, AACCGCTA');
const geneRe = /^[ACGTacgt]{8}$/;
const startGene = parts[0].trim().toUpperCase();
const endGene = parts[1].trim().toUpperCase();
if (!geneRe.test(startGene)) throw new Error('起点必须是 8 个 A/C/G/T 字符，收到 ' + parts[0]);
if (!geneRe.test(endGene)) throw new Error('终点必须是 8 个 A/C/G/T 字符，收到 ' + parts[1]);
const rawB = parts[2].trim().replace(/^\[/, '').replace(/\]$/, '');
const toks = rawB ? rawB.split(/[\s,，]+/).filter(Boolean).map(s => s.replace(/['"]/g, '').toUpperCase()) : [];
const uniq = [];
const seen = new Set();
for (const b of toks) {
  if (!geneRe.test(b)) throw new Error('bank 每一项需为 8 位 A/C/G/T，收到 ' + b);
  if (!seen.has(b)) { seen.add(b); uniq.push(b); }
}
if (uniq.length > 10) throw new Error('自定义基因库最多 10 项（力扣上限也是 10）');
return { startGene, endGene, bank: uniq };
"""

SPEC = {
    "id": "433",
    "title": "力扣 433 最小基因变化（限定基因库 BFS 一步一字符）",
    "input_label": "选基因与库：",
    "custom_placeholder": "自定义：起点 | 终点 | 库1, 库2",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：BFS 只在 bank 内一步改一个字符", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：直接返回首尾不同位数", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
