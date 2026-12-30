from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/27.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "value（本轮读到的数）"},
    {"type": "badge", "color": "orange", "text": "kept（下一个要写的位置）"},
    {"type": "fill", "color": "green", "text": "前 kept 格（已保留的非 val 元素）"},
]

GENERATOR_JS = r"""
const nums = input.nums, val = input.val;
const n = nums.length;
const arr = nums.slice();
let kept = 0;
const frames = [];

frames.push({
  array: arr.slice(), arrayLabel: 'nums',
  pointers: [{ idx: 0, label: 'kept=0', pos: 'bottom', color: 'orange' }],
  line: 7,
  vars: { val: val, kept: kept },
  caption: `目标：移除所有等于 ${val} 的元素，返回新长度 kept`,
  title: `要移除的值 val = ${val}，kept 从 0 开始`,
  text: '`kept` 记录前 kept 格里保留了多少个不等于 val 的数。它永远指向下一处可以写入的位置。'
});

for (let i = 0; i < n; i++) {
  const value = nums[i];
  if (value !== val) {
    const writeIdx = kept;
    const old = arr[writeIdx];
    arr[writeIdx] = value;
    kept++;
    frames.push({
      array: arr.map((v, idx) => idx < kept ? { v: v, cls: 'answer' } : v),
      pointers: kept < n ? [{ idx: kept, label: `kept=${kept}`, pos: 'bottom', color: 'orange' }] : [],
      boxes: [{ from: 0, to: kept - 1, color: 'green', style: 'solid' }],
      lines: [9, 10, 11],
      vars: { value: value, kept: kept },
      caption: `value = ${value} ≠ ${val}，写入下标 ${writeIdx} 后 kept 变为 ${kept}`,
      title: `value = ${value} 不等于 val，保留到第 ${writeIdx} 格`,
      text: old === value
        ? `条件 value != val 成立。写回它本来就在的位置 nums[${writeIdx}]（值不变），然后 kept 加 1 到 ${kept}。`
        : `条件 value != val 成立。把 nums[${i}] 的 ${value} 写到 nums[${writeIdx}]（覆盖旧值 ${old}），然后 ++kept。`
    });
  } else {
    frames.push({
      array: arr.map((v, idx) => idx < kept ? { v: v, cls: 'answer' } : (idx === i ? { v: v, cls: 'dim' } : v)),
      pointers: kept < n ? [{ idx: kept, label: `kept=${kept}`, pos: 'bottom', color: 'orange' }] : [],
      boxes: kept > 0 ? [{ from: 0, to: kept - 1, color: 'green', style: 'solid' }] : [],
      line: 9,
      vars: { value: value, kept: kept },
      caption: `遇到 value = ${val}，kept 停在 ${kept} 不动，它原来的位置会被后面的非 val 覆盖`,
      title: `value = ${value} 等于 val，跳过`,
      text: `第 ${i} 格是要移除的数。if 条件 value != val 为假，不进入循环体：既不写 nums[kept]，也不让 kept 增加。`
    });
  }
}

frames.push({
  array: arr.map((v, idx) => idx < kept ? { v: v, cls: 'answer' } : { v: v, cls: 'dim' }),
  boxes: kept > 0 ? [{ from: 0, to: kept - 1, color: 'green', style: 'solid', label: `前 ${kept} 格` }] : [],
  line: 14,
  vars: { kept: kept },
  caption: `返回 kept = ${kept}，前 ${kept} 格 = [${arr.slice(0, kept).join(', ')}]`,
  title: `结束：返回 ${kept}`,
  text: `原数组长度 ${n}，共跳过 ${n - kept} 个等于 ${val} 的元素。前 ${kept} 格为 [${arr.slice(0, kept).join(', ')}]，后面的格子判题不检查。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = text.split('|');
if (parts.length !== 2) throw new Error('请按“val | 数组”格式输入，例如：2 | 0 1 2 2 3');
if (!/^-?\d+$/.test(parts[0].trim())) throw new Error('竖线左边必须是整数 val');
const v = Number(parts[0].trim());
const t = parts[1].trim();
const nums = t ? t.split(/[\s,，]+/).filter(Boolean).map(s => {
  if (!/^-?\d+$/.test(s)) throw new Error(`“${s}” 不是整数`);
  return Number(s);
}) : [];
if (!nums.length) throw new Error('数组至少需要一个元素');
if (nums.length > 20) throw new Error('最多演示 20 个数');
return { nums: nums, val: v };
"""

SPEC = {
    "id": "27",
    "title": "力扣 27 移除元素（快慢指针写法）",
    "input_label": "选输入：",
    "custom_placeholder": "自定义如: 2 | 0 1 2 2 3",
    "legend": LEGEND,
    "code": CODE,
    "cases": [
        {"label": "示例1 [3,2,2,3] val=3", "input": {"nums": [3, 2, 2, 3], "val": 3}, "customText": "3 | 3 2 2 3"},
        {"label": "示例2 [0,1,2,2,3,0,4,2] val=2", "input": {"nums": [0, 1, 2, 2, 3, 0, 4, 2], "val": 2}, "customText": "2 | 0 1 2 2 3 0 4 2"},
        {"label": "没有 val [1,2,3] val=4", "input": {"nums": [1, 2, 3], "val": 4}, "customText": "4 | 1 2 3"},
        {"label": "全是 val [5,5] val=5", "input": {"nums": [5, 5], "val": 5}, "customText": "5 | 5 5"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
