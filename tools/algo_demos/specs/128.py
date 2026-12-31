from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/128.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("for (int start : values) {", "for (int start : nums) {")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "for (int start : nums) {" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前外层考察的起点 start"},
    {"type": "fill", "color": "green", "text": "绿底格：内层 while 找出的连续段 [start..end]"},
    {"type": "badge", "color": "blue", "text": "蓝实线圈：去重集合 values 中的元素"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：外层正遍历到的 nums[i]（含重复值）"},
    {"type": "fill", "color": "rose", "text": "红底/红框：重复的链头导致同一条连续链被重复扫描"},
    {"type": "fill", "color": "green", "text": "绿底格：本次内层 while 找到的连续段"},
]

GENERATOR_JS = r"""
const nums = input.nums.slice();
const n = nums.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：排序去重后扫连续段
const refLongest = (arr) => {
  if (!arr.length) return 0;
  const u = Array.from(new Set(arr)).sort((a, b) => a - b);
  let best = 1, len = 1;
  for (let i = 1; i < u.length; i++) {
    if (u[i] === u[i - 1] + 1) { len++; if (len > best) best = len; }
    else len = 1;
  }
  return best;
};
const correctAns = refLongest(nums);

// 去重集合 values（展示顺序：首次出现顺序；链头判断与集合顺序无关）
const valuesArr = [];
const valuesSet = new Set();
for (const v of nums) { if (!valuesSet.has(v)) { valuesSet.add(v); valuesArr.push(v); } }

// 外层遍历序列：正解遍历去重集合 values，错法遍历原数组 nums（记录该 start 来自 nums 的下标）
const outerSeq = [];
if (!buggy) {
  valuesArr.forEach(v => outerSeq.push({ start: v, srcIdx: nums.indexOf(v), dupOfFirst: false }));
} else {
  const firstSeenIdx = new Map();
  nums.forEach((v, idx) => {
    const firstIdx = firstSeenIdx.has(v) ? firstSeenIdx.get(v) : idx;
    if (!firstSeenIdx.has(v)) firstSeenIdx.set(v, idx);
    outerSeq.push({ start: v, srcIdx: idx, dupOfFirst: idx !== firstIdx });
  });
}

let best = 0;
let predChecks = 0;
let innerChecks = 0;
const scannedChains = {}; // start -> 已扫描次数

const buildRows = (opt = {}) => {
  const activeSrcIdx = opt.srcIdx;
  const chainArr = opt.chain || [];
  const chainBad = !!opt.chainBad;

  const nCells = nums.length
    ? nums.map((v, idx) => {
        let cls = '';
        if (idx === activeSrcIdx) cls = 'compare';
        else if (opt.doneSrc && opt.doneSrc.includes(idx)) cls = 'dim';
        return { v, cls, ring: '' };
      })
    : [{ v: '空数组', cls: 'placeholder', hideIndex: true }];

  const valCells = valuesArr.length
    ? valuesArr.map(v => {
        const isHead = !valuesSet.has(v - 1);
        const isCur = opt.curStart !== undefined && v === opt.curStart;
        return {
          v: v,
          cls: isCur ? 'compare' : (isHead ? 'active' : ''),
          ring: isHead ? 'blue-solid' : '',
          hideIndex: true
        };
      })
    : [{ v: '空集合', cls: 'placeholder', hideIndex: true }];

  const cCells = chainArr.length
    ? chainArr.map((v, idx) => ({ v, cls: chainBad && idx === 0 ? 'warn' : 'answer', ring: '', hideIndex: true }))
    : [{ v: '未扫描', cls: 'placeholder', hideIndex: true }];

  return [
    { label: 'nums', cells: nCells, pointers: (activeSrcIdx !== undefined && activeSrcIdx >= 0 && activeSrcIdx < n) ? [{ idx: activeSrcIdx, label: `start=${nums[activeSrcIdx]}`, pos: 'top', color: 'orange' }] : [], boxes: [] },
    { label: 'values', cells: valCells, pointers: [], boxes: [] },
    { label: '当前链', cells: cCells, pointers: [], boxes: (chainArr.length > 1) ? [{ from: 0, to: chainArr.length - 1, color: chainBad ? 'rose' : 'green', style: 'solid' }] : [] }
  ];
};

frames.push({
  rows: buildRows({}),
  line: 8,
  vars: { 原数组长度: n, 去重集合大小: valuesSet.size },
  caption: `先把 nums 放进 unordered_set values 去重：${n} 个数 → ${valuesSet.size} 个不同值（蓝圈标出没有前驱 start−1 的链头）`,
  title: '为什么外层循环要遍历 values 而不是 nums？',
  text: '外层循环只应该从「连续段最左边的链头」出发向右找。去重集合 values 里没有重复元素，每个链头只会被考察一次；错法改成遍历原数组 nums 后，如果同一个链头数值重复出现了很多次，每个重复值都会满足「没有前驱」而再扫一整条链！（注：图中 values 格子按首次出现顺序摆放仅为看清对应，真实集合无序，但链头是否成立与顺序无关。）'
});

const doneSrc = [];

for (let kIdx = 0; kIdx < outerSeq.length; kIdx++) {
  const item = outerSeq[kIdx];
  const start = item.start;
  predChecks++;
  const hasPred = valuesSet.has(start - 1);

  if (hasPred) {
    doneSrc.push(item.srcIdx);
    frames.push({
      rows: buildRows({ srcIdx: item.srcIdx, curStart: start, doneSrc: doneSrc.slice() }),
      line: 11,
      vars: { start: start, [`start−1=${start - 1}`]: '在集合中', predChecks, innerChecks, best },
      caption: `第 11 行 values.count(${start - 1}) 存在，start = ${start} 不是链头，continue 跳过${item.dupOfFirst ? '（这是重复出现的值，同样被拦下）' : ''}`,
      title: `start = ${start} 有前驱 ${start - 1}，跳过`,
      text: `因为 ${start - 1} 也在集合里，说明 ${start} 只是某条连续链的中间或右侧成员，不从它这里开头（否则会把整条链重复扫一遍）。即使错法遍历 nums 遇到重复的 ${start}，第 11 行照样能把它拦住。`
    });
    continue;
  }

  // 是链头：执行内层 while 完整延伸
  scannedChains[start] = (scannedChains[start] || 0) + 1;
  const scanTimes = scannedChains[start];
  let end = start;
  while (valuesSet.has(end + 1)) { innerChecks++; end++; }
  innerChecks++; // 最后一次 count(end + 1) 为 false 的判断
  const len = end - start + 1;
  if (len > best) best = len;
  const chainArr = [];
  for (let v = start; v <= end; v++) chainArr.push(v);

  const isRepeatScan = scanTimes > 1;
  doneSrc.push(item.srcIdx);

  frames.push({
    rows: buildRows({ srcIdx: item.srcIdx, curStart: start, chain: chainArr, chainBad: isRepeatScan, doneSrc: doneSrc.slice() }),
    lines: isRepeatScan ? [13, 14, 15] : [11, 12, 13, 14, 15],
    tone: isRepeatScan ? 'warn' : 'info',
    vars: { start, end, 段长: len, best, predChecks, innerChecks, [`链${start}已扫次数`]: scanTimes },
    caption: isRepeatScan
      ? `重复链头！start = ${start} 第 ${scanTimes} 次触发内层 while，又把 ${start}..${end} 整条链扫了一遍（内层判断累计 ${innerChecks} 次）`
      : `链头 start = ${start} 无前驱，内层 while 一路延伸到 end = ${end}，长度 ${len}，best 更新为 ${best}`,
    title: isRepeatScan
      ? `错法重复劳动：第 ${scanTimes} 次重扫 ${start}..${end}！`
      : `从链头 ${start} 一次找齐整条链：长度 ${len}`,
    text: isRepeatScan
      ? `正解遍历的是去重集合 values，链头 ${start} 在里面只有 1 个，这条链只会被扫描一次。错法遍历原数组 nums，下标 ${item.srcIdx} 又出现了一个 ${start}（且它的前驱 ${start - 1} 依然不存在），于是第 11 行没拦住，内层 while 又把 ${start} 到 ${end} 逐个 count 了一遍！本帧内层多判断了 ${len} 次。`
      : `第 11 行发现 ${start - 1} 不在集合中，确认 ${start} 是这条链唯一的开头；第 13–14 行不断查 end+1 把整段连续数找完（内层条件判断共 ${len} 次：沿链找到下一个数 ${len - 1} 次成立 + 到链尾后再查 1 次不成立）。`
  });
}

frames.push({
  rows: buildRows({}),
  line: 17,
  tone: 'success',
  vars: { best: best, predChecks, innerChecks, 原数组遍历数: buggy ? n : valuesSet.size },
  caption: (buggy
    ? `错法外层遍历 nums（${n} 次前驱判断），内层 while 共判断 ${innerChecks} 次；返回 best = ${best}（数值与正解相同！）`
    : `外层遍历去重集合（${predChecks} 次前驱判断），内层 while 共判断 ${innerChecks} 次；第 17 行 return best = ${best}`) + ` · 答案JSON：` + JSON.stringify(best),
  title: buggy
    ? `错法返回值仍是 ${best}，但白做了重复扫描`
    : `最长连续序列长度 = ${best}`,
  text: buggy
    ? `注意本题的错法**不会改变返回结果**（返回的长度依然正确等于 ${best}），它破坏的是时间复杂度：外层多执行了 ${n - predChecks === 0 ? '' : ''}前驱判断（共 ${predChecks} 次），内层 while 条件判断高达 ${innerChecks} 次。若数组是五万个 0 加上 1..50000，每个 0 都是无前驱的链头，错法会把 0..50000 这条 5 万长的链重扫五万遍（超过 25 亿次检查），在 OJ 上直接超时！`
    : `每条连续链只被它的最小链头完整扫描一次，所有链互不重叠。内层 while 总判断次数 ${innerChecks} 次是固定的（等于各链长度+1 之和），与 unordered_set 的遍历顺序无关，平均时间复杂度 O(n)。`
});

return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw) return { nums: [] };
const parts = raw.split(/[\s,，]+/).filter(Boolean);
if (parts.length > 12) throw new Error('为控制动画宽度，数组最多 12 个数字');
const nums = parts.map(Number);
if (nums.some(v => !Number.isInteger(v) || v < -300 || v > 300)) throw new Error('请输入 -300~300 之间的整数');
return { nums };
"""

SPEC = {
    "id": "128",
    "title": "力扣 128 最长连续序列（去重集合与链头去重）",
    "input_label": "选整数数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 0 3 7 2 5 8 4 6 0 1（留空表示空数组）",
    "modes": [
        {"key": "main", "label": "与提交版一致：外层遍历 values（去重）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：外层遍历 nums（含重复链头）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方例2 [0,3,7,2,5,8,4,6,0,1] 重扫", "input": {"nums": [0, 3, 7, 2, 5, 8, 4, 6, 0, 1]}, "customText": "0 3 7 2 5 8 4 6 0 1"},
        {"label": "重复链头 [1,1,2,3,4]（扫 2 遍链）", "input": {"nums": [1, 1, 2, 3, 4]}, "customText": "1 1 2 3 4"},
        {"label": "非链头重复 [8,3,1,2,2,9]（被拦）", "input": {"nums": [8, 3, 1, 2, 2, 9]}, "customText": "8 3 1 2 2 9"},
        {"label": "官方例1 [100,4,200,1,3,2]（正 4）", "input": {"nums": [100, 4, 200, 1, 3, 2]}, "customText": "100 4 200 1 3 2"},
        {"label": "最短重复链头 [1,1]（正 1）", "input": {"nums": [1, 1]}, "customText": "1 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
