from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/283.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "value（本轮读到的数）"},
    {"type": "badge", "color": "orange", "text": "write（下一个非零要写到的位置）"},
    {"type": "fill", "color": "green", "text": "绿底格（已确定的非零前缀或补好的零）"},
]

GENERATOR_JS = r"""
const n = input.length;
const arr = input.slice();
let write = 0;
const frames = [];

const view = (writtenIdx) => arr.map((v, idx) => {
  if (idx < write && idx !== writtenIdx) return { v: v, cls: 'answer' };
  if (idx === writtenIdx) return { v: v, cls: 'answer' };
  return v;
});

frames.push({
  array: view(-1), arrayLabel: 'nums',
  pointers: [{ idx: 0, label: 'write=0', pos: 'bottom', color: 'orange' }],
  line: 7,
  vars: { write: write },
  caption: '第一阶段：把所有非零数按原顺序写到数组前面',
  title: '初始化 write = 0',
  text: '`write` 指向下一个非零数要放的位置。前 write 格始终保存已经搬好的非零数，它们的先后顺序不会被打乱。'
});

for (let i = 0; i < n; i++) {
  const value = input[i];
  if (value !== 0) {
    const writeIdx = write;
    arr[write] = value;
    write++;
    frames.push({
      array: view(writeIdx),
      pointers: write < n ? [{ idx: write, label: `write=${write}`, pos: 'bottom', color: 'orange' }] : [],
      boxes: [{ from: 0, to: write - 1, color: 'green', style: 'solid' }],
      lines: [9, 10, 11],
      vars: { value: value, write: write },
      caption: `非零数 ${value} 写到下标 ${writeIdx}，write 右移到 ${write}`,
      title: `value = ${value} ≠ 0：写入并 ++write`,
      text: `第 ${i} 格读到 ${value}。if (value != 0) 成立，执行 nums[${writeIdx}] = ${value}，然后 ++write 让下一个非零数写在 ${write}。`
    });
  } else {
    frames.push({
      array: view(-1),
      pointers: write < n ? [{ idx: write, label: `write=${write}`, pos: 'bottom', color: 'orange' }] : [],
      boxes: write > 0 ? [{ from: 0, to: write - 1, color: 'green', style: 'solid' }] : [],
      line: 9,
      vars: { value: 0, write: write },
      caption: `读到 0：不写、不移动 write，它后面会统一补零`,
      title: `第 ${i} 格是 0，跳过不写`,
      text: `if (value != 0) 为假。write 仍停在 ${write}，把 0 留在原地，等第一阶段结束后一起把 [${write}, ${n}) 全部写成 0。`
    });
  }
}

frames.push({
  array: view(-1),
  pointers: write < n ? [{ idx: write, label: `write=${write}`, pos: 'bottom', color: 'orange' }] : [],
  boxes: write < n ? [{ from: write, to: n - 1, color: 'orange', style: 'dashed', label: '待补零区' }] : [],
  line: 14,
  vars: { write: write },
  caption: write < n ? `前 ${write} 格非零数已就位，接下来把 [${write}, ${n}) 的格子填成 0` : '没有剩余格子需要补零',
  title: '第一阶段完成，进入补零循环',
  text: '前 write 格已经按原相对顺序放好所有非零数。接下来 while 循环从 write 一直写到数组末尾，把每一格都赋成 0。'
});

while (write < n) {
  const idx = write;
  arr[idx] = 0;
  write++;
  frames.push({
    array: view(idx),
    pointers: write < n ? [{ idx: write, label: `write=${write}`, pos: 'bottom', color: 'orange' }] : [],
    boxes: [],
    lines: [15, 16],
    vars: { write: write },
    caption: `nums[${idx}] = 0，write 前进到 ${write}`,
    title: `补零：nums[${idx}] = 0`,
    text: `write = ${idx} 小于长度 ${n}，循环条件成立。把下标 ${idx} 设为 0，再 ++write 变成 ${write}。`
  });
}

frames.push({
  array: arr.map(v => ({ v: v, cls: 'answer' })),
  pointers: [],
  boxes: [{ from: 0, to: n - 1, color: 'green', style: 'solid' }],
  lines: [],
  vars: { write: write },
  caption: `最终 nums = [${arr.join(', ')}]，非零数相对顺序保持不变`,
  title: '完成：所有 0 都移到了最后',
  text: `返回类型是 void，直接在原数组上改好即可。最终结果是 [${arr.join(', ')}]，非零数字的相对先后顺序与原来完全一致。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = text.split(/[\s,，]+/).filter(Boolean);
if (!parts.length) throw new Error('请输入至少一个整数');
const nums = parts.map(s => {
  if (!/^-?\d+$/.test(s)) throw new Error(`“${s}” 不是整数`);
  return Number(s);
});
if (nums.length > 20) throw new Error('最多演示 20 个数');
return nums;
"""

SPEC = {
    "id": "283",
    "title": "力扣 283 移动零",
    "input_label": "选数组：",
    "custom_placeholder": "自定义如: 0 1 0 3 12",
    "legend": LEGEND,
    "code": CODE,
    "cases": [
        {"label": "示例 [0,1,0,3,12]", "input": [0, 1, 0, 3, 12], "customText": "0 1 0 3 12"},
        {"label": "开头多个零 [0,0,1,3]", "input": [0, 0, 1, 3], "customText": "0 0 1 3"},
        {"label": "全是零 [0,0,0]", "input": [0, 0, 0], "customText": "0 0 0"},
        {"label": "没有零 [1,2,3]", "input": [1, 2, 3], "customText": "1 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
