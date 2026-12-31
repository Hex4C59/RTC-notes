from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/763.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("end = std::max(end, last[s[i] - 'a']);", "end = last[s[i] - 'a'];")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "end = last[s[i] - 'a'];" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "green", "text": "绿虚线框：当前必须覆盖到的最远边界 [start, end]"},
    {"type": "badge", "color": "blue", "text": "蓝徽章 i：当前扫描位置"},
    {"type": "fill", "color": "green", "text": "绿底格：已经确定切开并输出的字符段"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "orange", "text": "橙虚线框：错法每次直接覆盖 end 得到的短边界"},
    {"type": "fill", "color": "rose", "text": "红底格：因 end 被错误缩小而提前剪开的段（段内字母与后文重复）"},
]

GENERATOR_JS = r"""
const s = input;
const n = s.length;
const buggy = modeKey === 'buggy';
const last = {};
for (let i = 0; i < n; i++) last[s[i]] = i;

let start = 0, end = 0;
const lengths = [];
const cutBad = [];
const frames = [];

// 独立参考解：把每个字母的 [首现, 末现] 区间做连通分量合并（相交/重叠即属于同一段）
const alphaMap = {};
for (let i = 0; i < n; i++) {
  const ch = s[i];
  if (!alphaMap[ch]) alphaMap[ch] = [i, i];
  alphaMap[ch][1] = i;
}
const spans = Object.values(alphaMap).sort((a, b) => a[0] - b[0]);
const bruteSpans = [];
for (const sp of spans) {
  if (!bruteSpans.length || sp[0] > bruteSpans[bruteSpans.length - 1][1]) bruteSpans.push(sp.slice());
  else bruteSpans[bruteSpans.length - 1][1] = Math.max(bruteSpans[bruteSpans.length - 1][1], sp[1]);
}
const brute = bruteSpans.map(sp => sp[1] - sp[0] + 1);

const chars = Array.from(new Set(s.split('')));

const buildRows = (opt = {}) => {
  const { i, segJustCut } = opt;
  const boxes = [];
  if (start < n && end < n && end >= start && i !== undefined && i <= start + n) {
    const boxEnd = Math.min(end, n - 1);
    if (start <= boxEnd) boxes.push({ from: start, to: boxEnd, color: buggy ? 'orange' : 'green', style: 'dashed', label: buggy ? 'end(错)' : 'end' });
  }
  const sCells = s.split('').map((ch, k) => {
    let cls = '';
    const cutIdx = lengths.findIndex((len, idx) => {
      const from = lengths.slice(0, idx).reduce((a, b) => a + b, 0);
      return k >= from && k < from + len;
    });
    if (cutIdx !== -1) {
      const badCut = cutBad.includes(cutIdx);
      cls = badCut ? 'warn' : 'answer';
    }
    if (opt.markK === k) cls = opt.markCls || cls || 'compare';
    return { v: ch, cls };
  });
  const ptrs = [];
  if (i !== undefined && i < n) ptrs.push({ idx: i, label: 'i', pos: 'top', color: 'blue' });
  if (!buggy && end < n && start <= end) ptrs.push({ idx: end, label: 'end', pos: 'bottom', color: 'green' });
  const lastCells = chars.map(ch => {
    const isCur = i !== undefined && i < n && s[i] === ch;
    return { v: `${ch}:${last[ch]}`, cls: isCur ? 'compare' : (last[ch] <= end && last[ch] >= start ? 'active' : '') };
  });
  const lenCells = lengths.length
    ? lengths.map((len, idx) => ({ v: len, cls: cutBad.includes(idx) ? 'warn' : 'answer' }))
    : [{ v: '暂无', cls: 'placeholder', hideIndex: true }];
  return [
    { label: 's', cells: sCells, pointers: ptrs, boxes },
    { label: '末次', cells: lastCells, pointers: [], boxes: [] },
    { label: '段长', cells: lenCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  vars: { n, start, end },
  lines: [11, 12, 13],
  caption: `预处理完成：每个字母最后一次出现的下标已存入 last（下方「末次位置」行列出 ${chars.map(c => c + ':' + last[c]).join(', ')}）`,
  title: '先查每个字母最后出现在哪里',
  text: '只有确定某个字母不会在当前段之后再次出现时，才能安全地把当前段剪开。预先记录每个字母的最后位置，扫描时维护这段字母覆盖的最远末次下标 end。',
  tone: 'info'
});

for (let i = 0; i < n; i++) {
  const prevEnd = end;
  end = buggy ? last[s[i]] : Math.max(end, last[s[i]]);
  const shrunk = buggy && end < prevEnd;
  frames.push({
    rows: buildRows({ i }),
    vars: { i, 当前字母: s[i], 字母末次: last[s[i]], 旧end: prevEnd, 新end: end, start },
    lines: [17, 18],
    caption: `s[${i}] = '${s[i]}'，其最后位置为 ${last[s[i]]}，end: ${prevEnd} → ${end}` + (shrunk ? `（变小！从 ${prevEnd} 缩回 ${end}）` : ''),
    title: shrunk
      ? `错法直接覆盖 end：边界从 ${prevEnd} 缩回 ${end}`
      : `更新 end = ${end}${end === prevEnd ? '（保持不缩）' : '（向外扩展）'}`,
    text: shrunk
      ? `错法写的是 end = last[s[i] - 'a']，没有和旧 end 取 max。前面读到的字母还需要等到下标 ${prevEnd} 才最后一次出现，但现在 end 被新字母的末次位置 ${last[s[i]]} 覆盖拉回到了 ${end}，就会提前剪开，让前面那个字母跨段重复。`
      : (end > prevEnd
          ? `当前段内出现了末次位置为 ${last[s[i]]} 的字母，比原边界 ${prevEnd} 更远，因此整段必须至少延伸到 ${last[s[i]]} 才能剪开。`
          : `当前字母的最后出现位置 ${last[s[i]]} 不超过已有边界 ${prevEnd}，本段必须覆盖的范围保持到 ${end} 不变。`),
    tone: shrunk ? 'warn' : 'info'
  });

  if (i === end) {
    const len = i - start + 1;
    // 检查该段每个字母是否在段外还出现
    const segChars = s.slice(start, i + 1).split('');
    const spills = segChars.filter(ch => last[ch] > i);
    const uniqueSpills = Array.from(new Set(spills));
    const bad = buggy && uniqueSpills.length > 0;
    lengths.push(len);
    if (bad) cutBad.push(lengths.length - 1);
    const oldStart = start;
    start = i + 1;
    frames.push({
      rows: buildRows({ i, segJustCut: true, markK: Math.min(i, n - 1) }),
      vars: { i, end, 切出长度: len, 下一段start: start, 是否合格: bad ? '不合格（字母跨段）' : '合格' },
      lines: [19, 20, 21, 22, 23],
      caption: `i(${i}) == end(${end})：记录长度 ${i} - ${oldStart} + 1 = ${len}，下一段起点 start = ${start}`,
      title: bad ? `提前剪开！切出长度 ${len}，但字母 ${uniqueSpills.join('、')} 在后面还会再出现` : `在边界 ${i} 安全切开一段，长度 ${len}`,
      text: bad
        ? `真正决定能否剪开的条件是：${oldStart} 到 ${i} 这段里出现过的所有字母，最后一次出现位置都不能超过 ${i}。但字母 ${uniqueSpills.map(c => `'${c}'（末次在 ${last[c]}）`).join('、')} 在切线之后还有出现，被切到了相邻两段里！`
        : `从 ${oldStart} 到 ${i} 这段里所有字母的最后位置都不超过 ${i}（最远恰好是 ${end} = ${i}），后面不会再出现这些字母，剪开互不影响。长度 i - start + 1 = ${len} 加入 lengths，start 更新为 ${start}。`,
      tone: bad ? 'warn' : 'success'
    });
  }
}

const same = JSON.stringify(lengths) === JSON.stringify(brute);
frames.push({
  rows: buildRows({}),
  vars: { lengths: JSON.stringify(lengths), 正确划分: JSON.stringify(brute) },
  lines: [24],
  caption: `扫描结束，返回 lengths = [${lengths.join(', ')}] · 答案JSON：${JSON.stringify(lengths)}`,
  title: buggy
    ? (same ? `错法本例碰巧返回正确划分 [${lengths.join(', ')}]` : `错法返回 [${lengths.join(', ')}]（正确应为 [${brute.join(', ')}]）`)
    : `返回各段长度 [${lengths.join(', ')}]`,
  text: buggy
    ? (same
        ? '本例没有出现「后读字母的末次位置小于当前已需要的 end」的情况，end 没有缩小，所以结果碰巧与正解一致。看 aba 或笔记手算可看到 end 被拉回导致的跨段剪开。'
        : '错法每次用单个字母的最后位置覆盖 end，导致已经展开的最远边界被后来的字母缩回去。红底格显示被提前剪断的段：同名字母出现在了切线两侧，不满足「同一字母只能属于同一段」的规则。')
    : `每次 i 到达累计最远末次位置 end 时才剪开，保证切出的每一段都是包含其所有字母全部出现位置的极小闭区间。段数最多且长度依次为 [${lengths.join(', ')}]。`,
  tone: buggy && !same ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const s = text.trim();
if (!s || !/^[a-z]+$/.test(s)) throw new Error('请输入非空的小写字母串，如 abaccbdefd');
if (s.length > 16) throw new Error('字符串最多 16 个字符，便于逐格显示');
return s;
"""

SPEC = {
    "id": "763",
    "title": "力扣 763 划分字母区间（最远末次位置）",
    "mode_label": "写法对比：",
    "input_label": "选小写字符串：",
    "custom_placeholder": "自定义如 abaccbdefd（小写字母，最多 16 个）",
    "modes": [
        {"key": "main", "label": "与提交版一致：end 与末次位置取 max", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：每次直接覆盖 end", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 abaccbdefd（正 [6,4] 错 [3,2,1,2,1,1]）", "input": "abaccbdefd", "customText": "abaccbdefd"},
        {"label": "aba（正 [3] 错 [2,1]）", "input": "aba", "customText": "aba"},
        {"label": "内层不截断 abba（正 [4] 错 [3,1]）", "input": "abba", "customText": "abba"},
        {"label": "abc（正 [1,1,1] 错碰巧同）", "input": "abc", "customText": "abc"},
        {"label": "变式 abacddce（正 [3,4,1] 错 [2,1,3,1,1]）", "input": "abacddce", "customText": "abacddce"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
