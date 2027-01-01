# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF05.hpp 等价（拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
#include <string>
class Solution {
public:
    std::string replaceSpace(const std::string& text) {
        std::string out;
        for (char c : text) {
            if (c == ' ') out += "%20";
            else out += c;
        }
        return out;
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "i（正在读取的原字符）"},
    {"type": "fill", "color": "orange", "text": "本轮识别到空格，追加 %20"},
    {"type": "fill", "color": "green", "text": "已写入 out 的结果字符"},
]

GENERATOR_JS = r"""
const s = input.text;
const chars = s.split('');
const out = [];
const frames = [];

const makeRows = (idx, isSpace) => [
  {
    label: 'text',
    cells: chars.length ? chars.map((ch, i) => ({
      v: ch,
      cls: i === idx ? (isSpace ? 'compare' : 'active') : (i < idx ? 'dim' : '')
    })) : [],
    pointers: idx >= 0 && idx < chars.length ? [{ idx, label: `i=${idx}`, pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'out',
    cells: out.map((ch, i) => ({
      v: ch,
      cls: (isSpace && i >= out.length - 3) ? 'compare' : 'answer'
    }))
  }
];

frames.push({
  rows: makeRows(-1, false),
  line: 5,
  vars: { len: s.length, outLen: 0 },
  caption: `准备新建输出串 out，逐字符扫描 text（长度 ${s.length}）`,
  title: '初始化空输出字符串 out',
  text: '原串为 `const std::string&` 不可修改，按顺序扫描：普通字符原样追加，空格 `' + '` `' + '` 替换为 `%20`。'
});

for (let i = 0; i < chars.length; i++) {
  const ch = chars[i];
  if (ch === ' ') {
    out.push('%', '2', '0');
    frames.push({
      rows: makeRows(i, true),
      line: 7,
      vars: { i, c: '␣(空格)', out: out.join('') },
      caption: `text[${i}] 是空格，向 out 追加 3 个字符 "%20"`,
      title: `i=${i}：遇到空格 → 追加 "%20"`,
      text: `\`c == ' '\` 成立，执行 \`out += "%20"\`，输出长度增加 3（变为 \`${out.length}\`）。`
    });
  } else {
    out.push(ch);
    frames.push({
      rows: makeRows(i, false),
      line: 8,
      vars: { i, c: ch, out: out.join('') },
      caption: `text[${i}] = '${ch}' 非空格，直接追加`,
      title: `i=${i}：普通字符 '${ch}' 原样写入`,
      text: `\`c == ' '\` 不成立，把 \`'${ch}'\` 追加到 \`out\` 末尾。`
    });
  }
}

frames.push({
  rows: makeRows(chars.length, false),
  line: 10,
  vars: { origLen: chars.length, outLen: out.length, result: out.join('') },
  caption: `返回 "${out.join('')}"（长度 ${chars.length} → ${out.length}）`,
  title: `结束：替换完成`,
  text: `每个空格净增 2 个字符，总时间 O(n)、额外空间 O(n)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length > 16) throw new Error('字符串长度最多 16 个字符，方便逐格展示');
return { text: s };
"""

SPEC = {
    "id": "OF05",
    "title": "OF05 替换空格（逐字符构建输出串）",
    "code": CODE,
    "input_label": "选输入：",
    "custom_placeholder": "任意短字符串（可含空格，最长 16），如：a b c",
    "legend": LEGEND,
    "cases": [
        {"label": "经典示例 a b c", "input": {"text": "a b c"}, "customText": "a b c"},
        {"label": "首尾及连续空格", "input": {"text": "  hi "}, "customText": "  hi "},
        {"label": "无空格原样返回", "input": {"text": "rtc"}, "customText": "rtc"},
        {"label": "空字符串边界", "input": {"text": ""}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
