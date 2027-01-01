from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/912.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "当前堆顶与末尾交换 / 下沉节点"},
    {"type": "fill", "color": "green", "text": "已在末尾排好序的区域"},
    {"type": "dashed", "color": "blue", "text": "未排序的大根堆区间 [0, end)"},
]

GENERATOR_JS = r"""
const a = input.nums.slice();
const n = a.length;
const frames = [];

const siftDown = (root, size) => {
  while (2 * root + 1 < size) {
    let child = 2 * root + 1;
    if (child + 1 < size && a[child + 1] > a[child]) child++;
    if (a[root] >= a[child]) break;
    const t = a[root]; a[root] = a[child]; a[child] = t;
    root = child;
  }
};

frames.push({
  array: a.slice(),
  arrayLabel: 'nums',
  line: 26,
  vars: { n, phase: '建大根堆' },
  caption: `两阶段：① 从最后一个非叶节点 n/2-1=${Math.floor(n / 2) - 1} 倒序建大根堆 ② 逐个把堆顶换到末尾并下沉`,
  title: '堆排序（Heapsort）开始',
  text: '原地排序，最坏时间保证 **O(n log n)**、额外空间 **O(1)**。'
});

for (let root = Math.floor(n / 2) - 1; root >= 0; root--) {
  siftDown(root, n);
  frames.push({
    array: a.map((v, i) => ({ v, cls: i === root ? 'compare' : '' })),
    arrayLabel: 'nums',
    pointers: [{ idx: root, label: `root=${root}`, pos: 'top', color: 'blue' }],
    line: 27,
    vars: { phase: '建堆', root },
    caption: `对 root=${root} 执行 siftDown，当前堆顶最大值 = ${a[0]}`,
    title: `建堆：下沉节点 ${root}`,
    text: '从下向上把每个子树调整为大根堆，结束后 `nums[0]` 必为全局最大值。'
  });
}

for (let end = n - 1; end > 0; end--) {
  const maxVal = a[0];
  const t = a[0]; a[0] = a[end]; a[end] = t;
  siftDown(0, end);
  frames.push({
    array: a.map((v, i) => ({ v, cls: i >= end ? 'answer' : (i === 0 ? 'compare' : '') })),
    arrayLabel: 'nums',
    boxes: [
      { from: 0, to: end - 1, color: 'blue', style: 'dashed', label: '大根堆' },
      { from: end, to: n - 1, color: 'green', style: 'solid', label: '已排好' }
    ],
    lines: [30, 31],
    vars: { phase: '提取最大值', locked: maxVal, end },
    caption: `堆顶 ${maxVal} 换到下标 ${end} 并锁定；对 [0, ${end - 1}] 下沉恢复大根堆`,
    title: `固定最大值 ${maxVal} 到下标 ${end}`,
    text: `每轮把当前最大值放到有序区左端，堆大小减 1。`
  });
}

frames.push({
  array: a.map(v => ({ v, cls: 'answer' })),
  arrayLabel: 'nums',
  line: 33,
  vars: { sorted: `[${a.join(',')}]` },
  caption: `升序排序完成：[${a.join(', ')}]`,
  title: '结束：堆排序完成',
  text: '时间 O(n log n)，原地 O(1) 辅助空间。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!nums.length || nums.length > 8 || nums.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 1~8 个整数，如：5 2 3 1 4');
}
return { nums };
"""

SPEC = {
    "id": "912",
    "title": "力扣 912 排序数组（原地堆排序 Heapsort）",
    "code": CODE,
    "input_label": "选数组：",
    "custom_placeholder": "1~8 个整数，如：5 2 3 1 4",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 [5,2,3,1]", "input": {"nums": [5, 2, 3, 1]}, "customText": "5 2 3 1"},
        {"label": "含重复 [5,1,1,2,0,0]", "input": {"nums": [5, 1, 1, 2, 0, 0]}, "customText": "5 1 1 2 0 0"},
        {"label": "已逆序 [6,5,4,3,2,1]", "input": {"nums": [6, 5, 4, 3, 2, 1]}, "customText": "6 5 4 3 2 1"},
        {"label": "单元素边界 [7]", "input": {"nums": [7]}, "customText": "7"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
