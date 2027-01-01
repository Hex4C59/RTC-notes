from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR142.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "l1（第一条升序链表头）"},
    {"type": "badge", "color": "orange", "text": "l2（第二条升序链表头）"},
    {"type": "fill", "color": "green", "text": "已接入 dummy 身后的合并结果"},
    {"type": "fill", "color": "purple", "text": "本轮选中的较小编号节点"},
]

GENERATOR_JS = r"""
const a = input.l1.slice();
const b = input.l2.slice();
const frames = [];

const makeRows = (i, j, merged, pickFrom) => [
  {
    label: 'l1',
    cells: a.map((v, k) => ({ v, cls: k < i ? 'dim' : (k === i ? (pickFrom === 1 ? 'written' : 'active') : '') })),
    pointers: i < a.length ? [{ idx: i, label: 'l1', pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'l2',
    cells: b.map((v, k) => ({ v, cls: k < j ? 'dim' : (k === j ? (pickFrom === 2 ? 'written' : 'compare') : '') })),
    pointers: j < b.length ? [{ idx: j, label: 'l2', pos: 'top', color: 'orange' }] : []
  },
  {
    label: 'dummy→',
    cells: [{ v: 'D', cls: 'placeholder' }].concat(merged.map((v, k) => ({ v, cls: k === merged.length - 1 && pickFrom ? 'written' : 'answer' }))),
    pointers: [{ idx: merged.length, label: 'tail', pos: 'bottom', color: 'green' }]
  }
];

frames.push({
  rows: makeRows(0, 0, [], 0),
  lines: [4, 5],
  vars: { l1: a.length ? a[0] : 'null', l2: b.length ? b[0] : 'null' },
  caption: '建立哨兵节点 dummy，避免单独处理合并头节点为空的分支',
  title: '初始化哨兵 dummy 与 tail',
  text: '循环比较 `l1->val` 和 `l2->val`，较小者摘出（并清空其 `next`）接到 `tail->next` 后。'
});

let i = 0, j = 0;
const merged = [];
while (i < a.length && j < b.length) {
  const choose1 = a[i] <= b[j];
  const val = choose1 ? a[i] : b[j];
  frames.push({
    rows: makeRows(i, j, merged, choose1 ? 1 : 2),
    lines: choose1 ? [8, 9, 10] : [12, 13],
    vars: { 'l1->val': a[i], 'l2->val': b[j], chosen: choose1 ? `l1(${val})` : `l2(${val})` },
    caption: `比较 ${a[i]} 与 ${b[j]}：${choose1 ? `${a[i]} ≤ ${b[j]}，选 l1` : `${a[i]} > ${b[j]}，选 l2`}`,
    title: `选中较小的节点 ${val}`,
    text: choose1
      ? `第 8 行条件 \`l1->val <= l2->val\` 成立，取 \`l1\` 当前节点 \`${val}\` 并推进 \`l1\`。`
      : `\`l2->val\` 更小，取 \`l2\` 当前节点 \`${val}\` 并推进 \`l2\`。`
  });
  merged.push(val);
  if (choose1) i++; else j++;
  frames.push({
    rows: makeRows(i, j, merged, 0),
    lines: [15, 16, 17],
    vars: { tail: val, mergedLen: merged.length },
    caption: `将 ${val} 接在 tail 后面并清空其 next，tail 移动到 ${val}`,
    title: `接入 ${val}，推进 tail`,
    text: `当前合并序列：\`[${merged.join(' → ')}]\`。`
  });
}

const rest = i < a.length ? a.slice(i) : b.slice(j);
const restName = i < a.length ? 'l1' : (j < b.length ? 'l2' : 'nullptr');
frames.push({
  rows: makeRows(a.length, b.length, merged.concat(rest), 0),
  line: 19,
  vars: { remain: rest.length ? `${restName}: [${rest.join('→')}]` : '空' },
  caption: rest.length ? `有一条链表已空，把剩余 ${restName} [${rest.join('→')}] 整段挂到 tail->next` : '两条链表同时耗尽，tail->next = nullptr',
  title: '拼接剩余节点',
  text: rest.length ? `剩余链 \`${restName}\` 本身有序，直接挂接即可，无需再逐个遍历。` : '两条输入链都已全部接入。'
});

const finalArr = merged.concat(rest);
frames.push({
  rows: makeRows(a.length, b.length, finalArr, 0),
  line: 20,
  vars: { result: `[${finalArr.join('→')}]` },
  caption: `返回 dummy.next，合并完成：[${finalArr.join(' → ')}]`,
  title: '结束：两条有序链表合并完成',
  text: `总时间 **O(m + n)**、额外空间 **O(1)**（复用原节点）。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按“升序 l1 | 升序 l2”输入，如：1 2 4 | 1 3 4');
const parseList = s => {
  const t = s.trim();
  if (!t) return [];
  const arr = t.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (arr.length > 6 || arr.some(x => !Number.isInteger(x))) throw new Error('每条链表需为 0~6 个整数');
  for (let i = 1; i < arr.length; i++) if (arr[i] < arr[i - 1]) throw new Error('输入链表必须是升序（非递减）');
  return arr;
};
return { l1: parseList(parts[0]), l2: parseList(parts[1]) };
"""

SPEC = {
    "id": "LCR142",
    "title": "LCR142 训练计划 IV（合并两个有序链表）",
    "code": CODE,
    "input_label": "选链表：",
    "custom_placeholder": "升序 l1 | 升序 l2，如：1 2 4 | 1 3 4",
    "legend": LEGEND,
    "cases": [
        {"label": "常规交错 [1,2,4] | [1,3,4]", "input": {"l1": [1, 2, 4], "l2": [1, 3, 4]}, "customText": "1 2 4 | 1 3 4"},
        {"label": "不等长 [1,5] | [2,3,4,6]", "input": {"l1": [1, 5], "l2": [2, 3, 4, 6]}, "customText": "1 5 | 2 3 4 6"},
        {"label": "一条为空 [] | [1,3]", "input": {"l1": [], "l2": [1, 3]}, "customText": " | 1 3"},
        {"label": "都为空 [] | []", "input": {"l1": [], "l2": []}, "customText": " | "},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
