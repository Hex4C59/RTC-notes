from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR172.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "blue", "text": "当前二分半开区间 [left, right)"},
    {"type": "fill", "color": "orange", "text": "本轮比较的 scores[middle]"},
    {"type": "badge", "color": "purple", "text": "first（首个 >= target 位置）"},
    {"type": "badge", "color": "green", "text": "after（首个 > target 位置）"},
]

GENERATOR_JS = r"""
const scores = input.scores;
const target = input.target;
const n = scores.length;
const frames = [];

const makeRow = (left, right, mid, firstFound, afterFound, done) => {
  const cells = scores.map((v, k) => ({
    v,
    cls: done
      ? (k >= firstFound && k < afterFound ? 'answer' : 'dim')
      : (k === mid ? 'compare' : (left >= 0 && (k < left || k >= right) ? 'dim' : '')),
  }));
  const boxes = [];
  if (!done && left >= 0 && left < right && right - 1 < n) {
    boxes.push({ from: left, to: right - 1, color: 'blue', style: 'dashed', label: `[${left},${right})` });
  } else if (done && firstFound < afterFound) {
    boxes.push({ from: firstFound, to: afterFound - 1, color: 'green', style: 'solid', label: `共${afterFound - firstFound}个` });
  }
  const ptrs = [];
  if (mid >= 0 && mid < n) ptrs.push({ idx: mid, label: `mid=${mid}`, pos: 'top', color: 'orange' });
  if (firstFound !== null) ptrs.push({ idx: firstFound, label: `first=${firstFound}`, pos: 'bottom', color: 'purple' });
  if (afterFound !== null) ptrs.push({ idx: afterFound, label: `after=${afterFound}`, pos: 'top', color: 'green' });
  return { label: 'scores', cells, pointers: ptrs, boxes };
};

if (n === 0) {
  frames.push({
    rows: [{ label: 'scores', cells: [], pointers: [], boxes: [] }],
    line: 20,
    vars: { target, first: 0, after: 0 },
    caption: '空数组：两次二分都直接返回 0',
    title: `初始化：scores = []，target = ${target}`,
    text: '`left = 0, right = 0`，`while (left < right)` 均不进入。',
  });
  frames.push({
    rows: [{ label: 'scores', cells: [], pointers: [], boxes: [] }],
    line: 22,
    vars: { 返回: '0 - 0 = 0' },
    caption: 'after - first = 0 - 0 = 0',
    title: '结束：出现次数为 0',
    text: '空数组不包含任何目标值。',
    tone: 'success',
  });
  return frames;
}

frames.push({
  rows: [makeRow(0, n, -1, null, null, false)],
  lines: [20, 21, 22],
  vars: { target, n },
  caption: '两次左闭右开 [left, right) 二分：first 找首个 >= target，after 找首个 > target',
  title: `目标成绩 target = ${target}`,
  text: '用同一个 `findBoundary(includeTargetOnLeft)`：`false` 时把等于 `target` 留在右侧找左界 `first`；`true` 时把等于 `target` 划入左侧找右开界 `after`。',
});

function runPass(includeEq, firstFound) {
  let left = 0, right = n;
  const tag = includeEq ? 'after' : 'first';
  while (left < right) {
    const mid = left + Math.floor((right - left) / 2);
    const goRight = scores[mid] < target || (includeEq && scores[mid] === target);
    const cmpText = scores[mid] < target
      ? `${scores[mid]} < ${target}`
      : (scores[mid] === target ? `${scores[mid]} == ${target}` : `${scores[mid]} > ${target}`);
    frames.push({
      rows: [makeRow(left, right, mid, firstFound, null, false)],
      lines: goRight ? [10, 11, 12, 13] : [10, 14, 15],
      vars: { 阶段: tag, includeTargetOnLeft: includeEq, left, right, middle: mid, 'scores[mid]': scores[mid] },
      caption: `${tag}：${cmpText} → ${goRight ? `left = ${mid + 1}` : `right = ${mid}`}`,
      title: `找 ${tag}：scores[${mid}]=${scores[mid]}`,
      text: goRight
        ? `当前项归入左侧，收缩左边界到 \`${mid + 1}\`。`
        : `当前项归入右侧，收缩右开边界到 \`${mid}\`。`,
    });
    if (goRight) left = mid + 1;
    else right = mid;
  }
  return left;
}

const first = runPass(false, null);
frames.push({
  rows: [makeRow(-1, -1, -1, first, null, false)],
  line: 20,
  vars: { first, 下一步: 'findBoundary(true)' },
  caption: `找到左界 first = ${first}，接下来找右开界 after`,
  title: `确定 first = ${first}`,
  text: `所有下标小于 \`${first}\` 的元素都严格小于 \`${target}\`。`,
});

const after = runPass(true, first);
const count = after - first;
frames.push({
  rows: [makeRow(-1, -1, -1, first, after, true)],
  line: 22,
  vars: { first, after, 'after - first': count },
  caption: `区间 [${first}, ${after}) 左闭右开，长度 = ${after} - ${first} = ${count}`,
  title: `结束：target=${target} 共出现 ${count} 次`,
  text: '时间复杂度 O(log n)，空间复杂度 O(1)。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：target | 升序数组，如：4 | 2 2 3 4 4 4 5 6 6 8');
const target = Number(parts[0].trim());
const raw = parts[1].trim();
const scores = raw ? raw.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (!Number.isInteger(target) || scores.length > 12 || scores.some(x => !Number.isInteger(x))) {
  throw new Error('请输入整数 target 与最多 12 个整数');
}
for (let i = 1; i < scores.length; i++) if (scores[i] < scores[i - 1]) throw new Error('成绩数组必须是非递减的');
return { scores, target };
"""

SPEC = {
    "id": "LCR172",
    "title": "LCR 172 统计目标成绩的出现次数（两次二分边界）",
    "code": CODE,
    "input_label": "选成绩单：",
    "custom_placeholder": "target | 升序数组（0~12 个），如：4 | 2 2 3 4 4 4 5 6 6 8",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 target=4 → 3", "input": {"scores": [2, 2, 3, 4, 4, 4, 5, 6, 6, 8], "target": 4}, "customText": "4 | 2 2 3 4 4 4 5 6 6 8"},
        {"label": "示例2 未出现 target=6 → 0", "input": {"scores": [1, 2, 3, 5, 7, 9], "target": 6}, "customText": "6 | 1 2 3 5 7 9"},
        {"label": "笔记手算 [1,3,3,3,7] target=3", "input": {"scores": [1, 3, 3, 3, 7], "target": 3}, "customText": "3 | 1 3 3 3 7"},
        {"label": "空数组 [] → 0", "input": {"scores": [], "target": 5}, "customText": "5 | "},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
