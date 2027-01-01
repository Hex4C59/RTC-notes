from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR164.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "当前参与 a+b vs b+a 比较的纸条"},
    {"type": "fill", "color": "green", "text": "已按拼接规则排好的前缀 / 最终结果"},
    {"type": "fill", "color": "blue", "text": "发生交换并向左前移"},
]

GENERATOR_JS = r"""
const password = input.nums;
const parts = password.map(String);
const n = parts.length;
const frames = [];

frames.push({
  rows: [{ label: 'parts', cells: parts.map(s => ({ v: s })), pointers: [], boxes: [] }],
  lines: [8, 9, 10],
  vars: { n, 比较规则: 'a+b < b+a' },
  caption: '先把每个整数转成字符串，准备按「a+b < b+a」的顺序排列',
  title: '转换为字符串数组 parts',
  text: 'C++ 实际调用 `std::sort`，为了逐步演示每次比较，这里用同样的 `a + b < b + a` 规则做相邻插入排序；交换方向和最终顺序完全一致。',
});

for (let i = 1; i < n; i++) {
  let j = i;
  while (j > 0) {
    const a = parts[j - 1];
    const b = parts[j];
    const ab = a + b;
    const ba = b + a;
    const needSwap = ba < ab;
    if (needSwap) {
      parts[j - 1] = b;
      parts[j] = a;
      frames.push({
        rows: [{
          label: 'parts',
          cells: parts.map((s, k) => ({
            v: s,
            cls: (k === j - 1 || k === j) ? 'active' : (k < i ? 'answer' : ''),
          })),
          pointers: [
            { idx: j - 1, label: `左="${b}"`, pos: 'top', color: 'blue' },
            { idx: j, label: `右="${a}"`, pos: 'bottom', color: 'orange' },
          ],
          boxes: [],
        }],
        lines: [11, 12],
        vars: { 'a+b': ab, 'b+a': ba, 判断: `"${ba}" < "${ab}"`, 动作: '交换' },
        caption: `"${ba}" < "${ab}"：把 "${b}" 移到 "${a}" 前面`,
        title: `比较 "${a}" 与 "${b}" → 交换`,
        text: `直接比数值容易出错（如 \`3\` 和 \`30\`），比拼接串 \`"${b}${a}" = "${ba}" < "${a}${b}" = "${ab}"\`，所以 \`"${b}"\` 应排在前面。`,
      });
      j--;
    } else {
      frames.push({
        rows: [{
          label: 'parts',
          cells: parts.map((s, k) => ({
            v: s,
            cls: (k === j - 1 || k === j) ? 'compare' : (k < i ? 'answer' : ''),
          })),
          pointers: [
            { idx: j - 1, label: `a="${a}"`, pos: 'top', color: 'orange' },
            { idx: j, label: `b="${b}"`, pos: 'bottom', color: 'green' },
          ],
          boxes: [],
        }],
        lines: [11, 12],
        vars: { 'a+b': ab, 'b+a': ba, 判断: `"${ba}" >= "${ab}"`, 动作: '不动' },
        caption: `"${ab}" <= "${ba}"，"${a}" 已在 "${b}" 前面，停止前移`,
        title: `比较 "${a}" 与 "${b}" → 顺序已正确`,
        text: `拼接比较 \`"${ab}" <= "${ba}"\`，\`"${b}"\` 留在下标 \`${j}\` 即可。`,
      });
      break;
    }
  }
}

const answer = parts.join('');
frames.push({
  rows: [
    { label: 'parts', cells: parts.map(s => ({ v: s, cls: 'answer' })), pointers: [], boxes: [] },
    { label: 'answer', cells: [{ v: `"${answer}"`, text: `"${answer}"`, hideIndex: true, cls: 'answer' }], pointers: [], boxes: [] },
  ],
  lines: [13, 14, 15, 16],
  vars: { 拼接结果: `"${answer}"` },
  caption: `按排好序的 parts 顺序拼接 → "${answer}"（保留前导 0）`,
  title: `结束：返回 "${answer}"`,
  text: '题面要求返回字符串且不去掉前导 0。`std::sort` 时间复杂度 O(n log n · L)（L 为单串平均长度）。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!parts.length || parts.length > 8) {
  throw new Error('请输入 1~8 个非负整数，如：0 3 30 34 5 9');
}
const nums = parts.map(Number);
if (nums.some(x => !Number.isInteger(x) || x < 0)) {
  throw new Error('所有元素必须是非负整数');
}
return { nums };
"""

SPEC = {
    "id": "LCR164",
    "title": "LCR 164 破解闯关密码（自定义拼接比较排序）",
    "code": CODE,
    "input_label": "选密码段：",
    "custom_placeholder": "空格分隔非负整数（1~8 个），如：0 3 30 34 5 9",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 [15,8,7] → 1578", "input": {"nums": [15, 8, 7]}, "customText": "15 8 7"},
        {"label": "示例2 [0,3,30,34,5,9]", "input": {"nums": [0, 3, 30, 34, 5, 9]}, "customText": "0 3 30 34 5 9"},
        {"label": "关键反例 [3,30] → 303", "input": {"nums": [3, 30]}, "customText": "3 30"},
        {"label": "全零 [0,0,0] → 000", "input": {"nums": [0, 0, 0]}, "customText": "0 0 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
