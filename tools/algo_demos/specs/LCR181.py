from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR181.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "orange", "text": "end（词尾后一格）"},
    {"type": "badge", "color": "blue", "text": "begin（词首）"},
    {"type": "fill", "color": "green", "text": "本次正序写入 result 的单词"},
    {"type": "fill", "color": "dim", "text": "已处理或已跳过的空格/字符"},
]

GENERATOR_JS = r"""
const msg = input.message;
const chars = msg.split('');
let end = chars.length;
let result = '';
const processed = new Array(chars.length).fill(false);
const frames = [];

const makeRows = (beginIdx, endIdx, wordBox, resultHiStart) => {
  const ptrs = [];
  if (endIdx >= 0 && endIdx <= chars.length) {
    ptrs.push({ idx: endIdx, label: `end=${endIdx}`, pos: 'top', color: 'orange' });
  }
  if (beginIdx >= 0 && beginIdx <= chars.length) {
    ptrs.push({ idx: beginIdx, label: `begin=${beginIdx}`, pos: 'bottom', color: 'blue' });
  }
  const boxes = wordBox ? [{ from: wordBox[0], to: wordBox[1], color: 'green', style: 'dashed', label: '当前词' }] : [];
  const resCells = result.split('').map((ch, i) => ({
    v: ch,
    cls: resultHiStart !== null && i >= resultHiStart ? 'answer' : ''
  }));
  return [
    {
      label: 'message',
      cells: chars.map((ch, i) => ({
        v: ch,
        cls: (wordBox && i >= wordBox[0] && i <= wordBox[1]) ? 'answer' : (processed[i] ? 'dim' : '')
      })),
      pointers: ptrs,
      boxes
    },
    { label: 'result', cells: resCells }
  ];
};

frames.push({
  rows: makeRows(-1, end, null, null),
  line: 7,
  vars: { end, len: chars.length, result: `"${result}"` },
  caption: `从末尾 end = ${end} 开始倒着找词，每个词内部仍按从左到右追加进 result`,
  title: `初始化 end = ${end}`,
  text: '采用左闭右开区间 `[begin, end)` 表示一个单词，词长恰好是 `end - begin`。'
});

while (end > 0) {
  const oldEnd = end;
  while (end > 0 && chars[end - 1] === ' ') {
    processed[end - 1] = true;
    end--;
  }
  if (end < oldEnd) {
    frames.push({
      rows: makeRows(-1, end, null, null),
      lines: [9, 10],
      vars: { end, '跳过空格数': oldEnd - end, result: `"${result}"` },
      caption: `跳过 ${oldEnd - end} 个空格，end 停在 ${end}`,
      title: `向左跳过空格 → end=${end}`,
      text: `连续跳过 \`message[${end}..${oldEnd - 1}]\` 的空格，直到前一个字符不是空格或到达开头。`
    });
  }
  if (end === 0) {
    frames.push({
      rows: makeRows(-1, 0, null, null),
      line: 11,
      vars: { end: 0, result: `"${result}"` },
      caption: 'end == 0，前面已无单词，break 退出循环',
      title: '到达字符串开头，结束找词',
      text: '剩余全为空格，跳出外层 `while` 循环。'
    });
    break;
  }
  let begin = end;
  while (begin > 0 && chars[begin - 1] !== ' ') begin--;
  const word = msg.slice(begin, end);
  frames.push({
    rows: makeRows(begin, end, [begin, end - 1], null),
    lines: [12, 13, 14],
    vars: { begin, end, word: `"${word}"`, '词长': end - begin },
    caption: `锁定单词 [${begin}, ${end}) = "${word}"，长度 ${end - begin}`,
    title: `找到单词 "${word}"`,
    text: `\`begin\` 向左停在 \`${begin}\`，\`message[${begin}..${end - 1}]\` 组成完整单词 \`"${word}"\`。`
  });

  const hiStart = result.length;
  if (result.length > 0) result += ' ';
  result += word;
  for (let i = begin; i < end; i++) processed[i] = true;
  frames.push({
    rows: makeRows(begin, end, [begin, end - 1], hiStart),
    lines: [15, 16, 17],
    vars: { result: `"${result}"`, nextEnd: begin },
    caption: `${hiStart > 0 ? '先补 1 个空格，再' : ''}正序追加 "${word}"，然后 end = begin = ${begin}`,
    title: `追加 "${word}" 到 result`,
    text: `如果 \`result\` 已有内容就先放一个空格，再把 \`"${word}"\` 正序接上，并把 \`end\` 移到 \`${begin}\`。`
  });
  end = begin;
}

frames.push({
  rows: makeRows(-1, -1, null, null),
  line: 19,
  vars: { result: `"${result}"` },
  caption: `返回 "${result}"（长度 ${result.length}）`,
  title: `结束：返回 "${result}"`,
  text: '没有前导/尾随空格，单词间严格只有一个空格，每个词内部顺序保持不变。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length > 24) throw new Error('为便于观察格子，请输入不超过 24 个字符的字符串');
return { message: s };
"""

SPEC = {
    "id": "LCR181",
    "title": "LCR 181 字符串中的单词反转（倒序扫描）",
    "code": CODE,
    "input_label": "选消息：",
    "custom_placeholder": "任意字符串（可含前后和多空格），如：  hello world!  ",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 the sky is blue", "input": {"message": "the sky is blue"}, "customText": "the sky is blue"},
        {"label": "示例 2 首尾空格", "input": {"message": "  hello world!  "}, "customText": "  hello world!  "},
        {"label": "示例 3 中间多空格", "input": {"message": "a good   example"}, "customText": "a good   example"},
        {"label": "边界 全空格", "input": {"message": "   "}, "customText": "   "},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
