from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/58.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "end / start（右边界和左边界位置）"},
    {"type": "fill", "color": "green", "text": "[start, end)（已圈出的字母）"},
    {"type": "fill", "color": "orange", "text": "橙底格 s[... - 1]（本轮正在检查的字符）"},
]

GENERATOR_JS = r"""
const s = String(input);
const n = s.length;
const cellsBase = () => s.split('').map(ch => ({ v: ch, cls: '' }));
const wordOf = (a, b) => s.slice(a, b);

let end = n;
const frames = [];

frames.push({
  array: cellsBase(), arrayLabel: 's',
  pointers: [{ idx: end, label: `end=${end}`, pos: 'top', color: 'blue' }],
  line: 7,
  vars: { end: end },
  caption: `s 长度是 ${n}，合法下标是 0~${n - 1}；下标 ${n} 是右开边界位置`,
  title: `end 先取字符串长度 ${n}`,
  text: '`end` 是单词右边的开边界（不包含 end 这一格本身）。所以判断字符时要看 `s[end - 1]`，它才是紧挨在 end 左边的那一格。'
});

while (end > 0 && s[end - 1] === ' ') {
  const oldEnd = end;
  const checkedIdx = end - 1;
  end--;
  const arr = cellsBase();
  arr[checkedIdx].cls = 'dim';
  frames.push({
    array: arr, arrayLabel: 's',
    pointers: [{ idx: end, label: `end=${end}`, pos: 'top', color: 'blue' }],
    lines: [8, 9],
    vars: { end: end },
    caption: `s[${checkedIdx}] 是空格 → end 从 ${oldEnd} 减到 ${end}，继续检查它左边的格子`,
    title: `s[end - 1] = s[${checkedIdx}] 是空格，--end`,
    text: `当前 end=${oldEnd}，所以检查 s[end - 1] = s[${checkedIdx}]，里面是空格 ' '。执行 --end 后 end=${end}，下一次要看 s[${end - 1}]。`
  });
}

if (end === 0) {
  frames.push({
    array: cellsBase(), arrayLabel: 's',
    pointers: [{ idx: 0, label: 'end=0', pos: 'top', color: 'blue' }],
    line: 8,
    vars: { end: 0 },
    caption: 'end 已经为 0，左边 > 0 条件不成立',
    title: '第一段循环结束：end = 0',
    text: '`end > 0` 为假时右边 `s[end - 1]` 不会再执行（短路保护），因此不会读到 s[−1]。'
  });
} else {
  const stopIdx = end - 1;
  frames.push({
    array: cellsBase(), arrayLabel: 's',
    pointers: [{ idx: end, label: `end=${end}`, pos: 'top', color: 'blue' }],
    line: 8,
    vars: { end: end },
    caption: `s[${stopIdx}] 是字母 ${s[stopIdx]}，不是空格，第一段循环停下`,
    title: `遇到非空格字符，end 固定在 ${end}`,
    text: `现在 s[end - 1] = s[${stopIdx}] = '${s[stopIdx]}'，条件 s[end - 1] == ' ' 为假。end 左边紧挨的最后一个非空字符已找到，右边界 end=${end} 之后不再改变。`
  });
}

let start = end;
frames.push({
  array: cellsBase(), arrayLabel: 's',
  pointers: [
    { idx: start, label: `start=${start}`, pos: 'top', color: 'blue' },
    { idx: end, label: `end=${end}`, pos: 'bottom', color: 'green' }
  ],
  line: 11,
  vars: { start: start, end: end },
  caption: `start 和 end 暂时重合在 ${end}，区间 [${start}, ${end}) 还是空的`,
  title: `复制右边界：int start = ${end}`,
  text: '`start` 从 end 出发向左走，每遇到一个非空格字符就把它纳入左边界。`start` 本身指向区间左边第一格，判断时读 `s[start - 1]`。'
});

while (start > 0 && s[start - 1] !== ' ') {
  const oldStart = start;
  const checkIdx = start - 1;
  start--;
  const arr = cellsBase();
  for (let k = start; k < end; k++) arr[k].cls = 'answer';
  arr[checkIdx].cls = 'compare';
  frames.push({
    array: arr, arrayLabel: 's',
    pointers: [
      { idx: start, label: `start=${start}`, pos: 'top', color: 'blue' },
      { idx: end, label: `end=${end}`, pos: 'bottom', color: 'green' }
    ],
    boxes: [{ from: start, to: end - 1, color: 'green', style: 'solid' }],
    lines: [12, 13],
    vars: { start: start, end: end, '已数到': end - start },
    caption: `s[${checkIdx}] = '${s[checkIdx]}' 是字母 → start 从 ${oldStart} 减到 ${start}，区间 [${start}, ${end}) 有 ${end - start} 格`,
    title: `左边还是字母 ${s[checkIdx]}：--start`,
    text: `检查 s[start - 1] = s[${checkIdx}] = '${s[checkIdx]}'，不是空格，条件成立，执行 --start。现在绿框 [${start}, ${end}) 圈住的就是已确认的 ${end - start} 个字母。`
  });
}

const arrStop = cellsBase();
for (let k = start; k < end; k++) arrStop[k].cls = 'answer';
let stopReason = '';
if (start === 0) {
  stopReason = 'start 已经到 0，`start > 0` 不成立，短路保护不会访问 s[−1]';
} else {
  arrStop[start - 1].cls = 'compare';
  stopReason = `s[start - 1] = s[${start - 1}] 是空格 ' '，左边已经没有属于这个单词的字母了`;
}
const word = wordOf(start, end);
frames.push({
  array: arrStop, arrayLabel: 's',
  pointers: [
    { idx: start, label: `start=${start}`, pos: 'top', color: 'blue' },
    { idx: end, label: `end=${end}`, pos: 'bottom', color: 'green' }
  ],
  boxes: end > start ? [{ from: start, to: end - 1, color: 'green', style: 'solid', label: `[${start}, ${end})` }] : [],
  line: 12,
  vars: { start: start, end: end },
  caption: `区间 [${start}, ${end})：左闭右开，包含下标 ${start} 到 ${end - 1}`,
  title: '第二个循环停下：左边界已确定',
  text: stopReason + `。左边界 start=${start} 本身指向最后一个单词的第一个字母。`
});

const finalCells = cellsBase().map((c, idx) => idx >= start && idx < end ? Object.assign({}, c, { cls: 'answer' }) : Object.assign({}, c, { cls: 'dim' }));
frames.push({
  array: finalCells, arrayLabel: 's',
  pointers: [],
  boxes: end > start ? [{ from: start, to: end - 1, color: 'green', style: 'solid', label: '最后一个单词' }] : [],
  line: 15,
  vars: { end: end, start: start },
  caption: `end − start = ${end} − ${start} = ${end - start}（左闭右开区间长度直接相减，不用加 1）`,
  title: `返回 end - start = ${end - start}`,
  text: `最后一个完整单词是 "${word}"，落在区间 [${start}, ${end}) 内。左闭右开区间的格数就是 end − start = ${end} − ${start} = ${end - start}，所以返回 ${end - start}。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
if (!text.length) throw new Error('请输入字符串（可以包含空格）');
if (text.length > 24) throw new Error('最多演示 24 个字符，方便看清每一步');
if (/\n|\r/.test(text)) throw new Error('不支持换行，只演示单行字符串');
return text;
"""

SPEC = {
    "id": "58",
    "title": "力扣 58 最后一个单词的长度",
    "input_label": "选字符串：",
    "custom_placeholder": "自定义字符串（可含空格）",
    "legend": LEGEND,
    "code": CODE,
    "cases": [
        {"label": "Hello World", "input": "Hello World", "customText": "Hello World"},
        {"label": "示例2 首尾空格 moon", "input": " fly me to the moon ", "customText": " fly me to the moon "},
        {"label": "带尾空格 'luffy is on '", "input": "luffy is on ", "customText": "luffy is on "},
        {"label": "只有一个词", "input": "leetcode", "customText": "leetcode"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
