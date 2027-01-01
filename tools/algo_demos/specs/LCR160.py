from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR160.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "本轮插入的新数 num"},
    {"type": "fill", "color": "blue", "text": "lower 大顶堆堆顶（左半最大）"},
    {"type": "fill", "color": "green", "text": "upper 小顶堆堆顶（右半最小）"},
]

GENERATOR_JS = r"""
const stream = input.nums;
const lower = []; // 展示时保持升序，最右侧为 lower.top()
const upper = []; // 展示时保持升序，最左侧为 upper.top()
const frames = [];

const fmtMed = () => {
  if (!lower.length) return '无';
  if (lower.length > upper.length) return String(lower[lower.length - 1]);
  const avg = (lower[lower.length - 1] + upper[0]) / 2;
  return Number.isInteger(avg) ? String(avg) : avg.toFixed(1);
};

const makeRows = (stepIdx, highlightNum) => {
  const sRow = {
    label: '数据流',
    cells: stream.map((v, k) => ({
      v,
      cls: k === stepIdx ? 'compare' : (k < stepIdx ? 'dim' : ''),
    })),
    pointers: stepIdx >= 0 && stepIdx < stream.length
      ? [{ idx: stepIdx, label: `num=${stream[stepIdx]}`, pos: 'top', color: 'orange' }]
      : [],
    boxes: [],
  };
  const lRow = {
    label: 'lower',
    cells: lower.map((v, k) => ({
      v,
      hideIndex: true,
      cls: k === lower.length - 1 ? 'active' : '',
    })),
    pointers: lower.length
      ? [{ idx: lower.length - 1, label: 'top', pos: 'bottom', color: 'blue' }]
      : [],
    boxes: [],
  };
  const uRow = {
    label: 'upper',
    cells: upper.map((v, k) => ({
      v,
      hideIndex: true,
      cls: k === 0 ? 'answer' : '',
    })),
    pointers: upper.length
      ? [{ idx: 0, label: 'top', pos: 'bottom', color: 'green' }]
      : [],
    boxes: [],
  };
  return [sRow, lRow, uRow];
};

frames.push({
  rows: makeRows(-1),
  lines: [6, 7],
  vars: { lowerSize: 0, upperSize: 0 },
  caption: '维护不变量：lower 存较小一半（可多 1 个），upper 存较大一半',
  title: '初始化双堆：大顶堆 lower 与小顶堆 upper',
  text: '为便于观察堆顶，`lower` 和 `upper` 均按升序展示：`lower` 最右边是堆顶最大值，`upper` 最左边是堆顶最小值。实际程序只用优先队列读取堆顶。',
});

for (let i = 0; i < stream.length; i++) {
  const num = stream[i];
  const goLower = lower.length === 0 || num <= lower[lower.length - 1];
  const reason = lower.length === 0
    ? 'lower 为空，先放 lower'
    : (goLower ? `${num} <= lower.top()(${lower[lower.length - 1]})，放 lower` : `${num} > lower.top()(${lower[lower.length - 1]})，放 upper`);
  if (goLower) {
    lower.push(num);
    lower.sort((a, b) => a - b);
  } else {
    upper.push(num);
    upper.sort((a, b) => a - b);
  }

  frames.push({
    rows: makeRows(i),
    lines: goLower ? [12, 13] : [14, 15],
    vars: { num, lowerSize: lower.length, upperSize: upper.length },
    caption: reason,
    title: `addNum(${num})：先放入 ${goLower ? 'lower' : 'upper'}`,
    text: `${reason}。接下来检查两堆大小是否失衡。`,
  });

  if (lower.length > upper.length + 1) {
    const moved = lower.pop();
    upper.push(moved);
    upper.sort((a, b) => a - b);
    frames.push({
      rows: makeRows(i),
      lines: [16, 17, 18],
      vars: { moved, lowerSize: lower.length, upperSize: upper.length, 中位数: fmtMed() },
      caption: `lower 多出 2 个，将堆顶 ${moved} 移到 upper；当前中位数 = ${fmtMed()}`,
      title: `再平衡：把 lower.top()=${moved} 移到 upper`,
      text: `执行后 \`lower.size() = ${lower.length}\`、\`upper.size() = ${upper.length}\`，满足不变量。`,
    });
  } else if (upper.length > lower.length) {
    const moved = upper.shift();
    lower.push(moved);
    lower.sort((a, b) => a - b);
    frames.push({
      rows: makeRows(i),
      lines: [19, 20, 21],
      vars: { moved, lowerSize: lower.length, upperSize: upper.length, 中位数: fmtMed() },
      caption: `upper 比 lower 多，将堆顶 ${moved} 移到 lower；当前中位数 = ${fmtMed()}`,
      title: `再平衡：把 upper.top()=${moved} 移到 lower`,
      text: `执行后 \`lower.size() = ${lower.length}\`、\`upper.size() = ${upper.length}\`，满足不变量。`,
    });
  } else {
    frames.push({
      rows: makeRows(i),
      lines: lower.length > upper.length ? [25] : [26],
      vars: { lowerSize: lower.length, upperSize: upper.length, 中位数: fmtMed() },
      caption: `大小平衡，无需搬移；当前中位数 = ${fmtMed()}`,
      title: `findMedian() = ${fmtMed()}`,
      text: lower.length > upper.length
        ? `\`lower\` 多 1 个，直接返回 \`lower.top() = ${lower[lower.length - 1]}\`。`
        : `两堆一样大，返回 \`(${lower[lower.length - 1]} + ${upper[0]}) / 2.0 = ${fmtMed()}\`。`,
    });
  }
}

frames.push({
  rows: makeRows(stream.length),
  line: lower.length > upper.length ? 25 : 26,
  vars: { lowerSize: lower.length, upperSize: upper.length, 中位数: fmtMed() },
  caption: `全部 ${stream.length} 个数处理完毕，最终中位数 = ${fmtMed()}`,
  title: `结束：findMedian() 返回 ${fmtMed()}`,
  text: '每次 `addNum` 时间复杂度 O(log n)，`findMedian` 时间复杂度 O(1)。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!parts.length || parts.length > 8) {
  throw new Error('请输入 1~8 个整数，如：7 1 5 9 8');
}
const nums = parts.map(Number);
if (nums.some(x => !Number.isInteger(x))) {
  throw new Error('所有数据流元素必须是整数');
}
return { nums };
"""

SPEC = {
    "id": "LCR160",
    "title": "LCR 160 数据流中的中位数（大顶堆 + 小顶堆）",
    "code": CODE,
    "input_label": "选数据流：",
    "custom_placeholder": "空格分隔整数（1~8 个），如：7 1 5 9 8",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 [1,2,3] → 2", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "示例2 [2,3] → 2.5", "input": {"nums": [2, 3]}, "customText": "2 3"},
        {"label": "笔记手算 [7,1,5,9,8] → 7", "input": {"nums": [7, 1, 5, 9, 8]}, "customText": "7 1 5 9 8"},
        {"label": "负数与重复 [-3,5,-3,0] → -1.5", "input": {"nums": [-3, 5, -3, 0]}, "customText": "-3 5 -3 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
