from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR169.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "第一遍统计 / 第二遍检查的字符"},
    {"type": "fill", "color": "green", "text": "第一个出现次数 == 1 的字符"},
    {"type": "fill", "color": "slate", "text": "已检查过但出现次数 > 1 的字符"},
]

GENERATOR_JS = r"""
const s = input.s;
const n = s.length;
const count = new Map();
const seenOrder = [];
const frames = [];

const makeCountRow = (focusCh, winCh) => ({
  label: 'count',
  cells: seenOrder.map(ch => ({
    v: `${ch}:${count.get(ch)}`,
    text: `${ch}:${count.get(ch)}`,
    hideIndex: true,
    cls: ch === winCh ? 'answer' : (ch === focusCh ? 'compare' : ''),
  })),
  pointers: [],
  boxes: [],
});

if (n === 0) {
  frames.push({
    rows: [
      { label: 'arr', cells: [], pointers: [], boxes: [] },
      makeCountRow(null, null),
    ],
    line: 7,
    vars: { len: 0 },
    caption: '空串没有任何字符，两个循环均跳过',
    title: '初始化：arr = ""',
    text: '定长计数数组 `count[26]` 初始化为全 0，但字符串为空。',
  });
  frames.push({
    rows: [
      { label: 'arr', cells: [], pointers: [], boxes: [] },
      makeCountRow(null, null),
    ],
    line: 14,
    vars: { 返回: "' '" },
    caption: "未找到只出现一次的字符，返回空格 ' '",
    title: "结束：返回 ' '",
    text: '第 14 行返回普通空格字符 `\' \'`。',
    tone: 'success',
  });
  return frames;
}

frames.push({
  rows: [
    { label: 'arr', cells: s.split('').map(ch => ({ v: ch })), pointers: [], boxes: [] },
    makeCountRow(null, null),
  ],
  line: 7,
  vars: { len: n },
  caption: '第一遍统计所有字母出现次数；第二遍按原顺序找第一个 count == 1',
  title: `初始化：arr = "${s}"`,
  text: '只存出现过的字符方便展示；C++ 实际使用固定 26 格的 `std::array<int, 26>`。',
});

for (let i = 0; i < n; i++) {
  const ch = s[i];
  if (!count.has(ch)) seenOrder.push(ch);
  count.set(ch, (count.get(ch) || 0) + 1);
  frames.push({
    rows: [
      {
        label: 'arr',
        cells: s.split('').map((c, k) => ({ v: c, cls: k === i ? 'compare' : (k < i ? 'dim' : '') })),
        pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'orange' }],
        boxes: [],
      },
      makeCountRow(ch, null),
    ],
    lines: [8, 9],
    vars: { 阶段: '第一遍计数', i, letter: `'${ch}'`, [`count['${ch}']`]: count.get(ch) },
    caption: `第一遍：count['${ch}'] 增加到 ${count.get(ch)}`,
    title: `计数 '${ch}' → ${count.get(ch)}`,
    text: `按 \`letter - 'a'\` 定位计数格并加 1。此时还不能提前返回，因为后面可能再出现相同的字符。`,
  });
}

for (let i = 0; i < n; i++) {
  const ch = s[i];
  const cnt = count.get(ch);
  if (cnt === 1) {
    frames.push({
      rows: [
        {
          label: 'arr',
          cells: s.split('').map((c, k) => ({ v: c, cls: k === i ? 'answer' : (k < i ? 'dim' : '') })),
          pointers: [{ idx: i, label: `ans='${ch}'`, pos: 'top', color: 'green' }],
          boxes: [],
        },
        makeCountRow(null, ch),
      ],
      lines: [11, 12],
      vars: { 阶段: '第二遍查找', i, letter: `'${ch}'`, [`count['${ch}']`]: 1, 返回: `'${ch}'` },
      caption: `第二遍：arr[${i}] = '${ch}' 出现次数恰好为 1，立即返回！`,
      title: `结束：第一个唯一字符是 '${ch}'`,
      text: `必须按**原字符串**顺序扫描，而不是按字母表顺序扫描。`,
      tone: 'success',
    });
    return frames;
  }
  frames.push({
    rows: [
      {
        label: 'arr',
        cells: s.split('').map((c, k) => ({ v: c, cls: k === i ? 'compare' : (k < i ? 'dim' : '') })),
        pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'orange' }],
        boxes: [],
      },
      makeCountRow(ch, null),
    ],
    lines: [11, 12],
    vars: { 阶段: '第二遍查找', i, letter: `'${ch}'`, [`count['${ch}']`]: cnt },
    caption: `第二遍：'${ch}' 出现了 ${cnt} 次（≠ 1），跳过`,
    title: `检查 '${ch}'：出现 ${cnt} 次，继续`,
    text: `\`count['${ch}'] = ${cnt} != 1\`，继续检查下一个字符。`,
  });
}

frames.push({
  rows: [
    { label: 'arr', cells: s.split('').map(c => ({ v: c, cls: 'dim' })), pointers: [], boxes: [] },
    makeCountRow(null, null),
  ],
  line: 14,
  vars: { 返回: "' '" },
  caption: "所有字符出现次数都大于 1，返回空格 ' '",
  title: "结束：不存在唯一字符，返回 ' '",
  text: '时间复杂度 O(n)，空间复杂度 O(1)（26 格定长数组）。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (s.length > 14) throw new Error('长度请不超过 14 个小写字母');
if (s && !/^[a-z]+$/.test(s)) throw new Error('题面限制只含小写英文字母 a-z');
return { s };
"""

SPEC = {
    "id": "LCR169",
    "title": "LCR 169 招式拆解 II（两遍扫描找首个唯一字符）",
    "code": CODE,
    "input_label": "选动作串：",
    "custom_placeholder": "小写字母串（0~14 位），如：bczbadc",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 abbccdeff → 'a'", "input": {"s": "abbccdeff"}, "customText": "abbccdeff"},
        {"label": "示例2 ccdd → ' '", "input": {"s": "ccdd"}, "customText": "ccdd"},
        {"label": "笔记手算 bczbadc → 'z'", "input": {"s": "bczbadc"}, "customText": "bczbadc"},
        {"label": "空串 \"\" → ' '", "input": {"s": ""}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
