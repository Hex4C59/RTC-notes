from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR157.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "counts 频次表（按键字典序排列，余量 > 0）"},
    {"type": "fill", "color": "orange", "text": "order（当前正在构造的排列前缀）"},
    {"type": "fill", "color": "green", "text": "answers（已收集的唯一排列）"},
]

GENERATOR_JS = r"""
const s = input.goods;
const counts = {};
for (const ch of s) counts[ch] = (counts[ch] || 0) + 1;
const keys = Object.keys(counts).sort();
const order = [];
const answers = [];
const frames = [];

const makeRows = (hiKey) => [
  {
    label: 'counts',
    cells: keys.map(k => ({ v: `${k}:${counts[k]}`, cls: k === hiKey ? 'active' : (counts[k] === 0 ? 'dim' : '') })),
    pointers: hiKey ? [{ idx: keys.indexOf(hiKey), label: '选', pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'order',
    cells: order.map(ch => ({ v: ch, cls: 'compare' })),
    pointers: []
  },
  {
    label: 'answers',
    cells: answers.map(w => ({ v: w, cls: 'answer' })),
    pointers: []
  }
];

frames.push({
  rows: makeRows(null),
  lines: [26, 27, 28, 31],
  vars: { goods: `"${s}"`, distinct: keys.length, left: s.length },
  caption: `先统计每种字符出现次数存入有序 map：${keys.map(k => `${k}:${counts[k]}`).join(' ')}`,
  title: `开始生成 "${s}" 的全部去重排列`,
  text: '同一层递归按**字符种类**遍历 `counts`（而不是按原字符串下标），天然不会选出重复分支，无需额外集合去重。'
});

function arrange(left) {
  if (left === 0) {
    const word = order.join('');
    answers.push(word);
    frames.push({
      rows: makeRows(null),
      line: 10,
      vars: { left: 0, emit: `"${word}"`, total: answers.length },
      caption: `left == 0，收集完整排列 "${word}"`,
      title: `收录排列 #${answers.length}："${word}"`,
      text: `当前共得到 \`${answers.length}\` 个互不相同的排列。`,
      tone: 'success'
    });
    return;
  }
  for (const k of keys) {
    if (counts[k] === 0) continue;
    counts[k]--;
    order.push(k);
    if (frames.length < 36) {
      frames.push({
        rows: makeRows(k),
        lines: [15, 16, 17],
        vars: { choose: k, remain: counts[k], order: `"${order.join('')}"`, left: left - 1 },
        caption: `选择 '${k}'（余量减为 ${counts[k]}），前缀变为 "${order.join('')}"`,
        title: `填入 '${k}' → "${order.join('')}"`,
        text: `继续递归填充剩余 \`${left - 1}\` 个位置。`
      });
    }
    arrange(left - 1);
    order.pop();
    counts[k]++;
  }
}

arrange(s.length);

frames.push({
  rows: makeRows(null),
  line: 32,
  vars: { total: answers.length, answers: answers.join(', ') },
  caption: `回溯完成，共 ${answers.length} 个不重复排列（按字典序输出）`,
  title: `结束：共 ${answers.length} 个排列`,
  text: `结果：\`[${answers.map(w => '"' + w + '"').join(', ')}]\`。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!s.length || s.length > 4) throw new Error('为控制演示帧数，请输入 1~4 个字符，如：aab 或 abc');
return { goods: s };
"""

SPEC = {
    "id": "LCR157",
    "title": "LCR157 套餐内商品的排列顺序（频次表回溯去重）",
    "code": CODE,
    "input_label": "选字符串：",
    "custom_placeholder": "1~4 个字符，如：aab / abc",
    "legend": LEGEND,
    "cases": [
        {"label": "含重复 \"aab\"（3 种）", "input": {"goods": "aab"}, "customText": "aab"},
        {"label": "全不同 \"abc\"（6 种）", "input": {"goods": "abc"}, "customText": "abc"},
        {"label": "全相同 \"aa\"（1 种）", "input": {"goods": "aa"}, "customText": "aa"},
        {"label": "单字符 \"z\"（1 种）", "input": {"goods": "z"}, "customText": "z"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
