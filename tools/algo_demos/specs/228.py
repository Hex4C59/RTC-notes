from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/228.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "static_cast<long long>(nums[last + 1]) - nums[last] == 1",
    "static_cast<long long>(nums[last + 1] - nums[last]) == 1"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "nums[last + 1] - nums[last]" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前正在延长的一段 [first, last]"},
    {"type": "fill", "color": "orange", "text": "橙底格：正要比较 nums[last+1] 与 nums[last]"},
    {"type": "fill", "color": "green", "text": "绿底格：已输出成段的结果区间，或相邻差恰好为 1"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前正在延长的一段 [first, last]"},
    {"type": "fill", "color": "rose", "text": "红底格：先算 int 减法发生 32 位溢出回绕，差值被算错的位置"},
    {"type": "fill", "color": "green", "text": "绿底格：已输出的段（严格递增输入下结果碰巧仍正确，但过程含未定义行为）"},
]

GENERATOR_JS = r"""
const nums = input.slice();
const n = nums.length;
const buggy = modeKey === 'buggy';
const result = [];
const diffCells = Array.from({ length: n }, (_, k) => k === 0 ? { v: '—', cls: 'placeholder' } : null);
const done = Array(n).fill(false);
const frames = [];

// 独立参考解：按相邻差是否等于 1 切分并格式化
const brute = [];
for (let i = 0; i < n; ) {
  let j = i;
  while (j + 1 < n && nums[j + 1] - nums[j] === 1) j++;
  brute.push(j > i ? `${nums[i]}->${nums[j]}` : `${nums[i]}`);
  i = j + 1;
}

const buildRows = (opt = {}) => {
  const { first, last, checkIdx } = opt;
  const boxes = [];
  if (first !== undefined && last !== undefined && first < n && last >= first && last < n) {
    boxes.push({ from: first, to: last, color: 'blue', style: 'dashed', label: '当前段' });
  }
  const numsRow = nums.map((v, k) => {
    let cls = '';
    if (k === checkIdx) cls = opt.overflowAtCheck ? 'warn' : 'compare';
    else if (done[k]) cls = 'answer';
    return { v, cls };
  });
  const pointers = [];
  if (opt.ptrLast !== undefined && opt.ptrLast < n) pointers.push({ idx: opt.ptrLast, label: 'last', pos: 'bottom', color: 'green' });
  if (checkIdx !== undefined && checkIdx < n) pointers.push({ idx: checkIdx, label: 'last+1', pos: 'top', color: 'orange' });
  return [
    { label: 'nums', cells: numsRow, pointers, boxes },
    { label: '相邻差', cells: diffCells.map(c => c || { v: '?', cls: 'placeholder' }), pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  vars: { n, first: 0 },
  lines: [9, 10],
  caption: `初始化：n = ${n}，first = 0，准备从第 0 格起扫描严格递增数组`,
  title: '汇总区间：只看相邻差是否恰好等于 1',
  text: 'nums 按升序排列。维护段首 first，只要 nums[last+1] - nums[last] == 1 就把 last 往后延长；差不为 1 就输出这一段并跳到 last + 1。',
  tone: 'info'
});

let first = 0;
while (first < n) {
  let last = first;
  frames.push({
    rows: buildRows({ first, last, ptrLast: last }),
    vars: { first, last, 当前段起点: nums[first] },
    lines: [11, 12],
    caption: `开启新的一段：first = ${first}，last = ${last}（当前值 ${nums[first]}）`,
    title: `从 nums[${first}] = ${nums[first]} 开始找连续段`,
    text: `内层循环会把所有「与前一格相邻差为 1」的位置并入本段，直到遇到断点或到达数组末尾。`,
    tone: 'info'
  });

  while (last + 1 < n) {
    const nextIdx = last + 1;
    const rawD = nums[nextIdx] - nums[last];
    // C++ 在 int 减法溢出时属于未定义行为；动画按主流 32 位回绕值展示中间量
    const intD = (rawD | 0);
    const overflowed = intD !== rawD;
    const usedD = buggy ? intD : rawD;
    const isOne = usedD === 1;
    diffCells[nextIdx] = {
      v: String(buggy ? intD : rawD),
      cls: overflowed ? 'warn' : (isOne ? 'answer' : '')
    };
    const diffNote = overflowed
      ? `注意：真实差为 ${rawD}，超出 int 范围，32 位回绕后得到 ${intD}（C++ 有符号溢出属于未定义行为，此处按回绕值展示）。`
      : `相邻差为 ${rawD}。`;
    frames.push({
      rows: buildRows({ first, last, checkIdx: nextIdx, overflowAtCheck: overflowed }),
      vars: { first, last, 比较位置: nextIdx, 真实差: rawD, 本模式采用差值: usedD },
      lines: isOne ? [13, 14, 15] : [13, 14],
      caption: `比较 nums[${nextIdx}]=${nums[nextIdx]} 与 nums[${last}]=${nums[last]}：${buggy ? `int 差 = ${usedD}` : `差 = ${usedD}`}，${isOne ? '等于 1，续接本段' : '不等于 1，在此切开'}`,
      title: isOne ? `差值可续接：把 last 延长到 ${nextIdx}` : `遇到断点：差值不为 1，本段停在 ${last}`,
      text: diffNote + (isOne
        ? '差恰好为 1，说明两数相邻，可以把 right 端点推进到 nextIdx 合并成一段。'
        : `差不是 1，说明中间断了，不能把下标 ${nextIdx} 并入当前段。`),
      tone: overflowed ? 'warn' : (isOne ? 'info' : 'info')
    });
    if (isOne) {
      last++;
    } else {
      break;
    }
  }

  const segment = String(nums[first]) + (last > first ? `->${nums[last]}` : '');
  for (let k = first; k <= last; k++) done[k] = true;
  result.push(segment);
  frames.push({
    rows: buildRows({ first, last, ptrLast: last }),
    vars: { first, last, 本段输出: segment },
    lines: last > first ? [17, 18, 19] : [17, 18, 19],
    caption: `段 [${first}, ${last}] 结束：last ${last > first ? '>' : '=='} first，格式化为 "${segment}" 加入 result`,
    title: last > first ? `输出区间段 "${segment}"` : `单点段不能写箭头，输出 "${segment}"`,
    text: last > first
      ? `本段跨了多个连续整数（下标 ${first} 到 ${last}），写成 起点->终点 形式。`
      : '段里只有第一个元素（last == first），题目要求只写单个数字字符串，不能写成 x->x。',
    tone: 'success'
  });

  first = last + 1;
  frames.push({
    rows: buildRows({ first: first < n ? first : undefined, last: first < n ? first : undefined }),
    vars: { first, n, 已完成段数: result.length },
    lines: [20],
    caption: `跳到下一个未覆盖位置：first = last + 1 = ${first}${first < n ? '，准备开新段' : '，已越过数组末尾'}`,
    title: `推进 first 到 ${first}`,
    text: first < n
      ? `下标 0 到 ${first - 1} 都已被前面输出的段覆盖，从下标 ${first} 继续找下一段。`
      : `first(${first}) >= n(${n})，外层 while (first < n) 条件不再成立，准备返回。`,
    tone: 'info'
  });
}

const gotJson = JSON.stringify(result);
const bruteJson = JSON.stringify(brute);
const same = gotJson === bruteJson;
const overflowCases = result.length >= 0 && nums.some((v, k) => k > 0 && Math.abs(nums[k] - nums[k - 1]) > 2147483647);
frames.push({
  rows: buildRows({}),
  vars: { 输出段数: result.length, 结果: gotJson },
  lines: [22],
  caption: `循环结束，返回 ${result.length} 段 · 答案JSON：${gotJson}`,
  title: buggy
    ? (same ? `错法本例返回 ${gotJson}（与正解碰巧一致，但减法过程可能溢出 UB）` : `错法返回 ${gotJson}`)
    : `返回 ${result.length} 个汇总字符串`,
  text: buggy
    ? `错法把 (long long) 放在了括号最外层：nums[last+1] - nums[last] 先在 32 位 int 内相减，超出范围时发生有符号整数溢出（C++ 标准下属于未定义行为），之后再转 long long 已经来不及。` +
      `不过在严格递增输入下，两数真实差落在 [1, 2^32-1] 内，模 2^32 后恰好等于 1 当且仅当真实差就是 1，所以 == 1 的判断结果与正解相同——「碰巧对」不等于写法正确，编译器优化或 UBSan 检查都可能出问题。` +
      (overflowCases ? '本例「相邻差」行里的红底格就是真实差超出 int 范围的位置。' : '')
    : `所有段互不重叠且相邻差都大于 1（断点处必须切开），已把连续整数完整压缩成区间字符串。`,
  tone: buggy && overflowCases ? 'warn' : (same ? 'success' : 'warn')
});

return frames;
"""

PARSE_JS = r"""
let arr;
if (text.trim() === '') {
  arr = [];
} else {
  arr = text.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
}
if (arr.some(x => !Number.isInteger(x))) throw new Error('请输入整数（空格分隔，空数组可直接留空）');
if (arr.length > 12) throw new Error('元素最多 12 个，便于看清区间切分');
if (arr.some(x => x < -2147483648 || x > 2147483647)) throw new Error('每个数需在 32 位 int 范围内');
for (let i = 1; i < arr.length; i++) if (arr[i] <= arr[i - 1]) throw new Error('按题意 nums 必须严格递增');
return arr;
"""

SPEC = {
    "id": "228",
    "title": "力扣 228 汇总区间（相邻差 1 续段）",
    "mode_label": "写法对比：",
    "input_label": "选有序数组：",
    "custom_placeholder": "自定义如 -2 -1 0 3 5 6（留空表示空数组）",
    "modes": [
        {"key": "main", "label": "与提交版一致：先转 long long 再相减", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：先 int 相减再转 long long", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 [-2,-1,0,3,5,6]（正错碰巧同）", "input": [-2, -1, 0, 3, 5, 6], "customText": "-2 -1 0 3 5 6"},
        {"label": "极值相减 [MIN,MAX]（int 差溢出但碰巧同）", "input": [-2147483648, 2147483647], "customText": "-2147483648 2147483647"},
        {"label": "差超 2^31 [-1e9,2e9]（红格看溢出回绕）", "input": [-1000000000, 2000000000], "customText": "-1000000000 2000000000"},
        {"label": "最大相邻 MAX-1,MAX（正错同）", "input": [2147483646, 2147483647], "customText": "2147483646 2147483647"},
        {"label": "空数组 []（正 []）", "input": [], "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
