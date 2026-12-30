from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/560.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = """#include <vector>
#include <unordered_map>

class Solution {
public:
    int subarraySum(std::vector<int>& nums, int k) {

        std::unordered_map<int, int> frequency;
        frequency[0] = 1;
        int prefix = 0;
        int answer = 0;
        for (int value : nums) {
            prefix += value;
            ++frequency[prefix]; // 错法：先把当前前缀和放进表里
            int needed = prefix - k;
            auto found = frequency.find(needed);
            if (found != frequency.end()) {
                answer += found->second;
            }
        }
        return answer;
    }
};"""

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前元素下标 index"},
    {"type": "fill", "color": "orange", "text": "当前读到的数 / 刚更新的前缀计数格"},
    {"type": "fill", "color": "green", "text": "在表中查到的 needed 计数格"},
    {"type": "dashed", "color": "purple", "text": "一段满足和为 k 的子数组示例"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前元素下标 index"},
    {"type": "fill", "color": "orange", "text": "查找之前就被提前登记的 prefix 计数格"},
    {"type": "fill", "color": "rose", "text": "错法把刚登记的自己（或空区间）算进去"},
    {"type": "fill", "color": "green", "text": "合法的 needed 历史计数格"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const k = input.k;
const n = nums.length;
const buggy = modeKey === 'buggy';
const L = (m, b) => buggy ? b : m;

const bruteCount = () => {
  let c = 0;
  for (let a = 0; a < n; a++) {
    let s = 0;
    for (let b = a; b < n; b++) { s += nums[b]; if (s === k) c++; }
  }
  return c;
};
const refAns = bruteCount();

const freq = new Map(); // key -> { count, positions: 前缀边界下标（-1 表示空前缀） }
const freqRow = (opts = {}) => ({
  label: '计数',
  cells: Array.from(freq.entries()).map(([key, ent]) => {
    let cls = '';
    if (opts.prefixKey !== undefined && key === opts.prefixKey) cls = opts.prefixKind || 'written';
    else if (opts.neededKey !== undefined && key === opts.neededKey && opts.found) cls = 'answer';
    return { text: `${key}:${ent.count}`, cls: cls, hideIndex: true };
  }),
  pointers: [],
  boxes: []
});

const addPrefix = (p, pos) => {
  if (!freq.has(p)) freq.set(p, { count: 0, positions: [] });
  const ent = freq.get(p);
  ent.count += 1;
  ent.positions.push(pos);
};

addPrefix(0, -1);
let prefix = 0, answer = 0;
const frames = [];

frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v })), pointers: [{ idx: 0, label: 'i=0', pos: 'top', color: 'blue' }], boxes: [] },
    freqRow({ prefixKey: 0, prefixKind: 'answer' })
  ],
  lines: [8, 9, 10, 11],
  vars: { k, prefix: 0, answer: 0, 'frequency[0]': 1 },
  caption: '先放一条“空前缀和” frequency[0] = 1，表示一个元素都不选时前缀和为 0',
  title: '初始化 frequency = {0:1}，prefix = 0，answer = 0',
  text: '如果某段 `[j+1 .. i]` 的和等于 k，那么 `prefix[i] - prefix[j] == k`，也就是 `prefix[j] = prefix[i] - k`。下面计数表行里的 `和:次数` 表示某个前缀和在之前出现过几次。初始放 `0:1` 是为了让从下标 0 开始的子数组也能被查到。'
});

for (let i = 0; i < n; i++) {
  const value = nums[i];
  prefix += value;
  frames.push({
    rows: [
      { label: 'nums', cells: nums.map((v, j) => ({ v, cls: j === i ? 'compare' : (j < i ? '' : 'dim') })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: i > 0 ? [{ from: 0, to: i - 1, color: 'slate', style: 'dashed', label: '' }] : [] },
      freqRow()
    ],
    line: 13,
    vars: { value, prefix, k },
    caption: `读完 nums[${i}] = ${value}，前缀和 prefix 更新为 ${prefix}`,
    title: `计算前缀和：prefix = ${prefix}`,
    text: `第 ${L(13, 12)} 行执行 \`prefix += value\`，从数组开头累计到下标 ${i} 的前缀和是 ${prefix}。要找以 ${i} 结尾、和为 ${k} 的子数组，就需要前面有前缀和等于 \`prefix - k = ${prefix - k}\` 的切分点。`
  });

  if (buggy) {
    addPrefix(prefix, i);
    frames.push({
      rows: [
        { label: 'nums', cells: nums.map((v, j) => ({ v, cls: j === i ? 'compare' : (j < i ? '' : 'dim') })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
        freqRow({ prefixKey: prefix, prefixKind: k === 0 ? 'warn' : 'written' })
      ],
      line: 14,
      vars: { prefix, k, 提示: `已先写入 ${prefix}` },
      caption: `错法第 14 行先执行 ++frequency[${prefix}]，把当前前缀和放进表里`,
      title: `错法：还没查 needed，先登记 prefix = ${prefix}`,
      text: k === 0
        ? `k = 0 时 needed = prefix - 0 = ${prefix}，正好等于刚写进去的这个 key！下一步查找时会把自己当成“前面已有的切分点”数进去。`
        : `错法先执行了第 14 行 \`++frequency[prefix]\`（本格已变成 ${freq.get(prefix).count}）。当 k = 0 时这一步会把自己数成一段和为 0 的子数组，而正确版应该先查后存。`,
      tone: k === 0 ? 'warn' : 'info'
    });
  }

  const needed = prefix - k;
  const foundEnt = freq.get(needed);
  const found = Boolean(foundEnt && foundEnt.count > 0);
  const hitCount = found ? foundEnt.count : 0;
  const hitPos = found ? foundEnt.positions[0] : -2;
  const subFrom = found ? hitPos + 1 : -1;
  const subTo = found ? i : -1;

  const addAmt = found ? hitCount : 0;
  answer += addAmt;

  const boxList = found && subFrom <= subTo ? [{ from: subFrom, to: subTo, color: buggy && k === 0 && needed === prefix ? 'rose' : 'purple', style: 'dashed', label: `和=${k}` }] : [];
  const cellsNow = nums.map((v, j) => ({
    v,
    cls: (found && j >= subFrom && j <= subTo) ? 'compare' : (j <= i ? '' : 'dim')
  }));

  if (buggy && found && needed === prefix) {
    cellsNow.fill({ v: 0, cls: '' });
    nums.forEach((v, j) => { cellsNow[j] = { v, cls: (j >= subFrom && j <= subTo && j === i) ? 'warn' : (j <= i ? '' : 'dim') }; });
  }

  frames.push({
    rows: [
      { label: 'nums', cells: cellsNow, pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: boxList },
      freqRow({ neededKey: needed, found: found, prefixKey: found && needed === prefix ? undefined : undefined })
    ],
    lines: found ? (buggy ? [15, 16, 17, 18] : [14, 15, 16, 17]) : (buggy ? [15, 16] : [14, 15]),
    vars: { prefix, needed, 命中次数: hitCount, answer },
    caption: found ? `表里有 needed = ${needed}，共 ${hitCount} 次，answer 增加 ${hitCount} → ${answer}` : `表里没有 needed = ${needed}，answer 不变`,
    title: found ? `查到 ${needed}（${hitCount} 次）：answer += ${hitCount}` : `未查到 ${needed}：不增加`,
    text: found
      ? `表里 ` + '`frequency[' + needed + ']`' + ` 是 ${hitCount}，说明有 ${hitCount} 个历史切分点的累计和是 ${needed}，从它们各自的下一格连到 ${i} 的子数组和都为 ${k}。图中虚线框画出最早的一段 [${subFrom}, ${subTo}]，合计 answer 变为 ${answer}。`
      : `之前的计数表里没有前缀和 ${needed}，说明不存在以 ${i} 结尾且和为 ${k} 的子数组。`,
    tone: buggy && needed === prefix ? 'warn' : 'info'
  });

  if (!buggy) {
    addPrefix(prefix, i);
    frames.push({
      rows: [
        { label: 'nums', cells: nums.map((v, j) => ({ v, cls: j <= i ? 'answer' : 'dim' })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
        freqRow({ prefixKey: prefix, prefixKind: 'written' })
      ],
      line: 19,
      vars: { prefix, 当前prefix出现次数: freq.get(prefix).count, answer },
      caption: `查完以后才把 prefix = ${prefix} 加进计数表（黄底格）`,
      title: `登记前缀：++frequency[${prefix}]`,
      text: `第 19 行把当前前缀和 ${prefix} 的次数加 1（现在是 ${freq.get(prefix).count}），供后面的元素查询用。注意它在查找之后才执行，所以不会把自己当成切分点。`
    });
  }
}

const wrong = buggy && answer !== refAns;
frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v, cls: 'answer' })), pointers: [], boxes: [] },
    freqRow()
  ],
  line: L(21, 20),
  vars: buggy ? { 错法结果: answer, 正确答案: refAns } : { answer },
  caption: `循环结束，返回 answer = ${answer}`,
  title: wrong ? `错法结果：返回 ${answer}，正确答案应为 ${refAns}` : `返回 answer = ${answer}`,
  text: wrong
    ? `错法先存后查，导致 k = 0 或某些前缀相等的场景把“当前位置到当前位置”这种空区间（和不存在的配对）也算了进去。正确答案应为 ${refAns}。`
    : `累计得到的和为 ${k} 的连续子数组共有 ${answer} 个（元素允许为负，所以不能只靠普通滑窗，前缀和加计数表才能覆盖负数）。`,
  tone: wrong ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = text.split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔数组和 k，例如 1 -1 | 0');
const nums = parts[0].trim().split(/\s+/).filter(Boolean).map(Number);
const k = Number(parts[1].trim());
if (!nums.length || nums.length > 20) throw new Error('数组长度需在 1~20 之间');
if (nums.some(x => !Number.isInteger(x))) throw new Error('数组元素必须是整数');
if (!Number.isInteger(k)) throw new Error('k 必须是整数');
return { nums: nums, k: k };
"""

SPEC = {
    "id": "560",
    "title": "力扣 560 和为 K 的子数组（前缀和 + 频次表）",
    "modes": [
        {"key": "main", "label": "与提交版一致（先查后存）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：先存 prefix 再查", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组 | k：",
    "custom_placeholder": "格式: 数组 | k（可含负数），如 1 -1 1 | 1",
    "cases": [
        {"label": "示例1 [1,1,1] k=2", "input": {"nums": [1, 1, 1], "k": 2}, "customText": "1 1 1 | 2"},
        {"label": "示例2 [1,2,3] k=3", "input": {"nums": [1, 2, 3], "k": 3}, "customText": "1 2 3 | 3"},
        {"label": "手算 [1,-1,1] k=1", "input": {"nums": [1, -1, 1], "k": 1}, "customText": "1 -1 1 | 1"},
        {"label": "错法典型 [1,-1] k=0", "input": {"nums": [1, -1], "k": 0}, "customText": "1 -1 | 0"},
        {"label": "全零 [0,0] k=0", "input": {"nums": [0, 0], "k": 0}, "customText": "0 0 | 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
