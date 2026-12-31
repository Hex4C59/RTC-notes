from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/162.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("right = mid;", "right = mid - 1;", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底格：被一起检查的右邻 nums[mid+1]；蓝虚线框与 L/R 指针：闭区间 [left, right]"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮中点 nums[mid]，拿来和右边邻居 nums[mid+1] 比大小"},
    {"type": "fill", "color": "green", "text": "绿底格：循环收敛后返回的下标（合法峰，即严格大于左右两邻；边界外视为 -∞）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮中点 mid；蓝底格为其右邻 mid+1（先比较的相邻一对）"},
    {"type": "fill", "color": "rose", "text": "红底格：合法峰所在下标，却已被错法新区间排除（或末帧返回的下标本身不是峰）"},
    {"type": "fill", "color": "green", "text": "绿底格：末帧返回的下标且确实是合法峰（错法碰巧也找对）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const nums = input.slice();
const n = nums.length;
const frames = [];

const isPeak = (i) => i >= 0 && i < n && (i === 0 || nums[i] > nums[i - 1]) && (i === n - 1 || nums[i] > nums[i + 1]);
const peakIdxs = [];
for (let i = 0; i < n; i++) if (isPeak(i)) peakIdxs.push(i);

const fmtV = (v) => (v <= -1000000000 || v >= 1000000000) ? (v < 0 ? '-2.1e9' : '2.1e9') : String(v);

let noPeakInRange = false;
const makeRow = (left, right, mid, ansIdx, ansIsPeak) => {
  const cells = nums.map((v, i) => {
    let cls = (i < left || i > right) ? 'dim' : '';
    if (mid !== null && i === mid + 1) cls = 'active';
    if (mid !== null && i === mid) cls = 'compare';
    if (noPeakInRange && peakIdxs.includes(i)) cls = 'warn';
    if (ansIdx !== null && i === ansIdx) cls = ansIsPeak ? 'answer' : 'warn';
    return { v: fmtV(v), cls };
  });
  const ps = [];
  if (left >= 0 && left < n) ps.push({ idx: left, label: 'L', color: 'blue' });
  if (right >= 0 && right < n) ps.push({ idx: right, label: 'R', color: 'orange' });
  if (mid !== null) ps.push({ idx: mid, label: 'mid', color: 'purple' });
  return { label: '数组', cells, pointers: ps, boxes: left <= right ? [{ from: left, to: right, color: 'blue', style: 'dashed' }] : [] };
};

const exactVals = `数组精确值 [${nums.join(', ')}]；合法峰下标集合为 [${peakIdxs.join(', ')}]（峰需严格大于左右相邻元素，两端外侧视为无穷小）`;
const pushF = (opt) => {
  frames.push({
    rows: [makeRow(opt.left, opt.right, opt.mid ?? null, opt.ansIdx ?? null, !!opt.ansIsPeak)],
    vars: { left: opt.left, mid: opt.mid ?? '-', right: opt.right, 合法峰下标: '[' + peakIdxs.join(',') + ']' },
    lines: opt.lines,
    caption: opt.caption,
    title: opt.title,
    text: (opt.text ? opt.text + ' ' : '') + exactVals,
    tone: opt.tone || 'info',
  });
};

pushF({
  left: 0, right: n - 1, lines: [7, 8],
  caption: `闭区间初始为 [0, ${n - 1}]，只需要返回任意一个合法峰的下标（不保证全局最大），数组两端外侧视为无穷小`,
  title: '不排序也能二分：顺着「上坡方向」走，闭区间里保证留有一个峰',
  text: '比较相邻对 (nums[mid], nums[mid+1])：若 nums[mid] < nums[mid+1] 是在上坡，从 mid+1 继续往右走，要么遇到第一个下坡点（那就是峰），要么一直走到数组最右端（最右端外侧是 -∞，也是峰），所以 mid 左侧可全丢。若不在上坡（nums[mid] > nums[mid+1]，下坡或谷底右侧先不管），mid 本身可能是峰或峰在它左边，保留 mid。',
});

let left = 0, right = n - 1;
while (left < right) {
  const mid = left + Math.floor((right - left) / 2);
  const up = nums[mid] < nums[mid + 1];
  if (up) {
    left = mid + 1;
    pushF({
      left, right, mid, lines: [11, 12],
      vars: { mid, nums_mid: String(nums[mid]), nums_mid1: String(nums[mid + 1]), 方向: '上升，往右' },
      caption: `nums[${mid}](${fmtV(nums[mid])}) < nums[${mid + 1}](${fmtV(nums[mid + 1])}) 上坡 → 峰必在 mid 右侧方向 → left = mid + 1 = ${left}，闭区间 [${left}, ${right}]`,
      title: `相邻对上升：排除 mid=${mid} 及其左侧`,
      text: `从 ${fmtV(nums[mid])} 走向 ${fmtV(nums[mid + 1])} 是上坡。沿这个方向走到尽头（右端外侧视作 -∞），第一次由升转降的地方就是峰；因此下标 ${mid} 本身不需要再留作候选。`,
    });
  } else {
    right = buggy ? mid - 1 : mid;
    const remainPeak = peakIdxs.some(p => p >= left && p <= right);
    if (!remainPeak) noPeakInRange = true;
    pushF({
      left, right, mid, lines: [11, 13, 14], tone: !remainPeak ? 'warn' : 'info',
      vars: { mid, nums_mid: String(nums[mid]), nums_mid1: String(nums[mid + 1]), 方向: '非上升（右邻更小）', 新区间还含峰: remainPeak ? '含' : '不含任何峰！' },
      caption: buggy
        ? `nums[${mid}](${fmtV(nums[mid])}) ≥ nums[${mid + 1}](${fmtV(nums[mid + 1])})：正解保留 mid 写 right = mid = ${mid}；错法写 right = mid - 1 = ${right}${!remainPeak ? '，新区间 [left, right] 里已经一个合法峰都不剩（红格即被排除的峰）！' : ''}`
        : `nums[${mid}](${fmtV(nums[mid])}) ≥ nums[${mid + 1}](${fmtV(nums[mid + 1])})（右邻更小）→ mid 自身或其左侧有峰，闭区间保留 mid → right = mid = ${right}，区间 [${left}, ${right}]`,
      title: buggy
        ? (!remainPeak ? `错法写 right = mid - 1 = ${right}，把包含峰的区间整段切没了` : `错法写 right = mid - 1 = ${right}（本步区间内尚留有峰）`)
        : `右邻更小：保留中点 ${mid}，right 收到 mid`,
      text: buggy
        ? `闭区间 [left, right] 里 right 本来包含在候选内；错法额外减 1 把中点左边的格子也提前删掉。若恰好中点左邻就是峰而右段无解，这一步就会把峰直接杀掉（正解写 right = mid 只删 mid 右侧元素、保留 mid 本身）。`
        : `写 right = mid 只排除了 mid+1 及其右侧；mid 本身仍在 [${left}, ${right}] 内。代码用 < 直接比大小而不做减法，所以 -2147483648 与 2147483647 相减也不会溢出。`,
    });
  }
}

const ans = left;
const okAns = isPeak(ans);
pushF({
  left, right, ansIdx: ans, ansIsPeak: okAns, lines: [16], tone: okAns ? 'success' : 'warn',
  caption: `left(${left}) == right(${right})，第 16 行返回下标 left = ${ans}（值 ${fmtV(nums[ans])}），该下标${okAns ? '是合法峰' : '不是合法峰！'} · 答案JSON：${ans}`,
  title: okAns ? `返回下标 ${ans}，它确实是合法峰` : `错法返回下标 ${ans}，但它根本不是峰！`,
  text: okAns
    ? `nums[${ans}] = ${nums[ans]}${ans > 0 ? ` > 左邻 ${nums[ans - 1]}` : '（左外侧为 -∞）'}${ans < n - 1 ? ` > 右邻 ${nums[ans + 1]}` : '（右外侧为 -∞）'}。所有合法峰下标为 [${peakIdxs.join(', ')}]，正解任给一个即可。`
    : `返回下标 ${ans} 处值为 ${nums[ans]}，但它没有同时严格大于左右相邻值（合法峰在下标 [${peakIdxs.join(', ')}]，上方红格），不满足题意。`,
});

return frames;
"""

PARSE_JS = r"""
const t = text.trim();
if (!t) throw new Error('请输入数组整数，如 1 3 2');
const inner = t.replace(/^\[|\]$/g, '').trim();
const toks = inner.split(/[\s,，]+/).filter(Boolean);
if (toks.some(s => !/^[+-]?\d+$/.test(s))) throw new Error('元素需为十进制整数');
const nums = toks.map(Number);
if (nums.length < 1 || nums.length > 10) throw new Error('数组长度需为 1~10 个整数');
if (nums.some(x => !Number.isInteger(x) || x < -2147483648 || x > 2147483647)) throw new Error('元素需为 int32 范围内的整数（-2147483648 ~ 2147483647）');
for (let i = 1; i < nums.length; i++) {
  if (nums[i] === nums[i - 1]) throw new Error('第 162 题题面保证相邻元素不相等，请勿输入相邻重复值');
}
return nums;
"""

SPEC = {
    "id": "162",
    "title": "力扣 162 寻找峰值（闭区间与右邻比较方向）",
    "mode_label": "写法对比：",
    "input_label": "选数组：",
    "custom_placeholder": "自定义：空格分隔整数 1~10 个、相邻不相等（如 1 3 2 或 1 4 2 3 6 5）",
    "modes": [
        {"key": "main", "label": "与提交版一致：非上升写 right = mid 保留中点", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：下降分支写 right = mid - 1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记反例 [1,3,2]（正 1 错 0 非峰）", "input": [1, 3, 2], "customText": "1 3 2"},
        {"label": "笔记多峰 [1,4,2,3,6,5]（正 4 错 3 非峰）", "input": [1, 4, 2, 3, 6, 5], "customText": "1 4 2 3 6 5"},
        {"label": "int 极值 [INT_MIN,INT_MAX,INT_MIN]（正 1 错 0 非峰）", "input": [-2147483648, 2147483647, -2147483648], "customText": "-2147483648 2147483647 -2147483648"},
        {"label": "左端即峰 [2,1]（正 0 错碰巧 0）", "input": [2, 1], "customText": "2 1"},
        {"label": "右端即峰 [1,2,3]（正 2 错碰巧 2）", "input": [1, 2, 3], "customText": "1 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
