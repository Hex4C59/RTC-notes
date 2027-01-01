from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/1109.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "orange", "text": "本轮差分修改的两端（first-1 加、last 减）"},
    {"type": "fill", "color": "green", "text": "前缀和还原后的航班座位总数"},
]

GENERATOR_JS = r"""
const n = input.n, bookings = input.bookings;
const change = new Array(n + 1).fill(0);
const answer = new Array(n).fill(0);
const frames = [];

frames.push({
  rows: [
    { label: 'change', cells: change.slice() },
    { label: 'answer', cells: answer.slice() }
  ],
  line: 6,
  vars: { n, bookings: bookings.length },
  caption: '差分数组长度 n+1：区间 [first, last] + seats 只需改两个端点（O(1)）',
  title: `初始化差分数组 change（n=${n}）`,
  text: '注意航班编号从 1 开始：左端点是 `first - 1` 加 `seats`，右端点外一格 `last` 减 `seats`。'
});

for (const [first, last, seats] of bookings) {
  change[first - 1] += seats;
  change[last] -= seats;
  frames.push({
    rows: [
      {
        label: 'change',
        cells: change.map((v, i) => ({ v, cls: (i === first - 1 || i === last) ? 'compare' : '' })),
        pointers: [
          { idx: first - 1, label: `+${seats}`, pos: 'top', color: 'blue' },
          { idx: last, label: `-${seats}`, pos: 'bottom', color: 'orange' }
        ]
      },
      { label: 'answer', cells: answer.slice() }
    ],
    lines: [11, 12],
    vars: { booking: `[${first},${last},+${seats}]` },
    caption: `change[${first - 1}] += ${seats}，change[${last}] -= ${seats}`,
    title: `应用预订 [${first}, ${last}] 加 ${seats} 座`,
    text: `只改头尾 2 个格子，不必逐个航班循环累加。`
  });
}

let active = 0;
for (let i = 0; i < n; i++) {
  active += change[i];
  answer[i] = active;
  frames.push({
    rows: [
      { label: 'change', cells: change.map((v, k) => ({ v, cls: k === i ? 'compare' : 'dim' })) },
      { label: 'answer', cells: answer.map((v, k) => ({ v, cls: k <= i ? 'answer' : '' })) }
    ],
    lines: [17, 18],
    vars: { index: i, flight: i + 1, active },
    caption: `前缀累加：active += ${change[i]} → 航班 ${i + 1} 共 ${active} 座`,
    title: `还原第 ${i + 1} 个航班：${active}`,
    text: `逐格对 \`change\` 做前缀和，就得到每个航班的实际预订数。`
  });
}

frames.push({
  rows: [{ label: 'answer', cells: answer.map(v => ({ v, cls: 'answer' })) }],
  line: 20,
  vars: { result: `[${answer.join(',')}]` },
  caption: `返回 [${answer.join(', ')}]`,
  title: '结束：全部航班统计完成',
  text: '时间 O(m + n)，把多次区间修改降为端点 O(1) 操作。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：n | f,l,s;... ，如：5 | 1,2,10; 2,3,20; 2,5,25');
const n = Number(parts[0].trim());
if (!Number.isInteger(n) || n < 1 || n > 7) throw new Error('n 需为 1~7');
const bookings = parts[1].trim().split(/\s*;\s*/).filter(Boolean).map(seg => {
  const a = seg.split(/[\s,]+/).filter(Boolean).map(Number);
  if (a.length !== 3 || a[0] < 1 || a[1] < a[0] || a[1] > n || a[2] < 0) throw new Error('预订格式错：' + seg);
  return a;
});
if (!bookings.length || bookings.length > 5) throw new Error('预订数需 1~5 条');
return { n, bookings };
"""

SPEC = {
    "id": "1109",
    "title": "力扣 1109 航班预订统计（差分数组）",
    "code": CODE,
    "input_label": "选预订：",
    "custom_placeholder": "n | f,l,s;... ，如：5 | 1,2,10; 2,3,20; 2,5,25",
    "legend": LEGEND,
    "cases": [
        {"label": "经典示例 1（n=5）", "input": {"n": 5, "bookings": [[1, 2, 10], [2, 3, 20], [2, 5, 25]]}, "customText": "5 | 1,2,10; 2,3,20; 2,5,25"},
        {"label": "示例 2（n=2）", "input": {"n": 2, "bookings": [[1, 2, 10], [2, 2, 15]]}, "customText": "2 | 1,2,10; 2,2,15"},
        {"label": "全区间叠加", "input": {"n": 4, "bookings": [[1, 4, 5], [2, 3, 10]]}, "customText": "4 | 1,4,5; 2,3,10"},
        {"label": "单航班单预订", "input": {"n": 3, "bookings": [[2, 2, 7]]}, "customText": "3 | 2,2,7"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
