from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/4.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("int aLeft = i == 0 ? low : a[i - 1];", "int aLeft = a[i - 1];", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底格与蓝虚线框：切口左侧已分到左半区的元素；指针 i 指在 a[i]（右半首格），j 指在 b[j]"},
    {"type": "fill", "color": "green", "text": "绿底格：最终进入答案计算的边界值（左半最大 aLeft/bLeft，偶数总长时还有右半最小 aRight/bRight）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "蓝底格：切口左侧元素；指针 i / j 标出两排当前切口位置"},
    {"type": "fill", "color": "rose", "text": "红底格（若出现）：错法结果分量；i = 0 时错法越界读 a[-1]（真实为未定义行为，这里与 C++ 校验统一模拟为残留值 9），对应说明框变为橙色"},
    {"type": "fill", "color": "green", "text": "绿底格：错法返回中位数时采用的边界值；末帧右侧说明框为橙色表示结果与正确中位数不一致"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const nums1 = input.nums1.slice();
const nums2 = input.nums2.slice();
const low = -2147483648, high = 2147483647;
const firstShorter = nums1.length <= nums2.length;
const a = firstShorter ? nums1 : nums2;
const b = firstShorter ? nums2 : nums1;
const aName = firstShorter ? 'nums1' : 'nums2';
const bName = firstShorter ? 'nums2' : 'nums1';
const m = a.length, n = b.length;
const half = Math.floor((m + n + 1) / 2);

// 独立暴力参考解：合并排序后取中位数
const merged = nums1.concat(nums2).slice().sort((x, y) => x - y);
const tot = merged.length;
const brute = (tot % 2 === 1) ? merged[Math.floor(tot / 2)] : (merged[tot / 2 - 1] + merged[tot / 2]) / 2;
const fmtNum = (v) => Number.isInteger(v) ? String(v) : String(Math.round(v * 1e12) / 1e12);

const rowsFor = (cutA, cutB, hlSetA, hlSetB) => {
  // cutA: a 的切口（0..m），cutB: b 的切口（0..n）
  const mk = (arr, cut, hl, label, ptrLabel) => {
    const cells = arr.map((v, idx) => {
      let cls = idx < cut ? 'active' : '';
      if (hl && hl.has(idx)) cls = 'answer';
      return { v, cls };
    });
    cells.push({ v: '·', cls: 'dim', hideIndex: true });
    return {
      label, cells,
      pointers: [{ idx: cut, label: ptrLabel, color: 'blue' }],
      boxes: cut > 0 ? [{ from: 0, to: cut - 1, color: 'blue', style: 'dashed' }] : [],
    };
  };
  return firstShorter
    ? [mk(nums1, cutA, hlSetA, 'nums1', 'i'), mk(nums2, cutB, hlSetB, 'nums2', 'j')]
    : [mk(nums1, cutB, hlSetB, 'nums1', 'j'), mk(nums2, cutA, hlSetA, 'nums2', 'i')];
};

const fmtB = (v, isInfLow, oobTag) => {
  if (isInfLow) return oobTag ? '9(越界模拟)' : '-∞';
  if (v === high) return '+∞';
  return String(v);
};

const frames = [];
frames.push({
  rows: rowsFor(0, 0, null, null),
  vars: { 短排来源: aName, m, n, 左半目标张数: half, 正确中位数: fmtNum(brute) },
  lines: [9, 10, 11, 12, 13, 14],
  caption: `nums1 长度 ${nums1.length}、nums2 长度 ${nums2.length}，短排取 ${aName}（m=${m}，若等长优先取 nums1），长排 ${bName}（n=${n}），左半目标张数 half = ${half}`,
  title: `只在短排 ${aName} 的二分区间 [0, ${m}] 上找切口 i`,
  text: `两排各自有序，切口左边共 half=${half} 张卡。短排切口 i 有 ${m + 1} 种可能（0~${m}），长排切口 j = half - i 自动确定。` +
    `下方「蓝底格」表示切口左侧（左半区）的元素，i / j 徽章所在格是切口右边（右半区）的第一格；末尾 · 是承接切口到数组末尾的边界槽。` +
    (buggy ? '错法说明：真实代码在 i=0 时读 a[i-1] 属未定义越界行为，每次运行值不可预测；本动画和 C++ 校验统一把这次越界读模拟为内存残留值 9 以便复现对比。' : ''),
});

let left = 0, right = m;
let ans = null;
let done = false;

while (left <= right) {
  const i = left + Math.floor((right - left) / 2);
  const j = half - i;
  const oob = buggy && i === 0;
  const aLeft = buggy ? (i === 0 ? 9 : a[i - 1]) : (i === 0 ? low : a[i - 1]);
  const aRight = i === m ? high : a[i];
  const bLeft = j === 0 ? low : b[j - 1];
  const bRight = j === n ? high : b[j];

  frames.push({
    rows: rowsFor(i, j, null, null),
    vars: { 切口i: i, 切口j: j, aLeft: fmtB(aLeft, !buggy && i === 0, oob), aRight: i === m ? '+∞' : String(aRight), bLeft: j === 0 ? '-∞' : String(bLeft), bRight: j === n ? '+∞' : String(bRight), 当前区间: `[${left}, ${right}]` },
    lines: [20, 21, 22, 23, 24, 25],
    caption: `i = ${i}（${aName} 切口），j = half - i = ${j}（${bName} 切口）→ aLeft = ${fmtB(aLeft, !buggy && i === 0, oob)}，aRight = ${i === m ? '+∞' : aRight}，bLeft = ${j === 0 ? '-∞' : bLeft}，bRight = ${j === n ? '+∞' : bRight}`,
    title: oob ? `i = 0 触发错法越界读：把 a[-1] 模拟为残留值 9` : `检查切口 i = ${i} 两侧的四个临界值`,
    text: oob
      ? '蓝底格为切口左侧元素。错法第 22 行写 aLeft = a[i - 1]，当 i = 0 时读的是数组第 -1 格——真实运行是未定义行为。这里统一按残留值 9 参与下一步比较，看看它会怎样污染 max(aLeft, bLeft) 或区间判断。'
      : `切口左侧共 ${i} + ${j} = ${i + j} 张卡（目标 ${half} 张）。要满足「左半最大值 ≤ 右半最小值」，需同时满足 aLeft ≤ bRight 且 bLeft ≤ aRight。`,
    tone: oob ? 'warn' : 'info',
  });

  const cond1 = aLeft > bRight;
  const cond2 = bLeft > aRight;
  if (cond1) {
    right = i - 1;
    frames.push({
      rows: rowsFor(i, j, null, null), vars: { 切口i: i, 切口j: j, aLeft: oob ? '9(模拟)' : String(aLeft), bRight: String(bRight), 新搜索区间: `[${left}, ${right}]` },
      lines: [26, 27], tone: oob ? 'warn' : 'info',
      caption: `aLeft(${fmtB(aLeft, false, oob)}) > bRight(${bRight}) → ${aName} 切口左边塞了过大的数，切口向左移：right = i - 1 = ${right}，新搜索区间 [${left}, ${right}]`,
      title: oob ? `越界残留值 9 参与比较导致 aLeft(${aLeft}) > bRight(${bRight})` : `左半最大值过大：把搜索区间右端缩到 i - 1 = ${right}`,
      text: `${aLeft} 比长排右半首值 ${bRight} 还大，说明左半区拿多了 ${aName} 的大数，下一轮换更小的 i 试。${right < left ? '现在 left > right，下一轮 while (left <= right) 不成立，循环将直接结束并落到第 37 行 return 0.0。' : ''}`,
    });
  } else if (cond2) {
    left = i + 1;
    frames.push({
      rows: rowsFor(i, j, null, null), vars: { 切口i: i, 切口j: j, bLeft: String(bLeft), aRight: i === m ? '+∞' : String(aRight), 新搜索区间: `[${left}, ${right}]` },
      lines: [28, 29],
      caption: `bLeft(${bLeft}) > aRight(${i === m ? '+∞' : aRight}) → ${bName} 切口左边有数偏大，切口向右移：left = i + 1 = ${left}，新搜索区间 [${left}, ${right}]`,
      title: `bLeft(${bLeft}) > aRight：需要把短排切口往右扩大`,
      text: `左半区从短排拿得不够多（或长排左半末尾偏大），增加 i 后 j = half - i 会减小，让长排多让出左边的位置给短排。`,
    });
  } else {
    const lower = Math.max(aLeft, bLeft);
    const hlA = new Set(), hlB = new Set();
    if (aLeft >= bLeft && i > 0) hlA.add(i - 1); else if (j > 0) hlB.add(j - 1);
    if ((m + n) % 2 === 1) {
      ans = lower;
      done = true;
      frames.push({
        rows: rowsFor(i, j, hlA, hlB),
        vars: { 切口i: i, 切口j: j, lower, 总长奇偶: '奇数', 返回中位数: fmtNum(ans), 正确值: fmtNum(brute) },
        lines: [30, 31, 32], tone: Math.abs(ans - brute) < 1e-9 ? 'success' : 'warn',
        caption: `aLeft ≤ bRight 且 bLeft ≤ aRight，切分合法！左半最大值 lower = max(${fmtB(aLeft, false, oob)}, ${fmtB(bLeft, j === 0, false)}) = ${lower}；总长 ${m + n} 为奇数 → 第 32 行返回 ${fmtNum(ans)} · 答案JSON：${ans}`,
        title: Math.abs(ans - brute) < 1e-9 ? `奇数总长，中位数就是左半最大者 ${fmtNum(ans)}` : `错法算出 ${fmtNum(ans)}，但正确中位数应为 ${fmtNum(brute)}`,
        text: Math.abs(ans - brute) < 1e-9
          ? `左半恰好 ${half} 张卡且整体最大者就是 ${lower}（上方绿格），它就是整个合并序列的中位数。`
          : `错法把被污染的边界值（如越界读到的 ${aLeft}）当成了左半最大者 max(aLeft, bLeft)，于是返回了 ${fmtNum(ans)}，而真实合并后的中位数是 ${fmtNum(brute)}。`,
      });
      break;
    }
    const upper = Math.min(aRight, bRight);
    if (aRight <= bRight && i < m) hlA.add(i); else if (j < n) hlB.add(j);
    ans = (lower + upper) / 2;
    done = true;
    frames.push({
      rows: rowsFor(i, j, hlA, hlB),
      vars: { 切口i: i, 切口j: j, lower, upper, 总长奇偶: '偶数', 返回中位数: fmtNum(ans), 正确值: fmtNum(brute) },
      lines: [31, 33, 34], tone: Math.abs(ans - brute) < 1e-9 ? 'success' : 'warn',
      caption: `切分合法！左半最大 lower = ${lower}，右半最小 upper = min(${i === m ? '+∞' : aRight}, ${j === n ? '+∞' : bRight}) = ${upper}，总长 ${m + n} 为偶数 → (${lower} + ${upper}) / 2 = ${fmtNum(ans)} · 答案JSON：${ans}`,
      title: Math.abs(ans - brute) < 1e-9 ? `偶数总长，取左右两半交界均值 ${fmtNum(ans)}` : `错法算出 ${fmtNum(ans)}，正确中位数应为 ${fmtNum(brute)}`,
      text: Math.abs(ans - brute) < 1e-9
        ? '绿格标出了左半最大者与右半最小者，两者平均即为偶数个元素的中位数。'
        : `错法得到的 lower = ${lower} 被越界读到的残留值 ${aLeft} 抬高（正确左半最大应更小），使平均值算成了 ${fmtNum(ans)}，而暴力合并排序的中位数是 ${fmtNum(brute)}。`,
    });
    break;
  }
}

if (!done) {
  ans = 0.0;
  frames.push({
    rows: rowsFor(m, half - m, null, null),
    vars: { 退出时left: left, 退出时right: right, 返回结果: 0, 正确中位数: fmtNum(brute) },
    lines: [37], tone: 'warn',
    caption: `while (left <= right) 因 left(${left}) > right(${right}) 退出且未执行任何 return，函数落到末尾第 37 行 return 0.0 · 答案JSON：0`,
    title: `错法二分区间提前崩溃，落到兜底 return 0.0（正确应为 ${fmtNum(brute)}）`,
    text: `真实中位数是 ${fmtNum(brute)}，但错法因为之前错误的切口判断把 right 推到了 left 左边，循环直接结束，返回了写死的兜底值 0.0。`,
  });
}
return frames;
"""

PARSE_JS = r"""
const raw = text.trim();
if (!raw) throw new Error('请输入「数组1 | 数组2」，如 5 6 | 1 2 或 | -1');
const parts = raw.split(/[|;；]/);
if (parts.length !== 2) throw new Error('用竖线 | 分隔两个数组，如 1 2 | 3 4 6 7');
const parseSide = (s, label) => {
  let t = s.trim();
  if (!t || t === '空' || t === '[]') return [];
  if (t.startsWith('[') && t.endsWith(']')) t = t.slice(1, -1).trim();
  if (!t) return [];
  const arr = t.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (arr.some(x => !Number.isInteger(x) || x < -1000000 || x > 1000000)) throw new Error(label + ' 元素需为 -1000000~1000000 的整数');
  if (arr.length > 6) throw new Error(label + ' 最多 6 个元素');
  for (let i = 1; i < arr.length; i++) {
    if (arr[i] < arr[i - 1]) throw new Error(label + ' 必须非递减排序（从小到大排列）');
  }
  return arr;
};
const nums1 = parseSide(parts[0], '数组1');
const nums2 = parseSide(parts[1], '数组2');
if (nums1.length + nums2.length < 1) throw new Error('两个数组不能同时为空');
return { nums1, nums2 };
"""

SPEC = {
    "id": "4",
    "title": "力扣 4 寻找两个正序数组的中位数（短排切口二分）",
    "mode_label": "写法对比：",
    "input_label": "选两排有序数组：",
    "custom_placeholder": "自定义：两排用 | 分隔（如 1 2 | 3 4 6 7，某一排为空可写 | -1 或 5 6 |）",
    "modes": [
        {"key": "main", "label": "与提交版一致：i==0 时 aLeft 取 -∞ 哨兵", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：不加保护直接读 a[i - 1]（越界）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "两短排 [5,6] 与 [1,2]（正 3.5 错 7）", "input": {"nums1": [5, 6], "nums2": [1, 2]}, "customText": "5 6 | 1 2"},
        {"label": "一短排为空 [] 与 [-1]（正 -1 错 9）", "input": {"nums1": [], "nums2": [-1]}, "customText": "| -1"},
        {"label": "推到兜底 return 0：[5] 与 [1,2,3]（正 2.5 错 0）", "input": {"nums1": [5], "nums2": [1, 2, 3]}, "customText": "5 | 1 2 3"},
        {"label": "两短排相等 [1] 与 [1]（正 1 错 5）", "input": {"nums1": [1], "nums2": [1]}, "customText": "1 | 1"},
        {"label": "笔记例 [1,3] 与 [2]（正 2 错碰巧 2）", "input": {"nums1": [1, 3], "nums2": [2]}, "customText": "1 3 | 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
