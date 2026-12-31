from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/347.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "if (times > 0) byFrequency[times].push_back(value);",
    "if (times > 0) byFrequency[times].push_back(times);",
    1,
)
assert CODE_BUGGY != CODE_MAIN and len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前正在统计出现次数的元素 value"},
    {"type": "fill", "color": "blue", "text": "蓝底格：非空频次桶（格内文字是 次数:成员列表），从最高频次桶往下扫描"},
    {"type": "fill", "color": "green", "text": "绿底格：已放入结果 answer 的数；凑满 k 个立即返回"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底格：错法往桶里 push 的是「次数 times」而不是「数值 value」，结果出现频次值甚至重复值"},
    {"type": "fill", "color": "blue", "text": "蓝底格：频次桶（注意桶里存的成员已经被错法换成了次数）"},
    {"type": "fill", "color": "green", "text": "绿底格：已放入错法结果 answer 的元素"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const nums = input.nums.slice();
const k = input.k;
const n = nums.length;
const offset = 10000;
const count = new Array(2 * offset + 1).fill(0);
const frames = [];

// 先独立用简单排序统计算一份「合法前 k 种」作为参照（频次降序、同频按值升序取前 k）
const freqMap = new Map();
for (const v of nums) freqMap.set(v, (freqMap.get(v) || 0) + 1);
const distinctSorted = Array.from(freqMap.keys()).sort((a, b) => freqMap.get(b) - freqMap.get(a) || a - b);
const validTopK = new Set(distinctSorted.slice(0, Math.min(k, distinctSorted.length)));

const fmtArr = (arr) => '[' + arr.join(',') + ']';
const bucketRow = (buckets, activeTimes, filledBuckets) => {
  const nonEmpty = buckets
    .map((arr, times) => ({ times, arr }))
    .filter(x => x.arr.length > 0);
  if (!nonEmpty.length) return { label: '频次桶', cells: [], pointers: [], boxes: [] };
  const cells = nonEmpty.map((b, idx) => {
    let cls = 'compare';
    if (filledBuckets.has(b.times)) cls = 'dim';
    if (activeTimes === b.times) cls = 'active';
    if (buggy) cls = (activeTimes === b.times) ? 'warn' : 'dim';
    return { v: `${b.times}次:${b.arr.join('/')}`, cls, hideIndex: true };
  });
  return { label: '频次桶', cells, pointers: [], boxes: [] };
};

frames.push({
  rows: [
    { label: '输入', cells: nums.map(v => ({ v })), pointers: [], boxes: [] },
    bucketRow(new Array(n + 1).fill(0).map(() => []), -1, new Set()),
    { label: '结果', cells: [], pointers: [], boxes: [] },
  ],
  lines: [5, 6, 7],
  vars: { 目标个数k: k, 数组长度n: n, 已统计元素: 0 },
  caption: `输入 ${fmtArr(nums)}，要取出现次数最多的前 ${k} 种数；值域固定在 [-10000,10000]，先用计数数组统计次数`,
  title: '前 K 个高频元素：先统计次数，再按次数分组',
  text: '不用对数字两两排序：第 7 行开一个长度 20001 的计数数组 count，下标 value + 10000 对应数值 value，只需一趟扫描就得到每个值的出现次数。频次最大不超过数组长度 n，所以可以按次数分桶。',
  tone: 'info',
});

const curCount = new Array(n + 1).fill(0).map(() => []);
let counted = 0;
for (let i = 0; i < n; i++) {
  const v = nums[i];
  count[v + offset]++;
  counted++;
  const liveCount = new Map();
  for (let val = -offset; val <= offset; val++) if (count[val + offset] > 0) liveCount.set(val, count[val + offset]);
  frames.push({
    rows: [
      {
        label: '输入',
        cells: nums.map((x, idx) => ({ v: x, cls: idx === i ? 'active' : (idx < i ? 'dim' : '') })),
        pointers: [{ idx: i, label: '当前', color: 'orange' }],
        boxes: [],
      },
      {
        label: '已计数',
        cells: Array.from(liveCount.entries()).map(([val, c]) => ({ v: `${val}→${c}次`, cls: val === v ? 'written' : 'compare', hideIndex: true })),
        pointers: [],
        boxes: [],
      },
      { label: '结果', cells: [], pointers: [], boxes: [] },
    ],
    lines: [8, 9],
    vars: { 当前元素: v, 当前累计次数: count[v + offset], 已扫描长度: counted },
    caption: `读到 nums[${i}] = ${v}，count[${v} + 10000] 加 1 → ${v} 已出现 ${count[v + offset]} 次`,
    title: `第 8~9 行：统计 value = ${v} 的次数`,
    text: `「${v}→${count[v + offset]}次」这一行实时显示当前非零的 数值→次数 记录（正式代码用定长数组按下标直接访问，这里只把非零项画出来方便看）。`,
    tone: 'info',
  });
}

// 分桶阶段：模拟 for value = -offset..offset，按提交版顺序装入 byFrequency
const buckets = Array.from({ length: n + 1 }, () => []);
for (let value = -offset; value <= offset; value++) {
  const times = count[value + offset];
  if (times > 0) {
    buckets[times].push(buggy ? times : value);
    frames.push({
      rows: [
        { label: '输入', cells: nums.map(x => ({ v: x, cls: 'dim' })), pointers: [], boxes: [] },
        bucketRow(buckets, times, new Set()),
        { label: '结果', cells: [], pointers: [], boxes: [] },
      ],
      lines: [12, 13, 14, 15],
      vars: { '扫描到的值value': value, '出现次数times': times, 写入内容: buggy ? times + '（错法写了次数！）' : value },
      caption: buggy
        ? `值 ${value} 出现 ${times} 次 → 错法把次数 ${times} 塞进第 ${times} 组（应为 ${value}）`
        : `值 ${value} 出现 ${times} 次 → 把 ${value} 放进 byFrequency[${times}]`,
      title: buggy ? `错法装错桶：把次数 ${times} 当成了答案值` : `把值 ${value} 放进「${times} 次」桶`,
      text: buggy
        ? `第 14 行写的是 byFrequency[times].push_back(times)。桶编号 times 是出现次数，结果应该装「出现这么多次的那个值 ${value}」，现在桶里装的却是 ${times}。`
        : `第 13 行查出 value=${value} 出现了 times=${times} 次，第 14 行 byFrequency[times].push_back(value) 把值本身放进对应次数桶（同一桶内按值从小到大排列）。`,
      tone: buggy ? 'warn' : 'info',
    });
  }
}

const answer = [];
const filled = new Set();
const refAnswer = [];
// 计算正解精确输出（同提交版顺序）
{
  const refBuckets = Array.from({ length: n + 1 }, () => []);
  for (let v = -offset; v <= offset; v++) if (count[v + offset] > 0) refBuckets[count[v + offset]].push(v);
  for (let t = n; t >= 1 && refAnswer.length < k; t--) for (const v of refBuckets[t]) { refAnswer.push(v); if (refAnswer.length === k) break; }
}

for (let times = n; times >= 1; times--) {
  if (!buckets[times].length) continue;
  for (const item of buckets[times]) {
    if (answer.length >= k) break;
    answer.push(item);
    const idxInGroup = answer.length - 1;
    const isBuggyVal = buggy && item !== refAnswer[idxInGroup];
    frames.push({
      rows: [
        { label: '输入', cells: nums.map(x => ({ v: x, cls: 'dim' })), pointers: [], boxes: [] },
        bucketRow(buckets, times, filled),
        {
          label: '结果',
          cells: answer.map((v, i) => ({ v, cls: i === idxInGroup ? (buggy ? 'warn' : 'answer') : (buggy ? 'warn' : 'answer') })),
          pointers: [],
          boxes: [],
        },
      ],
      lines: buggy ? [17, 18, 19, 20] : [17, 18, 19, 20],
      vars: { 当前桶次数: times, 刚放入元素: item, 已收集个数: answer.length, 目标k: k },
      caption: buggy
        ? `错法从 ${times} 次桶取出 ${item}（正确这里应取 ${refAnswer[idxInGroup]}），当前结果 ${fmtArr(answer)}`
        : `从 ${times} 次桶取出值 ${item} 放入答案，当前 answer = ${fmtArr(answer)}`,
      title: buggy ? `错法取到了 ${item}（此处正确值应为 ${refAnswer[idxInGroup]}）` : `按次数从高到低取：拿到 ${item}`,
      text: buggy
        ? `结果格标红是因为第 14 行存进桶的就是次数。例如频次为 3 的桶本该交出值本身，却交出了 3，甚至不同桶都会交出同一个数字造成重复。`
        : `第 17 行 times 从 n 往下减，频次越高的桶越先被取空；第 20 行一旦 answer.size() == k 立刻 return，不再看剩下的低频桶。`,
      tone: buggy ? 'warn' : 'info',
    });
  }
  filled.add(times);
  if (answer.length >= k) break;
}

frames.push({
  rows: [
    { label: '输入', cells: nums.map(x => ({ v: x, cls: 'dim' })), pointers: [], boxes: [] },
    bucketRow(buckets, -1, filled),
    { label: '结果', cells: answer.map(v => ({ v, cls: buggy ? 'warn' : 'answer' })), pointers: [], boxes: [] },
  ],
  lines: [20, 23],
  vars: { 最终返回: fmtArr(answer), 正确参考: fmtArr(refAnswer) },
  caption: `答案JSON：${JSON.stringify(answer)}`,
  title: !buggy
    ? `凑满 ${k} 个高频元素返回 ${fmtArr(answer)}`
    : (JSON.stringify(answer) === JSON.stringify(refAnswer) ? `错法这次碰巧返回 ${fmtArr(answer)}` : `错法返回 ${fmtArr(answer)}，正确答案为 ${fmtArr(refAnswer)}`),
  text: !buggy
    ? '不同值之间若频次相同，任取满足前 k 高频的都算对；本动画与提交版一致按值从小到大装桶，因此顺序固定。时间复杂度 O(n + 值域常数)，省去 O(n log n) 排序。'
    : `错法向桶里 push_back(times) 把「频次」当成了「数值」，交回的不再是高频出现的那些值本身（详见红格）。`,
  tone: buggy ? 'warn' : 'info',
});

return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('输入不能为空：请写 数字列表 | k，如 1,1,1,2,2 | 1');
const parts = s.split('|');
if (parts.length !== 2) throw new Error('请用竖线 | 分隔数组和 k，例如 9,9,9 | 1');
const left = parts[0].trim();
if (!left) throw new Error('数组不能为空');
const toks = left.split(/[\s,，]+/).filter(Boolean);
if (toks.length < 1 || toks.length > 40) throw new Error('数组长度需在 1~40 个元素之间');
const nums = toks.map(t => {
  if (!/^[+-]?\d+$/.test(t)) throw new Error(`"${t}" 不是整数`);
  const v = Number(t);
  if (v < -10000 || v > 10000) throw new Error(`数值 ${v} 超出 [-10000, 10000]（提交版计数数组范围）`);
  return v;
});
const kt = parts[1].trim();
if (!/^\d+$/.test(kt)) throw new Error(`k "${kt}" 不是非负整数`);
const k = Number(kt);
if (k < 1 || k > 20) throw new Error('k 需在 1~20 之间');
const distinct = new Set(nums).size;
if (k > distinct) throw new Error(`数组只有 ${distinct} 种不同数字，k 不能大于不同数字个数（力扣题设 k <= 不同值个数）`);
return { nums, k };
"""

SPEC = {
    "id": "347",
    "title": "力扣 347 前 K 个高频元素（按频次分桶取值）",
    "modes": [
        {"key": "main", "label": "与提交版一致：桶里存数值 value", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：桶里错存次数 times", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选示例：",
    "custom_placeholder": "自定义：数字列表 | k，如 -1,3,3,5,-1,-1 | 2（长度≤40，k≤不同值个数）",
    "cases": [
        {"label": "笔记错法反例 [9,9,9] k=1（正 [9] 错 [3]）", "input": {"nums": [9, 9, 9], "k": 1}, "customText": "9,9,9 | 1"},
        {"label": "负数与同频 [1,1,2,2,3] k=2（正 [1,2] 错 [2,2]）", "input": {"nums": [1, 1, 2, 2, 3], "k": 2}, "customText": "1,1,2,2,3 | 2"},
        {"label": "自测含负数 [-1,3,3,5,-1,-1] k=2（正 [-1,3] 错 [3,2]）", "input": {"nums": [-1, 3, 3, 5, -1, -1], "k": 2}, "customText": "-1,3,3,5,-1,-1 | 2"},
        {"label": "单值 [0] k=1（正 [0] 错 [1]）", "input": {"nums": [0], "k": 1}, "customText": "0 | 1"},
        {"label": "正负边界 ±10000 k=1（正 [10000] 错 [2]）", "input": {"nums": [-10000, 10000, 10000], "k": 1}, "customText": "-10000,10000,10000 | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
