from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR158.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "i（当前扫描的下标）"},
    {"type": "fill", "color": "orange", "text": "本轮计数 +1 的商品 id"},
    {"type": "fill", "color": "green", "text": "计数严格大于 half，立即返回"},
    {"type": "fill", "color": "slate", "text": "已统计完毕的旧位置"},
]

GENERATOR_JS = r"""
const stock = input.stock;
const n = stock.length;
const half = Math.floor(n / 2);
const counts = new Map();
const frames = [];

const countRow = (focusId, winId) => {
  const entries = Array.from(counts.entries());
  return {
    label: 'count',
    cells: entries.map(([k, v]) => ({
      v: `${k}:${v}`,
      text: `${k}:${v}`,
      hideIndex: true,
      cls: k === winId ? 'answer' : (k === focusId ? 'compare' : ''),
    })),
    pointers: [],
    boxes: [],
  };
};

frames.push({
  rows: [
    { label: 'stock', cells: stock.map(v => ({ v })), pointers: [], boxes: [] },
    countRow(null, null),
  ],
  lines: [7, 8],
  vars: { n, half, 门槛: `> ${half}` },
  caption: `总件数 n = ${n}，floor(n / 2) = ${half}；某编号次数 > ${half} 即立即返回`,
  title: `初始化计数表与门槛 half = ${half}`,
  text: `先算出固定门槛 \`half = ${half}\`。接下来逐个扫描 \`stock\`，用 \`unordered_map<int,int>\` 给每个出现过的编号累计次数。`,
});

for (let i = 0; i < n; i++) {
  const id = stock[i];
  const prev = counts.get(id) || 0;
  const next = prev + 1;
  counts.set(id, next);
  const won = next > half;

  if (!won) {
    frames.push({
      rows: [
        {
          label: 'stock',
          cells: stock.map((v, k) => ({
            v,
            cls: k === i ? 'compare' : (k < i ? 'dim' : ''),
          })),
          pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }],
          boxes: [],
        },
        countRow(id, null),
      ],
      lines: [9, 10, 11],
      vars: { i, id, [`count[${id}]`]: `${prev}→${next}`, half },
      caption: `stock[${i}] = ${id}：count[${id}] 从 ${prev} 变成 ${next}，未超过 ${half}`,
      title: `统计 stock[${i}] = ${id}（${next} ≤ ${half}）`,
      text: `执行 \`++count[${id}]\` 后得到 \`${next}\`，不满足 \`count[${id}] > ${half}\`，继续向后扫描。`,
    });
  } else {
    frames.push({
      rows: [
        {
          label: 'stock',
          cells: stock.map((v, k) => ({
            v,
            cls: k === i ? 'answer' : (k < i ? 'dim' : ''),
          })),
          pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'green' }],
          boxes: [],
        },
        countRow(null, id),
      ],
      lines: [10, 11],
      vars: { i, id, [`count[${id}]`]: next, half, 返回: id },
      caption: `count[${id}] = ${next} > ${half}，提前返回 ${id}！`,
      title: `结束：编号 ${id} 严格过半，返回 ${id}`,
      text: `第 11 行条件 \`${next} > ${half}\` 成立。后面的元素不会减少已有计数，因此不必扫完 \`stock\`，直接返回 \`${id}\`。`,
      tone: 'success',
    });
    return frames;
  }
}

frames.push({
  rows: [
    { label: 'stock', cells: stock.map(v => ({ v, cls: 'dim' })), pointers: [], boxes: [] },
    countRow(null, null),
  ],
  line: 13,
  vars: { half, 返回: 0 },
  caption: '循环结束仍未找到超过 half 的编号，执行兜底 return 0',
  title: '结束：无过半编号，返回 0',
  text: '题面保证一定存在过半编号，第 13 行 `return 0` 只是语法上的兜底返回值。',
  tone: 'warn',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!parts.length || parts.length > 14) {
  throw new Error('请输入 1~14 个整数，如：8 4 8 1 8 8 3');
}
const stock = parts.map(Number);
if (stock.some(x => !Number.isInteger(x))) {
  throw new Error('所有商品编号必须是整数');
}
return { stock };
"""

SPEC = {
    "id": "LCR158",
    "title": "LCR 158 库存管理 II（哈希计数提前返回）",
    "code": CODE,
    "input_label": "选库存：",
    "custom_placeholder": "空格分隔整数（1~14 个），如：8 4 8 1 8 8 3",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 [6,1,3,1,1,1] → 1", "input": {"stock": [6, 1, 3, 1, 1, 1]}, "customText": "6 1 3 1 1 1"},
        {"label": "笔记手算 [8,4,8,1,8,8,3] → 8", "input": {"stock": [8, 4, 8, 1, 8, 8, 3]}, "customText": "8 4 8 1 8 8 3"},
        {"label": "单元素 [0] → 0", "input": {"stock": [0]}, "customText": "0"},
        {"label": "前半即过半 [5,5,5,2,3] → 5", "input": {"stock": [5, 5, 5, 2, 3]}, "customText": "5 5 5 2 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
