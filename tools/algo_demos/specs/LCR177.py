from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR177.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前读取的元素"},
    {"type": "fill", "color": "green", "text": "分入 first 组（该标志位为 0）"},
    {"type": "fill", "color": "orange", "text": "分入 second 组（该标志位为 1）"},
]

GENERATOR_JS = r"""
const sockets = input.sockets.slice();
const toBin = v => {
  const u = v >>> 0;
  return u.toString(2).padStart(4, '0');
};
const frames = [];

frames.push({
  rows: [
    { label: 'sockets', cells: sockets.map(v => ({ v })) },
    { label: '二进制', cells: sockets.map(v => ({ v: toBin(v), hideIndex: true, cls: 'dim' })) }
  ],
  line: 8,
  vars: { xorAll: 0, '二进制': '0000' },
  caption: '第 1 步：把全部元素异或在一起，成对出现的颜色会自动抵消（a ^ a = 0）',
  title: '初始化 xorAll = 0',
  text: '最终留下的 `xorAll` 等于两个单身编号的异或结果 `first ^ second`。因为两者不同，`xorAll` 至少有一位是 `1`。'
});

let xorAll = 0;
for (let i = 0; i < sockets.length; i++) {
  const v = sockets[i];
  const prev = xorAll;
  xorAll = (xorAll ^ (v >>> 0)) >>> 0;
  frames.push({
    rows: [
      {
        label: 'sockets',
        cells: sockets.map((x, k) => ({ v: x, cls: k === i ? 'active' : (k < i ? 'dim' : '') })),
        pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }]
      },
      { label: '二进制', cells: sockets.map((x, k) => ({ v: toBin(x), hideIndex: true, cls: k === i ? 'active' : 'dim' })) }
    ],
    lines: [9, 10],
    vars: { i, value: v, xorAll: `${prev}^${v}=${xorAll}`, 'xorAll二进制': toBin(xorAll) },
    caption: `xorAll = ${prev} ^ ${v} = ${xorAll}（二进制 ${toBin(xorAll)}）`,
    title: `异或 sockets[${i}] = ${v}`,
    text: `相同编号两次异或后会抵消为 0，当前累积结果是 \`${xorAll}\`（\`${toBin(xorAll)}\`）。`
  });
}

const bit = (xorAll & (-xorAll)) >>> 0;
const bitPos = Math.log2(bit);
frames.push({
  rows: [
    { label: 'sockets', cells: sockets.map(v => ({ v })) },
    { label: '二进制', cells: sockets.map(v => ({ v: toBin(v), hideIndex: true, cls: ((v >>> 0) & bit) === 0 ? 'answer' : 'compare' })) }
  ],
  lines: [11, 12],
  vars: { xorAll, bit, '最低1位': `第${bitPos}位`, first: 0, second: 0 },
  caption: `bit = xorAll & (0u - xorAll) = ${bit}（二进制 ${toBin(bit)}），这一位恰好把两个答案分开`,
  title: `找到最低不同位：bit = ${bit}`,
  text: `\`xorAll = ${xorAll}\` 的最低 \`1\` 位是第 \`${bitPos}\` 位（掩码 \`${bit}\`）。两个答案在这一位必然一个为 \`0\`、一个为 \`1\`；而成对的相同编号会分到同一组并继续抵消。`
});

let first = 0, second = 0;
const grp = new Array(sockets.length).fill(-1);
for (let i = 0; i < sockets.length; i++) {
  const v = sockets[i];
  const isZero = ((v >>> 0) & bit) === 0;
  grp[i] = isZero ? 0 : 1;
  if (isZero) first = (first ^ (v >>> 0)) | 0;
  else second = (second ^ (v >>> 0)) | 0;
  frames.push({
    rows: [
      {
        label: 'sockets',
        cells: sockets.map((x, k) => ({
          v: x,
          cls: k === i ? (isZero ? 'answer' : 'compare') : (k < i ? (grp[k] === 0 ? 'answer' : 'compare') : '')
        })),
        pointers: [{ idx: i, label: isZero ? '→first' : '→second', pos: 'top', color: isZero ? 'green' : 'orange' }]
      },
      { label: '二进制', cells: sockets.map((x, k) => ({ v: toBin(x), hideIndex: true, cls: k <= i ? (grp[k] === 0 ? 'answer' : 'compare') : 'dim' })) }
    ],
    lines: isZero ? [14, 15] : [16, 17],
    vars: { i, value: v, 'value&bit': isZero ? 0 : bit, first, second },
    caption: `(${v} & ${bit}) = ${isZero ? 0 : bit} → 归入 ${isZero ? 'first' : 'second'} 组异或`,
    title: `分组异或 sockets[${i}] = ${v}`,
    text: `\`${v}\`（\`${toBin(v)}\`）在第 \`${bitPos}\` 位为 \`${isZero ? 0 : 1}\`，异或进 \`${isZero ? 'first' : 'second'}\`，目前 \`first = ${first}\`、\`second = ${second}\`。`
  });
}

frames.push({
  rows: [
    {
      label: 'sockets',
      cells: sockets.map((x, k) => ({ v: x, cls: (x === first || x === second) ? (grp[k] === 0 ? 'answer' : 'compare') : 'dim' }))
    }
  ],
  line: 19,
  vars: { first, second, '返回': `[${first}, ${second}]` },
  caption: `返回 [${first}, ${second}]（题面允许任意顺序）`,
  title: `结束：撞色搭配是 [${first}, ${second}]`,
  text: `两组内成对编号各自抵消，最后留下的就是 \`first = ${first}\` 和 \`second = ${second}\`。时间 O(n)，额外空间 O(1)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 2 || nums.length > 10 || nums.length % 2 !== 0 || nums.some(x => !Number.isInteger(x) || x < 0 || x > 255)) {
  throw new Error('请输入偶数个 0~255 的整数（2~10 个），如：4 5 2 4 6 6');
}
const cnt = new Map();
for (const x of nums) cnt.set(x, (cnt.get(x) || 0) + 1);
const singles = [...cnt.values()].filter(v => v === 1).length;
const invalid = [...cnt.values()].some(v => v !== 1 && v !== 2);
if (singles !== 2 || invalid) {
  throw new Error('必须恰好有两个数出现 1 次，其余数各出现 2 次');
}
return { sockets: nums };
"""

SPEC = {
    "id": "LCR177",
    "title": "LCR 177 撞色搭配（异或分组）",
    "code": CODE,
    "input_label": "选礼盒：",
    "custom_placeholder": "偶数个 0~255 整数，如：4 5 2 4 6 6",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 [4,5,2,4,6,6]", "input": {"sockets": [4, 5, 2, 4, 6, 6]}, "customText": "4 5 2 4 6 6"},
        {"label": "示例 2 [1,2,4,1,4,3,12,3]", "input": {"sockets": [1, 2, 4, 1, 4, 3, 12, 3]}, "customText": "1 2 4 1 4 3 12 3"},
        {"label": "最小边界 [7,9]", "input": {"sockets": [7, 9]}, "customText": "7 9"},
        {"label": "含 0 边界 [0,3,0,5,3,8]", "input": {"sockets": [0, 3, 0, 5, 3, 8]}, "customText": "0 3 0 5 3 8"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
