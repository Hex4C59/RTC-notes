from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR120.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "index（当前检查下标）"},
    {"type": "badge", "color": "orange", "text": "id = documents[index]（目标槽位）"},
    {"type": "fill", "color": "green", "text": "已就位（documents[k] == k）"},
    {"type": "fill", "color": "rose", "text": "发现重复文件 id"},
]

GENERATOR_JS = r"""
const arr = input.docs.slice();
const n = arr.length;
const frames = [];

const makeCells = (idx, target, dupIdx) =>
  arr.map((v, k) => {
    if (k === dupIdx) return { v, cls: 'warn' };
    if (k === idx || k === target) return { v, cls: 'compare' };
    if (v === k) return { v, cls: 'answer' };
    return { v, cls: '' };
  });

frames.push({
  array: makeCells(-1, -1, -1),
  arrayLabel: 'docs',
  lines: [7, 8],
  vars: { n, index: 0 },
  caption: `值域 0..${n - 1}，尝试把每个编号 id 换回下标 id 处；目标格已有同值即找到副本`,
  title: '初始化：原地归位',
  text: '没有重复时，全部归位后每个格子都满足 `documents[k] == k`。交换前若发现目标格 `documents[id]` 已经是 `id`，就找到了重复编号。'
});

for (let index = 0; index < n; index++) {
  while (arr[index] !== index) {
    const id = arr[index];
    if (id < 0 || id >= n) {
      frames.push({
        array: makeCells(index, -1, index),
        arrayLabel: 'docs',
        pointers: [{ idx: index, label: `index=${index}`, pos: 'top', color: 'blue' }],
        line: 10,
        vars: { index, id, ret: -1 },
        caption: `编号 id=${id} 超出合法下标 [0, ${n - 1}]`,
        title: `输入越界：${id}`,
        text: '原题保证 `0 <= documents[i] <= n - 1`，否则不能直接用作数组下标。',
        tone: 'warn'
      });
      return frames;
    }
    if (arr[id] === id) {
      frames.push({
        array: makeCells(index, id, id),
        arrayLabel: 'docs',
        pointers: [
          { idx: index, label: `index=${index}`, pos: 'top', color: 'blue' },
          { idx: id, label: `id=${id}`, pos: 'bottom', color: 'orange' }
        ],
        line: 11,
        vars: { index, id, 'docs[id]': arr[id], ret: id },
        caption: `index=${index} 读到 ${id}，但 ${id} 号格已经是 ${id} → 找到重复编号 ${id}`,
        title: `结束：发现副本 ${id}`,
        text: `\`index=${index}\` 与 \`id=${id}\` 是两个不同位置，且两格的值都是 \`${id}\`，立即返回 \`${id}\`。`,
        tone: 'success'
      });
      return frames;
    }
    const oldVal = arr[id];
    frames.push({
      array: makeCells(index, id, -1),
      arrayLabel: 'docs',
      pointers: [
        { idx: index, label: `index=${index}`, pos: 'top', color: 'blue' },
        { idx: id, label: `id=${id}`, pos: 'bottom', color: 'orange' }
      ],
      line: 12,
      vars: { index, id, 'docs[index]': id, 'docs[id]': oldVal },
      caption: `目标格 ${id} 里是 ${oldVal}（不是 ${id}），交换 docs[${index}] 和 docs[${id}]`,
      title: `交换：把 ${id} 放回 ${id} 号格`,
      text: `交换后 \`${id}\` 永久就位；原位置换回的 \`${oldVal}\` 还没检查，因此保持 \`index=${index}\` 继续 \`while\`。`
    });
    arr[index] = oldVal;
    arr[id] = id;
    frames.push({
      array: makeCells(index, id, -1),
      arrayLabel: 'docs',
      pointers: [
        { idx: index, label: `index=${index}`, pos: 'top', color: 'blue' },
        { idx: id, label: `id=${id}`, pos: 'bottom', color: 'orange' }
      ],
      line: 9,
      vars: { index, 'docs[index]': arr[index], 'docs[id]': arr[id] },
      caption: `交换完成：${id} 已就位，当前格换成了 ${arr[index]}`,
      title: `继续检查 index=${index}`,
      text: `至少多了一个永久就位的位置，所以全程交换次数不超过 \`n\`。`
    });
  }
  frames.push({
    array: makeCells(index, -1, -1),
    arrayLabel: 'docs',
    pointers: [{ idx: index, label: `index=${index}`, pos: 'top', color: 'blue' }],
    line: 8,
    vars: { index, 'docs[index]': arr[index] },
    caption: `docs[${index}] == ${index} 已就位，index 右移`,
    title: `index=${index} 已就位`,
    text: `当前下标与编号相同，跳过 \`while\`，检查下一格。`
  });
}

frames.push({
  array: makeCells(-1, -1, -1),
  arrayLabel: 'docs',
  line: 15,
  vars: { ret: -1 },
  caption: '所有格子都满足 docs[k] == k，没有重复编号，返回 -1',
  title: '结束：无重复文件（-1）',
  text: '所有位置都已归位且未发生冲突，执行第 15 行返回 `-1`。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const arr = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.length > 10 || arr.some(x => !Number.isInteger(x) || x < 0 || x >= arr.length)) {
  throw new Error('请输入 1~10 个范围在 0~n-1 的整数，如：2 5 3 0 5 0');
}
return { docs: arr };
"""

SPEC = {
    "id": "LCR120",
    "title": "LCR 120 寻找文件副本（原地交换归位）",
    "code": CODE,
    "input_label": "选数组：",
    "custom_placeholder": "0~n-1 整数（1~10个），如：2 5 3 0 5 0",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 [2,5,3,0,5,0]", "input": {"docs": [2, 5, 3, 0, 5, 0]}, "customText": "2 5 3 0 5 0"},
        {"label": "手算 [3,0,1,2,2]", "input": {"docs": [3, 0, 1, 2, 2]}, "customText": "3 0 1 2 2"},
        {"label": "首部碰撞 [1,1,0]", "input": {"docs": [1, 1, 0]}, "customText": "1 1 0"},
        {"label": "无重复 [0,1,2,3] → -1", "input": {"docs": [0, 1, 2, 3]}, "customText": "0 1 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
