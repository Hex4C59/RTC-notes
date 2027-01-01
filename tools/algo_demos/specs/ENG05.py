from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/ENG05.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "小根堆当前保留的前 K 大候选"},
    {"type": "fill", "color": "orange", "text": "本轮刚入堆或刚比较的新元素"},
    {"type": "badge", "color": "blue", "text": "top（K 个里的最小值 / 淘汰门槛）"},
]

GENERATOR_JS = r"""
const k = input.k;
const stream = input.stream;
const heap = [];
const frames = [];

const sortAsc = arr => arr.slice().sort((a, b) => a - b);

frames.push({
  array: [],
  arrayLabel: 'minHeap',
  line: 10,
  vars: { k, size: 0 },
  caption: `目标：用大小至多为 ${k} 的小根堆动态维护流中最大的 ${k} 个数`,
  title: `创建实时 TopK（k=${k}）`,
  text: '为什么用**小根堆**而不是大根堆？因为我们只需要随时淘汰“当前前 K 大里**最小**的那一个”——小根堆堆顶正是这个淘汰门槛。'
});

for (let i = 0; i < stream.length; i++) {
  const val = stream[i];
  if (k === 0) {
    frames.push({
      array: [],
      arrayLabel: 'minHeap',
      line: 13,
      vars: { i, add: val, k: 0 },
      caption: 'k == 0，直接忽略所有输入',
      title: `add(${val}) → 忽略`,
      text: '第 13 行保护：`k == 0` 时直接 `return`，不会触发空堆 `top()`。'
    });
    continue;
  }
  if (heap.length < k) {
    heap.push(val);
    const view = sortAsc(heap);
    const idx = view.indexOf(val);
    frames.push({
      array: view.map((v, j) => ({ v, cls: j === idx ? 'compare' : 'answer' })),
      arrayLabel: 'minHeap',
      pointers: [{ idx: 0, label: `top=${view[0]}`, pos: 'top', color: 'blue' }],
      lines: [14, 15],
      vars: { i, add: val, size: heap.length, k },
      caption: `堆未满（${heap.length - 1} < ${k}），直接压入 ${val}；新门槛 top=${view[0]}`,
      title: `add(${val}) 直接入堆`,
      text: `当前候选不足 \`${k}\` 个，无需比较直接入堆，小根堆按升序展示，堆顶 \`${view[0]}\` 是当前门槛。`
    });
  } else {
    heap.sort((a, b) => a - b);
    const threshold = heap[0];
    if (val > threshold) {
      heap[0] = val;
      const view = sortAsc(heap);
      const idx = view.lastIndexOf(val);
      frames.push({
        array: view.map((v, j) => ({ v, cls: j === idx ? 'compare' : 'answer' })),
        arrayLabel: 'minHeap',
        pointers: [{ idx: 0, label: `top=${view[0]}`, pos: 'top', color: 'blue' }],
        lines: [16, 17, 18],
        vars: { i, add: val, evicted: threshold, newTop: view[0] },
        caption: `${val} > 门槛 ${threshold}：弹出 ${threshold}，压入 ${val}`,
        title: `add(${val}) 替换掉门槛 ${threshold}`,
        text: `新值 \`${val}\` 大于当前第 K 大候选 \`${threshold}\`，淘汰 \`${threshold}\` 后堆顶更新为 \`${view[0]}\`。`
      });
    } else {
      frames.push({
        array: heap.map((v, j) => ({ v, cls: j === 0 ? 'compare' : 'answer' })),
        arrayLabel: 'minHeap',
        pointers: [{ idx: 0, label: `top=${threshold}`, pos: 'top', color: 'blue' }],
        line: 16,
        vars: { i, add: val, top: threshold, kept: '不变' },
        caption: `${val} ≤ 门槛 ${threshold}：直接丢弃，堆保持不变`,
        title: `add(${val}) 未超过门槛，丢弃`,
        text: `\`${val}\` 无法进入前 \`${k}\` 大，既不弹出也不压入，时间复杂度 O(1)。`
      });
    }
  }
}

const finalView = sortAsc(heap);
frames.push({
  array: finalView.map(v => ({ v, cls: 'answer' })),
  arrayLabel: 'values',
  line: 29,
  vars: { k, result: `[${finalView.join(', ')}]` },
  caption: `values() 升序弹出结果：[${finalView.join(', ')}]`,
  title: `结束：当前 Top ${k} 为 [${finalView.join(', ')}]`,
  text: `处理完 ${stream.length} 个元素，仅占用 O(k) 空间、单次 \`add\` 最坏 O(log k)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按“k | 数据流”输入，如：3 | 4 1 9 2 7 9 3');
const k = Number(parts[0].trim());
if (!Number.isInteger(k) || k < 0 || k > 6) throw new Error('k 需为 0~6 的整数');
const stream = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!stream.length || stream.some(x => !Number.isInteger(x))) throw new Error('数据流需为整数列表');
if (stream.length > 14) throw new Error('数据流长度最多 14 个');
return { k, stream };
"""

SPEC = {
    "id": "ENG05",
    "title": "ENG05 实时 Top K（小根堆）",
    "code": CODE,
    "input_label": "选数据流：",
    "custom_placeholder": "k | 数据流，如：3 | 4 1 9 2 7 9 3",
    "legend": LEGEND,
    "cases": [
        {
            "label": "含重复值（k=3）",
            "input": {"k": 3, "stream": [4, 1, 9, 2, 7, 9, 3]},
            "customText": "3 | 4 1 9 2 7 9 3",
        },
        {
            "label": "递增持续淘汰（k=2）",
            "input": {"k": 2, "stream": [1, 3, 5, 7, 9]},
            "customText": "2 | 1 3 5 7 9",
        },
        {
            "label": "元素少于 k（k=4）",
            "input": {"k": 4, "stream": [8, 2]},
            "customText": "4 | 8 2",
        },
        {
            "label": "k=0 边界",
            "input": {"k": 0, "stream": [5, 10, 15]},
            "customText": "0 | 5 10 15",
        },
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
