from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/1.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = """#include <vector>
#include <unordered_map>

class Solution {
public:
    std::vector<int> twoSum(std::vector<int>& nums, int target) {

        std::unordered_map<int, int> position;
        for (int index = 0; index < static_cast<int>(nums.size()); ++index) {
            position[nums[index]] = index; // 错法：先把自己登记进表
            int needed = target - nums[index];
            auto match = position.find(needed);
            if (match != position.end()) {
                return {match->second, index};
            }
        }
        return {};
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "index（当前读到的位置）"},
    {"type": "fill", "color": "orange", "text": "当前正在判断的元素"},
    {"type": "fill", "color": "green", "text": "找到答案的下标 / 哈希表命中项"},
    {"type": "fill", "color": "rose", "text": "错法里同一格被用了两次"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const target = input.target;
const n = nums.length;
const buggy = modeKey === 'buggy';
const L = (m, b) => buggy ? b : m;

// 独立求正确答案，用于判断错法结果是否出错
const bruteAns = () => {
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      if (nums[i] + nums[j] === target) return [i, j];
    }
  }
  return [];
};
const correctAns = bruteAns();

// position: 数字 -> 下标（用普通 Map 保持插入顺序便于展示）
const map = new Map();
const entryList = () => Array.from(map.entries()).map(([k, v]) => ({ key: k, val: v }));

const buildRows = (opts) => {
  const idx = opts.index;
  const pairSet = opts.pairIdx || [];
  const mapHiKey = opts.mapHiKey;
  const mapHiKind = opts.mapHiKind; // 'ok' | 'bug' | 'new'

  const numCells = nums.map((v, i) => {
    let cls = '';
    if (pairSet.includes(i)) cls = (opts.pairBug ? 'warn' : 'answer');
    else if (idx !== undefined && idx !== null) {
      if (i === idx) cls = 'compare';
      else if (i > idx) cls = '';
    }
    return { v: v, cls: cls };
  });
  const numPtrs = [];
  if (idx !== undefined && idx !== null) {
    numPtrs.push({ idx: idx, label: `index=${idx}`, pos: 'top', color: 'blue' });
  }
  if (pairSet.length === 2 && pairSet[0] !== pairSet[1]) {
    numPtrs.push({ idx: pairSet[0], label: `下标 ${pairSet[0]}`, pos: 'bottom', color: 'green' });
    numPtrs.push({ idx: pairSet[1], label: `下标 ${pairSet[1]}`, pos: 'bottom', color: 'green' });
  }

  const entries = entryList();
  const mapCells = entries.map((e) => {
    let cls = '';
    if (mapHiKey !== undefined && e.key === mapHiKey) {
      cls = mapHiKind === 'bug' ? 'warn' : (mapHiKind === 'new' ? 'written' : 'answer');
    }
    return { v: e.val, text: `${e.key}→${e.val}`, cls: cls, hideIndex: true };
  });
  const mapPtrs = [];
  if (mapHiKey !== undefined) {
    const mi = entries.findIndex(e => e.key === mapHiKey);
    if (mi >= 0) mapPtrs.push({ idx: mi, label: mapHiKind === 'bug' ? '错查到自己' : (mapHiKind === 'new' ? '新写入' : 'match 命中'), pos: 'bottom', color: mapHiKind === 'bug' ? 'rose' : 'orange' });
  }

  return [
    { label: 'nums', cells: numCells, pointers: numPtrs, boxes: [] },
    { label: 'position 表', cells: mapCells, pointers: mapPtrs, boxes: [] }
  ];
};

const frames = [];
frames.push({
  rows: buildRows({}),
  line: L(8, 8),
  vars: { target: target, n: n },
  caption: `目标 target = ${target}，哈希表 position 初始为空`,
  title: '先准备一张「数值 → 下标」的表',
  text: '第二行格子里 `数值→下标`（例如 `7→1` 表示数字 7 之前出现在下标 1）。核心规则：' + (buggy ? '当前模式是错法——每读一格先把自己写进表里，再去查缺口。' : '每读一格**先查缺口，再登记自己**。这样表里永远只有下标比 index 小的数，绝不会查到自己。')
});

let result = null, resultBug = false;

for (let index = 0; index < n; index++) {
  const val = nums[index];
  const needed = target - val;

  if (buggy) {
    const existed = map.has(val);
    map.set(val, index);
    frames.push({
      rows: buildRows({ index: index, mapHiKey: val, mapHiKind: 'new' }),
      line: 10,
      vars: { index: index, 当前值: val, needed: needed },
      caption: `错法先把 position[${val}] = ${index} 写进表，再准备查缺口 needed = ${target} − ${val} = ${needed}`,
      title: `错法先登记：position[${val}] = ${index}`,
      text: `顺序反了！现在表里已经有了下标 ${index} 自己的记录（键是 ${val}）。如果恰好 ${target} − ${val} = ${val}（即当前数的两倍等于 target），下一步就会查到刚写进去的自己。`,
      tone: 'warn'
    });
  }

  const hasNeeded = map.has(needed);
  const matchIdx = hasNeeded ? map.get(needed) : undefined;

  frames.push({
    rows: buildRows({ index: index, mapHiKey: hasNeeded ? needed : undefined, mapHiKind: 'ok' }),
    lines: buggy ? [11, 12, 13] : [10, 11, 12],
    vars: { index: index, 'nums[index]': val, needed: needed, 查到: hasNeeded ? matchIdx : '没有' },
    caption: `needed = target − nums[${index}] = ${target} − ${val} = ${needed}，查 position 表：` + (hasNeeded ? `找到键 ${needed}（对应下标 ${matchIdx}）` : `没找到 ${needed}`),
    title: `index = ${index}：算缺口 needed = ${needed}，` + (hasNeeded ? `表里查到了！` : '表里还没有'),
    text: hasNeeded
      ? (buggy
          ? `position.find(${needed}) 找到了下标 ${matchIdx}。但注意：这个键可能是刚才先写进去的本格自己！下一步看返回的两个下标是否合法。`
          : `当前右格是 nums[${index}] = ${val}，要凑 ${target} 还需要 ${needed}。表里存有 ${needed}→${matchIdx}（下标 ${matchIdx} < 当前 ${index}），说明这是两个不同的位置。`)
      : `表里没有值为 ${needed} 的键，说明前面读过的数没有一个能和当前的 ${val} 配成 ${target}。` + (buggy ? '本格已登记过，进入下一轮。' : '既然没查到，现在才把当前数登记进表，留给右边的数查。'),
    tone: hasNeeded && buggy && matchIdx === index ? 'warn' : 'info'
  });

  if (hasNeeded) {
    result = [matchIdx, index];
    resultBug = buggy && (matchIdx === index);
    const pairBug = resultBug || (matchIdx === index);
    frames.push({
      rows: buildRows({ index: index, pairIdx: [matchIdx, index], pairBug: pairBug }),
      line: L(13, 14),
      vars: { 返回下标: `[${matchIdx}, ${index}]`, 两数之和: nums[matchIdx] + nums[index] },
      caption: pairBug
        ? `两个下标都是 ${index}（同一格被用了两次）！nums[${index}] + nums[${index}] = ${nums[matchIdx] + nums[index]}`
        : `下标 ${matchIdx} 的 ${nums[matchIdx]} + 下标 ${index} 的 ${nums[index]} = ${target}，返回 [${matchIdx}, ${index}]`,
      title: pairBug ? `错法出错：交回 [${matchIdx}, ${index}]，同一格被用了两次` : `命中答案：返回 [${matchIdx}, ${index}]`,
      text: pairBug
        ? `题目明确规定「不能使用两次相同的元素」。正确答案是下标 ${correctAns.join(' 和 ')}（nums[${correctAns[0]}]=${nums[correctAns[0]]}，nums[${correctAns[1]}]=${nums[correctAns[1]]}），错法却返回了 [${matchIdx}, ${index}]。原因就是先把自己存进表再查缺口。`
        : `match->second 是键对应的值（存的下标）${matchIdx}，不是键本身 ${needed}。两个下标 ${matchIdx} ≠ ${index}，数值之和为 ${target}，立即返回。`,
      tone: pairBug ? 'warn' : 'success'
    });
    return frames;
  }

  if (!buggy) {
    map.set(val, index);
    frames.push({
      rows: buildRows({ index: index, mapHiKey: val, mapHiKind: 'new' }),
      line: 15,
      vars: { 'position[val]': index, index: index },
      caption: `查不到才登记：position[${val}] = ${index}，表里多了一条 ${val}→${index}`,
      title: `登记当前数：position[${val}] = ${index}`,
      text: `把「数值 ${val} 出现在下标 ${index}」写进哈希表，方便后面位置上的数查缺口。然后 ++index 走到下标 ${index + 1}。注意查不到的数写进表不会影响已有表项的含义。`
    });
  }
}

frames.push({
  rows: buildRows({}),
  line: L(17, 17),
  vars: { 返回: '空数组' },
  caption: '扫完整个数组都没找到配对（原题保证有解时不会走到这里）',
  title: '防护性返回空数组 {}',
  text: '循环结束后还没有 return，执行最后的 return {}。力扣原题保证恰有一组解，所以这行只是兜底防护。'
});
return frames;
"""

PARSE_JS = r"""
const segs = text.split('|');
if (segs.length !== 2) throw new Error('格式请写成：数组 | target，例如 3 2 4 | 6');
const parts = segs[0].split(/[\s,，、]+/).filter(Boolean);
if (parts.length < 2) throw new Error('数组至少需要 2 个整数');
if (parts.length > 10) throw new Error('数组最多 10 个数，方便看清每一步');
const nums = parts.map(s => {
  if (!/^-?\d+$/.test(s)) throw new Error(`“${s}” 不是整数`);
  return Number(s);
});
const tParts = segs[1].split(/[\s,，]+/).filter(Boolean);
if (tParts.length !== 1 || !/^-?\d+$/.test(tParts[0])) throw new Error('竖线右侧请写一个整数 target');
return { nums: nums, target: Number(tParts[0]) };
"""

SPEC = {
    "id": "1",
    "title": "力扣 1 两数之和（哈希表：先查后存）",
    "input_label": "选示例：",
    "mode_label": "写法对比：",
    "custom_placeholder": "格式: 数组 | target，如 3 3 | 6",
    "modes": [
        {"key": "main", "label": "与提交版一致（先查后存）", "code": CODE_MAIN, "legend": LEGEND},
        {"key": "buggy", "label": "常见错法：先存自己再查", "code": CODE_BUGGY, "legend": LEGEND},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "示例1 [2,7,11,15] t=9", "input": {"nums": [2, 7, 11, 15], "target": 9}, "customText": "2 7 11 15 | 9"},
        {"label": "示例2 [3,2,4] t=6", "input": {"nums": [3, 2, 4], "target": 6}, "customText": "3 2 4 | 6"},
        {"label": "错法典型 [3,3] t=6", "input": {"nums": [3, 3], "target": 6}, "customText": "3 3 | 6"},
        {"label": "含 0 与负数 [0,-1,1] t=0", "input": {"nums": [0, -1, 1], "target": 0}, "customText": "0 -1 1 | 0"},
        {"label": "负数配对 [4,-3,6,1] t=3", "input": {"nums": [4, -3, 6, 1], "target": 3}, "customText": "4 -3 6 1 | 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
