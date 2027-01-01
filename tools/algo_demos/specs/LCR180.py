from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR180.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前滑动窗口 [left, right]"},
    {"type": "fill", "color": "green", "text": "窗口和正好等于 target（记录一组）"},
    {"type": "badge", "color": "orange", "text": "right（右边界编号）"},
]

GENERATOR_JS = r"""
const target = input.target;
const maxShown = Math.max(2, Math.min(20, Math.floor(target / 2) + 2));
const nums = [];
for (let i = 1; i <= maxShown; i++) nums.push(i);
let left = 1, right = 1, sum = 1;
const groups = [];
const frames = [];

const makeFrame = (clsOverride, lines, title, text, tone) => {
  const showBox = left >= 1 && right >= left && right <= nums.length;
  const cells = nums.map((v, idx) => {
    const inWin = v >= left && v <= right;
    return {
      v,
      hideIndex: true,
      cls: inWin ? (clsOverride || 'active') : (v < left ? 'dim' : '')
    };
  });
  const ptrs = [];
  if (left <= nums.length) ptrs.push({ idx: left - 1, label: `L=${left}`, pos: 'top', color: 'blue' });
  if (right <= nums.length) ptrs.push({ idx: right - 1, label: `R=${right}`, pos: 'bottom', color: 'orange' });
  return {
    array: cells,
    arrayLabel: '编号',
    boxes: showBox ? [{ from: left - 1, to: right - 1, color: clsOverride === 'answer' ? 'green' : 'blue', style: 'solid', label: `sum=${sum}` }] : [],
    pointers: ptrs,
    lines,
    vars: { target, left, right, sum, '已找到': groups.length ? groups.map(g => `[${g.join(',')}]`).join(' ') : '无' },
    caption: `窗口 [${left}, ${right}]，当前和 sum = ${sum}（循环条件 left <= ${Math.floor(target / 2)}）`,
    title,
    text,
    tone: tone || 'info'
  };
};

frames.push(makeFrame(
  'active', [7, 8],
  `初始化窗口 [1, 1]，sum = 1（target=${target}）`,
  `连续正整数至少包含 2 个数，所以起点只需尝试到 \`target / 2 = ${Math.floor(target / 2)}\`：再往后最小两个数之和已超过 \`${target}\`。`
));

let steps = 0;
while (left <= Math.floor(target / 2) && steps < 40) {
  steps++;
  if (sum < target) {
    right++;
    sum += right;
    frames.push(makeFrame(
      sum === target ? 'answer' : 'active',
      [10, 11, 12],
      `sum 不足 → 右扩到 right=${right}，sum=${sum}`,
      `窗口和小于 \`${target}\`，将右边界扩到 \`${right}\`，\`sum\` 变为 \`${sum}\`。`
    ));
  } else {
    if (sum === target) {
      const grp = [];
      for (let id = left; id <= right; id++) grp.push(id);
      groups.push(grp);
      frames.push(makeFrame(
        'answer',
        [14, 15, 16, 17],
        `命中组合：[${grp.join(', ')}]`,
        `\`sum == ${target}\`！把 \`[${grp.join(', ')}]\` 写入 \`groups\`，随后还要收缩左端继续找下一组。`,
        'success'
      ));
    }
    const removed = left;
    sum -= left;
    left++;
    frames.push(makeFrame(
      'active',
      [19, 20],
      `左端收缩：移出 ${removed}，left=${left}，sum=${sum}`,
      `将旧左端 \`${removed}\` 从窗口减去，\`sum\` 变为 \`${sum}\`，\`left\` 移到 \`${left}\`。`
    ));
  }
}

frames.push({
  array: nums.map(v => ({ v, hideIndex: true, cls: 'dim' })),
  arrayLabel: '编号',
  line: 23,
  vars: { target, left, '返回组数': groups.length, '结果': groups.length ? groups.map(g => `[${g.join(',')}]`).join(' ') : '[]' },
  caption: `left = ${left} > ${Math.floor(target / 2)}，循环结束，共找到 ${groups.length} 组`,
  title: `结束：返回 ${groups.length} 组序列`,
  text: groups.length
    ? `最终返回：\`[${groups.map(g => '[' + g.join(',') + ']').join(', ')}]\`。`
    : `不存在和为 \`${target}\` 的至少两个连续正整数，返回空列表 \`[]\`。`,
  tone: groups.length ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const target = Number(String(text).trim());
if (!Number.isInteger(target) || target < 1 || target > 18) {
  throw new Error('为保持演示步骤精简，请输入 1~18 的整数 target，如：12');
}
return { target };
"""

SPEC = {
    "id": "LCR180",
    "title": "LCR 180 文件组合（滑动窗口）",
    "code": CODE,
    "input_label": "选目标值：",
    "custom_placeholder": "1~18 的整数 target，如：12",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 (target=12)", "input": {"target": 12}, "customText": "12"},
        {"label": "手算例 (target=9)", "input": {"target": 9}, "customText": "9"},
        {"label": "示例 2 (target=15)", "input": {"target": 15}, "customText": "15"},
        {"label": "边界无解 (target=2)", "input": {"target": 2}, "customText": "2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
