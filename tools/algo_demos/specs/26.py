from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/26.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("nums[kept - 1]", "nums[kept]")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "蓝标 value（本轮读到的数）"},
    {"type": "fill", "color": "green", "text": "前 kept 格（已保留的答案区）"},
    {"type": "dashed", "color": "green", "text": "绿虚线框 = nums[kept - 1]（上一个保留的数）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "蓝标 value（本轮读到的数）"},
    {"type": "fill", "color": "green", "text": "前 kept 格（以为已保留的区域）"},
    {"type": "dashed", "color": "orange", "text": "橙虚线框 = nums[kept]（错拿来比较的格子）"},
]

GENERATOR_JS = r"""
const n = input.length;
const arr = input.slice();
let kept = 0;
const buggy = modeKey === 'buggy';
const frames = [];

frames.push({
  array: arr.slice(), arrayLabel: 'nums',
  pointers: [{ idx: 0, label: 'kept=0', pos: 'bottom', color: 'orange' }],
  line: 7,
  vars: { kept: 0 },
  caption: '还没保留任何数，前 kept 格是空集',
  title: '先初始化 kept = 0',
  text: '`kept` 表示已经保留了多少个不同的数，同时指向下一格要写入的位置。此时 kept=0，0 到 n−1 都还是原数组。'
});

for (let r = 0; r < input.length; r++) {
  const i = r;
  const value = input[r];
  const prefixBefore = arr.slice(0, kept).join(', ');
  const ok = buggy ? (kept === 0 || value !== arr[kept]) : (kept === 0 || value !== arr[kept - 1]);

  const dupAccepted = buggy && kept > 0 && value === arr[kept - 1];
  let text = '';
  if (kept === 0) {
    text = `这是第一个数 value = ${value}。因为左边 \`kept == 0\` 成立，按 \`||\` 短路规则右边不再计算，不会访问下标 −1。条件成立，收下它。`;
  } else if (buggy && ok) {
    text = `错法拿 value = ${value} 和 nums[kept] = nums[${kept}] = ${arr[kept]} 比，两者不同就写入。但真正的上一个保留值是 nums[${kept - 1}] = ${arr[kept - 1]}。` + (dupAccepted ? `注意：它和上一个保留值其实相等，重复值被收进去了！` : '');
  } else if (buggy && !ok) {
    text = `错法拿 value = ${value} 和 nums[kept] = nums[${kept}] = ${arr[kept]} 比，两者相等就不写了。可 nums[${kept}] 是还没读到的旧数据，并不是上一个保留值 nums[${kept - 1}] = ${arr[kept - 1]}！`;
  } else if (ok) {
    text = `当前 value = ${value}，上一个保留的数是 nums[kept - 1] = nums[${kept - 1}] = ${arr[kept - 1]}。两者不同，可以开启新的一组。`;
  } else {
    text = `当前 value = ${value}，和上一个保留的 nums[${kept - 1}] = ${arr[kept - 1]} 相等，属于同一组。if 不成立，不写数组、不增加 kept。`;
  }

  const ptrs = [{ idx: i, label: `value=${value}`, pos: 'top', color: 'blue' }];
  ptrs.push({ idx: Math.min(kept, n - 1), label: `kept=${kept}`, pos: 'bottom', color: 'orange' });
  const arrView = arr.map((v, idx) => {
    const c = idx < kept ? { v: v, cls: 'answer' } : { v: v };
    if (kept > 0 && !buggy && idx === kept - 1) c.ring = 'green-dashed';
    if (kept < n && buggy && idx === kept) c.ring = 'orange-dashed';
    return c;
  });

  frames.push({
    array: arrView, arrayLabel: 'nums',
    pointers: ptrs,
    line: 9,
    vars: { value: value, kept: kept },
    caption: kept > 0 ? `前 ${kept} 格 [${prefixBefore}] 是已保留区，当前读到第 ${i} 格` : '第一格没有“上一个保留值”，直接用 kept == 0 放行',
    title: dupAccepted ? `错法出错：把重复值 ${value} 当成新数了` : (buggy
      ? (ok ? `错法判断通过：和 nums[${kept}] 比较` : `错法误拒：把新数 ${value} 跳过了`)
      : (ok ? `轮到 i = ${i}：是一个新数` : `轮到 i = ${i}：重复项，跳过`)),
    text: text,
    tone: dupAccepted || (buggy && !ok) ? 'warn' : 'info'
  });

  if (ok) {
    const writeIdx = kept;
    const oldVal = arr[writeIdx];
    arr[writeIdx] = value;
    kept++;
    const after = arr.slice(0, kept);
    frames.push({
      array: arr.map((v, idx) => idx < kept ? { v: v, cls: 'answer' } : v),
      pointers: kept < n ? [{ idx: kept, label: `kept=${kept}`, pos: 'bottom', color: 'orange' }] : [],
      lines: [10, 11],
      vars: { kept: kept },
      caption: `写入后前 ${kept} 格 = [${after.join(', ')}]`,
      title: `执行 nums[${writeIdx}] = ${value}，再 ++kept`,
      text: oldVal === value
        ? `nums[${writeIdx}] 本来就是 ${value}，写回同样的值再让 kept 加 1（变到 ${kept}）。`
        : `把 ${value} 写到下标 ${writeIdx}（覆盖旧值 ${oldVal}），然后 kept 从 ${kept - 1} 加 1 变成 ${kept}。`,
      tone: dupAccepted ? 'warn' : 'info'
    });
  }
}

const correctK = new Set(input).size;
const okFinal = kept === correctK && new Set(arr.slice(0, kept)).size === kept;
const displayArr = arr.map((v, idx) => idx < kept ? v : { v: v, cls: 'dim' });
frames.push({
  array: displayArr, arrayLabel: 'nums',
  boxes: [{ from: 0, to: kept - 1, color: okFinal ? 'green' : 'orange', style: 'solid', label: `前 ${kept} 格` }],
  line: 14,
  vars: { kept: kept },
  caption: `返回 kept = ${kept}；题目只检查前 ${kept} 格，后面的格子内容不影响判题`,
  title: okFinal ? `结束：返回 kept = ${kept}，答案正确` : `错法结果：返回 kept = ${kept}，但正确答案应为 ${correctK}`,
  text: okFinal
    ? `前 ${kept} 个元素依次是 [${arr.slice(0, kept).join(', ')}]，每个不同值恰好出现一次。时间 O(n)，只多用两个整数，额外空间 O(1)。`
    : `kept 停在了 ${kept}，但前 ${kept} 格是 [${arr.slice(0, kept).join(', ')}]，里面仍有相邻重复值。原因是拿待写入格 nums[kept] 去比，它可能刚被写过重复值或还是旧值。`,
  tone: okFinal ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const parts = text.split(/[\s,，、]+/).filter(Boolean);
if (!parts.length) throw new Error('请输入至少一个整数');
const nums = parts.map(s => {
  if (!/^-?\d+$/.test(s)) throw new Error(`“${s}” 不是整数`);
  return Number(s);
});
if (nums.length > 20) throw new Error('最多演示 20 个数，方便看清每一步');
return nums;
"""

SPEC = {
    "id": "26",
    "title": "力扣 26 双指针去重",
    "input_label": "选数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如: 1 1 3 3 5",
    "modes": [
        {"key": "main", "label": "与提交版一致", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：和 nums[kept] 比", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "示例1 [1,1,2]", "input": [1, 1, 2], "customText": "1 1 2"},
        {"label": "示例2 [0,0,1,1,1,2,2,3,3,4]", "input": [0, 0, 1, 1, 1, 2, 2, 3, 3, 4], "customText": "0 0 1 1 1 2 2 3 3 4"},
        {"label": "无重复 [1,2,3,4]", "input": [1, 2, 3, 4], "customText": "1 2 3 4"},
        {"label": "全相同 [5,5,5,5]", "input": [5, 5, 5, 5], "customText": "5 5 5 5"},
        {"label": "错法典型 [1,2,2]", "input": [1, 2, 2], "customText": "1 2 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
