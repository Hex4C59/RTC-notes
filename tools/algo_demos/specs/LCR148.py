from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR148.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "putIn（待入栈书序）"},
    {"type": "fill", "color": "orange", "text": "shelf（模拟栈，栈顶在右侧）"},
    {"type": "fill", "color": "green", "text": "takeOut 中已成功匹配出栈的书"},
]

GENERATOR_JS = r"""
const putIn = input.putIn.slice();
const takeOut = input.takeOut.slice();
const shelf = [];
let next = 0;
const frames = [];

const makeRows = (inIdx, hiShelf) => [
  {
    label: 'putIn',
    cells: putIn.map((v, i) => ({ v, cls: i < inIdx ? 'dim' : (i === inIdx ? 'active' : '') })),
    pointers: inIdx >= 0 && inIdx < putIn.length ? [{ idx: inIdx, label: '入栈', pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'shelf',
    cells: shelf.map((v, i) => ({ v, cls: i === hiShelf ? 'compare' : '' })),
    pointers: shelf.length ? [{ idx: shelf.length - 1, label: 'back', pos: 'top', color: 'orange' }] : []
  },
  {
    label: 'takeOut',
    cells: takeOut.map((v, i) => ({ v, cls: i < next ? 'answer' : '' })),
    pointers: next < takeOut.length ? [{ idx: next, label: `next=${next}`, pos: 'bottom', color: 'green' }] : []
  }
];

frames.push({
  rows: makeRows(putIn.length ? 0 : -1, -1),
  lines: [6, 7],
  vars: { next: 0, shelfSize: 0 },
  caption: '每本书依次入栈 shelf；只要栈顶等于 takeOut[next] 就立刻出栈',
  title: '初始化：空栈 shelf 与指针 next = 0',
  text: '所有元素各不相同，因此“只要栈顶匹配就立即弹出”是唯一且最优的贪心模拟。'
});

for (let i = 0; i < putIn.length; i++) {
  const book = putIn[i];
  shelf.push(book);
  frames.push({
    rows: makeRows(i, shelf.length - 1),
    line: 9,
    vars: { book, 'shelf.back()': book, 'takeOut[next]': next < takeOut.length ? takeOut[next] : '越界' },
    caption: `将书 ${book} 压入 shelf 栈顶`,
    title: `入栈：${book}`,
    text: `接下来检查 \`shelf.back() (${book})\` 是否等于 \`takeOut[${next}] (${takeOut[next]})\`。`
  });

  while (shelf.length && next < takeOut.length && shelf[shelf.length - 1] === takeOut[next]) {
    const popped = shelf.pop();
    const matchedIdx = next;
    next++;
    frames.push({
      rows: makeRows(i, shelf.length - 1),
      lines: [11, 12],
      vars: { pop: popped, matched: `takeOut[${matchedIdx}]`, next },
      caption: `栈顶 ${popped} == takeOut[${matchedIdx}]，立刻弹出并让 next → ${next}`,
      title: `出栈匹配：${popped}`,
      text: shelf.length
        ? `继续检查新栈顶 \`${shelf[shelf.length - 1]}\` 与 \`takeOut[${next}]\`。`
        : '`shelf` 暂空，退出内层 while，等待下一本入栈。'
    });
  }
}

const ok = shelf.length === 0;
frames.push({
  rows: makeRows(-1, -1),
  line: 15,
  vars: { 'shelf.empty()': ok ? 'true' : 'false', matched: `${next}/${takeOut.length}` },
  caption: ok ? '全部书都已按 takeOut 顺序弹出，返回 true' : `shelf 仍有 [${shelf.join(', ')}] 无法匹配 takeOut[${next}]=${takeOut[next]}，返回 false`,
  title: ok ? '结束：合法出栈序列' : '结束：非法出栈序列',
  text: ok ? '每本书入栈 1 次、出栈 1 次，时间 **O(n)**、空间 **O(n)**。' : '剩余元素被埋在栈底，无法满足后续取出顺序。',
  tone: ok ? 'success' : 'warn'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按“入栈序列 | 出栈序列”输入，如：6 7 8 9 10 11 | 9 11 10 8 7 6');
const parse = s => {
  const t = s.trim();
  if (!t) return [];
  const a = t.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (a.some(x => !Number.isInteger(x))) throw new Error('序列元素必须是整数');
  return a;
};
const putIn = parse(parts[0]);
const takeOut = parse(parts[1]);
if (putIn.length !== takeOut.length || putIn.length > 7) throw new Error('两个序列长度必须相同且 ≤ 7');
return { putIn, takeOut };
"""

SPEC = {
    "id": "LCR148",
    "title": "LCR148 验证图书取出顺序（栈模拟）",
    "code": CODE,
    "input_label": "选序列：",
    "custom_placeholder": "putIn | takeOut，如：1 2 3 4 5 | 4 5 3 2 1",
    "legend": LEGEND,
    "cases": [
        {"label": "合法 [1..5] | [4,5,3,2,1]", "input": {"putIn": [1, 2, 3, 4, 5], "takeOut": [4, 5, 3, 2, 1]}, "customText": "1 2 3 4 5 | 4 5 3 2 1"},
        {"label": "非法 [1..5] | [4,3,5,1,2]", "input": {"putIn": [1, 2, 3, 4, 5], "takeOut": [4, 3, 5, 1, 2]}, "customText": "1 2 3 4 5 | 4 3 5 1 2"},
        {"label": "单本 [1] | [1]", "input": {"putIn": [1], "takeOut": [1]}, "customText": "1 | 1"},
        {"label": "空序列 [] | []", "input": {"putIn": [], "takeOut": []}, "customText": " | "},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
