from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/68.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (gap < spaces % gaps) ++width;", "if (gap <= spaces % gaps) ++width;")
assert "if (gap <= spaces % gaps) ++width;" in CODE_BUGGY and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "begin 指针：当前行第一个单词下标"},
    {"type": "badge", "color": "orange", "text": "end 指针：下一个候选单词下标（开边界）"},
    {"type": "fill", "color": "green", "text": "绿框/绿底：已选定放进当前行的单词，或已排好的行"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前间隙填入的空格（显示为 ␣）"},
]
LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "begin 指针"},
    {"type": "badge", "color": "orange", "text": "end 指针"},
    {"type": "fill", "color": "orange", "text": "橙底格：间隙空格（显示为 ␣）"},
    {"type": "fill", "color": "rose", "text": "红底/红框：超出 maxWidth 的多余字符（导致 length_error 异常）"},
]

GENERATOR_JS = r"""
const words = input.words.slice();
const maxWidth = input.maxWidth;
const n = words.length;
const buggy = modeKey === 'buggy';
const frames = [];
const result = [];

// 把一行字符串转成「字符格」行，不足 maxWidth 补占位格；超出部分标红
const lineCells = (lineStr, gapRanges = [], overflow = false, doneStyle = false) => {
  const chars = lineStr.split('');
  const len = Math.max(maxWidth, chars.length);
  const cells = [];
  for (let i = 0; i < len; i++) {
    if (i < chars.length) {
      const inGap = gapRanges.some(r => i >= r[0] && i < r[1]);
      cells.push({
        v: chars[i],
        cls: overflow && i >= maxWidth ? 'warn' : (inGap ? 'compare' : (doneStyle ? 'answer' : '')),
        ring: ''
      });
    } else {
      cells.push({ v: '·', cls: 'placeholder', hideIndex: true });
    }
  }
  const boxes = [];
  if (overflow && chars.length > maxWidth) {
    boxes.push({ from: maxWidth, to: chars.length - 1, color: 'rose', style: 'solid', label: `超出 maxWidth 的部分` });
  } else {
    gapRanges.forEach(r => boxes.push({ from: r[0], to: r[1] - 1, color: 'orange', style: 'dashed' }));
  }
  return cells;
};

const makeRows = (lineStr, opt = {}) => {
  const rows = [];
  const wCells = words.map((w, idx) => {
    let cls = '';
    if (opt.begin !== undefined && opt.end !== undefined && idx >= opt.begin && idx < opt.end) cls = 'answer';
    if (opt.end !== undefined && idx === opt.end && opt.endActive) cls = 'compare';
    return { v: w, cls, ring: '' };
  });
  const wPtrs = [];
  if (opt.begin !== undefined && opt.begin < n) wPtrs.push({ idx: opt.begin, label: `begin=${opt.begin}`, pos: 'top', color: 'blue' });
  if (opt.end !== undefined && opt.end < n) wPtrs.push({ idx: opt.end, label: `end=${opt.end}`, pos: 'bottom', color: 'orange' });

  rows.push({
    label: 'words',
    cells: wCells,
    pointers: wPtrs,
    boxes: (opt.begin !== undefined && opt.end !== undefined && opt.end > opt.begin) ? [{ from: opt.begin, to: opt.end - 1, color: 'green', style: 'solid' }] : []
  });

  for (let r = 0; r < result.length; r++) {
    rows.push({
      label: `result[${r}]`,
      cells: lineCells(result[r], [], false, true),
      pointers: [],
      boxes: []
    });
  }

  if (opt.showCurLine !== false) {
    rows.push({
      label: opt.curLabel || '当前行 line',
      cells: lineCells(lineStr, opt.gapRanges || [], opt.overflow || false, false),
      pointers: [],
      boxes: []
    });
  }
  return rows;
};

frames.push({
  rows: makeRows('', { begin: 0, end: 0, showCurLine: false }),
  line: 10,
  vars: { n: n, begin: 0, maxWidth: maxWidth },
  caption: `n = ${n} 个单词，最大行宽 maxWidth = ${maxWidth}；begin 指向当前行第一个单词下标，初始为 0`,
  title: '文本左右对齐：一行一行地选词、分配间隙空格',
  text: '规则回顾：① 除最后一行外尽量两端对齐；② 非最后行如果有多个单词，间隙均分空格，除不尽时左边的间隙多 1 个（所以用 gap < spaces % gaps）；③ 最后一行或只有一个单词的行左对齐，右边补空格到 maxWidth。空格在格子里显示为 ␣。',
  tone: 'info'
});

let crashed = false;
let lastCrashInfo = null;

let begin = 0;
while (begin < n) {
  let end = begin;
  let letters = 0;

  frames.push({
    rows: makeRows('', { begin: begin, end: end, endActive: false, showCurLine: false }),
    lines: [11, 12, 13],
    vars: { begin: begin, end: end, letters: 0 },
    caption: `开始选第 ${result.length + 1} 行：end = begin = ${begin}，已选字母数 letters = 0`,
    title: `第 ${result.length + 1} 行：从 words[${begin}] = "${words[begin]}" 开始往后挑词`,
    text: `只要「加上当前单词的字母数，再加上让它们之间各留至少 1 个空格所需的格数（end − begin 个间隙）」仍然 ≤ maxWidth，就可以把 words[end] 也放进这一行。`,
    tone: 'info'
  });

  while (end < n && letters + words[end].length + (end - begin) <= maxWidth) {
    const prevLetters = letters;
    letters += words[end].length;
    end++;
    frames.push({
      rows: makeRows('', { begin: begin, end: end, endActive: false, showCurLine: false }),
      lines: [14, 17, 18],
      vars: { 加入词: words[end - 1], 原letters: prevLetters, letters: letters, end: end },
      caption: `第 14–18 行：words[${end - 1}] = "${words[end - 1]}" 放得下，letters += ${words[end - 1].length} → ${letters}，end 前进到 ${end}`,
      title: `选中单词 "${words[end - 1]}"（字母数 ${words[end - 1].length}）`,
      text: `当前已选 ${end - begin} 个单词，纯字母共 ${letters} 格。绿框标出的就是目前选进本行的单词范围 [begin, end)。`,
      tone: 'info'
    });
  }

  const stopReason = end === n
    ? `end(${end}) 已经等于单词总数 n(${n})，所有剩余单词都装进了这一行`
    : `再加 words[${end}]="${words[end]}"（长 ${words[end].length}）及最小间隔后会超宽：${letters} + ${words[end].length} + ${end - begin} = ${letters + words[end].length + (end - begin)} > ${maxWidth}`;

  frames.push({
    rows: makeRows('', { begin: begin, end: end, endActive: end < n, showCurLine: false }),
    line: 14,
    vars: { begin: begin, end: end, letters: letters },
    caption: `选词循环停止：${stopReason}`,
    title: `本行共选中 ${end - begin} 个单词（letters = ${letters}）`,
    text: stopReason + '。接下来计算间隙数 gaps、可分配空格数 spaces，并决定是不是左对齐。',
    tone: 'info'
  });

  const gaps = end - begin - 1;
  const spaces = maxWidth - letters;
  const alignLeft = end === n || gaps === 0;

  frames.push({
    rows: makeRows('', { begin: begin, end: end, showCurLine: false }),
    lines: [20, 21, 22],
    vars: { gaps: gaps, letters: letters, spaces: spaces, alignLeft: alignLeft },
    caption: `gaps = ${end} − ${begin} − 1 = ${gaps} 个间隙；spaces = ${maxWidth} − ${letters} = ${spaces} 格空格要分；alignLeft = ${alignLeft}`,
    title: alignLeft ? `本行走左对齐（alignLeft = true，所有间隙只给 1 格或靠末尾补空格）` : `本行走两端对齐：${spaces} 格空格分给 ${gaps} 个间隙`,
    text: alignLeft
      ? (end === n ? '这是最后一行（end == n）：题目规定最后一行左对齐，词间只放 1 个空格，右边剩下的空格统一补在末尾。' : '这一行只有 1 个单词（gaps == 0），没有词间间隙，直接算左对齐、右边补满空格。')
      : `两端对齐公式：每个间隙基础宽度 width = spaces / gaps = ${Math.floor(spaces / gaps)}（C++ 整数除法向下取整），余数 spaces % gaps = ${spaces % gaps} 表示前几个间隙需要再多 1 格。`,
    tone: 'info'
  });

  let line = words[begin];
  frames.push({
    rows: makeRows(line, { begin: begin, end: end }),
    line: 23,
    vars: { line: line, 'line.size()': line.length },
    caption: `第 23 行先把第一个单词 words[${begin}] = "${words[begin]}" 放进 line（长 ${line.length}）`,
    title: `line 以 "${words[begin]}" 起头`,
    text: '接下来进入间隙循环：依次在每个间隙填好空格，再把下一个单词接上。每填满一段都能看右侧长度读数的变化。',
    tone: 'info'
  });

  const gapRanges = [];
  for (let gap = 0; gap < gaps; gap++) {
    let width = 1;
    if (!alignLeft) {
      width = Math.floor(spaces / gaps);
      const rem = spaces % gaps;
      const cond = buggy ? (gap <= rem) : (gap < rem);
      frames.push({
        rows: makeRows(line, { begin: begin, end: end, gapRanges: gapRanges.slice() }),
        line: 28,
        vars: { gap: gap, spaces: spaces, gaps: gaps, 余数spaces_mod_gaps: rem, 判断: cond },
        caption: `第 28 行（${buggy ? '错法 gap <= spaces % gaps' : '正解 gap < spaces % gaps'}）：余数 = ${rem}，当前 gap = ${gap} → ${cond ? '++width（多给 1 格）' : '不多给'}`,
        title: buggy
          ? (cond && !(gap < rem) ? `错法多给：gap(${gap}) <= 余数(${rem}) 成立，第 ${gap} 个间隙平白多 1 格！` : `错法判断间隙 ${gap}：width 基础值 + ${cond ? 1 : 0}`)
          : `间隙 ${gap}：${gap} < ${rem} → ${gap < rem ? '是，多给 1 格空格' : '否，只给基础格数'}`,
        text: `spaces % gaps = ${spaces % gaps}，表示「前 ${spaces % gaps} 个间隙」各多 1 格。它们的下标是 0, 1, …, ${Math.max(0, spaces % gaps) - 1}（一共 ${spaces % gaps} 个），所以正确写法必须是严格小于 <。` + (buggy ? `错法写成 <=，当下标 gap 正好等于余数 ${spaces % gaps} 时也满足 <=，会多给整整第 ${rem + 1} 个间隙加 1 格！` : ''),
        tone: buggy && cond !== (gap < rem) ? 'warn' : 'info'
      });
      if (cond) width++;
    }

    const gapStartInLine = line.length;
    line += ' '.repeat(width);
    gapRanges.push([gapStartInLine, line.length]);
    line += words[begin + gap + 1];

    frames.push({
      rows: makeRows(line, { begin: begin, end: end, gapRanges: [gapRanges[gapRanges.length - 1]] }),
      lines: [30, 31],
      vars: { gap: gap, width: width, 'line.size()': line.length, maxWidth: maxWidth },
      caption: `第 30–31 行：填 ${width} 个空格后接上 "${words[begin + gap + 1]}"，当前 line.size() = ${line.length}${line.length > maxWidth ? '（已经超过 maxWidth！）' : ''}`,
      title: `间隙 ${gap} 填了 ${width} 格空格，接上 "${words[begin + gap + 1]}"`,
      text: line.length > maxWidth
        ? `注意右侧格子：当前行已经排了 ${line.length} 格，比 maxWidth = ${maxWidth} 多了 ${line.length - maxWidth} 格（红框标出）！这就是刚才错法多分配空格累积出来的后果。`
        : `当前已拼好的部分是 ${line.length} 格，还差后面的间隙或末尾空格没到，继续下一步。`,
      tone: line.length > maxWidth ? 'warn' : 'info'
    });
  }

  if (line.length > maxWidth) {
    const diff = line.length - maxWidth;
    frames.push({
      rows: makeRows(line, {
        begin: begin, end: end, overflow: true,
        curLabel: '当前行(超长)'
      }),
      line: 33,
      vars: { maxWidth: maxWidth, 'line.size()': line.length, 无符号差值: `size_t 下溢为极大值` },
      caption: `错法触发异常：第 33 行 maxWidth(${maxWidth}) − line.size()(${line.length}) 在 C++ 无符号 size_t 下相减得到极大正数，append 申请超大空间失败，抛出 std::length_error 异常、程序终止！ · 答案JSON："异常:length_error"`,
      title: '错法崩溃：长度差为负导致无符号下溢，抛 std::length_error',
      text: `本行本来应该恰好排满 ${maxWidth} 格，错法因为把第 28 行的 < 改成了 <=，在非左对齐且有空余间隙的行里总会比正确版多分 1 格空格，导致 line.size() 变成 ${line.length}（maxWidth + 1）。第 33 行 line.append(maxWidth - line.size(), ' ') 中 maxWidth 是 int、line.size() 是无符号 size_t，相减被提升为无符号运算：${maxWidth} − ${line.length} 下溢成一个天文数字（约 1.8×10^19），std::string::append 无法分配这么多字符，直接抛出 std::length_error（实测 GCC 报错 what() 为 basic_string::_M_replace_aux，捕获后程序退出码非 0）。这行连 result 都进不去，函数没有正常返回。`,
      tone: 'warn'
    });
    crashed = true;
    break;
  }

  const tailPad = maxWidth - line.length;
  line += ' '.repeat(tailPad);
  frames.push({
    rows: makeRows(line, { begin: begin, end: end, curLabel: '当前行 line' }),
    line: 33,
    vars: { 补尾空格数: tailPad, 'line.size()': line.length },
    caption: `第 33 行 line.append(${maxWidth} − ${maxWidth - tailPad}, ' ')：末尾补 ${tailPad} 格空格，line 长度正好 ${line.length}`,
    title: `右端补齐：line 宽度达到 ${line.length}`,
    text: alignLeft ? `左对齐行把全部剩余空格 ${tailPad} 格都放在右边末尾（左对齐样式）` : (tailPad === 0 ? '两端对齐已经把间隙空格分配得刚刚好，一行里不需要再补额外尾部空格。' : `补上剩余 ${tailPad} 格空格，让整行宽度恰好等于 ${maxWidth}。`),
    tone: 'info'
  });

  result.push(line);
  frames.push({
    rows: makeRows('', { begin: begin, end: end, showCurLine: false }),
    line: 34,
    vars: { 已生成行数: result.length, begin将更新为: end },
    caption: `第 34–35 行 result.push_back(line)，然后 begin = end = ${end} 开始准备下一行`,
    title: `第 ${result.length} 行完成入库："${line.replace(/ /g, '·')}"`,
    text: `上面绿色行是已经排好的结果，下面 words 行里灰掉/未圈的部分是还没排的单词。` + (crashed ? '' : ''),
    tone: 'info'
  });

  begin = end;
}

if (!crashed) {
  const sameIfBuggy = buggy && result.length === correctRef(words, maxWidth).length && result.every((v, i) => v === correctRef(words, maxWidth)[i]);
  frames.push({
    rows: result.map((rLine, r) => ({
      label: `result[${r}]`,
      cells: lineCells(rLine, [], false, true),
      pointers: [],
      boxes: []
    })),
    line: 37,
    vars: { 返回行数: result.length, ...(buggy ? { 与正确解一致: sameIfBuggy } : {}) },
    caption: `while 循环结束，第 37 行 return result（共 ${result.length} 行） · 答案JSON：${JSON.stringify(result)}`,
    title: buggy ? (sameIfBuggy ? '错法本例碰巧正常返回且与正确解一致' : '错法返回结果与正确解不同') : '全部行排版完成，返回 result',
    text: `result 共 ${result.length} 行，每行长度都是 ${maxWidth}（上方每行末尾的 ␣ 就是补在右边的空格）。` + (buggy ? '本例没有任何一行触发「非左对齐且有余数/间隙多分配」的错误（比如每行只有 1 个单词，gaps = 0，内层间隙循环根本没执行），所以错法也正常跑完并给出了与正确解一致的结果。' : ''),
    tone: buggy ? (sameIfBuggy ? 'info' : 'warn') : 'success'
  });
}

function correctRef(ws, mw) {
  const res = [];
  let b = 0;
  const nn = ws.length;
  while (b < nn) {
    let e = b, lt = 0;
    while (e < nn && lt + ws[e].length + (e - b) <= mw) { lt += ws[e].length; e++; }
    const g = e - b - 1, sp = mw - lt, al = (e === nn || g === 0);
    let ln = ws[b];
    for (let gp = 0; gp < g; gp++) {
      let w = 1;
      if (!al) { w = Math.floor(sp / g); if (gp < sp % g) w++; }
      ln += ' '.repeat(w) + ws[b + gp + 1];
    }
    ln += ' '.repeat(Math.max(0, mw - ln.length));
    res.push(ln);
    b = e;
  }
  return res;
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按 “单词1 单词2 ... | maxWidth” 格式输入，例如：a bb c ddd e | 9');
const wsPart = parts[0].trim();
const mwText = parts[1].trim();
if (!wsPart) throw new Error('至少需要一个单词');
const words = wsPart.split(/\s+/).filter(Boolean);
if (words.length > 8) throw new Error('最多演示 8 个单词');
if (words.some(w => !/^[A-Za-z.]{1,14}$/.test(w))) throw new Error('每个单词只能是 1~14 个英文字母（可含句点 .），不能含空格');
if (!/^\d+$/.test(mwText)) throw new Error('竖线右边 maxWidth 必须是正整数');
const maxWidth = Number(mwText);
if (maxWidth < 1 || maxWidth > 30) throw new Error('maxWidth 需为 1~30 的整数');
for (const w of words) {
  if (w.length > maxWidth) throw new Error(`单词 “${w}” 长度 ${w.length} 超过 maxWidth=${maxWidth}，力扣题目保证单词都能放下`);
}
return { words, maxWidth };
"""

SPEC = {
    "id": "68",
    "title": "力扣 68 文本左右对齐（选词与余数间隙分配）",
    "input_label": "选单词序列：",
    "mode_label": "写法对比：",
    "custom_placeholder": "单词1 单词2 ... | maxWidth，如 a bb c ddd e | 9",
    "modes": [
        {"key": "main", "label": "与提交版一致：gap < spaces % gaps", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：gap <= spaces % gaps", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记点名 a bb c ddd e 宽9（错法超长抛异常）", "input": {"words": ["a", "bb", "c", "ddd", "e"], "maxWidth": 9}, "customText": "a bb c ddd e | 9"},
        {"label": "官方例1 16 宽（错法抛异常）", "input": {"words": ["this", "is", "an", "example", "of", "text", "justification."], "maxWidth": 16}, "customText": "this is an example of text justification. | 16"},
        {"label": "笔记变式 a b c ddd 宽8（错法异常）", "input": {"words": ["a", "b", "c", "ddd"], "maxWidth": 8}, "customText": "a b c ddd | 8"},
        {"label": "单间隙反例 a bb 宽5（错法抛异常）", "input": {"words": ["a", "bb"], "maxWidth": 5}, "customText": "a bb | 5"},
        {"label": "碰巧一致：只有单词 a 宽1", "input": {"words": ["a"], "maxWidth": 1}, "customText": "a | 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
