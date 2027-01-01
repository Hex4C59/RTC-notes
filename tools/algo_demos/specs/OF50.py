# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF50.hpp 等价（拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
#include <string>
#include <unordered_map>
class Solution {
public:
    char firstUnique(const std::string& text) {
        std::unordered_map<char, int> count;
        for (char c : text) ++count[c];
        for (char c : text)
            if (count[c] == 1) return c;
        return '#';
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "正在扫描的字符 c"},
    {"type": "fill", "color": "orange", "text": "第 1 遍统计计数 / 第 2 遍判 freq==1"},
    {"type": "fill", "color": "green", "text": "第一个出现次数为 1 的答案字符"},
]

GENERATOR_JS = r"""
const s = input.text;
const chars = s.split('');
const count = {};
const order = [];
const frames = [];

const makeRows = (phase, idx, foundIdx) => {
  const rows = [
    {
      label: 'text',
      cells: chars.map((ch, i) => ({
        v: ch,
        cls: i === foundIdx ? 'answer' : (i === idx ? 'compare' : (phase === 2 && i < idx ? 'dim' : ''))
      })),
      pointers: idx >= 0 && idx < chars.length ? [{ idx, label: `i=${idx}`, pos: 'top', color: 'blue' }] : []
    },
    {
      label: 'count',
      cells: order.map(ch => ({
        v: `${ch}:${count[ch]}`,
        cls: (foundIdx >= 0 && chars[foundIdx] === ch) ? 'answer' : (phase === 2 && count[ch] === 1 ? 'active' : (count[ch] > 1 ? 'dim' : ''))
      }))
    }
  ];
  return rows;
};

frames.push({
  rows: makeRows(1, -1, -1),
  line: 6,
  vars: { phase: '准备第 1 遍', len: chars.length },
  caption: '哈希表 count 初始化为空，准备统计每个字符的出现次数',
  title: '两遍扫描法：第 1 遍统计频次',
  text: '为什么不能直接遍历 `unordered_map`？因为哈希表不保证按原字符串顺序存储，第 2 遍必须再按 **`text` 原顺序**找第一个 `count[c] == 1`。'
});

for (let i = 0; i < chars.length; i++) {
  const ch = chars[i];
  if (!(ch in count)) { count[ch] = 0; order.push(ch); }
  count[ch]++;
  frames.push({
    rows: makeRows(1, i, -1),
    line: 7,
    vars: { phase: '统计', i, c: ch, 'count[c]': count[ch] },
    caption: `++count['${ch}'] → ${count[ch]}`,
    title: `第 1 遍：记录 '${ch}'（累计 ${count[ch]} 次）`,
    text: `扫到 \`text[${i}] = '${ch}'\`，将其频次加 1。`
  });
}

for (let i = 0; i < chars.length; i++) {
  const ch = chars[i];
  if (count[ch] === 1) {
    frames.push({
      rows: makeRows(2, i, i),
      lines: [8, 9],
      vars: { phase: '查找', i, c: ch, 'count[c]': 1, ret: ch },
      caption: `第 2 遍：'${ch}' 频次恰好为 1，立即返回 '${ch}'`,
      title: `结束：找到第一个唯一字符 '${ch}'`,
      text: `按原顺序扫到下标 \`${i}\` 时首次遇到 \`count['${ch}'] == 1\`，立刻返回。时间 O(n)，空间 O(|Σ|)。`,
      tone: 'success'
    });
    return frames;
  } else {
    frames.push({
      rows: makeRows(2, i, -1),
      lines: [8, 9],
      vars: { phase: '查找', i, c: ch, 'count[c]': count[ch] },
      caption: `'${ch}' 频次为 ${count[ch]}（≠ 1），跳过`,
      title: `第 2 遍：跳过重复字符 '${ch}'`,
      text: `\`count['${ch}'] = ${count[ch]}\`，不符合条件，继续向后检查。`
    });
  }
}

frames.push({
  rows: makeRows(2, chars.length, -1),
  line: 10,
  vars: { result: '#' },
  caption: '没有任何只出现一次的字符，返回占位符 \'#\'',
  title: '结束：无唯一字符 → 返回 \'#\'',
  text: '所有字符均重复或字符串为空，按接口约定返回 `\'#\'`。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (s.length > 14) throw new Error('字符串长度最多 14 个字符');
return { text: s };
"""

SPEC = {
    "id": "OF50",
    "title": "OF50 第一个只出现一次的字符（哈希计数 + 原序复查）",
    "code": CODE,
    "input_label": "选字符串：",
    "custom_placeholder": "任意短字符串（最长 14），如：abaccdeff",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 abaccdeff → b", "input": {"text": "abaccdeff"}, "customText": "abaccdeff"},
        {"label": "靠后唯一 aabbc → c", "input": {"text": "aabbc"}, "customText": "aabbc"},
        {"label": "全重复 aabb → #", "input": {"text": "aabb"}, "customText": "aabb"},
        {"label": "空串边界 → #", "input": {"text": ""}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
