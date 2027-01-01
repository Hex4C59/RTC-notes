from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/32.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("ending[i] = before + 2 + inside;", "ending[i] = inside + 2;")
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前右括号位置 i"},
    {"type": "outline", "color": "blue", "text": "蓝框格：跳过内部段找到的配对左括号 open"},
    {"type": "fill", "color": "purple", "text": "紫底格：open 左边相邻的前段合法长度 ending[open-1]"},
    {"type": "fill", "color": "green", "text": "绿底格：ending 数组（以该位置结尾的最长合法长度）"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前右括号位置 i"},
    {"type": "fill", "color": "rose", "text": "错法只写 inside+2，漏加左边紧贴的相邻合法段 ending[open-1]"},
    {"type": "fill", "color": "green", "text": "绿底格：ending 当前内容"},
]

GENERATOR_JS = r"""
const s = String(input.s);
const buggy = modeKey === 'buggy';
const n = s.length;
const frames = [];

// 独立参考解：栈匹配求最长合法括号
const st = [-1];
let refBest = 0;
for (let i = 0; i < n; i++) {
  if (s[i] === '(') st.push(i);
  else {
    st.pop();
    if (!st.length) st.push(i);
    else refBest = Math.max(refBest, i - st[st.length - 1]);
  }
}

const ending = new Array(n).fill(0);
let best = 0;
let curI = -1, openIdx = -1, befIdx = -1, eCur = -1, eBad = false;

const makeRows = () => {
  const sCells = s.split('').map((ch, i) => {
    let cls = '';
    if (i === curI) cls = 'compare';
    else if (i === openIdx) cls = 'active';
    else if (befIdx >= 0 && openIdx >= 0 && i >= openIdx - (befIdx >= 0 ? 0 : 0) - 1 && i === befIdx) cls = 'placeholder';
    if (i === befIdx) cls = 'placeholder';
    return { v: ch, cls, hideIndex: false };
  });
  const sPtrs = [];
  if (curI >= 0 && curI < n) sPtrs.push({ idx: curI, label: `i=${curI}`, pos: 'top', color: 'orange' });
  if (openIdx >= 0 && openIdx < n && openIdx !== curI) sPtrs.push({ idx: openIdx, label: `开${openIdx}`, pos: 'bottom', color: 'blue' });

  const eCells = ending.map((v, i) => {
    let cls = v > 0 ? 'answer' : '';
    if (i === openIdx) cls = 'active';
    if (i === befIdx) cls = 'written';
    if (i === eCur) cls = eBad ? 'warn' : 'compare';
    return { v, cls };
  });
  const ePtrs = [];
  if (eCur >= 0 && eCur < n) ePtrs.push({ idx: eCur, label: `end[${eCur}]`, pos: 'top', color: 'orange' });
  if (befIdx >= 0 && befIdx < n && befIdx !== eCur) ePtrs.push({ idx: befIdx, label: `前段${befIdx}`, pos: 'bottom', color: 'purple' });

  return [
    { label: '括号串', cells: sCells, pointers: sPtrs, boxes: [] },
    { label: 'ending', cells: eCells, pointers: ePtrs, boxes: [] },
  ];
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(),
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  lines: [9, 10],
  vars: { ending: '[' + ending.join(', ') + ']', best: 0 },
  caption: `初始化 ending 全 0（长度 ${n}），best = 0`,
  title: 'ending[i] 只记录「必须以位置 i 结尾」的最长合法括号子串长度',
  text: '题目要的是最长合法「子串」（中间不能断开，必须连续）。固定右端点 i：如果 s[i] 是左括号 \'(\'，没有任何以它结尾的合法子串，ending[i] 保持 0。如果 s[i] 是右括号 \')\'，它前面紧邻的合法段长度是 ending[i−1]（这就是 inside）。跳过这段合法段后，真正能和当前 \')\' 配对的 \'(\' 在下标 open = i − inside − 1。配对成功后，还要把紧贴 open 左边的那段合法段（长度 ending[open−1]，记作 before）一起接进来！',
});

for (let i = 1; i < n; i++) {
  curI = i; openIdx = -1; befIdx = -1; eCur = i; eBad = false;
  if (s[i] !== ')') {
    pushF({
      lines: [11, 12],
      vars: { i, 当前字符: s[i], ['ending[' + i + ']']: 0 },
      caption: `s[${i}] = '(' 是左括号：以它结尾不可能有合法子串，ending[${i}] 保持 0`,
      title: `位置 i = ${i} 是 '('：跳过，ending[${i}] = 0`,
      text: '合法括号子串必须以右括号收尾（一个以左括号结尾的串显然不平衡）。因此遇到左括号直接继续下一个位置。',
    });
    continue;
  }

  const inside = ending[i - 1];
  const open = i - inside - 1;
  openIdx = open;
  if (open < 0 || s[open] !== '(') {
    pushF({
      lines: [13, 14, 15],
      vars: { i, inside, open, 原因: open < 0 ? 'open 越过左边界 < 0' : `s[${open}] 不是左括号` },
      caption: `s[${i}] = ')'，inside = ending[${i - 1}] = ${inside}，open = ${i} − ${inside} − 1 = ${open} → 左界越界/非 '('，无法配对`,
      title: `open = ${open} ${open < 0 ? '小于 0（跳出了字符串左边界）' : `处的字符是 '${s[open]}' 不是 '('`}，当前右括号配不上对`,
      text: `先用 inside = ending[${i - 1}] = ${inside} 跳过前面已经完整配对的一段，再往前看一位 open = i − inside − 1 = ${open}。${open < 0 ? '这个位置已经在字符串外面了，说明当前右括号左边没有足够的左括号来配它。' : '那里不是左括号，说明中间隔着没配上的右括号。'}因此 ending[${i}] 只能留 0（第 15 行 continue）。`,
      tone: 'info',
    });
    continue;
  }

  const before = open > 0 ? ending[open - 1] : 0;
  befIdx = open > 0 ? open - 1 : -1;
  ending[i] = buggy ? inside + 2 : before + 2 + inside;
  best = Math.max(best, ending[i]);

  // 计算以 i 结尾的真实最长合法长度
  let trueLen = 0;
  for (let L = 2; L <= i + 1; L += 2) {
    const sub = s.substr(i - L + 1, L);
    let bal = 0, ok = true;
    for (const ch of sub) { bal += ch === '(' ? 1 : -1; if (bal < 0) { ok = false; break; } }
    if (ok && bal === 0) { trueLen = L; break; }
  }
  eBad = buggy && ending[i] !== trueLen;

  pushF({
    lines: [16, 17, 18],
    vars: {
      i, inside, open, before,
      ['ending[' + open + '] 的左前段 before']: before,
      ...(buggy ? { 错法公式: `inside + 2 = ${inside} + 2 = ${ending[i]}（漏了 before=${before}）` } : { 正解公式: `before + 2 + inside = ${before} + 2 + ${inside} = ${ending[i]}` }),
      当前best: best,
      ...(eBad ? { 真实应为: trueLen } : {}),
    },
    caption: buggy
      ? `错法 ending[${i}] = inside + 2 = ${inside} + 2 = ${ending[i]}（漏掉了 open 左边的相邻合法段 before = ${before}）`
      : `第 17 行 ending[${i}] = before(${before}) + 2 + inside(${inside}) = ${ending[i]}，best = ${best}`,
    title: eBad
      ? `错法漏接左边相邻合法段：只算了 ${ending[i]}，漏掉左边紧挨着的 before = ${before}，真实长度是 ${trueLen}`
      : `配对成功！open=${open}，拼上「前段 ${before} + 本对 2 + 内部 ${inside}」= ${ending[i]}`,
    text: `1) 当前右括号 i=${i} 与跳过 inside=${inside} 后的 open=${open}（字符 '${s[open]}'）配成一对，贡献 2 个字符；` +
      `2) open 与 i 之间包着的正好是一段长度为 inside=${inside} 的合法串，也算在内；` +
      `3) 关键在 open 的左边：下标 open−1（即 ${open - 1}）如果紧挨着一段合法括号，长度是 ending[${open - 1}] = ${before}。` +
      (buggy
        ? `错法只写 ending[${i}] = inside + 2，把第 3 部分的 before=${before} 整段丢掉了！合法子串必须连续，( ) 和 ( ) 只要挨着就是一个长 4 的连续合法串，不能把它们拆开只算其中一对。`
        : `正解把这三段连续拼起来：before(${before}) + 本对(2) + 内部(${inside}) = ${ending[i]}。`),
    tone: eBad ? 'warn' : 'success',
  });
}

const ans = best;
const wrong = buggy && ans !== refBest;
curI = -1; openIdx = -1; befIdx = -1; eCur = -1; eBad = wrong;
pushF({
  lines: [21],
  vars: buggy ? { 错法返回: ans, 正确答案: refBest, 最终ending: '[' + ending.join(', ') + ']' } : { 返回: ans, 最终ending: '[' + ending.join(', ') + ']' },
  caption: `第 21 行 return best = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 ${ans}，正确答案长度是 ${refBest}` : `返回 best = ${ans}`,
  text: wrong
    ? `错法每次只写 ending[i] = inside + 2，相当于每对括号都「各自为政」，永远不把左边紧邻的兄弟合法段接起来。因此碰到 "()()" 时只能报 2 而丢掉 4，碰到复杂嵌套拼接时也会丢掉前段长度。本例正确最长合法子串长度是 ${refBest}，错法报了 ${ans}。`
    : (buggy
      ? `本例没有出现「两段非空合法子串左右紧邻拼接」的情况（例如每段合法子串左边要么是 unmatched 右括号、要么超出左界），错法漏掉的 before 恰好都是 0，所以返回 ${ans} 与正确答案碰巧一致。试试 ()() 或 ()(()) 看分歧。`
      : `跳过内部段定位 open，再把左前段 before、当前对 2、内部段 inside 三段相加，既处理了相邻拼接也处理了层层嵌套，得到正确长度 ${ans}。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (s.length === 0 || s === '-') return { s: '' };
if (s.length > 20) throw new Error('括号串请不超过 20 个字符，便于逐格展示');
if (!/^[()]+$/.test(s)) throw new Error('括号串只能包含 ( 和 )，例如 ()() 或 ()(())');
return { s };
"""

SPEC = {
    "id": "32",
    "title": "力扣 32 最长有效括号（跳过内部段找 open + 接上左前段 before）",
    "input_label": "选括号串：",
    "mode_label": "写法对比：",
    "custom_placeholder": "只含 ( 和 )，最多 20 字符，如 ()()",
    "modes": [
        {"key": "main", "label": "与提交版一致：ending[i] = before + 2 + inside", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：ending[i] = inside + 2（漏左前段）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 ()()（正 4 错 2）", "input": {"s": "()()"}, "customText": "()()"},
        {"label": "嵌套拼接 ()(())（正 6 错 4）", "input": {"s": "()(())"}, "customText": "()(())"},
        {"label": "嵌套 (()())（正 6 错 2）", "input": {"s": "(()())"}, "customText": "(()())"},
        {"label": "双重相邻 ()()()（正 6 错 2）", "input": {"s": "()()()"}, "customText": "()()()"},
        {"label": "(()（碰巧一致：正错同 2）", "input": {"s": "(()"}, "customText": "(()"},
        {"label": "())（碰巧一致：正错同 2）", "input": {"s": "())"}, "customText": "())"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
