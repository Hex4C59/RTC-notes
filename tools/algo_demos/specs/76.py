from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/76.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (need[added] > 0) --missing;", "--missing;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "--missing;" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前窗口 [left, right]"},
    {"type": "dashed", "color": "green", "text": "绿虚线框：已记录的最短覆盖窗口"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前读入或移出的边界字符"},
    {"type": "fill", "color": "green", "text": "需求行绿底格：该字符需求差 <= 0（已不缺）"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前窗口 [left, right]（left > right 时为空）"},
    {"type": "fill", "color": "rose", "text": "红底格：错法多减 missing 后误把不具备覆盖性的窗口当成合格，或越出原窗口继续左删"},
]

GENERATOR_JS = r"""
const s = input.s;
const t = input.t;
const n = s.length;
const buggy = modeKey === 'buggy';
const frames = [];

const need = Array(128).fill(0);
for (let i = 0; i < t.length; i++) need[t.charCodeAt(i)]++;
const codeOf = ch => (ch && ch !== '\0' ? ch.charCodeAt(0) : 0);
// 严格对齐 C++ std::string::operator[]（pos == size() 时返回 '\0'）与 substr 行为
const atCpp = i => (i >= 0 && i < n ? s[i] : '\0');
const substrCpp = (pos, len) => {
  if (pos >= n) return '';
  if (len < 0 || len > n - pos) return s.slice(pos);
  return s.slice(pos, pos + len);
};

const refMinWindow = () => {
  const tc = {};
  for (const c of t) tc[c] = (tc[c] || 0) + 1;
  let bestLen = n + 1, bestPos = -1;
  for (let i = 0; i < n; i++) {
    const cnt = {};
    for (let j = i; j < n; j++) {
      cnt[s[j]] = (cnt[s[j]] || 0) + 1;
      let ok = true;
      for (const c in tc) if ((cnt[c] || 0) < tc[c]) { ok = false; break; }
      if (ok) {
        const L = j - i + 1;
        if (L < bestLen) { bestLen = L; bestPos = i; }
        break;
      }
    }
  }
  return bestPos === -1 ? '' : s.substr(bestPos, bestLen);
};
const correctAns = refMinWindow();

const tLetters = [];
for (const ch of t) if (!tLetters.includes(ch)) tLetters.push(ch);

let missing = t.length;
let bestStart = 0, bestLength = n + 1, left = 0;

const buildRows = (opt = {}) => {
  const boxes = [];
  if (opt.rightIdx !== undefined && left <= opt.rightIdx && left < n) {
    boxes.push({ from: left, to: opt.rightIdx, color: 'blue', style: 'dashed' });
  }
  if (bestLength > 0 && bestLength <= n && bestStart + bestLength <= n) {
    boxes.push({ from: bestStart, to: bestStart + bestLength - 1, color: 'green', style: 'dashed' });
  }
  const sCells = s.split('').map((ch, k) => {
    let cls = '';
    if (opt.warnIdx !== undefined && k === opt.warnIdx) cls = 'warn';
    else if (k === opt.justIdx) cls = 'compare';
    else if (bestLength > 0 && bestLength <= n && k >= bestStart && k < bestStart + bestLength) cls = 'answer';
    else if (opt.rightIdx !== undefined && k > opt.rightIdx) cls = 'dim';
    return { v: ch, cls };
  });
  const needCells = tLetters.map(ch => {
    const v = need[ch.charCodeAt(0)];
    return { v: `${ch}:${v}`, cls: v <= 0 ? 'answer' : 'compare', hideIndex: true };
  });
  return [
    { label: 's', cells: sCells, pointers: [], boxes },
    { label: '需求差', cells: needCells, pointers: [], boxes: [] }
  ];
};

const bestStr = () => (bestLength === n + 1 ? '未找到' : `"${substrCpp(bestStart, bestLength)}"`);
const needDesc = () => tLetters.map(ch => `${ch}差${need[ch.charCodeAt(0)]}`).join('，');

frames.push({
  rows: buildRows({}),
  vars: { missing, bestLength, bestStart, 当前最优: bestStr() },
  line: 14,
  caption: `初始缺口 missing = t 的长度 = ${t.length}（每缺一份字符算 1），bestLength 先设为 n+1 = ${n + 1}`,
  title: '登记 t 的字符份数，初始化缺口 missing',
  text: `need 行只列出 t 中出现的字母，格内格式为「字母:需求差」。正数表示还缺几份，0 表示刚好够，负数表示窗口里多拿了。只有 missing == 0 时窗口才真的覆盖了 t。`,
  tone: 'info'
});

for (let right = 0; right < n; right++) {
  const added = s[right];
  const c = added.charCodeAt(0);
  const oldNeed = need[c];
  let helped = need[c] > 0;
  if (buggy || need[c] > 0) missing--;
  need[c]--;

  const addText = buggy
    ? (helped
        ? `错法无条件执行 --missing：added = "${added}" 本来缺 ${oldNeed} 份，减后需求差为 ${need[c]}，missing 从 ${missing + 1} 减到 ${missing}（本步恰好确实补了缺口）。`
        : `错法无条件执行 --missing：added = "${added}" 需求差原本只有 ${oldNeed}（0 表示已够、负数表示多余），这一份并没有补任何缺口，但错法硬把 missing 从 ${missing + 1} 减到 ${missing}，把多出来的字符当成了目标缺口来抵消！`)
    : (helped
        ? `need["${added}"] 加入前为 ${oldNeed} > 0，说明这一份补上了真缺口，missing 减 1 变为 ${missing}；随后需求差减 1 变为 ${need[c]}。`
        : `need["${added}"] 加入前为 ${oldNeed}（不缺它），不减少 missing（仍为 ${missing}）；只把需求差减 1 记为多余（变为 ${need[c]}），多余字符不能替其他字母补缺。`);

  frames.push({
    rows: buildRows({ rightIdx: right, justIdx: right }),
    vars: { right, left, missing, 新读入: added, bestLength },
    lines: buggy ? [17, 18, 19] : [17, 18, 19],
    caption: `right = ${right} 加入 "${added}" 后，窗口为 [${left}, ${right}]（若 left 未越过右端），missing = ${missing}`,
    title: buggy ? `right = ${right}：错法把缺口减为 ${missing}` : `right = ${right}：读入 "${added}"，missing = ${missing}`,
    text: addText,
    tone: buggy && !helped ? 'warn' : 'info'
  });

  let guard = 0;
  while (missing === 0) {
    guard++;
    if (guard > n + 3) throw new Error('76 生成器异常：收缩循环未按预期终止');
    const length = right - left + 1;
    const improved = length < bestLength;
    if (improved) { bestLength = length; bestStart = left; }

    const weirdLen = length <= 0;
    frames.push({
      rows: buildRows({ rightIdx: right, warnIdx: weirdLen || left > right ? left : undefined }),
      vars: { right, left, length, bestLength, bestStart },
      lines: improved ? [21, 22, 23, 24, 25] : [21, 22],
      caption: `收缩检查：当前长度 ${right} - ${left} + 1 = ${length}，历史最短 bestLength = ${bestLength}`,
      title: improved ? `记录更短窗口：长度 ${length}（起点 ${left}）` : `当前长度 ${length} 未短于 bestLength（${bestLength}）`,
      text: weirdLen
        ? `注意：因为错法让 missing 失真，left(${left}) 已经越过 right(${right})，算出的长度只有 ${length}！若它比 bestLength 小还会被当成「更短」记下来，产生根本不存在的短答案。`
        : `当前窗口从 ${left} 到 ${right} 共 ${length} 格，${improved ? `比原纪录 ${bestLength} 短，更新 bestLength = ${bestLength}、bestStart = ${bestStart}（先记位置不复制串）` : `不比原纪录短，保留原 best`}。`,
      tone: weirdLen ? 'warn' : (improved ? 'success' : 'info')
    });

    const leftBefore = left;
    const removed = atCpp(left);
    const oldRemNeed = need[codeOf(removed)];
    need[codeOf(removed)]++;
    let remChangedMissing = false;
    if (need[codeOf(removed)] > 0) { missing++; remChangedMissing = true; }
    const outsideWindow = left > right;
    left++;

    frames.push({
      rows: buildRows({ rightIdx: right, warnIdx: outsideWindow ? leftBefore : undefined, justIdx: leftBefore < n ? leftBefore : undefined }),
      vars: { left, missing, 移出位置: leftBefore, bestLength },
      lines: [26, 27, 28, 29, 30],
      caption: `左端从 ${leftBefore} 移到 ${left}，missing = ${missing}（${missing === 0 ? '窗口仍合格，继续收缩' : '重新缺字，退出收缩去扩右端'}）`,
      title: `移出 s[${leftBefore}] = "${removed === '\0' ? '\\0(串尾)' : removed}"，left 变为 ${left}`,
      text: (outsideWindow
          ? `left(${leftBefore}) 已在原窗口 [·, ${right}] 之外，C++ 读到串中后面的字符或串尾结束符 '\\0'。`
          : `窗口左格 s[${leftBefore}] = "${removed}" 被移出，`) +
        `need 加 1 后从 ${oldRemNeed} 变为 ${need[codeOf(removed)]}，` +
        (remChangedMissing
          ? `需求差变成正数（开始缺它了），missing 加 1 变为 ${missing}。`
          : `需求差仍不大于 0（多出来的余量足够吸收这次删除），missing 保持 ${missing} 不变。`),
      tone: outsideWindow ? 'warn' : 'info'
    });
  }
}

const got = bestLength === n + 1 ? '' : substrCpp(bestStart, bestLength);
const same = got === correctAns;
frames.push({
  rows: buildRows({}),
  vars: { bestLength, bestStart, 返回子串: got === '' ? '""(空串)' : `"${got}"`, 正确答案: correctAns === '' ? '""(空串)' : `"${correctAns}"` },
  lines: bestLength === n + 1 ? [32, 33] : [33],
  caption: `循环结束，bestLength = ${bestLength} · 答案JSON：${JSON.stringify(got)}`,
  title: buggy
    ? (same ? `错法本例碰巧返回正确结果 "${got}"` : `错法返回 "${got}"（正确应为 "${correctAns}"）`)
    : (got === '' ? '从未覆盖目标，返回空串 ""' : `返回最短覆盖子串 "${got}"`),
  text: buggy
    ? (same
        ? `本例虽然中途对缺口判断有误，最后返回值恰好与正解 "${correctAns}" 相同。换 AB 找 AA 或 ABAAC 找 AAC 就能看到明显错答。`
        : `错法在加入任何字符（包括 t 不需要的字符）时都执行 --missing，导致 missing 提前归零、收缩循环在不该停的位置记下了不覆盖 t 的子串（甚至在空窗上算出 0 或负长度）。正确答案是 "${correctAns}"。`)
    : `bestLength 与 bestStart 记录的是整个扫描过程中出现过的最短合法窗口，按它截取原文返回，避免每次更新都复制字符串。`,
  tone: buggy && !same ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = text.split('|').map(x => x.trim());
if (parts.length !== 2 || !parts[0] || !parts[1]) throw new Error('请按 “s | t” 格式输入，例如 ABAAC | AAC');
const [s, t] = parts;
if (!/^[A-Za-z]+$/.test(s) || !/^[A-Za-z]+$/.test(t)) throw new Error('s 和 t 只能包含英文字母（区分大小写）');
if (s.length > 16 || t.length > 6) throw new Error('长度超限：s 最多 16 字符，t 最多 6 字符');
return { s, t };
"""

SPEC = {
    "id": "76",
    "title": "力扣 76 最小覆盖子串（缺口计数与先记后删）",
    "mode_label": "写法对比：",
    "input_label": "选原文和目标：",
    "custom_placeholder": "自定义如 ABAAC | AAC（英文字母，s≤16，t≤6）",
    "modes": [
        {"key": "main", "label": "与提交版一致：补缺才减 missing", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：加入字符都 --missing", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 ABAAC / AAC（正 AAC 错 AA）", "input": {"s": "ABAAC", "t": "AAC"}, "customText": "ABAAC | AAC"},
        {"label": "官方例1（正 BANC 错空串）", "input": {"s": "ADOBECODEBANC", "t": "ABC"}, "customText": "ADOBECODEBANC | ABC"},
        {"label": "笔记错例 AB / AA（正空串 错 AB）", "input": {"s": "AB", "t": "AA"}, "customText": "AB | AA"},
        {"label": "份数不够 a / aa（正空串）", "input": {"s": "a", "t": "aa"}, "customText": "a | aa"},
        {"label": "大小写不同 abB / AB（正空串）", "input": {"s": "abB", "t": "AB"}, "customText": "abB | AB"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
