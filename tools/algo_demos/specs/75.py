from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/75.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "                std::swap(nums[scan], nums[end]);",
    "                std::swap(nums[scan], nums[end]); ++scan;"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "绿底 [0, zeros)：0 区（已就位）"},
    {"type": "fill", "color": "orange", "text": "橙/黄底 [zeros, scan)：1 区（已就位）"},
    {"type": "fill", "color": "slate", "text": "灰底 [end, n)：2 区（已就位）"},
    {"type": "badge", "color": "blue", "text": "scan（当前检查的格子）"},
    {"type": "badge", "color": "purple", "text": "end（未知区右端开边界）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "绿底：以为已是 0 的区域"},
    {"type": "badge", "color": "blue", "text": "scan（错法换 2 后也会前进）"},
    {"type": "badge", "color": "green", "text": "zeros（0 区右边界）"},
    {"type": "badge", "color": "purple", "text": "end（未知区右边界）"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入由 0、1、2 组成的数组，例如 2 0 2 1 1 0');
const nums = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 1 || nums.length > 8) throw new Error('请输入 1~8 个元素');
if (nums.some(v => v !== 0 && v !== 1 && v !== 2)) throw new Error('颜色只能用 0（红/第一色）、1、2 表示，请只输入 0、1、2');
return { nums };
"""

GENERATOR_JS = r"""
const orig = input.nums.slice();
const arr = orig.slice();
const n = arr.length;
const buggy = modeKey === 'buggy';
let zeros = 0, scan = 0, end = n;
const frames = [];

const brute = orig.slice().sort((a, b) => a - b);

const makeRows = (opt = {}) => {
  const cells = arr.map((v, i) => {
    let cls = '';
    if (i < zeros) cls = 'answer';
    else if (i < scan) cls = 'compare';
    else if (i >= end) cls = 'dim';
    if (opt.hl === i) cls = opt.hlCls || (cls ? cls + ' active' : 'active');
    return { v, cls };
  });
  const ptrs = [
    { idx: scan, label: `scan=${scan}`, pos: 'top', color: 'blue' }
  ];
  if (zeros !== scan) ptrs.push({ idx: zeros, label: `zeros=${zeros}`, pos: 'bottom', color: 'green' });
  else ptrs[0].label = `scan=${scan},z=${zeros}`;
  ptrs.push({ idx: end, label: `end=${end}`, pos: 'top', color: 'purple' });
  const boxes = [];
  if (scan < end) boxes.push({ from: scan, to: end - 1, color: 'blue', style: 'dashed', label: '未知区' });
  return [{ label: 'nums', cells, pointers: ptrs, boxes }];
};

const snapshotText = () => {
  const zPart = arr.slice(0, zeros).join(',');
  const oPart = arr.slice(zeros, scan).join(',');
  const uPart = arr.slice(scan, end).join(',');
  const tPart = arr.slice(end).join(',');
  return `0 区[${zPart || '空'}] 1 区[${oPart || '空'}] 未知区[${uPart || '空'}] 2 区[${tPart || '空'}]`;
};

frames.push({
  rows: makeRows(),
  lines: [7, 8, 9],
  vars: { zeros: 0, scan: 0, end: n },
  caption: `初始化 zeros=0, scan=0, end=n=${n}，整段数组都是未知区`,
  title: '荷兰国旗三色划分：维护三个边界',
  text: `颜色编码：0、1、2。四个区间约定：下标 [0, zeros) 全是 0，[zeros, scan) 全是 1，[scan, end) 是还没检查的未知区，[end, n) 全是 2。指针均严格照 C++ 变量值指向（end 是开区间右端，初始指向最后一个格子的后一格）。`,
  tone: 'info'
});

let guard = 0;
while (scan < end && guard++ < 40) {
  const cur = arr[scan];
  frames.push({
    rows: makeRows({ hl: scan }),
    line: cur === 0 ? 11 : 15,
    vars: { 'nums[scan]': cur, scan, zeros, end },
    caption: `检查 nums[scan] = nums[${scan}] = ${cur}，当前分区：${snapshotText()}`,
    title: `while (scan < end)：未知区还有元素，scan 指到值 ${cur}`,
    text: cur === 0
      ? `nums[${scan}] = 0，走第 11 行 if 分支：把 0 换到 zeros 位置，zeros 和 scan 都前进 1。`
      : (cur === 1
        ? `nums[${scan}] = 1，走第 15 行 else if 分支：1 本来就属于 1 区，只需 scan 前进 1。`
        : `nums[${scan}] = 2，走第 17 行 else 分支：先把 end 减 1，再把 2 与末尾未知格 nums[end] 交换——换到 scan 上的新值还没看过！`),
    tone: 'info'
  });

  if (cur === 0) {
    const a = arr[zeros], b = arr[scan];
    arr[zeros] = b; arr[scan] = a;
    zeros++; scan++;
    frames.push({
      rows: makeRows(),
      lines: [12, 13, 14],
      vars: { zeros, scan, end },
      caption: `交换 nums[zeros] 与 nums[scan] 后 zeros=${zeros}, scan=${scan}：${snapshotText()}`,
      title: `值 0 换进 0 区，zeros 和 scan 同步前进到 ${zeros} / ${scan}`,
      text: `交换下标 ${zeros - 1} 和原 scan（若原 zeros == scan 则是自己和自己交换）。0 已固定，继续看新的 scan 位置。`,
      tone: 'info'
    });
  } else if (cur === 1) {
    scan++;
    frames.push({
      rows: makeRows(),
      line: 16,
      vars: { zeros, scan, end },
      caption: `scan++ 变为 ${scan}，值 1 留在 1 区：${snapshotText()}`,
      title: `值 1 留在中间，scan 前进到 ${scan}`,
      text: `1 区区间是 [zeros, scan)，所以 scan 右移后这个 1 自然落入 1 区，不需要任何交换。`,
      tone: 'info'
    });
  } else {
    --end;
    const a = arr[scan], b = arr[end];
    arr[scan] = b; arr[end] = a;
    const scanBeforeExtra = scan;
    if (buggy) scan++;
    frames.push({
      rows: makeRows({ hl: buggy ? Math.min(scan, n - 1) : scan }),
      lines: buggy ? [18, 19] : [18, 19],
      vars: { scan, end, zeros },
      caption: buggy
        ? `错法：end 减到 ${end}，交换后多执行了 ++scan：scan 从 ${scanBeforeExtra} 变成 ${scan}（跳过了新来的值 ${arr[scan]}）`
        : `--end 到 ${end}，交换 nums[${scanBeforeExtra}] 与 nums[${end}] 后 scan 保持 ${scan} 不动，准备重看换来的值 ${arr[scan]}`,
      title: buggy ? `错法第 19 行：换完 2 后又多走了一步 ++scan！` : `2 换到末尾，scan 留在原地重看`,
      text: buggy
        ? `错法在 else 分支的 std::swap 后面加了 ++scan。下标 ${scanBeforeExtra} 刚换进来的新值是 ${arr[scan]}，错法直接跳过去不检查它。当前分区：${snapshotText()}。`
        : `下标 ${end} 原本的值是 ${b}，把它换到了 scan = ${scanBeforeExtra}，这个新换进来的值可能是 0 或 1，还没检查过，所以正确版绝不执行 scan++。当前分区：${snapshotText()}。`,
      tone: buggy ? 'warn' : 'info'
    });
  }
}

const out = arr.slice();
const wrong = JSON.stringify(out) !== JSON.stringify(brute);
frames.push({
  rows: [{
    label: 'nums',
    cells: out.map((v, i) => ({ v, cls: buggy && wrong ? (v === brute[i] ? 'dim' : 'warn') : 'answer' })),
    pointers: [],
    boxes: []
  }],
  line: 22,
  vars: { 结果: '[' + out.join(',') + ']', 正确排序: '[' + brute.join(',') + ']' },
  caption: `scan = ${scan} ≥ end = ${end}，循环结束，返回 void（原地排序结果 [${out.join(',')}]） · 答案JSON：${JSON.stringify(out)}`,
  title: !buggy ? `排序完成：[${out.join(',')}]` : (wrong ? `错法提前停住，结果 [${out.join(',')}] 未排好序` : `错法本例碰巧也排成了 [${out.join(',')}]`),
  text: !buggy
    ? `最终 [0, zeros) 全是 0，[zeros, scan) 全是 1，[end, n) 全是 2，且 scan == end，所有格子各归其位。只用 O(1) 额外空间、一趟 O(n) 扫描。`
    : (wrong
      ? `因为错法在换 2 后把 scan 也加了 1，导致 scan 提前追上了 end，未知区里的 0 或 1 再也没被检查。最终数组 [${out.join(',')}]，正确应为 [${brute.join(',')}]。`
      : `本例错法结果 [${out.join(',')}] 与正确结果碰巧一致（每次换 2 换来的值恰好不需要移动，或末尾全是 2 直接满足结束条件）。想看明显反例请点「错法典型 [1,2,0]」。`),
  tone: !buggy ? 'success' : (wrong ? 'warn' : 'info')
});
return frames;
"""

SPEC = {
    "id": "75",
    "title": "力扣 75 颜色分类（荷兰国旗三指针分区）",
    "input_label": "选数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "只用 0、1、2，如 2 0 2 1 1 0",
    "modes": [
        {"key": "main", "label": "与提交版一致（换 2 后 scan 不动）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：else 换 2 末尾多写 ++scan", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方示例 [2,0,2,1,1,0]", "input": {"nums": [2, 0, 2, 1, 1, 0]}, "customText": "2 0 2 1 1 0"},
        {"label": "笔记手算 [2,0,2,1,0]", "input": {"nums": [2, 0, 2, 1, 0]}, "customText": "2 0 2 1 0"},
        {"label": "错法典型 [1,2,0]（笔记点名）", "input": {"nums": [1, 2, 0]}, "customText": "1 2 0"},
        {"label": "错法反例 [2,2,0,1]", "input": {"nums": [2, 2, 0, 1]}, "customText": "2 2 0 1"},
        {"label": "只有一个 2 [2]", "input": {"nums": [2]}, "customText": "2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
