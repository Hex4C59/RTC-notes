from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/80.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "if (kept < 2 || value != nums[kept - 2])",
    "if (kept == 0 || nums[kept - 1] != value)"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "value（本轮从原数组读到的数）"},
    {"type": "badge", "color": "orange", "text": "kept（已保留份数 = 下一写入下标）"},
    {"type": "fill", "color": "green", "text": "前 kept 格：已保留的答案区"},
    {"type": "outline", "color": "green", "text": "绿虚线圈 = 用来比较的倒数第二格 nums[kept-2]"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "value（本轮从原数组读到的数）"},
    {"type": "badge", "color": "orange", "text": "kept（错法去重后的长度）"},
    {"type": "fill", "color": "green", "text": "前 kept 格：错法写入的结果区"},
    {"type": "outline", "color": "orange", "text": "橙虚线圈 = 错法拿来比较的最后一格 nums[kept-1]"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入至少一个排好序的整数，例如 1 1 1 2 2 3');
const nums = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length > 10) throw new Error('最多演示 10 个元素');
if (nums.some(v => !Number.isInteger(v) || v < -100 || v > 100)) throw new Error('元素需为 -100~100 的整数');
for (let i = 1; i < nums.length; i++) if (nums[i] < nums[i - 1]) throw new Error('本题要求输入按非降序排好序，请从小到大输入');
return { nums };
"""

GENERATOR_JS = r"""
const src = input.nums;
const n = src.length;
const arr = src.slice();
let kept = 0;
const buggy = modeKey === 'buggy';
const frames = [];

const prevIdx = () => buggy ? kept - 1 : kept - 2;
const condOf = (value) => buggy
  ? (kept === 0 || arr[kept - 1] !== value)
  : (kept < 2 || value !== arr[kept - 2]);

const buildRows = (rIdx, wroteIdx = -1) => {
  const cells = arr.map((v, i) => {
    let cls = i < kept ? 'answer' : '';
    if (wroteIdx >= 0 && i === wroteIdx) cls = 'answer';
    return { v, cls };
  });
  const ptrs = [];
  if (rIdx !== null && rIdx >= 0 && rIdx < n) ptrs.push({ idx: rIdx, label: `value=${src[rIdx]}`, pos: 'top', color: 'blue' });
  ptrs.push({ idx: kept, label: `kept=${kept}`, pos: 'bottom', color: 'orange' });
  if (kept > 0 && !buggy) {
    // kept==1 时比较条件因 kept<2 短路，不画比较圈
    if (kept >= 2 && rIdx !== null) cells[kept - 2].ring = 'green-dashed';
  } else if (kept > 0 && buggy && rIdx !== null) {
    cells[kept - 1].ring = 'orange-dashed';
  }
  const boxes = kept > 0 ? [{ from: 0, to: kept - 1, color: 'green', style: 'solid', label: `已留 ${kept}` }] : [];
  return [{ label: 'nums', cells, pointers: ptrs, boxes }];
};

frames.push({
  rows: buildRows(null),
  line: 7,
  vars: { kept: 0 },
  caption: `kept = 0：前 0 格为空，下一格要写到下标 0`,
  title: '初始化写入位置 kept = 0',
  text: `数组长度为 n = ${n}。本题允许每个值最多保留两份，提交版拿「已写好倒数第二格 nums[kept-2]」判断。` + (buggy ? '错法照搬第 26 题只留一份的判断 nums[kept-1]。' : '')
});

for (let r = 0; r < n; r++) {
  const value = arr[r];
  const ok = condOf(value);
  const cmpIdx = prevIdx();
  let text = '';
  if (buggy) {
    if (kept === 0) text = `错法 kept == 0 成立（短路，不读 nums[-1]），收下第一个数 ${value}。`;
    else if (ok) text = `错法把 ${value} 和最后一格 nums[${cmpIdx}] = ${arr[cmpIdx]} 比较，不同就写。但这里真正的规则是「同一值最多两份」，前 ${kept} 格为 [${arr.slice(0, kept).join(', ')}]。`;
    else text = `错法拿 ${value} 和最后一格 nums[${cmpIdx}] = ${arr[cmpIdx]} 比较，相等就不写——结果把合法的第 2 份也删掉了！已写好区只有 [${arr.slice(0, kept).join(', ')}]。`;
  } else {
    if (kept === 0) text = `kept = 0 < 2 成立（|| 短路，不读下标 -1），直接收下第一个数 ${value}。`;
    else if (kept === 1) text = `kept = 1 < 2 成立（|| 短路，不读下标 ${kept - 2}），第二个格子还没写满两份，直接收下 ${value}，允许和最后一个值相同。`;
    else if (ok) text = `kept = ${kept} ≥ 2，比较 value = ${value} 和倒数第二格 nums[${cmpIdx}] = ${arr[cmpIdx]}：两者不等，说明不是「同值连续第 3 份」，可以写入。`;
    else text = `kept = ${kept} ≥ 2，倒数第二格 nums[${cmpIdx}] = ${arr[cmpIdx]} 与 value = ${value} 相等，说明已保留区的最后两格已经都是 ${value}，这一份（第 3 份或更多）必须跳过。`;
  }

  frames.push({
    rows: buildRows(r),
    line: 9,
    vars: { value, kept, 比较格下标: kept < (buggy ? 1 : 2) ? '短路不读' : cmpIdx },
    caption: `value = nums[${r}] = ${value}，${buggy ? `比较 nums[kept-1]` : `kept<2 || value != nums[kept-2]`} → ${ok}`,
    title: ok ? (buggy ? `错法条件成立：准备写入 ${value}` : `条件成立：保留 ${value}`) : (buggy ? `错法误删：把第 2 份 ${value} 跳过了` : `跳过第 3 份及以上的 ${value}`),
    text,
    tone: (!ok && buggy && kept < 2 && arr.slice(0, kept).filter(x => x === value).length < 2) ? 'warn' : (buggy ? 'info' : 'info')
  });

  if (ok) {
    const wIdx = kept;
    const oldV = arr[wIdx];
    arr[wIdx] = value;
    kept++;
    const prefix = arr.slice(0, kept);
    const expectedPrefix = [];
    for (const x of src) if (expectedPrefix.filter(v => v === x).length < 2) expectedPrefix.push(x);
    const alreadyWrong = kept <= expectedPrefix.length && prefix.some((v, k) => v !== expectedPrefix[k]);
    frames.push({
      rows: buildRows(r, wIdx),
      lines: [10, 11],
      vars: { kept, 已写前缀: '[' + prefix.join(',') + ']' },
      caption: `nums[${wIdx}] = ${value}，kept 变为 ${kept}（前 ${kept} 格 = [${prefix.join(', ')}]）`,
      title: `写入下标 ${wIdx}：${value}` + (oldV !== value ? `（覆盖原值 ${oldV}）` : ''),
      text: `写入前 kept = ${kept - 1}，执行 nums[${wIdx}] = ${value} 后 kept 加 1 变成 ${kept}。` + (alreadyWrong && buggy ? `注意此时前 ${kept} 格 [${prefix.join(',')}] 与正确前缀 [${expectedPrefix.slice(0, kept).join(',')}] 已经不同。` : ''),
      tone: alreadyWrong && buggy ? 'warn' : 'info'
    });
  }
}

const expected = [];
for (const x of src) if (expected.filter(v => v === x).length < 2) expected.push(x);
const finalPrefix = arr.slice(0, kept);
const wrong = JSON.stringify(finalPrefix) !== JSON.stringify(expected) || kept !== expected.length;
const ansObj = { kept, prefix: finalPrefix };

frames.push({
  rows: [{
    label: 'nums',
    cells: arr.map((v, i) => ({ v, cls: i < kept ? (wrong && buggy ? 'warn' : 'answer') : 'dim' })),
    pointers: [{ idx: kept, label: `kept=${kept}`, pos: 'bottom', color: 'orange' }],
    boxes: kept > 0 ? [{ from: 0, to: kept - 1, color: wrong ? 'orange' : 'green', style: 'solid', label: `前 ${kept} 格` }] : []
  }],
  line: 14,
  vars: { kept, 正确答案kept: expected.length },
  caption: `返回 kept = ${kept}，前 ${kept} 格为 [${finalPrefix.join(', ')}]，下标 ${kept} 起的尾部不检查 · 答案JSON：${JSON.stringify(ansObj)}`,
  title: !buggy ? `返回 kept = ${kept}` : (wrong ? `错法返回 ${kept}，正确答案应为 ${expected.length}` : `错法碰巧返回正确结果 kept = ${kept}`),
  text: !buggy
    ? `每个值最多保留两份，前 ${kept} 格为 [${finalPrefix.join(', ')}]，与原数组相对顺序一致。时间 O(n)，额外空间 O(1)。`
    : (wrong
      ? `错法只保留每个值的一份，导致前 ${kept} 格为 [${finalPrefix.join(',')}]，而正确应为 [${expected.join(',')}]（kept=${expected.length}）。问题出在第 9 行比较了 nums[kept-1] 而不是 nums[kept-2]。`
      : `本例错法结果 [${finalPrefix.join(',')}] 与正确结果碰巧一致（数组里没有需要保留两份的值，或长度本就不触发差异）。想看分歧请点「错法典型 [1,1]」或「手算 [1,1,1,2,2,3]」。`),
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info')
});
return frames;
"""

SPEC = {
    "id": "80",
    "title": "力扣 80 删除有序数组中的重复项 II（每个值最多留两份）",
    "input_label": "选数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "非降序整数，如 1 1 1 2 3",
    "modes": [
        {"key": "main", "label": "与提交版一致（比 nums[kept-2]，最多两份）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：照 26 题比 nums[kept-1]（只留一份）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "手算 [1,1,1,2,2,3]（笔记例）", "input": {"nums": [1, 1, 1, 2, 2, 3]}, "customText": "1 1 1 2 2 3"},
        {"label": "错法典型 [1,1]", "input": {"nums": [1, 1]}, "customText": "1 1"},
        {"label": "负数三连同值 [-1,-1,-1]", "input": {"nums": [-1, -1, -1]}, "customText": "-1 -1 -1"},
        {"label": "多次缩短 [1,2,2,2,3,3,3]", "input": {"nums": [1, 2, 2, 2, 3, 3, 3]}, "customText": "1 2 2 2 3 3 3"},
        {"label": "只有一项 [0]（碰巧一致）", "input": {"nums": [0]}, "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
