from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/295.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "return (static_cast<double>(lower.top()) + upper.top()) / 2.0;",
    "return (lower.top() + upper.top()) / 2;",
    1,
)
assert CODE_BUGGY != CODE_MAIN and len(CODE_BUGGY.splitlines()) == len(CODE_MAIN.splitlines())

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝底格 + 顶徽章：lower 最大堆的堆顶（lower 行按降序排，左端即堆顶）；序列行是已依次加入的数"},
    {"type": "fill", "color": "orange", "text": "橙底格：upper 最小堆的堆顶（较大一半的最小值）；橙底单格：刚 addNum 放入的数"},
    {"type": "fill", "color": "green", "text": "绿底格：本次 findMedian() 的正确中位数（odd 个数取 lower 顶，even 个数取两顶平均）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "蓝底格 + 顶徽章：lower 堆顶（整数）；橙底格：upper 堆顶"},
    {"type": "fill", "color": "rose", "text": "红底格：错法用整数相加再除以 2 得到的错误中位数（丢了 .5 小数部分，负奇数向零截断）"},
    {"type": "fill", "color": "green", "text": "绿底格：中位数恰好是整数时错法碰巧算对（例如奇数个元素或两顶之和为偶数）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const stream = input;
const lower = []; // 最大堆，展示时按降序排，左端即堆顶
const upper = []; // 最小堆，展示时按升序排，左端即堆顶
const outMedians = [];
const refMedians = []; // 用排序数组独立算出的参考中位数序列
const frames = [];
let lastMedIdx = -1;

const fmtM = (m) => (Number.isInteger(m) ? String(m) : m.toFixed(1));
const truncDiv2 = (s) => (s < 0 ? -Math.floor(-s / 2) : Math.floor(s / 2));

const pushLower = (v) => { lower.push(v); lower.sort((a, b) => b - a); };
const pushUpper = (v) => { upper.push(v); upper.sort((a, b) => a - b); };

const buildRows = (activeSide, currentNum, refMedSoFar) => {
  const r0 = {
    label: '序列',
    cells: stream.slice(0, curIdx + 1).map((v, i) => ({ v: fmtM(v), cls: i === curIdx ? 'active' : 'dim' })),
    pointers: currentNum !== undefined ? [{ idx: curIdx, label: '刚加', color: 'orange' }] : [],
    boxes: [],
  };
  const r1 = {
    label: 'lower',
    cells: lower.map((v, i) => ({ v: fmtM(v), cls: i === 0 ? (activeSide === 'lowerTop' ? 'active' : 'compare') : '', hideIndex: true })),
    pointers: lower.length ? [{ idx: 0, label: '顶', color: 'blue' }] : [],
    boxes: [],
  };
  const r2 = {
    label: 'upper',
    cells: upper.map((v, i) => ({ v: fmtM(v), cls: i === 0 ? (activeSide === 'upperTop' ? 'active' : 'written') : '', hideIndex: true })),
    pointers: upper.length ? [{ idx: 0, label: '顶', color: 'orange' }] : [],
    boxes: [],
  };
  const r3 = {
    label: '中位数',
    cells: outMedians.map((m, i) => ({
      v: fmtM(m),
      cls: buggy ? (m !== refMedSoFar[i] ? 'warn' : 'answer') : 'answer',
    })),
    pointers: [],
    boxes: [],
  };
  return [r0, r1, r2, r3];
};

let curIdx = -1;
const allSorted = [];
frames.push({
  rows: [
    { label: '序列', cells: [], pointers: [], boxes: [] },
    { label: 'lower', cells: [], pointers: [], boxes: [] },
    { label: 'upper', cells: [], pointers: [], boxes: [] },
    { label: '中位数', cells: [], pointers: [], boxes: [] },
  ],
  lines: [5, 6, 7],
  vars: { lower大小: 0, upper大小: 0, 不变量: 'lower 顶 ≤ upper 顶，且两堆大小最多差 1' },
  caption: '两个堆维护数据流切口：lower 存较小一半（最大堆），upper 存较大一半（最小堆），每加入一个数后查一次中位数',
  title: '数据流中位数：两个堆守住中间切口',
  text: 'lower 是最大堆（下标最左画的是堆顶最大值），upper 是最小堆（最左是堆顶最小值）。要求所有 lower 元素 ≤ 所有 upper 元素，且 lower 要么与 upper 一样多、要么只多 1 个，查询中位数就是 O(1)。',
  tone: 'info',
});

for (let idx = 0; idx < stream.length; idx++) {
  curIdx = idx;
  const num = stream[idx];
  allSorted.push(num);
  allSorted.sort((a, b) => a - b);
  const midRef = allSorted.length % 2 === 1
    ? allSorted[(allSorted.length - 1) / 2]
    : (allSorted[allSorted.length / 2 - 1] + allSorted[allSorted.length / 2]) / 2.0;
  refMedians.push(midRef);

  pushLower(num);
  frames.push({
    rows: buildRows('lowerTop', num, refMedians),
    lines: [13],
    vars: { 刚加入num: num, lower大小: lower.length, upper大小: upper.length },
    caption: `第 13 行 lower.push(${num})：先把新数放进左堆`,
    title: `addNum(${num}) 第一步：先压入 lower`,
    text: `先把 ${num} 放进较小一半的最大堆 lower，当前 lower 堆顶（最大值）变成 ${lower[0]}。`,
    tone: 'info',
  });

  pushUpper(lower[0]);
  frames.push({
    rows: buildRows('upperTop', num, refMedians),
    lines: [14],
    vars: { '移入upper的值': lower[0], lower大小: lower.length, upper大小: upper.length },
    caption: `第 14 行 upper.push(lower.top())：把当前左堆最大值 ${lower[0]} 挪到右堆`,
    title: `把 lower 最大值 ${lower[0]} 推入 upper`,
    text: `这一步保证「所有 lower ≤ 所有 upper」：刚放进来的 ${num} 若偏大，它留在 lower 后顶值变大，把更大的顶值 ${lower[0]} 推给 upper 就维持了左右分界。`,
    tone: 'info',
  });

  const moved = lower.shift();
  frames.push({
    rows: buildRows('lowerTop', num, refMedians),
    lines: [15],
    vars: { lower弹出的顶: moved, lower大小: lower.length, upper大小: upper.length },
    caption: `第 15 行 lower.pop()：弹走刚才那个顶，避免重复`,
    title: `第 15 行：lower.pop() 去掉重复的顶`,
    text: `${moved} 已经移交给 upper，这里从 lower 弹掉它，两堆合起来恰好只包含 ${idx + 1} 个不同的入流位置（值可以重复但位置不重复）。`,
    tone: 'info',
  });

  if (upper.length > lower.length) {
    const back = upper.shift();
    pushLower(back);
    frames.push({
      rows: buildRows('lowerTop', num, refMedians),
      lines: [16, 17, 18, 19],
      vars: { 回拨值: back, lower大小: lower.length, upper大小: upper.length },
      caption: `第 16~18 行：upper 比 lower 多了，把 upper 最小值 ${back} 拨回 lower`,
      title: `平衡：upper 多了一个，拨回最小值 ${back}`,
      text: `保证两堆大小差至多 1 且 left >= right 或相等（提交版约定 lower.size() == upper.size() 或 lower 多 1）。`,
      tone: 'info',
    });
  } else {
    frames.push({
      rows: buildRows('none', num, refMedians),
      lines: [16],
      vars: { 平衡检查: `upper.size()=${upper.length} <= lower.size()=${lower.length}，无需回拨`, lower大小: lower.length, upper大小: upper.length },
      caption: `第 16 行判断：upper(${upper.length}) 不大于 lower(${lower.length})，跳过平衡`,
      title: '大小已平衡：无需回拨',
      text: `两堆大小差已在 {0, 1} 范围内，且左堆最大值 ≤ 右堆最小值。`,
      tone: 'info',
    });
  }

  let m;
  if (!buggy) {
    m = lower.length > upper.length ? lower[0] : (lower[0] + upper[0]) / 2.0;
  } else {
    m = lower.length > upper.length ? lower[0] : truncDiv2(lower[0] + upper[0]);
  }
  outMedians.push(m);
  lastMedIdx = outMedians.length - 1;
  const odd = lower.length > upper.length;
  const isWrong = buggy && m !== midRef;
  frames.push({
    rows: buildRows('none', num, refMedians),
    lines: odd ? [21, 22] : (buggy ? [21, 23] : [21, 23]),
    vars: {
      'lower.top()': lower[0],
      'upper.top()': upper[0],
      本步中位数: fmtM(m),
      正确参考中位数: fmtM(midRef),
    },
    caption: isWrong
      ? `错法 findMedian() → ${fmtM(m)}（整数除法丢了 .5，正确应为 ${fmtM(midRef)}）`
      : `findMedian() → ${fmtM(m)}（${odd ? '奇数个元素，取左堆顶' : '偶数个元素，两顶平均'}）`,
    title: isWrong
      ? `错法整数除法把 ${midRef} 截成了 ${m}`
      : (odd ? `中位数取左堆最大值 = ${m}` : `两堆等大，中位数 = 两顶平均 = ${fmtM(m)}`),
    text: odd
      ? `lower 比 upper 多一个元素，第 22 行直接返回 lower.top() = ${m}，没有除法参与，错法这一步也算对。`
      : (buggy
        ? `第 23 行 (lower.top() + upper.top()) / 2 先做整数加法再整数除 2：(${lower[0]} + ${upper[0]}) = ${lower[0] + upper[0]}，除以 2 向零取整得 ${m}，再赋给 double 也补不回 .5！`
        : `第 23 行先 static_cast<double>(lower.top()) 转成浮点数再除以 2.0：(${lower[0]} + ${upper[0]}) / 2.0 = ${fmtM(midRef)}，.5 被完整保留。`),
    tone: isWrong ? 'warn' : 'info',
  });
}

frames.push({
  rows: buildRows('none', undefined, refMedians),
  lines: [22, 23],
  vars: { 全部中位数: '[' + outMedians.map(fmtM).join(', ') + ']' },
  caption: `答案JSON：${JSON.stringify(outMedians)}`,
  title: buggy
    ? (JSON.stringify(outMedians) === JSON.stringify(refMedians) ? '错法在这组输入上碰巧全部算对（全是整除情况）' : `错法中位数序列 [${outMedians.map(fmtM).join(', ')}]，正确应为 [${refMedians.map(fmtM).join(', ')}]`)
    : `数据流全部处理完毕，中位数序列 [${outMedians.map(fmtM).join(', ')}]`,
  text: buggy
    ? '只要偶数情况下两个堆顶之和为奇数，整数除法就会丢掉 .5（负数还向零截断），把 double 返回值变成了截断整数。'
    : '每次 addNum 仅做若干次堆顶操作，时间 O(log n)，findMedian 只读两个堆顶，时间 O(1)。',
  tone: buggy ? 'warn' : 'info',
});

return frames;
"""

PARSE_JS = r"""
const s = String(text || '').trim();
if (!s) throw new Error('输入不能为空：请写依次加入的整数列表，如 5, 2, 8, 3');
const toks = s.split(/[\s,，]+/).filter(Boolean);
if (toks.length < 1 || toks.length > 20) throw new Error('加入数字个数需在 1~20 之间');
const nums = toks.map(t => {
  if (!/^[+-]?\d+$/.test(t)) throw new Error(`"${t}" 不是整数`);
  const v = Number(t);
  if (v < -100000 || v > 100000) throw new Error(`数值 ${v} 超出 [-100000, 100000]（避免两顶相加溢出）`);
  return v;
});
return nums;
"""

SPEC = {
    "id": "295",
    "title": "力扣 295 数据流的中位数（双堆维护切口与浮点平均）",
    "modes": [
        {"key": "main", "label": "与提交版一致：static_cast<double> 后除 2.0", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：先整数相加再除以 2", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选加入序列：",
    "custom_placeholder": "自定义依次加入的整数（逗号分隔，1~20 个，范围 ±100000），如 5,2,8,3",
    "cases": [
        {"label": "笔记自测 5,2,8,3（正 [5,3.5,5,4] 错 [5,3,5,4]）", "input": [5, 2, 8, 3], "customText": "5, 2, 8, 3"},
        {"label": "负奇数和（正 [-1,-1.5,-2,-2.5] 错 [-1,-1,-2,-2]）", "input": [-1, -2, -3, -4], "customText": "-1, -2, -3, -4"},
        {"label": "重复值 4,4,4（正 [4,4,4] 错碰巧全同）", "input": [4, 4, 4], "customText": "4, 4, 4"},
        {"label": "两端 ±100000（正 [-100000,0] 错碰巧同）", "input": [-100000, 100000], "customText": "-100000, 100000"},
        {"label": "最小两数 5,2（正 [5,3.5] 错 [5,3]）", "input": [5, 2], "customText": "5, 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
