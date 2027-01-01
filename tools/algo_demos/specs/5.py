from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/5.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "for (int right = n - 1; right >= left; --right) {",
    "for (int right = left; right < n; ++right) {",
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前检查的回文区间 [left, right]"},
    {"type": "outline", "color": "purple", "text": "紫框格：内部来源 palindrome[right-1]（上一行保留的真值）"},
    {"type": "fill", "color": "green", "text": "绿底格：palindrome 数组（记录当前行及上一轮结果）"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前检查的区间 [left, right]"},
    {"type": "fill", "color": "rose", "text": "错法内层从左往右：提前把 right-1 覆盖掉，回头再读时已不是上一轮真值"},
    {"type": "fill", "color": "green", "text": "绿底格：palindrome 数组当前内容"},
]

GENERATOR_JS = r"""
const s = String(input.s);
const buggy = modeKey === 'buggy';
const n = s.length;
const frames = [];

// 独立参考解：中心扩展求最长回文
let refStart = 0, refLen = n > 0 ? 1 : 0;
const expand = (l, r) => {
  while (l >= 0 && r < n && s[l] === s[r]) { l--; r++; }
  return r - l - 1;
};
for (let c = 0; c < n; c++) {
  const l1 = expand(c, c), l2 = expand(c, c + 1);
  for (const L of [l1, l2]) {
    if (L > refLen) { refLen = L; refStart = c - Math.floor((L - 1) / 2); }
  }
}
const refAns = s.substr(refStart, refLen);

const pal = new Array(n).fill(false);
let bestStart = 0, bestLength = 1;
let curL = -1, curR = -1, inR = -1, pCur = -1;

const makeRows = (opt = {}) => {
  const sCells = s.split('').map((ch, i) => {
    let cls = '';
    if (curL >= 0 && curR >= 0 && i >= curL && i <= curR) cls = opt.wrongCell ? 'warn' : 'compare';
    return { v: ch, cls, hideIndex: false };
  });
  const sPtrs = [];
  if (curL >= 0 && curL < n) sPtrs.push({ idx: curL, label: `L=${curL}`, pos: 'top', color: 'orange' });
  if (curR >= 0 && curR < n && curR !== curL) sPtrs.push({ idx: curR, label: `R=${curR}`, pos: 'bottom', color: 'green' });
  const pCells = pal.map((v, i) => {
    let cls = v ? 'answer' : '';
    if (i === inR && i !== pCur) cls = 'placeholder';
    if (i === pCur) cls = opt.wrongCell ? 'warn' : 'compare';
    return { v: v ? 1 : 0, cls };
  });
  const pPtrs = [];
  if (pCur >= 0 && pCur < n) pPtrs.push({ idx: pCur, label: `右${pCur}`, pos: 'top', color: 'orange' });
  if (inR >= 0 && inR < n && inR !== pCur) pPtrs.push({ idx: inR, label: `内${inR}`, pos: 'bottom', color: 'purple' });
  return [
    { label: '原串', cells: sCells, pointers: sPtrs, boxes: [] },
    { label: 'pal', cells: pCells, pointers: pPtrs, boxes: [] },
  ];
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  lines: [8, 9, 10],
  vars: { bestStart: 0, bestLength: 1, pal: '[' + pal.map(v => v ? 1 : 0).join(', ') + ']' },
  caption: '初始化 palindrome 全 false，bestStart=0、bestLength=1（单字符默认可作回文）',
  title: '把回文 DP 压成一行 pal：palindrome[j] 表示「以 right=j 结尾的某段是否为回文」',
  text: '要判断子串 s[left..right] 是不是回文，只需看两件事：两端字母是否相等（same），以及去掉两端后的内部 s[left+1..right-1] 是否回文。当长度 ≤ 2 时内部是空串或单字符，天然为真（right-left<2）；长度 ≥ 3 时，「内部段 [left+1, right-1]」的答案恰好等于上一轮 left+1 留下的 palindrome[right-1]！因此外循环 left 必须从 n−1 倒序走到 0：这样 right−1 > left−1，读到的右下标还是上一轮（上一层 left）没被你覆盖的结果。',
});

for (let left = n - 1; left >= 0; left--) {
  const rights = [];
  if (buggy) { for (let r = left; r < n; r++) rights.push(r); }
  else { for (let r = n - 1; r >= left; r--) rights.push(r); }

  curL = left; curR = -1;
  pushF({
    lines: [11],
    vars: { left, 内层方向: buggy ? `错法 right 从 ${left} 递增到 ${n - 1}` : `正解 right 从 ${n - 1} 递减到 ${left}` },
    caption: `外循环 left = ${left}：${buggy ? '内层从左往右（正序）' : '内层从右往左（倒序）'}检查所有右端`,
    title: `第 ${left} 行开始：以 s[${left}]='${s[left]}' 为左端点`,
    text: 'left 每减 1，上一行 palindrome 里保存的就是「以 left+1 为左端」时各右端点的回文真假。本行读取内部状态 palindrome[right-1] 后，会立即写入新的 palindrome[right] 供下一轮使用。',
  });

  for (const right of rights) {
    curR = right; pCur = right; inR = right - 1;
    const same = s[left] === s[right];
    const insideIdx = right - 1;
    // 在写入前读取 pal[right-1]；注意正解倒序时 right-1 < right 尚未被本行写，故保留旧值；
    // 错法正序时 right-1 刚刚在本行更早一步被写过！
    const inside = right - left < 2 || pal[insideIdx];
    const staleRead = buggy && right - left >= 2 && insideIdx >= left && insideIdx < right;
    const beforeVal = pal[right];
    pal[right] = same && inside;
    const length = right - left + 1;
    const prevBestLen = bestLength, prevBestStart = bestStart;
    if (pal[right] && length > bestLength) {
      bestStart = left;
      bestLength = length;
    }

    // 判断该区间真实回文性
    let isPalTrue = true;
    for (let a = left, b = right; a < b; a++, b--) if (s[a] !== s[b]) { isPalTrue = false; break; }
    const wrongCell = buggy && pal[right] !== isPalTrue;

    pushF({
      wrongCell,
      lines: [13, 14, 15, 16, 17, 18, 19],
      vars: {
        left, right, same: same ? 'true' : 'false',
        ['内部来源 pal[' + insideIdx + ']']: (right - left < 2 ? '无需查(长度≤2)' : inside ? 'true' : 'false'),
        ['pal[' + right + ']']: pal[right] ? 'true' : 'false',
        length, bestLength,
      },
      caption: `[${left}, ${right}] = "${s.substring(left, right + 1)}"：两端${same ? '同' : '不同'}，内部${right - left < 2 ? '无需查' : (inside ? 'true' : 'false')}` +
        (staleRead ? `（⚠️ pal[${insideIdx}] 刚被本行覆盖过！）` : '') + ` → ${pal[right] ? 'true' : 'false'}` +
        (pal[right] && length > prevBestLen ? `，刷新最长记录长度 ${length}` : ''),
      title: wrongCell
        ? `错法覆盖依赖：区间 "${s.substring(left, right + 1)}" 本不是回文，却因读到本行刚写的 pal[${insideIdx}] 被判真`
        : `区间 [${left}, ${right}] 判定为 ${pal[right] ? '回文 ✓' : '非回文 ✗'}`,
      text: `第 13–15 行：s[${left}]='${s[left]}' 与 s[${right}]='${s[right]}' ${same ? '相等' : '不相等'}（same=${same}）；内部判断条件 right-left<2 || palindrome[${insideIdx}]，` +
        (right - left < 2
          ? `长度只有 ${length}，不足 3 个字符，内部直接算 true，所以只需两端相等。`
          : `长度 ${length} ≥ 3，内部段是 [${left + 1}, ${right - 1}]，需要查 pal[${insideIdx}]。`) +
        (staleRead
          ? ` 注意！内层循环从左往右走，right 从 ${left} 一路加到 ${right} 的过程中，pal[${insideIdx}] 已经在本轮（left=${left} 这一行）被覆盖成了最新结果 ${inside ? 'true' : 'false'}，而不是上一轮 left=${left + 1} 留下的旧值！正解从右往左遍历时，下标比 right 小的格子本轮还完全没碰过，才能保证读到上一轮旧值。`
          : buggy
            ? ` 当前 right=${right} 是本轮内层的第 ${right - left + 1} 步；只要 right 足够小或长度 ≤ 2，暂时还没踩到「刚被自己覆盖」的坑。`
            : ` 因为内层 right 从右往左递减，比当前 right 小的下标 ${insideIdx} 在本行尚未被改写，里面仍然是上一轮 left+1 保存的内部段回文状态。`) +
        (pal[right] && length > prevBestLen
          ? ` 找到更长回文：s.substr(${left}, ${length}) = "${s.substring(left, right + 1)}"，超过原 bestLength=${prevBestLen}（原 bestStart=${prevBestStart}），更新 bestStart=${bestStart}、bestLength=${bestLength}。`
          : ` 当前长度 ${length} ${pal[right] ? `未超过已有最长长度 bestLength=${bestLength}，不更新记录` : '不是回文，不更新记录'}。`) +
        (wrongCell ? ` 用双指针核对真实字符串：「${s.substring(left, right + 1)}」并不是回文！` : ''),
      tone: wrongCell ? 'warn' : (pal[right] && length > prevBestLen ? 'success' : 'info'),
    });
  }
}

const ans = s.substr(bestStart, bestLength);
curL = bestStart; curR = bestStart + bestLength - 1; pCur = -1; inR = -1;
const wrong = buggy && ans !== refAns;
// 处理多解时：错法返回的子串本身也必须是回文且最长
const isAnsTrue = (t) => { for (let a = 0, b = t.length - 1; a < b; a++, b--) if (t[a] !== t[b]) return false; return true; };
const validWrong = wrong || (buggy && (!isAnsTrue(ans) || ans.length !== refAns.length));
pushF({
  wrongCell: validWrong,
  lines: [23],
  vars: buggy ? { 错法返回: ans || '(空)', 参考正确回文: refAns, bestStart, bestLength } : { 返回: ans, bestStart, bestLength },
  caption: `第 23 行 s.substr(${bestStart}, ${bestLength}) = "${ans}" · 答案JSON：${JSON.stringify(ans)}`,
  title: validWrong ? `错法返回 "${ans}"（正确最长回文为 "${refAns}"，长度 ${refAns.length}）` : `返回子串 "${ans}"（长度 ${ans.length}）`,
  text: validWrong
    ? `错法把内层改成 right 从小到大递增。算到 left=0、right=2 时（例如 abba 中的 "abb"），它把 palindrome[2] 覆盖成了 false，等到随后 right=3 需要查询内部段 [1,2]（也就是 palindrome[2]）的真实旧值时，拿到的却是刚被覆盖掉的假值，于是漏掉真正的长回文。本例正确答案可以是 "${refAns}"，错法只交出 "${ans}"。`
    : (buggy
      ? `本例虽然内层遍历方向反了，但最终 bestStart/bestLength 指向的子串 "${ans}" 恰好也是长度为 ${refAns.length} 的正确最长回文（回文结果不唯一时很容易碰巧选对，如 babad 返回 bab 或 aba 都合法）。试试输入 abba 看分歧。`
      : `left 倒序、right 倒序保证了「读 pal[right−1] 时它还是上一轮旧值、写 pal[right] 时旧值已用完」，一维数组就精确复现了二维回文表，得到最长回文子串 "${ans}"。`),
  tone: validWrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length < 1 || s.length > 10) throw new Error('请输入 1~10 个英文字母组成的字符串，例如 abba 或 cabbad');
if (!/^[A-Za-z]+$/.test(s)) throw new Error('字符串请只包含英文字母（与题目约束一致）');
if (/\s/.test(s)) throw new Error('字符串内请不要包含空格（直接连续输入字符即可）');
if (s.length * (s.length + 1) / 2 > 70) throw new Error('字符串过长导致区间数过多，请控制在 10 个字符以内');
return { s };
"""

SPEC = {
    "id": "5",
    "title": "力扣 5 最长回文子串（一行回文表 + 左端与右端同向倒序更新）",
    "input_label": "选字符串：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~10 个字符，如 abba",
    "modes": [
        {"key": "main", "label": "与提交版一致：内层 right 从右往左 n−1 → left", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：内层 right 从左往右 left → n−1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 abba（正 abba 错 bb）", "input": {"s": "abba"}, "customText": "abba"},
        {"label": "cabbad（正 abba 错 bb）", "input": {"s": "cabbad"}, "customText": "cabbad"},
        {"label": "abcba（正 abcba 错 a）", "input": {"s": "abcba"}, "customText": "abcba"},
        {"label": "abbaa（正 abba 错 aa）", "input": {"s": "abbaa"}, "customText": "abbaa"},
        {"label": "cbbd（碰巧一致：正错同 bb）", "input": {"s": "cbbd"}, "customText": "cbbd"},
        {"label": "aa（碰巧一致：正错同 aa）", "input": {"s": "aa"}, "customText": "aa"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
