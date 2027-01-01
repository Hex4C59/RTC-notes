from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/875.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "本轮测试速度 speed（不可行则提速）"},
    {"type": "fill", "color": "green", "text": "可行且最终收敛的最小速度"},
]

GENERATOR_JS = r"""
const piles = input.piles, h = input.h;
let low = 1, high = Math.max(...piles);
const frames = [];

const makeRow = (speed, ok) => ({
  label: 'piles',
  cells: piles.map(p => ({ v: `${p}→${Math.ceil(p / speed)}h`, cls: ok ? 'answer' : 'compare' }))
});

frames.push({
  array: piles.slice(),
  arrayLabel: 'piles',
  lines: [7, 8],
  vars: { h, low, high },
  caption: `答案二分：速度范围 [1, ${high}]，找满足总耗时 ≤ ${h} 小时的最小 speed`,
  title: `初始化二分范围 [1, ${high}]`,
  text: '速度越快耗时越短（单调性），所以可以在答案空间上直接二分：可行就保留左半 `high = speed`，不可行就 `low = speed + 1`。'
});

while (low < high) {
  const speed = low + Math.floor((high - low) / 2);
  let hours = 0;
  for (const p of piles) hours += 1 + Math.floor((p - 1) / speed);
  const ok = hours <= h;
  frames.push({
    rows: [makeRow(speed, ok)],
    line: ok ? 16 : 18,
    vars: { low, high, speed, hours, h, feasible: ok ? '是(≤h)' : '否(>h)' },
    caption: `speed=${speed}：共需 ${hours}h ${ok ? `≤ ${h}h，尝试更慢 high=${speed}` : `> ${h}h，必须更快 low=${speed + 1}`}`,
    title: `测试速度 ${speed} → ${hours} 小时（${ok ? '可行' : '超时'}）`,
    text: `每堆耗时上取整写作 \`1 + (pile - 1) / speed\`，避免浮点误差。`
  });
  if (ok) high = speed;
  else low = speed + 1;
}

frames.push({
  rows: [makeRow(low, true)],
  line: 20,
  vars: { minSpeed: low, h },
  caption: `low == high == ${low}，返回最小可行速度 ${low}`,
  title: `结束：最小吃香蕉速度 = ${low}`,
  text: `时间 O(n log max(piles))，空间 O(1)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：h | piles，如：8 | 3 6 7 11');
const h = Number(parts[0].trim());
const piles = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!piles.length || piles.length > 6 || piles.some(x => !Number.isInteger(x) || x < 1 || x > 100)) {
  throw new Error('请提供 1~6 堆正整数（1~100）');
}
if (!Number.isInteger(h) || h < piles.length) throw new Error('h 需至少等于堆数 n');
return { piles, h };
"""

SPEC = {
    "id": "875",
    "title": "力扣 875 爱吃香蕉的珂珂（答案空间二分）",
    "code": CODE,
    "input_label": "选输入：",
    "custom_placeholder": "h | 堆大小列表，如：8 | 3 6 7 11",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 [3,6,7,11] h=8 → 4", "input": {"piles": [3, 6, 7, 11], "h": 8}, "customText": "8 | 3 6 7 11"},
        {"label": "紧边界 h=n → max", "input": {"piles": [30, 11, 23, 4], "h": 4}, "customText": "4 | 30 11 23 4"},
        {"label": "宽裕 h=6 → 23", "input": {"piles": [30, 11, 23, 4, 20], "h": 6}, "customText": "6 | 30 11 23 4 20"},
        {"label": "单堆 [10] h=3 → 4", "input": {"piles": [10], "h": 3}, "customText": "3 | 10"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
