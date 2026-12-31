from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/438.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "if (left >= 0 && have == need) result.push_back(left);",
    "if (left >= 0 && have == need && (result.empty() || left - result.back() >= width)) result.push_back(left);"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "result.back() >= width" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前长度为 width 的满窗区间 [left, right]"},
    {"type": "fill", "color": "orange", "text": "橙底格：刚进入窗口的右端字符（刚移出的字符变灰）"},
    {"type": "fill", "color": "green", "text": "绿底格：两张计数表相等时命中的窗口"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前长度为 width 的满窗区间"},
    {"type": "fill", "color": "rose", "text": "红底格：因与上一命中起点间距小于 width 而被错法丢弃的重叠命中窗口"},
]

GENERATOR_JS = r"""
const s = input.s;
const p = input.p;
const n = s.length, m = p.length, width = m;
const buggy = modeKey === 'buggy';
const frames = [];

const need = Array(26).fill(0);
const have = Array(26).fill(0);
const idxOf = ch => ch.charCodeAt(0) - 97;
for (const ch of p) need[idxOf(ch)]++;

// 暴力参考解：逐起点切片排序比较
const refAns = [];
for (let i = 0; i + width <= n; i++) {
  const sub = s.slice(i, i + width).split('').sort().join('');
  if (sub === p.split('').sort().join('')) refAns.push(i);
}

const letters = [];
for (let k = 0; k < 26; k++) if (need[k] > 0) letters.push(String.fromCharCode(97 + k));

const result = [];
const buildRows = (opt = {}) => {
  const left = opt.left;
  const right = opt.right;
  const boxes = [];
  if (left >= 0 && left <= right && left < n) boxes.push({ from: left, to: right, color: 'blue', style: 'dashed' });
  const sCells = s.split('').map((ch, k) => {
    let cls = '';
    if (opt.hitWindow && left >= 0 && k >= left && k <= right) cls = 'answer';
    else if (opt.missedWindow && left >= 0 && k >= left && k <= right) cls = 'warn';
    else if (opt.outIdx !== undefined && k === opt.outIdx) cls = 'dim';
    else if (k === right) cls = 'compare';
    else if (left >= 0 && k >= left && k <= right) cls = '';
    else cls = 'dim';
    return { v: ch, cls };
  });
  const rCells = [];
  if (!result.length) rCells.push({ v: '暂无', cls: 'placeholder', hideIndex: true });
  else result.forEach((pos, ti) => rCells.push({ v: pos, cls: ti === result.length - 1 && opt.justPushed ? 'answer' : '', hideIndex: true }));

  const needCells = letters.map(ch => ({ v: `${ch}:${need[idxOf(ch)]}`, hideIndex: true }));
  const haveCells = letters.map(ch => {
    const diff = have[idxOf(ch)] - need[idxOf(ch)];
    return { v: `${ch}:${have[idxOf(ch)]}`, cls: diff === 0 ? 'answer' : 'compare', hideIndex: true };
  });
  return [
    { label: 's', cells: sCells, pointers: [], boxes },
    { label: 'have', cells: haveCells, pointers: [], boxes: [] },
    { label: 'need', cells: needCells, pointers: [], boxes: [] },
    { label: '命中', cells: rCells, pointers: [], boxes: [] }
  ];
};

const diffDesc = () => {
  const parts = [];
  for (const ch of letters) {
    const d = have[idxOf(ch)] - need[idxOf(ch)];
    if (d !== 0) parts.push(`${ch} ${d > 0 ? '多' : '少'} ${Math.abs(d)}`);
  }
  return parts.length ? parts.join('，') : '所有字母计数完全一致';
};

frames.push({
  rows: buildRows({}),
  vars: { width, right: '未开始', left: '未开始' },
  line: 13,
  caption: `窗口宽度 width = p 的长度 = ${width}，先统计 p 各字母次数到 need`,
  title: '先备好目标计数表 need',
  text: `p 为 "${p}"，长度为 ${width}，目标计数如 need 行所示。滑动窗口每次右移一格：右边加一个新字符，若超出宽度再从左边减一个字符，窗口内字符总数始终最多为 ${width}。`,
  tone: 'info'
});

for (let right = 0; right < n; right++) {
  const ch = s[right];
  have[idxOf(ch)]++;
  const left = right - width + 1;
  let outIdx;
  if (left > 0) {
    outIdx = left - 1;
    have[idxOf(s[outIdx])]--;
  }

  const isFull = left >= 0;
  const isMatch = isFull && have.every((v, k) => v === need[k]);
  let pushed = false;
  let skippedOverlap = false;

  if (isFull && isMatch) {
    if (!buggy) {
      result.push(left);
      pushed = true;
    } else {
      if (result.length === 0 || left - result[result.length - 1] >= width) {
        result.push(left);
        pushed = true;
      } else {
        skippedOverlap = true;
      }
    }
  }

  let title, text, tone = 'info', lines = [16, 17, 18];
  if (!isFull) {
    title = `right = ${right}：窗口还没装满（left = ${left} < 0）`;
    text = `加入 s[${right}] = "${ch}" 后，理论起点 left = ${right} - ${width} + 1 = ${left}，左边还不够 ${width} 格，只加不减，也不检查命中（L18、L19 因 left > 0 和 left >= 0 为假而跳过）。`;
  } else {
    lines = [16, 18, 19];
    const moveDesc = left > 0 ? `同时移出左界外的 s[${outIdx}] = "${s[outIdx]}"（计数减一），当前窗口为 [${left}, ${right}]，内容 "${s.slice(left, right + 1)}"。` : `left = 0，刚好第一次装满，无需移出旧字符。当前窗口 "${s.slice(left, right + 1)}"。`;
    if (!isMatch) {
      title = `right = ${right}：满窗但字母计数不同`;
      text = `${moveDesc}对比 have 与 need：${diffDesc()}，不能重排成 p，不记录起点。`;
    } else if (!buggy) {
      title = `right = ${right}：命中起点 ${left}，收入结果`;
      text = `${moveDesc}两张计数表完全一致，${s.slice(left, right + 1)} 可以重排成 "${p}"，第 19 行 result.push_back(${left})。`;
      tone = 'success';
    } else if (pushed) {
      title = `错法记录起点 ${left}（上一个答案间距够大）`;
      text = `${moveDesc}虽然两张表相等，但错法还要求与上一个命中起点相距至少 ${width}。本次间距条件满足，收下 ${left}。注意计数表 have 本身没有跳格，仍是一格一格维护的。`;
    } else {
      title = `错法漏掉重叠命中 ${left}！`;
      text = `当前窗口 "${s.slice(left, right + 1)}" 本来完全符合 p，但错法把它与上一个已收起点 ${result[result.length - 1]} 相减：${left} - ${result[result.length - 1]} = ${left - result[result.length - 1]} < width(${width})，第 19 行条件不成立而丢弃。窗口明明允许重叠，起点只差一格的异位词被漏掉了。`;
      tone = 'warn';
    }
  }

  frames.push({
    rows: buildRows({ left, right, hitWindow: pushed, missedWindow: skippedOverlap, outIdx, justPushed: pushed }),
    vars: { width, right, left, '窗口内容': isFull ? `"${s.slice(left, right + 1)}"` : '未满', have对比need: diffDesc() },
    lines,
    caption: isFull
      ? `窗口 [${left}, ${right}] 长度 ${right - left + 1}，计数对比：${diffDesc()}`
      : `窗口右端已到 ${right}，还差 ${width - right - 1} 格才装满 width = ${width}`,
    title, text, tone
  });
}

const got = result.slice();
const same = JSON.stringify(got) === JSON.stringify(refAns);
frames.push({
  rows: buildRows({}),
  vars: { 返回下标: JSON.stringify(got), 正确答案: JSON.stringify(refAns) },
  line: 21,
  caption: `共找到 ${got.length} 个起点 · 答案JSON：${JSON.stringify(got)}`,
  title: buggy
    ? (same ? `错法本例碰巧找全：${JSON.stringify(got)}` : `错法漏掉重叠起点：返回 ${JSON.stringify(got)}（正解 ${JSON.stringify(refAns)}）`)
    : `扫描结束，返回所有起点 ${JSON.stringify(got)}`,
  text: buggy
    ? (same
      ? `本例的命中起点之间恰好都相隔至少 ${width}（互不重叠），所以错法碰巧与正解一致。换成起点间距小于 ${width} 的输入（如 aaaa 找 aa）就会漏。`
      : `错法用「与上一答案间距至少 width」替代逐格移动记录，把重叠的合法起点排除了。正确结果应为 ${JSON.stringify(refAns)}。`)
    : `right 每格只挪一步，每个长度为 ${width} 的候选起点都被检查过一次，重叠答案不会被跳过。`,
  tone: buggy && !same ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = text.split('|').map(x => x.trim());
if (parts.length !== 2 || !parts[0] || !parts[1]) throw new Error('请按 “s | p” 格式输入，例如 abbab | ab');
const [s, p] = parts;
if (!/^[a-z]+$/.test(s) || !/^[a-z]+$/.test(p)) throw new Error('s 和 p 只能包含小写英文字母');
if (s.length > 20 || p.length > 12) throw new Error('长度超限：s 最多 20 字符，p 最多 12 字符');
return { s, p };
"""

SPEC = {
    "id": "438",
    "title": "力扣 438 找到字符串中所有字母异位词（定长滑动窗口）",
    "mode_label": "写法对比：",
    "input_label": "选原文和目标：",
    "custom_placeholder": "自定义如 abbab | ab（小写字母，s≤20，p≤12）",
    "modes": [
        {"key": "main", "label": "与提交版一致：右进左出逐格记录", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：命中后跳过整个词宽", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 abbab 找 ab（正 [0,2,3] 错 [0,2]）", "input": {"s": "abbab", "p": "ab"}, "customText": "abbab | ab"},
        {"label": "重叠反例 aaaa 找 aa（正 [0,1,2] 错 [0,2]）", "input": {"s": "aaaa", "p": "aa"}, "customText": "aaaa | aa"},
        {"label": "官方例1 cbaebabacd（正 [0,6] 错碰巧 [0,6]）", "input": {"s": "cbaebabacd", "p": "abc"}, "customText": "cbaebabacd | abc"},
        {"label": "重复要求 aabc 找 aab（正 [0]）", "input": {"s": "aabc", "p": "aab"}, "customText": "aabc | aab"},
        {"label": "装不满 ab 找 abc（正 []）", "input": {"s": "ab", "p": "abc"}, "customText": "ab | abc"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
