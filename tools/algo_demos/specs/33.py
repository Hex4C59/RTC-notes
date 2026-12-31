from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/33.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (nums[left] <= nums[mid]) {", "if (nums[left] < nums[mid]) {", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底格：被判定为「有序半区」的一段；蓝虚线框与 L/R 指针：闭区间 [left, right]"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮中点 nums[mid]；灰底格：已被排除在闭区间之外的下标"},
    {"type": "fill", "color": "green", "text": "绿底格：命中 nums[mid] == target 的下标，立即返回"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "蓝底格：错法判定的有序半区；蓝虚线框与 L/R 指针：错法更新后的闭区间 [left, right]"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮中点 mid；注意 nums[left] == nums[mid] 时错法因 < 误判左半无序"},
    {"type": "fill", "color": "rose", "text": "红底格：target 的真实下标，被错法错误分支排除到闭区间之外"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const nums = input.nums.slice();
const target = input.target;
const n = nums.length;
const frames = [];

// 独立暴力参考解：线性扫描 target 下标
let trueIdx = -1;
for (let i = 0; i < n; i++) if (nums[i] === target) { trueIdx = i; break; }

let lost = false;
const makeRow = (left, right, mid, ansIdx, leftSorted) => {
  const cells = nums.map((v, i) => {
    let cls = (i < left || i > right) ? 'dim' : '';
    if (left !== right && leftSorted === true && i >= left && i < mid) cls = 'active';
    if (left !== right && leftSorted === false && i > mid && i <= right) cls = 'active';
    if (mid !== null && i === mid) cls = 'compare';
    if (ansIdx !== null && i === ansIdx) cls = 'answer';
    if (lost && i === trueIdx && i !== ansIdx) cls = 'warn';
    return { v, cls };
  });
  const ps = [];
  if (left >= 0 && left < cells.length) ps.push({ idx: left, label: 'L', color: 'blue' });
  if (right >= 0 && right < n) ps.push({ idx: right, label: 'R', color: 'orange' });
  if (mid !== null) ps.push({ idx: mid, label: 'mid', color: 'purple' });
  return { label: '数组', cells, pointers: ps, boxes: left <= right ? [{ from: left, to: right, color: 'blue', style: 'dashed' }] : [] };
};

const pushF = (opt) => {
  frames.push({
    rows: [makeRow(opt.left, opt.right, opt.mid ?? null, opt.ansIdx ?? null, opt.leftSorted)],
    vars: { left: opt.left, mid: opt.mid ?? '-', right: opt.right, target, 'nums[left]': (opt.left >= 0 && opt.left < n) ? nums[opt.left] : '-', 有序判断: opt.leftSorted === undefined ? '-' : (opt.leftSorted ? '左半有序' : '右半有序（或仅两点）') },
    lines: opt.lines,
    caption: opt.caption,
    title: opt.title,
    text: opt.text || '',
    tone: opt.tone || 'info',
  });
};

pushF({
  left: 0, right: n - 1, lines: [7, 8],
  caption: `n = ${n}，target = ${target}，闭区间初始为 [0, ${n - 1}]，循环条件 while (left <= right)`,
  title: '旋转数组每次必有一半有序：先找有序半区，再看 target 在不在其中',
  text: '元素互不相同。比较 nums[left] 与 nums[mid] 判断左半是否有序（正解用 <=）：若左半有序，target 落在 [nums[left], nums[mid]) 内就去左半，否则去右半；若右半有序，target 落在 (nums[mid], nums[right]] 内就去右半，否则去左半。',
});

let left = 0, right = n - 1;
let returned = false;
while (left <= right) {
  const mid = left + Math.floor((right - left) / 2);
  if (nums[mid] === target) {
    pushF({
      left, right, mid, ansIdx: mid, leftSorted: nums[left] <= nums[mid], lines: [11], tone: 'success',
      caption: `nums[mid] = nums[${mid}] = ${nums[mid]} == target，第 11 行立即 return mid = ${mid} · 答案JSON：${mid}`,
      title: `在闭区间 [${left}, ${right}] 的中点 ${mid} 找到 target`,
      text: `下标 ${mid} 处元素正好等于 ${target}，搜索结束。`,
    });
    returned = true;
    break;
  }
  const prevLeft = left, prevRight = right;
  const nl = nums[prevLeft], nm = nums[mid], nr = nums[prevRight];
  const leftSorted = buggy ? nl < nm : nl <= nm;
  const eqCase = nl === nm;
  let nextLeft = prevLeft, nextRight = prevRight, lns = [12], branchDesc = '', halfDesc = '';
  if (leftSorted) {
    halfDesc = `蓝底有序半区为左半 [${prevLeft}, ${mid}]（值 ${nl}~${nm}）`;
    if (nl <= target && target < nm) {
      nextRight = mid - 1; lns = [13, 14];
      branchDesc = `${nl} ≤ target(${target}) < ${nm} 成立 → 缩左半 right = mid - 1 = ${nextRight}`;
    } else {
      nextLeft = mid + 1; lns = [13, 16];
      branchDesc = `target(${target}) 不在 [${nl}, ${nm}) 内 → 缩右半 left = mid + 1 = ${nextLeft}`;
    }
  } else {
    halfDesc = `蓝底有序半区为右半 [${mid}, ${prevRight}]（值 ${nm}~${nr}）`;
    if (nm < target && target <= nr) {
      nextLeft = mid + 1; lns = [18, 19];
      branchDesc = `${nm} < target(${target}) ≤ ${nr} 成立 → 缩右半 left = mid + 1 = ${nextLeft}`;
    } else {
      nextRight = mid - 1; lns = [18, 21];
      branchDesc = `target(${target}) 不在 (${nm}, ${nr}] 内 → 缩左半 right = mid - 1 = ${nextRight}`;
    }
  }
  left = nextLeft; right = nextRight;
  const willLost = trueIdx >= 0 && (trueIdx < left || trueIdx > right);
  if (willLost) lost = true;

  let text;
  if (buggy && eqCase) {
    const inRightHalf = nm < target && target <= nr;
    text = `当 mid == left 或区间只剩 2 格时 nums[left] == nums[mid] = ${nl}。正解 <= 为真（单格也算有序），错法 < 得到 false 误走「右半有序」分支。右半条件是 nums[mid] < target ≤ nums[right]，代入即 ${nm} < ${target}（结果 ${inRightHalf ? '真' : '假'}），最终把装着 target 的那一侧排除了。`;
  } else if (willLost) {
    text = `本轮分支把 target（下标 ${trueIdx}）所在半区排除了，目标已不在新闭区间 [${left}, ${right}] 内（上方红格）。${halfDesc}。`;
  } else if (leftSorted) {
    text = `${halfDesc}；只需判断 target 是否落在 [${nl}, ${nm}) 内，就可以安全决定缩左还是缩右。`;
  } else {
    text = `${halfDesc}；只需判断 target 是否落在 (${nm}, ${nr}] 内，就可以安全决定缩左还是缩右。`;
  }

  pushF({
    left, right, mid, lines: lns, tone: willLost ? 'warn' : 'info',
    caption: `nums[left]=${nl}、nums[mid]=${nm}：按 ${buggy ? '<' : '<='} 判为${leftSorted ? '左半有序' : '右半有序'}；${branchDesc}，新闭区间 [${left}, ${right}]${willLost ? `（target 在下标 ${trueIdx}，已被排除！）` : ''}`,
    title: (buggy && eqCase)
      ? `nums[left] == nums[mid]：错法用 < 把相等区间误判成左半无序`
      : `${leftSorted ? '左半有序' : '右半有序'}：${willLost ? '错误排除了含 target 的半区' : '朝含 target 的半区收缩'}`,
    text,
  });
}

if (!returned) {
  const same = trueIdx === -1;
  pushF({
    left, right, lines: [24], tone: same ? 'success' : 'warn',
    caption: `循环结束（left(${left}) > right(${right})），闭区间为空未命中 target → 第 24 行 return -1 · 答案JSON：-1`,
    title: same ? 'target 确实不在数组中（返回 -1 正确）' : `错法漏掉了数组中存在的 target = ${target}（正确下标为 ${trueIdx}）`,
    text: same ? '闭区间正常收缩为空且未遇见 target，说明目标确实不存在。' : `线性扫描可知 target 在下标 ${trueIdx}（上方红格），但错法在 nums[left] == nums[mid] 的短区间误走分支，提前把它排除了。`,
  });
}

return frames;
"""

PARSE_JS = r"""
const raw = text.trim();
if (!raw) throw new Error('请输入「旋转数组 | 目标」，如 3 1 | 1');
const parts = raw.split(/[|;；]/);
if (parts.length !== 2) throw new Error('用竖线 | 分隔数组与目标，如 3 1 | 1 或 4 5 6 1 2 3 | 2');
const leftRaw = parts[0].replace(/^\[|\]$/g, '').trim();
const tRaw = parts[1].trim();
if (!/^[+-]?\d+$/.test(tRaw)) throw new Error('target 需为 -1000~1000 的整数');
const target = Number(tRaw);
if (!Number.isInteger(target) || target < -1000 || target > 1000) throw new Error('target 需为 -1000~1000 的整数');
const toks = leftRaw ? leftRaw.split(/[\s,，]+/).filter(Boolean) : [];
if (toks.some(s => !/^[+-]?\d+$/.test(s))) throw new Error('数组元素需为整数');
const nums = toks.map(Number);
if (nums.length < 1 || nums.length > 10) throw new Error('数组长度需为 1~10 个整数');
if (nums.some(x => !Number.isInteger(x) || x < -1000 || x > 1000)) throw new Error('数组元素需为 -1000~1000 的整数');
if (new Set(nums).size !== nums.length) throw new Error('本题题面保证元素互不相同，请勿输入重复值');
let drops = 0;
for (let i = 0; i < nums.length; i++) if (nums[i] > nums[(i + 1) % nums.length]) drops++;
if (drops > 1) throw new Error('输入不是有序数组旋转得到的序列（最多只能有 1 处下降）');
return { nums, target };
"""

SPEC = {
    "id": "33",
    "title": "力扣 33 搜索旋转排序数组（每次找有序半区）",
    "mode_label": "写法对比：",
    "input_label": "选旋转数组与目标：",
    "custom_placeholder": "自定义：数组与目标用 | 分隔（如 3 1 | 1 或 6 8 9 1 3 5 | 3）",
    "modes": [
        {"key": "main", "label": "与提交版一致：左半有序判断用 <=", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：左半有序判断改成 <", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "长度 2 经典反例 [3,1] 找 1（正 1 错 -1）", "input": {"nums": [3, 1], "target": 1}, "customText": "3 1 | 1"},
        {"label": "[5,1,2,3,4] 找 1（正 1 错 -1）", "input": {"nums": [5, 1, 2, 3, 4], "target": 1}, "customText": "5 1 2 3 4 | 1"},
        {"label": "[2,3,4,5,1] 找 1（正 4 错 -1）", "input": {"nums": [2, 3, 4, 5, 1], "target": 1}, "customText": "2 3 4 5 1 | 1"},
        {"label": "笔记例题 [6,8,9,1,3,5] 找 3（正 4 错碰巧 4）", "input": {"nums": [6, 8, 9, 1, 3, 5], "target": 3}, "customText": "6 8 9 1 3 5 | 3"},
        {"label": "未旋转 [1,2,3] 找 1（正 0 错碰巧 0）", "input": {"nums": [1, 2, 3], "target": 1}, "customText": "1 2 3 | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
