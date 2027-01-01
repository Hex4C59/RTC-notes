from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR187.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "上一轮的幸存者下标（平移起点）"},
    {"type": "fill", "color": "green", "text": "本轮新幸存者下标 (old + target) % size"},
]

GENERATOR_JS = r"""
const num = input.num, target = input.target;
const frames = [];

const drawCircle = (size, oldPos, newPos) => {
  const cx = 270, cy = 155;
  const r = size <= 3 ? 62 : (size <= 6 ? 88 : 112);
  const nodes = [];
  const edges = [];
  for (let i = 0; i < size; i++) {
    const ang = -Math.PI / 2 + (2 * Math.PI * i) / size;
    const x = Math.round(cx + r * Math.cos(ang));
    const y = Math.round(cy + r * Math.sin(ang));
    let cls = '';
    const badges = [];
    if (i === oldPos && i !== newPos) {
      cls = 'compare';
      badges.push({ text: '旧', color: 'orange' });
    }
    if (i === newPos) {
      cls = 'answer';
      badges.push({ text: i === oldPos ? '旧=新' : '幸存', color: 'green' });
    }
    nodes.push({ id: 'p' + i, x, y, shape: 'circle', r: size >= 10 ? 18 : 21, label: String(i), cls, badges });
  }
  if (size > 1) {
    for (let i = 0; i < size; i++) {
      edges.push({ from: 'p' + i, to: 'p' + ((i + 1) % size), color: 'slate', width: 1.4 });
    }
  }
  return { width: 540, height: 310, nodes, edges };
};

let survivor = 0;
frames.push({
  graph: drawCircle(1, -1, 0),
  line: 3,
  vars: { num, target, size: 1, survivor: 0 },
  caption: '基础情况：圆圈只剩 1 个人（编号 0）时，幸存者一定是 0',
  title: '初始化 size = 1：survivor = 0',
  text: `递推思想：从 \`size = 1\` 倒推到 \`size = ${num}\`。每次圆圈多 1 人，旧答案在当前圆圈中的位置向右平移 \`target = ${target}\` 格并取模。`
});

for (let size = 2; size <= num; size++) {
  const prev = survivor;
  survivor = (prev + target) % size;
  frames.push({
    graph: drawCircle(size, prev < size ? prev : -1, survivor),
    line: 4,
    vars: { size, prev, target, '计算': `(${prev}+${target})%${size}`, survivor },
    caption: `size=${size}：survivor = (${prev} + ${target}) % ${size} = ${survivor}`,
    title: `扩展到 ${size} 人 → 幸存者 ${survivor}`,
    text: `\`${size - 1}\` 人圆圈的答案下标是 \`${prev}\`；反推回 \`${size}\` 人圆圈时加上删掉的步长 \`${target}\` 并对 \`${size}\` 取模，得到 \`${survivor}\`。`
  });
}

frames.push({
  graph: drawCircle(num, -1, survivor),
  line: 5,
  vars: { num, target, '返回': survivor },
  caption: `返回最终幸存者编号 ${survivor}（时间 O(num)，空间 O(1)）`,
  title: `结束：最后剩下 ${survivor} 号`,
  text: `约瑟夫环递推避免了模拟删除数组元素的 O(num×target) 开销。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：num | target，如：5 | 3');
const num = Number(parts[0].trim());
const target = Number(parts[1].trim());
if (!Number.isInteger(num) || num < 1 || num > 12) throw new Error('为保持圆圈清晰，num 需为 1~12 的整数');
if (!Number.isInteger(target) || target < 1 || target > 100) throw new Error('target 需为 1~100 的整数');
return { num, target };
"""

SPEC = {
    "id": "LCR187",
    "title": "LCR 187 破冰游戏（约瑟夫环递推）",
    "code": CODE,
    "input_label": "选参数：",
    "custom_placeholder": "num | target，如：5 | 3",
    "legend": LEGEND,
    "cases": [
        {"label": "手算例 (5, 3 → 3)", "input": {"num": 5, "target": 3}, "customText": "5 | 3"},
        {"label": "示例 1 (7, 4 → 1)", "input": {"num": 7, "target": 4}, "customText": "7 | 4"},
        {"label": "示例 2 (12, 5 → 0)", "input": {"num": 12, "target": 5}, "customText": "12 | 5"},
        {"label": "边界 (1, 3 → 0)", "input": {"num": 1, "target": 3}, "customText": "1 | 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
