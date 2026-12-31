from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/153.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("right = mid;", "right = mid - 1;", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝虚线框与 L/R 指针：闭区间 [left, right]（两端都包含在内）；灰底格为已排除的下标"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮中点 nums[mid]；它总是拿来和当前右端 nums[right]（R 徽章所在格）比较"},
    {"type": "fill", "color": "green", "text": "绿底格：循环收敛后 left === right 指向的最小值"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "蓝虚线框与 L/R 指针：错法更新后的闭区间 [left, right]；橙底格为本轮中点 mid"},
    {"type": "fill", "color": "rose", "text": "红底格：数组唯一的最小值所在下标，已被错法 right = mid - 1 排除在闭区间之外"},
    {"type": "fill", "color": "green", "text": "绿底格：末帧循环停下的位置 nums[left]（若错法则看其是否与红格重合）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const nums = input.slice();
const n = nums.length;
const frames = [];

// 独立暴力参考解：线性扫最小值与唯一下标（预设与解析器保证元素互不相同）
let bruteMin = nums[0], trueMinIdx = 0;
for (let i = 1; i < n; i++) if (nums[i] < bruteMin) { bruteMin = nums[i]; trueMinIdx = i; }

const makeRow = (left, right, mid, markMin) => {
  const cells = nums.map((v, i) => {
    let cls = (i < left || i > right) ? 'dim' : '';
    if (mid !== null && i === mid) cls = 'compare';
    if (markMin && i === trueMinIdx) cls = 'warn';
    return { v, cls };
  });
  const ps = [];
  if (left >= 0 && left < n) ps.push({ idx: left, label: 'L', color: 'blue' });
  if (right >= 0 && right < n) ps.push({ idx: right, label: 'R', color: 'rose' });
  if (mid !== null && mid >= 0 && mid < n) ps.push({ idx: mid, label: 'mid', color: 'purple' });
  return { label: '数组', cells, pointers: ps, boxes: left <= right ? [{ from: left, to: right, color: 'blue', style: 'dashed' }] : [] };
};

const pushF = (opt) => {
  frames.push({
    rows: [makeRow(opt.left, opt.right, opt.mid ?? null, !!opt.markMin)],
    vars: { left: opt.left, mid: opt.mid ?? '-', right: opt.right, 区间最小值若仍在内: opt.left <= trueMinIdx && trueMinIdx <= opt.right ? '是' : '否（已丢）' },
    lines: opt.lines,
    caption: opt.caption,
    title: opt.title,
    text: opt.text || '',
    tone: opt.tone || 'info',
  });
};

pushF({
  left: 0, right: n - 1, lines: [6, 7],
  caption: `n = ${n}，闭区间初始为 [0, ${n - 1}]（左右端点都包含在候选内）。最小值一定在 [left, right] 内`,
  title: '旋转后的单调数组：拿中点和右端比，判断断口在哪边',
  text: '数组元素互不相同。如果 nums[mid] > nums[right]，说明从 mid 到 right 这一段跨过了旋转断口、先大后小，最小值必在 mid 右侧（严格排除 mid）；否则 nums[mid] ≤ nums[right]，mid 到 right 单调不减，最小值就是 mid 或在 mid 左侧（保留 mid）。',
});

let left = 0, right = n - 1;
while (left < right) {
  const mid = left + Math.floor((right - left) / 2);
  const goRight = nums[mid] > nums[right];
  const cmpText = `nums[mid] = nums[${mid}] = ${nums[mid]}，nums[right] = nums[${right}] = ${nums[right]} → ${nums[mid]} > ${nums[right]} 为 ${goRight ? '真' : '假'}`;
  if (goRight) {
    left = mid + 1;
    pushF({
      left, right, mid, lines: [10, 11], markMin: buggy,
      caption: `${cmpText}：断口在 mid 与 right 之间，最小值必在 mid 右侧 → left = mid + 1 = ${left}，闭区间缩为 [${left}, ${right}]`,
      title: `nums[mid] > nums[right]：排除左半包括中点 ${mid} 在内`,
      text: `从右端 ${nums[right]} 往左看，在到达 ${nums[mid]} 之前一直更大，断口藏在下标 ${mid}~${right} 之间，因此最小值下标 > ${mid}。`,
      tone: 'info',
    });
  } else {
    right = buggy ? mid - 1 : mid;
    const lost = buggy && trueMinIdx < left ? false : (trueMinIdx > right);
    pushF({
      left, right, mid, lines: buggy ? [10, 12, 13] : [10, 12, 13], markMin: buggy,
      caption: buggy
        ? `${cmpText}：右段有序，最小值在 mid 或其左侧；正解保留 mid（right = mid = ${mid}），错法写 right = mid - 1 = ${right}${lost ? `，把装着最小值 ${bruteMin} 的下标 ${trueMinIdx} 排除了！` : '，多排除了一个已不需要的位置'}`
        : `${cmpText}：mid 到 right 单调不减，最小值在 mid 或其左侧 → 保留 mid，right = mid = ${right}，闭区间缩为 [${left}, ${right}]`,
      title: buggy
        ? `错法执行 right = mid - 1 = ${right}${lost ? '，把最小值所在下标切掉了' : '（本步碰巧未切掉最小值）'}`
        : `nums[mid] ≤ nums[right]：保留中点，right 收到 mid = ${right}`,
      text: lost
        ? `唯一最小值 ${bruteMin} 在下标 ${trueMinIdx}（上方红格）。本轮 mid = ${mid} 的左邻才是断点方向，错法把 mid 和 mid-1 所在的候选范围直接砍掉，区间里再也找不到最小值。`
        : `闭区间 [${left}, ${right}] 两端都含在候选里，所以保留中点写 right = mid 就够了。`,
      tone: lost ? 'warn' : 'info',
    });
  }
}
const ans = nums[left];
const same = ans === bruteMin;
pushF({
  left, right, lines: [15], tone: same ? 'success' : 'warn',
  caption: `left(${left}) == right(${right})，循环结束返回 nums[${left}] = ${ans} · 答案JSON：${ans}`,
  title: same ? `找到最小值 ${ans}（下标 ${left}）` : `错法返回 ${ans}，正确最小值应为 ${bruteMin}`,
  text: same
    ? `闭区间只剩一格下标 ${left}，值为 ${ans}，与独立线性扫描的最小值一致。`
    : `错法返回的是下标 ${left} 处的 ${ans}，而真正的最小值 ${bruteMin} 在下标 ${trueMinIdx}（上方红格），早在前面的 right = mid - 1 中被切出了候选闭区间。`,
});

return frames;
"""

PARSE_JS = r"""
const t = text.trim();
if (!t) throw new Error('请输入旋转排序数组，如 3 1 2 或 4,5,1,2,3');
const inner = t.replace(/^\[|\]$/g, '').trim();
const nums = inner.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 1 || nums.length > 10) throw new Error('数组长度需为 1~10 个整数');
if (nums.some(x => !Number.isInteger(x) || x < -1000 || x > 1000)) throw new Error('元素需为 -1000~1000 的整数');
if (new Set(nums).size !== nums.length) throw new Error('本题题面保证元素互不相同，请勿输入重复值');
let drops = 0;
for (let i = 0; i < nums.length; i++) if (nums[i] > nums[(i + 1) % nums.length]) drops++;
if (drops > 1) throw new Error('输入不是有序数组旋转得到的序列（最多只能有 1 处下降），如 4 5 1 2 3');
return nums;
"""

SPEC = {
    "id": "153",
    "title": "力扣 153 寻找旋转排序数组中的最小值（闭区间二分和右端比）",
    "mode_label": "写法对比：",
    "input_label": "选旋转数组：",
    "custom_placeholder": "自定义：空格分隔互不相同整数 1~10 个，为有序数组的旋转（如 3 1 2 或 4 5 1 2 3）",
    "modes": [
        {"key": "main", "label": "与提交版一致：闭区间 [left, right] 保留 mid", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：else 分支写 right = mid - 1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记反例 [3,1,2]（正 1 错 3）", "input": [3, 1, 2], "customText": "3 1 2"},
        {"label": "笔记错例 [4,5,1,2,3]（正 1 错 4）", "input": [4, 5, 1, 2, 3], "customText": "4 5 1 2 3"},
        {"label": "2 元素旋转 [2,1]（正 1 错碰巧 1）", "input": [2, 1], "customText": "2 1"},
        {"label": "未旋转 [1,2,3]（正 1 错碰巧 1）", "input": [1, 2, 3], "customText": "1 2 3"},
        {"label": "大跨度旋转 [5,7,9,1,3]（正 1 错碰巧 1）", "input": [5, 7, 9, 1, 3], "customText": "5 7 9 1 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
