from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR183.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前视野窗口 [left, right]"},
    {"type": "fill", "color": "green", "text": "peaks 队首（当前窗口最大海拔）"},
    {"type": "badge", "color": "orange", "text": "leaving（离开左端的海拔）"},
]

GENERATOR_JS = r"""
const heights = input.heights.slice();
const limit = input.limit;
const peaks = [];
const maxima = [];
const frames = [];

const makeRows = (right, leavingIdx, extraHi) => {
  const winL = Math.max(0, right - limit + 1);
  const hPtrs = [];
  if (right >= 0 && right < heights.length) hPtrs.push({ idx: right, label: `R=${right}`, pos: 'top', color: 'blue' });
  if (leavingIdx >= 0 && leavingIdx < heights.length) hPtrs.push({ idx: leavingIdx, label: `离开`, pos: 'bottom', color: 'orange' });
  const hBoxes = right >= 0 ? [{ from: winL, to: right, color: right + 1 >= limit ? 'blue' : 'slate', style: right + 1 >= limit ? 'solid' : 'dashed', label: right + 1 >= limit ? '满窗' : '攒窗' }] : [];
  return [
    {
      label: 'heights',
      cells: heights.map((v, i) => ({
        v,
        cls: i === leavingIdx ? 'compare' : (right >= 0 && i >= winL && i <= right ? 'active' : (right >= 0 && i < winL ? 'dim' : ''))
      })),
      pointers: hPtrs,
      boxes: hBoxes
    },
    {
      label: 'peaks',
      cells: peaks.map((v, i) => ({
        v,
        hideIndex: true,
        cls: i === 0 ? 'answer' : (extraHi === 'pop' && i === peaks.length - 1 ? 'compare' : '')
      }))
    },
    {
      label: 'maxima',
      cells: maxima.map((v, i) => ({ v, cls: i === maxima.length - 1 && right + 1 >= limit ? 'answer' : '' }))
    }
  ];
};

frames.push({
  rows: makeRows(-1, -1, null),
  lines: [7, 8],
  vars: { limit, n: heights.length },
  caption: `单调不升队列 peaks 只存仍有机会成为窗口最大值的海拔（保留重复最大值）`,
  title: `初始化空队列 peaks（limit=${limit}）`,
  text: '每次右移 1 格：先检查离开窗口的左端是否等于 `peaks.front()`，再从队尾弹出严格小于新高度的旧值，最后把新高度入队。'
});

for (let right = 0; right < heights.length; right++) {
  const height = heights[right];
  let leavingIdx = -1;
  if (right >= limit) {
    leavingIdx = right - limit;
    const leaving = heights[leavingIdx];
    const poppedFront = peaks.length > 0 && peaks[0] === leaving;
    if (poppedFront) peaks.shift();
    frames.push({
      rows: makeRows(right, leavingIdx, null),
      lines: [10, 11, 12],
      vars: { right, leaving, poppedFront: poppedFront ? '是' : '否', peaks: `[${peaks.join(',')}]` },
      caption: `窗口左端 leaving = heights[${leavingIdx}] = ${leaving}${poppedFront ? ' 等于队首 → pop_front()' : ' 不等于队首 → 不删'}`,
      title: `检查离开元素 ${leaving}`,
      text: poppedFront
        ? `队首 \`${leaving}\` 正是刚滑出视野的值，弹出 1 份（若窗口里还有第二个 \`${leaving}\`，它仍留在队列里）。`
        : `队首不是 \`${leaving}\`，说明它之前已被更高的元素挤掉了，无需出队。`
    });
  }

  const popped = [];
  while (peaks.length > 0 && peaks[peaks.length - 1] < height) {
    popped.push(peaks.pop());
  }
  peaks.push(height);
  const full = right + 1 >= limit;
  if (full) maxima.push(peaks[0]);

  frames.push({
    rows: makeRows(right, -1, null),
    lines: popped.length ? (full ? [14, 15, 16, 17, 18] : [14, 15, 16, 17]) : (full ? [14, 17, 18] : [14, 17]),
    vars: { right, height, '队尾弹出': popped.length ? `[${popped.join(',')}]` : '无', peaks: `[${peaks.join(',')}]`, maxima: `[${maxima.join(',')}]` },
    caption: `${popped.length ? `队尾弹出严格更小的 [${popped.join(', ')}]，` : ''}加入 ${height}${full ? `；满窗记录队首 ${peaks[0]}` : '；窗口未满'}`,
    title: `入队 heights[${right}] = ${height}${full ? ` → 最大值 ${peaks[0]}` : ''}`,
    text: popped.length
      ? `新高度 \`${height}\` 比队尾 \`${popped.join(', ')}\` 更高且更晚离开，这些旧点永远不可能再当最大值，因此全部移除。`
      : `队尾元素都 >= \`${height}\`（注意相同高度保留副本），直接将 \`${height}\` 放到队尾。`
  });
}

frames.push({
  rows: [
    { label: 'heights', cells: heights.map(v => ({ v, cls: 'dim' })) },
    { label: 'maxima', cells: maxima.map(v => ({ v, cls: 'answer' })) }
  ],
  line: 20,
  vars: { limit, '返回': `[${maxima.join(', ')}]` },
  caption: `返回 maxima = [${maxima.join(', ')}]（每个元素最多入队、出队各一次，时间 O(n)）`,
  title: `结束：返回 [${maxima.join(', ')}]`,
  text: '使用单调队列把找最大值从 O(n×limit) 降为 O(n)，队列空间不超过 `limit`。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：limit | 数组，如：3 | 14 2 27 -5 28 13 39');
const limit = Number(parts[0].trim());
const heights = parts[1].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!heights.length || heights.length > 10 || heights.some(x => !Number.isInteger(x))) {
  throw new Error('heights 需包含 1~10 个整数');
}
if (!Number.isInteger(limit) || limit < 1 || limit > heights.length) {
  throw new Error(`limit 需满足 1 <= limit <= ${heights.length}`);
}
return { limit, heights };
"""

SPEC = {
    "id": "LCR183",
    "title": "LCR 183 望远镜中最高的海拔（单调队列）",
    "code": CODE,
    "input_label": "选地形：",
    "custom_placeholder": "limit | 海拔数组，如：3 | 14 2 27 -5 28 13 39",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 limit=3", "input": {"limit": 3, "heights": [14, 2, 27, -5, 28, 13, 39]}, "customText": "3 | 14 2 27 -5 28 13 39"},
        {"label": "重复最高值 [5,5,2,4,1,6]", "input": {"limit": 3, "heights": [5, 5, 2, 4, 1, 6]}, "customText": "3 | 5 5 2 4 1 6"},
        {"label": "边界 limit=1", "input": {"limit": 1, "heights": [4, 1, 7]}, "customText": "1 | 4 1 7"},
        {"label": "单调递减 limit=3", "input": {"limit": 3, "heights": [9, 6, 3]}, "customText": "3 | 9 6 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
