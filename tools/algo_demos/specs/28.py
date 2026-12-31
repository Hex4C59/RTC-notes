from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/28.hpp").read_text(encoding="utf-8").strip()
# 只改匹配阶段的回退（第 20-21 行，12/16 空格缩进），保留建表阶段的 border 回退不动
OLD_MATCH_WHILE = "            while (matched > 0 && haystack[i] != needle[matched]) {\n                matched = border[matched - 1];"
NEW_MATCH_WHILE = "            while (matched > 0 && haystack[i] != needle[matched]) {\n                matched = 0;"
assert OLD_MATCH_WHILE in CODE_MAIN
CODE_BUGGY = CODE_MAIN.replace(OLD_MATCH_WHILE, NEW_MATCH_WHILE, 1)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "绿底格：needle 已经对齐匹配上的前缀（matched 个）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：当前正在比较的字符"},
    {"type": "fill", "color": "rose", "text": "红底格：本次失配的字符"},
    {"type": "badge", "color": "purple", "text": "紫色指针：建表阶段 matched（当前最长公共前后缀长度）"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "绿底格：已匹配上的前缀字符"},
    {"type": "fill", "color": "rose", "text": "红底格：失配位置（错法直接把 matched 清零而不是回退 border）"},
    {"type": "badge", "color": "orange", "text": "补位 · 格：仅用于把 needle 和 haystack 对应位置上下对齐"},
]

GENERATOR_JS = r"""
const haystack = String(input.haystack);
const needle = String(input.needle);
const m = needle.length;
const hLen = haystack.length;
const buggy = modeKey === 'buggy';
const frames = [];
const border = Array(m).fill(0);
let matched = 0;

const borderRow = (iPtr = -1, mPtr = -1, activeBorderIdx = -1) => ({
  label: 'border',
  cells: border.map((v, idx) => ({
    v: v,
    cls: idx === activeBorderIdx ? 'answer' : (idx === iPtr ? 'compare' : ''),
    ring: idx === mPtr ? 'purple-solid' : ''
  })),
  pointers: (iPtr >= 0 && iPtr < m) ? [{ idx: iPtr, label: `i=${iPtr}`, pos: 'top', color: 'blue' }] : [],
  boxes: []
});

const makeBuildRows = (i, matched, activeBorderIdx = -1, noteLabel = '') => {
  const nCells = needle.split('').map((ch, idx) => {
    let cls = '';
    if (idx < matched) cls = 'answer';
    if (idx === i) cls = (cls === 'answer' ? 'compare' : 'active');
    return { v: ch, cls, ring: '' };
  });
  const ptrs = [];
  if (i >= 1 && i < m) ptrs.push({ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' });
  if (matched >= 0 && matched < m) ptrs.push({ idx: matched, label: `matched=${matched}`, pos: 'bottom', color: 'purple' });
  return [
    { label: 'needle(建表)', cells: nCells, pointers: ptrs, boxes: matched > 0 ? [{ from: 0, to: matched - 1, color: 'green', style: 'dashed' }] : [] },
    borderRow(i, activeBorderIdx, activeBorderIdx)
  ];
};

const makeMatchRows = (hIdx, matched, failFlag = false) => {
  // needle[0] 对齐到 haystack 下标 offset = hIdx - matched 的位置（offset 可能因回退而增大，即窗口右移）
  const offset = hIdx - matched;
  const padCount = Math.max(0, offset);
  const hCells = haystack.split('').map((ch, idx) => {
    let cls = '';
    if (offset >= 0 && idx >= offset && idx < offset + matched) cls = 'answer';
    if (idx === hIdx) cls = failFlag ? 'warn' : 'active';
    return { v: ch, cls, ring: '' };
  });
  const hPtrs = (hIdx >= 0 && hIdx < hLen) ? [{ idx: hIdx, label: `i=${hIdx}`, pos: 'top', color: 'blue' }] : [];

  const alignedCells = [];
  for (let k = 0; k < padCount; k++) alignedCells.push({ v: '·', cls: 'placeholder', hideIndex: true });
  needle.split('').forEach((ch, j) => {
    let cls = j < matched ? 'answer' : '';
    if (j === matched) cls = failFlag ? 'warn' : 'compare';
    alignedCells.push({ v: ch, cls, ring: j === matched ? (failFlag ? 'rose-solid' : 'orange-solid') : '', hideIndex: true });
  });
  const nPtrs = (padCount + matched < alignedCells.length && matched < m)
    ? [{ idx: padCount + matched, label: `matched=${matched}`, pos: 'bottom', color: 'purple' }]
    : [];

  return [
    { label: 'haystack', cells: hCells, pointers: hPtrs, boxes: (offset >= 0 && matched > 0 && offset < hLen && offset + matched <= hLen) ? [{ from: offset, to: offset + matched - 1, color: 'green', style: 'solid' }] : [] },
    { label: 'needle', cells: alignedCells, pointers: nPtrs, boxes: (offset >= 0 && offset < hLen) ? [{ from: padCount, to: Math.min(padCount + m - 1, alignedCells.length - 1), color: 'blue', style: 'dashed', label: `起点 ${offset}` }] : [] },
    borderRow()
  ];
};

frames.push({
  rows: makeBuildRows(0, 0),
  lines: [8, 9, 10],
  vars: { length: m, matched: 0, border: `[${border.join(',')}]` },
  caption: `needle 长 length = ${m}，border 数组初始全 0，matched = 0；先对 needle 自己做 KMP 前缀表`,
  title: '第一阶段：给 needle 建 border 数组（失配时知道退回到哪）',
  text: 'border[i] 表示 needle 的前 i+1 个字符中，「最长的真前缀」与「最长的真后缀」相同时的长度（真前后缀不含整个串本身）。建好后，匹配时一旦失配，不用从头重来，而是把 matched 退到 border[matched-1]。',
  tone: 'info'
});

for (let i = 1; i < m; i++) {
  let guard = 0;
  while (matched > 0 && needle[i] !== needle[matched]) {
    const oldM = matched;
    const nextM = border[matched - 1];
    frames.push({
      rows: makeBuildRows(i, matched),
      lines: [12, 13],
      vars: { i: i, matched: nextM, '原matched': oldM, 'border[matched-1]': nextM },
      caption: `第 12–13 行：needle[${i}]='${needle[i]}' ≠ needle[${oldM}]='${needle[oldM]}'，回退 matched = border[${oldM - 1}] = ${nextM}`,
      title: `建表失配：matched 从 ${oldM} 跳到 border[${oldM - 1}] = ${nextM}`,
      text: '为什么要跳到 border[matched-1]？因为 needle 的前 matched 个字符已经自相匹配过，这一段内部最长的重复前后缀长度可以直接复用，不用每次退 1 格去重试。',
      tone: 'info'
    });
    matched = nextM;
    if (++guard > m + 2) throw new Error('建表 while 异常');
  }

  const eq = needle[i] === needle[matched];
  const beforeM = matched;
  if (eq) matched++;
  border[i] = matched;

  frames.push({
    rows: makeBuildRows(i, matched, i),
    lines: [15, 16],
    vars: { i: i, 'needle[i]': `'${needle[i]}'`, 'needle[matched]': `'${needle[eq ? beforeM : matched]}'`, matched: matched, 'border[i]': border[i] },
    caption: eq
      ? `第 15–16 行：needle[${i}]='${needle[i]}' == needle[${beforeM}]，++matched 得 ${matched}，border[${i}] = ${matched}`
      : `第 15–16 行：needle[${i}] 与 needle[${matched}] 不等且 matched=0，不 ++，border[${i}] = 0`,
    title: `填表 border[${i}] = ${matched}`,
    text: eq
      ? `当前后缀的末尾字符 '${needle[i]}' 恰好等于前缀的下一个字符 '${needle[beforeM]}'，说明最长公共前后缀又延长了 1 格，matched 变为 ${matched} 并写入 border[${i}]。`
      : `当前字符接不上任何更长的前缀，且 matched 已经是 0，所以 border[${i}] 只能是 0。`,
    tone: 'info'
  });
}

let foundIdx = -1;
matched = 0;
frames.push({
  rows: makeMatchRows(0, 0),
  line: 18,
  vars: { matched: 0, border: `[${border.join(',')}]`, needle: needle },
  caption: `border 表建完 = [${border.join(',')}]；现在 matched 清零，进入 haystack 匹配阶段`,
  title: '第二阶段：拿建好的 border 表在 haystack 里滑窗匹配',
  text: '上下两行是对齐画的：下面 needle 前面的「·」占位格只是为了让 needle 的第 0 个字符正好对在它当前对应的 haystack 字符正下方。绿框表示已经对齐匹配好的前 matched 个字符。',
  tone: 'info'
});

let returned = false;
for (let i = 0; i < hLen; i++) {
  // while 回退
  while (matched > 0 && haystack[i] !== needle[matched]) {
    const oldM = matched;
    if (buggy) {
      frames.push({
        rows: makeMatchRows(i, matched, true),
        lines: [20, 21],
        vars: { i: i, 'haystack[i]': `'${haystack[i]}'`, 'needle[matched]': `'${needle[matched]}'`, 原matched: oldM, 新matched: 0, '本该回退到border': border[oldM - 1] },
        caption: `错法第 21 行 matched = 0：haystack[${i}]='${haystack[i]}' ≠ needle[${matched}]='${needle[matched]}'，把已匹配的 ${oldM} 格全部清零（正确版应回退到 border[${oldM - 1}] = ${border[oldM - 1]}）`,
        title: `错法浪费已有匹配：matched 从 ${oldM} 直接砍成 0`,
        text: `本来 haystack 前 ${oldM} 个字符已经和 needle 前 ${oldM} 个字符匹配上了，错法一次失配就把它们全部作废（matched=0）。正确版用 KMP 回退 matched = border[matched-1] = ${border[oldM - 1]}，能保住前面仍然有效的那段匹配、让窗口只右移必要的距离。错法把 matched 清零后，下一轮 haystack 下标 i 仍照常 +1 前进，失配位置之前的字符就被彻底跳过了！`,
        tone: 'warn'
      });
      matched = 0;
      break; // matched 已归零，while (matched > 0 ...) 必退出
    } else {
      const nextM = border[oldM - 1];
      frames.push({
        rows: makeMatchRows(i, nextM),
        lines: [20, 21],
        vars: { i: i, 原matched: oldM, 新matched: nextM, 'border[matched-1]': nextM },
        caption: `KMP 回退：haystack[${i}] 与 needle[${oldM}] 失配，matched = border[${oldM - 1}] = ${nextM}（haystack 的 i 不动！）`,
        title: `窗口右移：matched 从 ${oldM} 退到 ${nextM}，i 仍停在 ${i}`,
        text: `注意 haystack 的下标 i 还是 ${i}，没有回退！变的只是 needle 对齐的位置（下面 needle 行整体右移了）。右移后拿 needle[${nextM}] 继续和 haystack[${i}] 比较，看改对齐这里能不能接上。`,
        tone: 'info'
      });
      matched = nextM;
    }
  }

  // line 23 比较与 ++matched
  const eq = haystack[i] === needle[matched];
  const beforeM = matched;
  if (eq) matched++;

  frames.push({
    rows: makeMatchRows(i, matched, false).map(r => {
      // 刚才 makeMatchRows 用的 matched 是加 1 后的，补一帧展示「++ 后」状态
      return r;
    }),
    line: 23,
    vars: { i: i, 'haystack[i]': `'${haystack[i]}'`, 'needle[原matched]': `'${needle[beforeM]}'`, matched: matched },
    caption: eq
      ? `第 23 行 haystack[${i}]='${haystack[i]}' == needle[${beforeM}]：匹配成功 ++matched，matched 从 ${beforeM} 变为 ${matched}`
      : `第 23 行 haystack[${i}] 与 needle[0] 不等：matched 保持 0，继续看 haystack 下一个字符`,
    title: eq ? `匹配前缀加长：matched = ${matched}` : `当前字符没匹配上：matched = ${matched}`,
    text: eq
      ? `当前 haystack 的这一格已经和 needle 的第 ${beforeM} 个字符对上了，绿框把前 ${matched} 个已匹配格圈了出来。`
      : `这一格没和 needle 开头匹配上，从 haystack 的下一个位置重新试。`,
    tone: 'info'
  });

  // line 24 命中判断
  if (matched === m) {
    foundIdx = i - m + 1;
    frames.push({
      rows: makeMatchRows(i, matched).map(r => {
        if (r.cells) r.cells = r.cells.map(c => (c.cls === 'answer' || c.cls === 'active' || c.cls === 'compare') ? Object.assign({}, c, { cls: 'answer' }) : c);
        return r;
      }),
      line: 24,
      vars: { i: i, length: m, 返回下标: foundIdx },
      caption: `第 24 行 matched(${matched}) == length(${m})：完整匹配成功！返回 i − length + 1 = ${i} − ${m} + 1 = ${foundIdx} · 答案JSON：${foundIdx}`,
      title: `找到 needle 第一次出现的位置：下标 ${foundIdx}`,
      text: `needle 完整匹配上了 haystack 的第 ${foundIdx} 到第 ${i} 个字符（共 ${m} 格）。起始下标就是 当前右端点 i(${i}) − 长度 length(${m}) + 1 = ${foundIdx}，马上 return。`,
      tone: 'success'
    });
    returned = true;
    break;
  }
}

if (!returned) {
  frames.push({
    rows: makeMatchRows(hLen - 1, matched).map(r => ({ ...r, cells: r.cells.map(c => ({ v: c.v, cls: c.cls, ring: '', hideIndex: c.hideIndex })) })),
    line: 26,
    vars: { 返回值: -1 },
    caption: `haystack 全部扫完仍未完整匹配 needle（结束时 matched = ${matched}），第 26 行 return -1 · 答案JSON：-1`,
    title: '没找到匹配：返回 -1',
    text: `haystack 的所有下标都遍历完了也没有让 matched 达到 ${m}，说明 needle 不是 haystack 的子串，返回 -1。`,
    tone: 'success'
  });
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按 “haystack | needle” 格式输入，例如 aaab | aab');
const haystack = parts[0].trim(), needle = parts[1].trim();
if (!haystack.length || haystack.length > 20) throw new Error('haystack 长度需为 1~20 个字符');
if (!needle.length || needle.length > 8) throw new Error('needle 长度需为 1~8 个字符');
if (!/^[a-z]+$/.test(haystack) || !/^[a-z]+$/.test(needle)) throw new Error('两个字符串只能包含小写英文字母 a-z');
return { haystack, needle };
"""

SPEC = {
    "id": "28",
    "title": "力扣 28 找出字符串中第一个匹配项的下标（KMP 前缀表）",
    "input_label": "选 (haystack, needle)：",
    "mode_label": "写法对比：",
    "custom_placeholder": "haystack | needle，如 aaab | aab",
    "modes": [
        {"key": "main", "label": "与提交版一致：失配回退 border[matched-1]", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：失配时只把 matched = 0", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 aaab | aab（正 1，错 -1）", "input": {"haystack": "aaab", "needle": "aab"}, "customText": "aaab | aab"},
        {"label": "aaaaab | aaaab（正 1，错 -1）", "input": {"haystack": "aaaaab", "needle": "aaaab"}, "customText": "aaaaab | aaaab"},
        {"label": "官方例 sadbutsad | sad（碰巧一致 0）", "input": {"haystack": "sadbutsad", "needle": "sad"}, "customText": "sadbutsad | sad"},
        {"label": "官方例2 leetcode | leeto（碰巧一致 -1）", "input": {"haystack": "leetcode", "needle": "leeto"}, "customText": "leetcode | leeto"},
        {"label": "ababa | aba（border 含 1，下标 0）", "input": {"haystack": "ababa", "needle": "aba"}, "customText": "ababa | aba"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
