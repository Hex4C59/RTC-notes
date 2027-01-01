from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR122.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "symbol（当前遍历字符）"},
    {"type": "fill", "color": "orange", "text": "命中分隔符 '.'"},
    {"type": "fill", "color": "green", "text": "已改写为空格（显示为 ␣）"},
]

GENERATOR_JS = r"""
const chars = Array.from(input.path);
const frames = [];

const makeCells = (cur, hitIdx) =>
  chars.map((ch, i) => {
    const show = ch === ' ' ? '␣' : ch;
    if (i === hitIdx) return { v: show, cls: 'compare' };
    if (ch === ' ' && i <= cur) return { v: '␣', cls: 'answer' };
    if (i === cur) return { v: show, cls: 'active' };
    if (i < cur) return { v: show, cls: 'dim' };
    return { v: show, cls: '' };
  });

if (!chars.length) {
  frames.push({
    array: [{ v: '∅', cls: 'placeholder' }],
    arrayLabel: 'path',
    line: 6,
    vars: { len: 0 },
    caption: '输入为空字符串，循环不执行',
    title: '边界：空字符串',
    text: '`path` 长度为 0，直接跳过 `for` 循环。'
  });
  frames.push({
    array: [{ v: '""', cls: 'answer' }],
    arrayLabel: 'return',
    line: 9,
    vars: { ret: '""' },
    caption: '原样返回空字符串',
    title: '结束：返回 ""',
    text: '时间 O(1)，空间 O(1)。',
    tone: 'success'
  });
  return frames;
}

frames.push({
  array: makeCells(-1, -1),
  arrayLabel: 'path',
  line: 6,
  vars: { len: chars.length, replaced: 0 },
  caption: `准备原地扫描 path（共 ${chars.length} 个字符），遇到 '.' 改写为空格`,
  title: '初始化：按引用遍历字符串',
  text: '参数 `path` 是值拷贝，循环里使用 `char& symbol` 引用每个字符位置，改写直接生效。'
});

let replaced = 0;
for (let i = 0; i < chars.length; i++) {
  if (chars[i] === '.') {
    frames.push({
      array: makeCells(i, i),
      arrayLabel: 'path',
      pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'orange' }],
      line: 7,
      vars: { i, symbol: "'.'", replaced },
      caption: `path[${i}] == '.'，准备替换为 ' '`,
      title: `命中 '.'（下标 ${i}）`,
      text: `满足 \`symbol == '.'\`，执行原地赋值 \`symbol = ' '\`。`
    });
    chars[i] = ' ';
    replaced++;
    frames.push({
      array: makeCells(i, -1),
      arrayLabel: 'path',
      pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'green' }],
      line: 7,
      vars: { i, symbol: "' '", replaced },
      caption: `已将 path[${i}] 改写为空格（␣），累计替换 ${replaced} 处`,
      title: `替换完成（共 ${replaced} 处）`,
      text: '等长替换不需要搬移后续字符，单个字符操作为 O(1)。'
    });
  } else {
    frames.push({
      array: makeCells(i, -1),
      arrayLabel: 'path',
      pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }],
      line: 6,
      vars: { i, symbol: `'${chars[i]}'`, replaced },
      caption: `path[${i}] = '${chars[i]}' 不是 '.'，保持不变`,
      title: `跳过 '${chars[i]}'（下标 ${i}）`,
      text: '非分隔符直接前进到下一个字符。'
    });
  }
}

frames.push({
  array: chars.map(ch => ({ v: ch === ' ' ? '␣' : ch, cls: ch === ' ' ? 'answer' : '' })),
  arrayLabel: 'return',
  line: 9,
  vars: { replaced, ret: `"${chars.join('')}"` },
  caption: `扫描结束，共替换 ${replaced} 个 '.'，返回结果`,
  title: '结束：返回加密后路径',
  text: `全程扫描一次，时间复杂度 O(n)，原地修改 \`path\` 副本，额外空间 O(1)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length > 16) throw new Error('请输入长度不超过 16 的字符串，如：a.aef.qerf.bb');
return { path: s };
"""

SPEC = {
    "id": "LCR122",
    "title": "LCR 122 路径加密（原地字符替换）",
    "code": CODE,
    "input_label": "选字符串：",
    "custom_placeholder": "输入路径（0~16 字符），如：a.aef.qerf.bb",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 a.aef.qerf.bb", "input": {"path": "a.aef.qerf.bb"}, "customText": "a.aef.qerf.bb"},
        {"label": "全是点 ...", "input": {"path": "..."}, "customText": "..."},
        {"label": "无点 abc", "input": {"path": "abc"}, "customText": "abc"},
        {"label": "空串 \"\"", "input": {"path": ""}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
