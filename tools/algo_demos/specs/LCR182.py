from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR182.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "前段 A：[0, target - 1]（移到末尾）"},
    {"type": "fill", "color": "green", "text": "后段 B：[target, n - 1]（放到开头）"},
]

GENERATOR_JS = r"""
const pwd = input.password;
const target = input.target;
const chars = pwd.split('');
const n = chars.length;
const partA = pwd.slice(0, target);
const partB = pwd.slice(target);
const frames = [];

const baseBoxes = () => [
  { from: 0, to: target - 1, color: 'orange', style: 'dashed', label: 'A（前段）' },
  { from: target, to: n - 1, color: 'green', style: 'dashed', label: 'B（后段）' }
];

frames.push({
  rows: [
    {
      label: 'password',
      cells: chars.map((ch, i) => ({ v: ch, cls: i < target ? 'compare' : 'answer' })),
      pointers: [{ idx: target, label: `target=${target}`, pos: 'top', color: 'blue' }],
      boxes: baseBoxes()
    },
    { label: 'result', cells: [] }
  ],
  lines: [6, 7],
  vars: { target, n, 'A段': `"${partA}"`, 'B段': `"${partB}"` },
  caption: `把原串按 target=${target} 切为 A=[0, ${target - 1}] 和 B=[${target}, ${n - 1}]`,
  title: '切分前后两段，预留 result 容量',
  text: `\`result.reserve(${n})\` 提前分配好空间，避免两次追加触发重新分配。两段各自内部顺序不变，只需按 **B 在前、A 在后** 拼接。`
});

frames.push({
  rows: [
    {
      label: 'password',
      cells: chars.map((ch, i) => ({ v: ch, cls: i < target ? 'dim' : 'answer' })),
      pointers: [{ idx: target, label: `start=${target}`, pos: 'top', color: 'green' }],
      boxes: [{ from: target, to: n - 1, color: 'green', style: 'solid', label: '复制 B' }]
    },
    {
      label: 'result',
      cells: partB.split('').map(ch => ({ v: ch, cls: 'answer' }))
    }
  ],
  line: 8,
  vars: { '追加起点': target, '追加内容': `"${partB}"`, result: `"${partB}"` },
  caption: `先追加后段 B：password[${target}..${n - 1}] = "${partB}"`,
  title: `追加后段 B："${partB}"`,
  text: `调用 \`result.append(password, ${target}, npos)\`，把从下标 \`${target}\` 到结尾的所有字符一次性追加到 \`result\`。`
});

frames.push({
  rows: [
    {
      label: 'password',
      cells: chars.map((ch, i) => ({ v: ch, cls: i < target ? 'compare' : 'dim' })),
      pointers: [{ idx: 0, label: 'start=0', pos: 'top', color: 'orange' }],
      boxes: [{ from: 0, to: target - 1, color: 'orange', style: 'solid', label: '复制 A' }]
    },
    {
      label: 'result',
      cells: (partB + partA).split('').map((ch, i) => ({ v: ch, cls: i < partB.length ? 'answer' : 'compare' }))
    }
  ],
  line: 9,
  vars: { '追加起点': 0, '追加长度': target, '追加内容': `"${partA}"`, result: `"${partB + partA}"` },
  caption: `再追加前段 A：password[0..${target - 1}] = "${partA}"`,
  title: `追加前段 A："${partA}"`,
  text: `调用 \`result.append(password, 0, ${target})\`，把前 \`${target}\` 个字符原样接在 \`result\` 末尾。`
});

frames.push({
  rows: [
    {
      label: 'result',
      cells: (partB + partA).split('').map((ch, i) => ({ v: ch, cls: i < partB.length ? 'answer' : 'compare' })),
      boxes: [
        { from: 0, to: partB.length - 1, color: 'green', style: 'solid', label: 'B' },
        { from: partB.length, to: n - 1, color: 'orange', style: 'solid', label: 'A' }
      ]
    }
  ],
  line: 10,
  vars: { '返回': `"${partB + partA}"` },
  caption: `返回 "${partB + partA}"（时间 O(n)，空间 O(n)）`,
  title: `结束：新口令是 "${partB + partA}"`,
  text: `每个字符只被复制一次，比每次左移 1 格重复 \`target\` 次的 O(n×target) 做法高效得多。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：target | password，如：4 | s3cur1tyC0d3');
const target = Number(parts[0].trim());
const pwd = parts[1].trim();
if (!pwd || pwd.length < 2 || pwd.length > 20) throw new Error('password 长度需在 2~20 之间');
if (!Number.isInteger(target) || target < 1 || target >= pwd.length) {
  throw new Error(`target 需满足 1 <= target < ${pwd.length}`);
}
return { target, password: pwd };
"""

SPEC = {
    "id": "LCR182",
    "title": "LCR 182 动态口令（双段拼接）",
    "code": CODE,
    "input_label": "选口令：",
    "custom_placeholder": "target | password，如：4 | s3cur1tyC0d3",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 (4 | s3cur1tyC0d3)", "input": {"target": 4, "password": "s3cur1tyC0d3"}, "customText": "4 | s3cur1tyC0d3"},
        {"label": "示例 2 (6 | lrloseumgh)", "input": {"target": 6, "password": "lrloseumgh"}, "customText": "6 | lrloseumgh"},
        {"label": "手算例 (3 | rtclab)", "input": {"target": 3, "password": "rtclab"}, "customText": "3 | rtclab"},
        {"label": "边界 (1 | ab)", "input": {"target": 1, "password": "ab"}, "customText": "1 | ab"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
