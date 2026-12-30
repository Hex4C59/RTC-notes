from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/3.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("left = std::max(left, lastSeen[c] + 1);", "left = lastSeen[c] + 1;")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "left（窗口左边界，只进不退）"},
    {"type": "badge", "color": "blue", "text": "right（窗口右边界）"},
    {"type": "dashed", "color": "purple", "text": "虚线框 = 当前无重复窗口 [left, right]"},
    {"type": "fill", "color": "green", "text": "最长合法子串（最佳窗口）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "left（错法里会往回退）"},
    {"type": "badge", "color": "blue", "text": "right"},
    {"type": "fill", "color": "rose", "text": "错法窗口里混进来的重复字符"},
    {"type": "fill", "color": "green", "text": "真正正确的最佳窗口（末帧对照）"},
]

GENERATOR_JS = r"""
const s = String(input);
const n = s.length;
const buggy = modeKey === 'buggy';

const correctBest = () => {
  let best = 0;
  for (let a = 0; a < n; a++) {
    const seen = new Set();
    for (let b = a; b < n; b++) {
      if (seen.has(s[b])) break;
      seen.add(s[b]);
      best = Math.max(best, b - a + 1);
    }
  }
  return best;
};
const refBest = correctBest();

let left = 0, best = 0, bestL = 0, bestR = -1;
const lastSeen = new Map();
const frames = [];

const mapRow = (hiChar) => ({
  label: 'lastSeen',
  cells: Array.from(lastSeen.entries()).map(([k, pos]) => ({
    text: (k === ' ' ? '␣' : k) + ':' + pos,
    cls: k === hiChar ? 'written' : '',
    hideIndex: true
  })),
  pointers: [],
  boxes: []
});

frames.push({
  rows: [
    { label: 's', cells: s.split('').map(ch => ({ v: ch })), pointers: n ? [{ idx: 0, label: 'right=0', pos: 'top', color: 'blue' }] : [], boxes: [] },
    mapRow(null)
  ],
  lines: [9, 10, 11, 12],
  vars: { left: 0, best: 0, right: 0 },
  caption: 'lastSeen 初始全为 -1；left = 0 是窗口左端，best = 0 记历史最大长度',
  title: '初始化：lastSeen 全为 -1，left = 0，best = 0',
  text: '`lastSeen[c]` 表示字符 c 上一次出现的下标（没见过是 -1）。窗口是闭区间 `[left, right]`，里面不允许有重复字符。下方 lastSeen 行里的 `字符:数字` 表示这个字符最近一次出现的下标。'
});

for (let right = 0; right < n; right++) {
  const c = s[right];
  const prevPos = lastSeen.has(c) ? lastSeen.get(c) : -1;
  const candidateLeft = prevPos + 1;
  const oldLeft = left;
  const newLeft = buggy ? candidateLeft : Math.max(oldLeft, candidateLeft);
  left = newLeft;
  const retreated = newLeft < oldLeft;

  const nextSeen = new Map(lastSeen);
  nextSeen.set(c, right);
  const dupSet = new Set();
  if (buggy) {
    const local = new Map();
    for (let j = newLeft; j <= right; j++) local.set(s[j], (local.get(s[j]) || 0) + 1);
    for (let j = newLeft; j <= right; j++) if (local.get(s[j]) > 1) dupSet.add(j);
  }

  const cells1 = s.split('').map((ch, j) => {
    if (j === prevPos && prevPos < right) return { v: ch, cls: j >= left && j <= right ? '' : 'dim', ring: 'orange-dashed' };
    if (retreated && dupSet.has(j)) return { v: ch, cls: 'warn' };
    return { v: ch, cls: j >= left && j <= right ? '' : 'dim' };
  });
  const ptrs1 = [];
  if (left >= 0) ptrs1.push({ idx: left, label: `left=${left}`, pos: 'bottom', color: 'orange' });
  ptrs1.push({ idx: right, label: `right=${right}`, pos: 'top', color: 'blue' });
  const boxes1 = left <= right ? [{ from: left, to: right, color: retreated ? 'rose' : 'purple', style: 'dashed', label: `窗口 [${left}, ${right}]` }] : [];

  frames.push({
    rows: [{ label: 's', cells: cells1, pointers: ptrs1, boxes: boxes1 }, mapRow(null)],
    line: 15,
    vars: { right, c: `'${c}'`, 上次位置: prevPos, 旧left: oldLeft, 新left: left, best },
    caption: retreated
      ? `left 从 ${oldLeft} 退回 ${left}，窗口 [${left}, ${right}] 把重复字符框进来了`
      : (prevPos < 0
        ? `'${c}' 没出现过（lastSeen = -1），候选左端是 0`
        : `'${c}' 上次在 ${prevPos}（橙虚线圈出），候选左端是 ${candidateLeft}`),
    title: retreated
      ? `错法：left 从 ${oldLeft} 退回到 ${left}`
      : (prevPos < oldLeft && prevPos >= 0 ? `重复在窗口外：left 保持 ${oldLeft} 不动` : `更新 left = ${left}`),
    text: retreated
      ? `s[${right}] = '${c}' 上次出现在下标 ${prevPos}，错法直接令 \`left = lastSeen[c] + 1 = ${newLeft}\`。可是旧 left 已经是 ${oldLeft}（在 ${candidateLeft} 右边），退回到 ${left} 会把旧字符重新框进窗口。红底格就是窗口里重复出现的字符。`
      : (prevPos < 0
        ? `字符 '${c}' 从没出现过，` + '`lastSeen[c] + 1`' + ` 是 0。\`max(${oldLeft}, ${candidateLeft})\` 取 ${left}，窗口左端不需要向左扩。`
        : (prevPos < oldLeft
          ? `'${c}' 上次出现在 ${prevPos}，已经在旧窗口左边之外了（${prevPos} < ${oldLeft}）。第 15 行 \`max(${oldLeft}, ${candidateLeft})\` 保留 ${oldLeft}，不把已经跳出去的字符放回来。`
          : `'${c}' 上次出现在当前窗口内的 ${prevPos}，所以左端必须跳过它，移到 ${candidateLeft}。第 15 行 \`max(${oldLeft}, ${candidateLeft})\` 得到 ${left}。`)),
    tone: retreated ? 'warn' : 'info'
  });

  lastSeen.set(c, right);
  const length = right - left + 1;
  const oldBest = best;
  if (length > best) { best = length; bestL = left; bestR = right; }

  const cells2 = s.split('').map((ch, j) => ({
    v: ch,
    cls: j >= left && j <= right ? (retreated ? (dupSet.has(j) ? 'warn' : '') : '') : 'dim',
    ring: j === left && right === left ? 'blue-dashed' : ''
  }));
  frames.push({
    rows: [
      { label: 's', cells: cells2, pointers: [{ idx: left, label: `left=${left}`, pos: 'bottom', color: 'orange' }, { idx: right, label: `right=${right}`, pos: 'top', color: 'blue' }], boxes: left <= right ? [{ from: left, to: right, color: 'purple', style: 'dashed', label: '' }] : [] },
      mapRow(c)
    ],
    lines: [16, 17, 18],
    vars: { left, right, length, best },
    caption: `记录 lastSeen['${c}'] = ${right}，当前长度 = ${right} - ${left} + 1 = ${length}，best = ${best}`,
    title: best > oldBest ? `刷新历史最大值：best = ${best}` : `更新 best：保持 ${best}`,
    text: `第 16 行把 '${c}' 的最新位置改成 ${right}；第 17 行算长度 \`right - left + 1 = ${length}\`；第 18 行与旧 best（${oldBest}）取最大得到 ${best}。` +
      (buggy && dupSet.size > 0 ? '注意错法这里的 length 是在含重复字符的窗口上算出来的，偏大。' : ''),
    tone: buggy && dupSet.size > 0 ? 'warn' : 'info'
  });
}

const mainBest = best;
const wrong = buggy && mainBest !== refBest;
const finalL = wrong ? bestL : bestL, finalR = wrong ? bestR : bestR;
// 错法若 best 偏大，计算正确最长窗口位置用于末帧绿底对照
let refL = 0, refR = -1;
if (wrong) {
  for (let a = 0; a < n; a++) {
    const seen = new Set();
    for (let b = a; b < n; b++) {
      if (seen.has(s[b])) break;
      seen.add(s[b]);
      if (b - a + 1 === refBest) { refL = a; refR = b; break; }
    }
    if (refR >= 0) break;
  }
}
const showL = wrong ? refL : finalL, showR = wrong ? refR : finalR;
frames.push({
  rows: [
    { label: 's', cells: s.split('').map((ch, j) => ({ v: ch, cls: (showR >= 0 && j >= showL && j <= showR) ? 'answer' : 'dim' })), pointers: [], boxes: [] },
    mapRow(null)
  ],
  line: 20,
  vars: buggy ? { 错法结果: best, 正确答案: refBest } : { best: best },
  caption: wrong ? `错法 best = ${best}（含重复子串），真正最大无重复子串长度是 ${refBest}` : `返回 best = ${best}`,
  title: wrong ? `错法结果：返回 ${best}，正确答案应为 ${refBest}` : `返回 best = ${best}`,
  text: wrong
    ? `错法让 left 回退后把重复字符也算进了子串长度。真正最长的无重复子串是绿底标出的 "${s.slice(showL, showR + 1)}"（下标 ${showL}..${showR}），长度应为 ${refBest}。`
    : `扫描完全部 ${n} 个字符，最长无重复子串长度是 ${best}` + (n && best > 0 ? `（例如 "${s.slice(showL, showR + 1)}"）` : '（空串或没有字符）') + '。',
  tone: wrong ? 'warn' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length > 24) throw new Error('字符串最多演示 24 个字符');
return s;
"""

SPEC = {
    "id": "3",
    "title": "力扣 3 无重复字符的最长子串（滑动窗口 + lastSeen）",
    "modes": [
        {"key": "main", "label": "与提交版一致（max 保证 left 不退）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：left 直接取 lastSeen+1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选字符串：",
    "custom_placeholder": "格式: 0~24 个字符（可留空），如 abba",
    "cases": [
        {"label": "示例1 abcabcbb", "input": "abcabcbb", "customText": "abcabcbb"},
        {"label": "示例2 bbbbb", "input": "bbbbb", "customText": "bbbbb"},
        {"label": "示例3 pwwkew", "input": "pwwkew", "customText": "pwwkew"},
        {"label": "手算 abba（错法典型）", "input": "abba", "customText": "abba"},
        {"label": "两个字符 ab", "input": "ab", "customText": "ab"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
