from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/219.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("        latest[value] = i;", "        if (previous == latest.end()) latest[value] = i;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "if (previous == latest.end()) latest[value] = i;" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前位置 i 上的数值 value"},
    {"type": "fill", "color": "green", "text": "绿底格：配对成功的两个相同数字下标"},
    {"type": "badge", "color": "blue", "text": "蓝实线圈：latest 表里该数值记录的旧位置"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前位置 i 上的数值 value"},
    {"type": "fill", "color": "rose", "text": "红底格：未刷新的旧位置导致后续漏配"},
    {"type": "fill", "color": "purple", "text": "紫底格：错法里过远但未刷新的旧记录"},
]

GENERATOR_JS = r"""
const nums = input.nums.slice();
const k = input.k;
const n = nums.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：枚举所有下标对
const refNearby = () => {
  for (let a = 0; a < n; a++) {
    for (let b = a + 1; b < n; b++) {
      if (nums[a] === nums[b] && Math.abs(a - b) <= k) return true;
    }
  }
  return false;
};
const correctAns = refNearby();

const latest = new Map(); // value -> latest index

const latestRow = (hiVal, hiKind) => {
  const entries = Array.from(latest.entries());
  const cells = entries.length
    ? entries.map(([v, pos]) => ({
        v: `${v}@${pos}`,
        text: `${v}→${pos}`,
        cls: v === hiVal ? (hiKind || 'compare') : '',
        ring: v === hiVal ? 'blue-solid' : '',
        hideIndex: true
      }))
    : [{ v: '空表', cls: 'placeholder', hideIndex: true }];
  return { label: 'latest', cells, pointers: [], boxes: [] };
};

const buildRows = (opt = {}) => {
  const i = opt.i;
  const nCells = nums.map((v, idx) => {
    let cls = '';
    let ring = '';
    if (opt.pairIdx && opt.pairIdx.includes(idx)) cls = opt.pairBad ? 'warn' : 'answer';
    else if (idx === i) cls = opt.curBad ? 'warn' : 'compare';
    else if (opt.prevIdx === idx) { cls = 'answer'; ring = 'blue-solid'; }
    return { v, cls, ring };
  });
  const boxes = [];
  if (opt.boxFrom !== undefined && opt.boxTo !== undefined && opt.boxFrom <= opt.boxTo) {
    boxes.push({ from: opt.boxFrom, to: opt.boxTo, color: opt.boxColor || 'slate', style: 'dashed', label: opt.boxLabel || '' });
  }
  return [
    { label: 'nums', cells: nCells, pointers: (i !== undefined && i < n) ? [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }] : [], boxes },
    latestRow(opt.hiVal, opt.hiValKind)
  ];
};

frames.push({
  rows: buildRows({}),
  line: 8,
  vars: { k: k, 规则: '记录每个数最近出现的下标' },
  caption: `目标：是否存在两个相同数字，下标距离不超过 k = ${k}`,
  title: '哈希表 latest 记录「这个数最近一次出现在哪个下标」',
  text: `第二行 ` + '`数值→位置`' + ` 表示 latest 表（如 ` + '`5→3`' + ` 表示数字 5 最近一次在下标 3）。每次先拿当前下标 i 减去表里旧位置，看差值是否 ≤ ${k}；第 13 行再把当前位置写进表里刷新记录。`
});

for (let i = 0; i < n; i++) {
  const value = nums[i];
  const hasPrev = latest.has(value);
  const prevPos = hasPrev ? latest.get(value) : -1;
  const dist = hasPrev ? i - prevPos : null;

  if (hasPrev && dist <= k) {
    frames.push({
      rows: buildRows({ i, prevIdx: prevPos, pairIdx: [prevPos, i], hiVal: value, hiValKind: 'answer', boxFrom: prevPos, boxTo: i, boxColor: 'green', boxLabel: `距离 ${dist} ≤ ${k}` }),
      line: 12,
      tone: 'success',
      vars: { i, value: value, 上次位置: prevPos, 距离: dist, k: k, 返回值: true },
      caption: `第 12 行 i − previous->second = ${i} − ${prevPos} = ${dist} ≤ ${k}，return true · 答案JSON：true`,
      title: `找到近距离重复：${i} − ${prevPos} = ${dist} ≤ ${k}`,
      text: `数值 ${value} 上次出现在下标 ${prevPos}，当前在下标 ${i}，两格相距 ${dist}，没有超过 k = ${k}，第 12 行直接返回 true。${buggy ? '本例错法同样找到了这对组合，返回 true 与正解一致。' : ''}`
    });
    return frames;
  }

  const checkCaption = hasPrev
    ? `第 11–12 行：latest 里 ${value} 在旧位置 ${prevPos}，距离 ${i} − ${prevPos} = ${dist} > ${k}，不满足条件`
    : `第 11–12 行：${value} 不在 latest 表中（previous == latest.end()），本轮跳过距离判断`;

  frames.push({
    rows: buildRows({ i, prevIdx: hasPrev ? prevPos : undefined, hiVal: hasPrev ? value : undefined, hiValKind: 'compare', boxFrom: hasPrev ? prevPos : undefined, boxTo: hasPrev ? i : undefined, boxColor: 'slate', boxLabel: hasPrev ? `距离 ${dist} > ${k}` : '' }),
    line: 12,
    vars: { i, value: value, previous位置: hasPrev ? prevPos : '未出现', 距离: hasPrev ? dist : '无', k: k },
    caption: checkCaption,
    title: hasPrev ? `距离 ${dist} 太远（> k=${k}），暂不返回` : `${value} 第一次出现，先查表`,
    text: hasPrev
      ? `虽然表里有数字 ${value}，但记录的位置 ${prevPos} 离当前 ${i} 太远了（相差 ${dist} 格）。现在更重要的是第 13 行要不要把表里的旧位置 ${prevPos} 更新成当前的 ${i}。`
      : `这是 ${value} 第一次出现，previous 指向 latest.end()（循环结束位置），第 12 行左侧条件为假直接短路，不会读 previous->second。`
  });

  // 第 13 行更新
  const doWrite = buggy ? (!hasPrev) : true;
  if (doWrite) latest.set(value, i);
  frames.push({
    rows: buildRows({ i, prevIdx: (!doWrite && hasPrev) ? prevPos : undefined, hiVal: value, hiValKind: doWrite ? 'written' : 'warn' }),
    line: 13,
    tone: doWrite ? 'info' : 'warn',
    vars: { i, value: value, 是否刷新latest: doWrite ? `更新为 ${i}` : `保留旧位置 ${prevPos}`, 旧位置prevPos: prevPos },
    caption: doWrite
      ? `第 13 行 latest[${value}] = ${i}，把 ${value} 的记录位置刷新为 ${i}`
      : `错法第 13 行只在第一次见到 ${value} 时才写表：${value} 的 latest 仍是旧位置 ${prevPos}，没有刷新成 ${i}！`,
    title: doWrite ? `刷新记录：latest[${value}] = ${i}` : `错法漏刷新：${value} 仍记在 ${prevPos}`,
    text: doWrite
      ? (hasPrev ? `刚算过 ${prevPos} 太远了，把最新位置 ${i} 写进 latest 后，后面如果很快再出现 ${value}，就能跟更近的这个位置 ${i} 比距离了。` : `第一次出现的 ${value} 被登记到表里，位置为 ${i}。`)
      : `笔记错法把第 13 行套上了「只有第一次见到才写」的条件。位置 ${i} 的 ${value} 明明刚刚出现过，表里却继续留着远在天边的 ${prevPos}，后面离 ${i} 很近的同值元素就会因为跟 ${prevPos} 比距离太远而被漏掉！`
  });
}

frames.push({
  rows: buildRows({}),
  line: 15,
  tone: (!buggy || correctAns === false) ? 'success' : 'warn',
  vars: { 返回值: false, 正确解: correctAns },
  caption: buggy
    ? (correctAns ? '错法循环结束返回 false，与正确解碰巧一致 false · 答案JSON：false' : '错法循环结束返回 false，但正确解应为 true！旧位置不刷新导致漏掉了近处的一对 · 答案JSON：false')
    : '循环全部结束也没有满足距离 ≤ k 的相同数字，第 15 行 return false · 答案JSON：false',
  title: buggy ? (correctAns ? '错法返回 false（本例碰巧一致）' : '错法漏掉答案：错误返回 false') : '没有发现近距离重复，返回 false',
  text: buggy && correctAns
    ? '因为错法只记每个数第一次出现的下标，当第二次出现的位置离第一次太远、但离第三次很近时，表里依然是第一次的远位置，算出的距离永远偏大，最终漏掉了原本满足条件的相邻重复对（正确答案应为 true）。'
    : '每一对相同数字只要距离 ≤ k 都会被及时捕获（或本例确实不存在这样的配对），返回 false。'
});

return frames;
"""

PARSE_JS = r"""
const raw = String(text);
const bar = raw.indexOf('|');
if (bar < 0) throw new Error('请按 “k | 数字序列” 格式输入，例如 1 | 5 2 3 5 5');
const k = Number(raw.slice(0, bar).trim());
if (!Number.isInteger(k) || k < 0 || k > 20) throw new Error('k 需要是 0~20 之间的整数');
const rest = raw.slice(bar + 1).trim();
if (!rest) throw new Error('数字序列不能为空');
const parts = rest.split(/[\s,，]+/).filter(Boolean);
if (parts.length > 12) throw new Error('为控制动画宽度，数字最多 12 个');
const nums = parts.map(Number);
if (nums.some(v => !Number.isInteger(v) || v < -99 || v > 99)) throw new Error('每个数字需为 -99~99 的整数');
return { nums, k };
"""

SPEC = {
    "id": "219",
    "title": "力扣 219 存在重复元素 II（记录最近下标并刷新）",
    "input_label": "选 k 与数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 1 | 5 2 3 5 5（k | 空格分隔数字）",
    "modes": [
        {"key": "main", "label": "与提交版一致：每次都刷新 latest", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只在第一次出现时写 latest", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记点名 [5,2,3,5,5] k=1（正 T 错 F）", "input": {"nums": [5, 2, 3, 5, 5], "k": 1}, "customText": "1 | 5 2 3 5 5"},
        {"label": "官方例3 [1,0,1,1] k=1（正 T 错 F）", "input": {"nums": [1, 0, 1, 1], "k": 1}, "customText": "1 | 1 0 1 1"},
        {"label": "等号边界 [3,4,3] k=2（true）", "input": {"nums": [3, 4, 3], "k": 2}, "customText": "2 | 3 4 3"},
        {"label": "k=0 相邻也不够 [2,2] k=0（false）", "input": {"nums": [2, 2], "k": 0}, "customText": "0 | 2 2"},
        {"label": "差一格不行 [-1,2,-1] k=1（false）", "input": {"nums": [-1, 2, -1], "k": 1}, "customText": "1 | -1 2 -1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
