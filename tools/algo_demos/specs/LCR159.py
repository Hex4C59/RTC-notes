from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR159.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "blue", "text": "当前递归区间 [first, last)"},
    {"type": "fill", "color": "orange", "text": "scan 当前检查的元素"},
    {"type": "fill", "color": "green", "text": "已确定属于前 cnt 小的元素"},
    {"type": "badge", "color": "purple", "text": "smaller（等于 pivot 段起点）"},
    {"type": "badge", "color": "rose", "text": "greater（大于 pivot 段起点）"},
]

GENERATOR_JS = r"""
const stock = input.stock.slice();
const cnt = input.cnt;
const n = stock.length;
const frames = [];

if (cnt === 0) {
  frames.push({
    array: stock.map(v => ({ v, cls: 'dim' })),
    arrayLabel: 'stock',
    line: 7,
    vars: { cnt: 0, n },
    caption: 'cnt == 0，不需要任何元素',
    title: '初始化：检查边界 cnt == 0',
    text: '第 7 行先处理 `cnt == 0` 的特殊情况，直接返回空数组 `{}`。',
  });
  frames.push({
    array: stock.map(v => ({ v, cls: 'dim' })),
    arrayLabel: 'stock',
    line: 7,
    vars: { cnt: 0, 结果: '[]' },
    caption: '直接返回空数组 []',
    title: '结束：返回 []',
    text: '无需对 `stock` 做任何划分或交换。',
    tone: 'success',
  });
  return frames;
}

let first = 0, last = n;
const makeCells = (scanIdx, f, l, smaller, greater, done) =>
  stock.map((v, k) => {
    if (done) return { v, cls: k < cnt ? 'answer' : 'dim' };
    if (k === scanIdx) return { v, cls: 'compare' };
    if (k < f || k >= l) return { v, cls: k < cnt && f >= cnt ? 'answer' : 'dim' };
    if (smaller !== null && k < smaller) return { v, cls: 'active' };
    if (greater !== null && k >= greater) return { v, cls: 'dim' };
    return { v, cls: '' };
  });

const makeBoxes = (f, l, pivotVal) => {
  const boxes = [];
  if (f < l && l - 1 < n) {
    boxes.push({ from: f, to: l - 1, color: 'blue', style: 'dashed', label: `pivot=${pivotVal}` });
  }
  return boxes;
};

frames.push({
  array: stock.slice(),
  arrayLabel: 'stock',
  boxes: n > 0 ? [{ from: 0, to: n - 1, color: 'blue', style: 'dashed', label: `[0,${n})` }] : [],
  lines: [8, 9],
  vars: { first, last, cnt },
  caption: `目标：让下标 [0, ${cnt}) 存放全数组最小的 ${cnt} 个数（顺序不限）`,
  title: `初始化区间 [${first}, ${last})，cnt = ${cnt}`,
  text: '采用三路快速选择：每次挑中点 `pivot`，把区间分成 `< pivot`、`== pivot`、`> pivot` 三段，只往切分点 `cnt` 所在的一侧继续。',
});

let guard = 0;
while (first < last && guard++ < 60) {
  const mid = first + Math.floor((last - first) / 2);
  const pivot = stock[mid];
  let smaller = first, scan = first, greater = last;

  frames.push({
    array: makeCells(mid, first, last, null, null, false),
    arrayLabel: 'stock',
    pointers: [
      { idx: mid, label: `pivot=${pivot}`, pos: 'top', color: 'orange' },
      { idx: first, label: `smaller=${smaller}`, pos: 'bottom', color: 'purple' },
    ],
    boxes: makeBoxes(first, last, pivot),
    lines: [11, 12, 13, 14],
    vars: { first, last, pivot, smaller, scan, greater, cnt },
    caption: `新轮次 [${first}, ${last})：选下标 ${mid} 的值 ${pivot} 作参照`,
    title: `选取 pivot = stock[${mid}] = ${pivot}`,
    text: `先复制 \`pivot = ${pivot}\` 避免后续交换覆盖它。初始化 \`smaller=${smaller}\`、\`scan=${scan}\`、\`greater=${greater}\`。`,
  });

  while (scan < greater && guard++ < 200) {
    const cur = stock[scan];
    let actionLines, desc, detail;
    if (cur < pivot) {
      const sw = stock[smaller];
      stock[scan] = sw;
      stock[smaller] = cur;
      actionLines = [16, 17, 18, 19];
      desc = `${cur} < ${pivot}：与 smaller(${smaller}) 交换，smaller/scan 各 +1`;
      detail = `把较小值 \`${cur}\` 放入左段末尾，然后 \`++scan; ++smaller;\`。`;
      scan++;
      smaller++;
    } else if (cur > pivot) {
      greater--;
      const sw = stock[greater];
      stock[scan] = sw;
      stock[greater] = cur;
      actionLines = [20, 21, 22];
      desc = `${cur} > ${pivot}：先 --greater(${greater}) 再交换，scan 原地再看`;
      detail = `把较大值 \`${cur}\` 甩到右段开头；换回来的 \`${sw}\` 还没检查，所以 \`scan\` 不动。`;
    } else {
      actionLines = [23, 24];
      desc = `${cur} == ${pivot}：留在相等段，++scan`;
      detail = `等于参照值，无需交换，直接扩展相等段。`;
      scan++;
    }
    const ptrs = [];
    if (scan <= n) ptrs.push({ idx: scan, label: `scan=${scan}`, pos: 'top', color: 'orange' });
    if (smaller <= n) ptrs.push({ idx: smaller, label: `sm=${smaller}`, pos: 'bottom', color: 'purple' });
    if (greater <= n && greater !== smaller) ptrs.push({ idx: greater, label: `gt=${greater}`, pos: 'bottom', color: 'rose' });
    frames.push({
      array: makeCells(scan < greater ? scan : -1, first, last, smaller, greater, false),
      arrayLabel: 'stock',
      pointers: ptrs,
      boxes: makeBoxes(first, last, pivot),
      lines: actionLines,
      vars: { pivot, smaller, scan, greater, cnt },
      caption: desc,
      title: `划分：${desc.split('：')[0]}`,
      text: detail,
    });
  }

  if (cnt < smaller) {
    last = smaller;
    frames.push({
      array: makeCells(-1, first, last, null, null, false),
      arrayLabel: 'stock',
      boxes: makeBoxes(first, last, pivot),
      lines: [27, 28],
      vars: { cnt, smaller, greater, 新区间: `[${first},${last})` },
      caption: `cnt(${cnt}) < smaller(${smaller})，切分线在左段 → 令 last = ${smaller}`,
      title: `收缩到左段 [${first}, ${last})`,
      text: `小于 \`pivot\` 的元素已经超过 \`cnt\` 个，答案一定在 \`[${first}, ${last})\` 中。`,
    });
  } else if (cnt > greater) {
    first = greater;
    frames.push({
      array: makeCells(-1, first, last, null, null, false),
      arrayLabel: 'stock',
      boxes: makeBoxes(first, last, pivot),
      lines: [29, 30],
      vars: { cnt, smaller, greater, 新区间: `[${first},${last})` },
      caption: `cnt(${cnt}) > greater(${greater})，前两段已确定保留 → 令 first = ${greater}`,
      title: `收缩到右段 [${first}, ${last})`,
      text: `前 \`${greater}\` 个数都不大于 \`pivot\`，可以全部留下，只需在 \`[${first}, ${last})\` 继续补足剩下的 ${cnt - greater} 个。`,
    });
  } else {
    frames.push({
      array: makeCells(-1, first, last, smaller, greater, true),
      arrayLabel: 'stock',
      lines: [31, 32],
      vars: { cnt, smaller, greater },
      caption: `smaller(${smaller}) <= cnt(${cnt}) <= greater(${greater})，直接 break！`,
      title: `命中相等段 [${smaller}, ${greater}]，划分完成`,
      text: `切分线 \`cnt = ${cnt}\` 恰好落在等于 \`pivot\` 的段内或边界，前 \`${cnt}\` 格已经不大于后面的任意一格。`,
      tone: 'info',
    });
    break;
  }
}

const ans = stock.slice(0, cnt);
frames.push({
  array: makeCells(-1, 0, n, null, null, true),
  arrayLabel: 'stock',
  boxes: [{ from: 0, to: cnt - 1, color: 'green', style: 'solid', label: `前${cnt}小` }],
  line: 34,
  vars: { cnt, 返回: `[${ans.join(', ')}]` },
  caption: `返回前 ${cnt} 项：[${ans.join(', ')}]（顺序不限）`,
  title: `结束：返回 [${ans.join(', ')}]`,
  text: `平均时间复杂度 O(n)，额外空间 O(1)。`,
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：cnt | 数组，如：3 | 7 3 5 2 5 1');
const cnt = Number(parts[0].trim());
const stock = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!stock.length || stock.length > 10 || stock.some(x => !Number.isInteger(x))) {
  throw new Error('数组需为 1~10 个整数');
}
if (!Number.isInteger(cnt) || cnt < 0 || cnt > stock.length) {
  throw new Error(`cnt 需满足 0 <= cnt <= ${stock.length}`);
}
return { stock, cnt };
"""

SPEC = {
    "id": "LCR159",
    "title": "LCR 159 库存管理 III（三路快速选择 Top-K 小）",
    "code": CODE,
    "input_label": "选库存：",
    "custom_placeholder": "cnt | 整数数组（1~10 个），如：3 | 7 3 5 2 5 1",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 [2,5,7,4] cnt=1", "input": {"stock": [2, 5, 7, 4], "cnt": 1}, "customText": "1 | 2 5 7 4"},
        {"label": "示例2 [0,2,3,6] cnt=2", "input": {"stock": [0, 2, 3, 6], "cnt": 2}, "customText": "2 | 0 2 3 6"},
        {"label": "笔记手算 [7,3,5,2,5,1] cnt=3", "input": {"stock": [7, 3, 5, 2, 5, 1], "cnt": 3}, "customText": "3 | 7 3 5 2 5 1"},
        {"label": "边界 cnt=0 → []", "input": {"stock": [4, 1, 3], "cnt": 0}, "customText": "0 | 4 1 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
