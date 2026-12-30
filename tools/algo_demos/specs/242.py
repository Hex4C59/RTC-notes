from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/242.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = """#include <string>
#include <array>

class Solution {
public:
    bool isAnagram(std::string s, std::string t) {
        if (s.size() != t.size()) return false;
        std::array<bool, 26> seen{};
        for (char letter : s) {
            seen[letter - 'a'] = true; // 错法：只记“见过”，不记次数
        }
        for (char letter : t) {
            int index = letter - 'a';
            if (!seen[index]) return false; // 只看字母在不在，不管用没用完
        }
        return true;
    }
};"""

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前正在读的字符位置"},
    {"type": "fill", "color": "orange", "text": "本轮要处理的字符 / 正在改动的计数格"},
    {"type": "fill", "color": "green", "text": "已处理完的字符或已清零的计数格"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前正在读的字符位置"},
    {"type": "fill", "color": "orange", "text": "本轮检查的字母（只看 ✓ 是否存在）"},
    {"type": "fill", "color": "green", "text": "seen 表里标记为 true（✓）的字母"},
]

GENERATOR_JS = r"""
const s = String(input.s);
const t = String(input.t);
const buggy = modeKey === 'buggy';
const L = (m, b) => buggy ? b : m;
const isLetter = ch => /^[a-z]$/.test(ch);

// 计算正确答案（用于错法末帧对照）
const correctAnagram = () => {
  if (s.length !== t.length) return false;
  const cnt = {};
  for (const c of s) cnt[c] = (cnt[c] || 0) + 1;
  for (const c of t) {
    if (!cnt[c]) return false;
    cnt[c]--;
  }
  return true;
};
const correctAns = correctAnagram();

// 只展示两串里实际出现的字母，避免 26 列格子太宽溢出
const activeLetters = Array.from(new Set((s + t).split(''))).sort();
const lIdx = (ch) => Math.max(0, activeLetters.indexOf(ch));
const count = {};
activeLetters.forEach(ch => { count[ch] = 0; });
const seen = {};
activeLetters.forEach(ch => { seen[ch] = false; });

const rowsView = (opts) => {
  const sIdx = opts.sIdx;
  const tIdx = opts.tIdx;
  const hotLetter = opts.hotLetter || null;
  const badLetter = opts.badLetter || null;
  const allDone = !!opts.allDone;

  const sCells = s.split('').map((c, i) => {
    let cls = '';
    if (allDone) cls = 'dim';
    else if (tIdx !== undefined && tIdx !== null) cls = 'dim'; // 进入第二轮后 s 已全部加完
    else if (sIdx !== undefined && sIdx !== null) {
      if (i < sIdx) cls = 'dim';
      if (i === sIdx) cls = 'compare';
    }
    return { v: c, cls: cls };
  });
  const sPtr = (sIdx !== undefined && sIdx !== null)
    ? [{ idx: sIdx, label: `s[${sIdx}]='${s[sIdx]}'`, pos: 'top', color: 'blue' }] : [];

  const tCells = t.split('').map((c, i) => {
    let cls = '';
    if (allDone) cls = 'dim';
    else if (tIdx !== undefined && tIdx !== null) {
      if (i < tIdx) cls = 'dim';
      if (i === tIdx) cls = (opts.badT ? 'warn' : 'compare');
    }
    return { v: c, cls: cls };
  });
  const tPtr = (tIdx !== undefined && tIdx !== null)
    ? [{ idx: tIdx, label: `t[${tIdx}]='${t[tIdx]}'`, pos: 'top', color: 'blue' }] : [];

  const cntCells = activeLetters.map(ch => {
    const val = buggy ? (seen[ch] ? '✓' : '—') : count[ch];
    let cls = '';
    if (allDone && !buggy && count[ch] === 0) cls = 'answer';
    if (ch === badLetter) cls = 'warn';
    else if (ch === hotLetter) cls = cls === 'answer' ? 'answer compare' : 'compare';
    return {
      v: count[ch],
      text: `${ch}:${val}`,
      cls: cls,
      hideIndex: true
    };
  });

  return [
    { label: 's', cells: sCells, pointers: sPtr, boxes: [] },
    { label: 't', cells: tCells, pointers: tPtr, boxes: [] },
    { label: '计数', cells: cntCells, pointers: [], boxes: [] }
  ];
};

const tableTip = buggy
  ? '第三行 `字母:✓` 表示这个字母在 s 里出现过（true），`字母:—` 表示没出现过（false）。'
  : '第三行 `字母:数字` 表示这个字母当前还剩多少个可分配（例如 `a:2` 就是字母 a 还剩 2 个）。';

const frames = [];

frames.push({
  rows: rowsView({}),
  line: L(8, 8),
  vars: { 's 长度': s.length, 't 长度': t.length },
  caption: `s 长度 = ${s.length}，t 长度 = ${t.length}；先检查长度是否相等`,
  title: '第 0 步：先比较两串长度',
  text: `重排字母不会改变字符个数。当前 |s| = ${s.length}，|t| = ${t.length}，两者` + (s.length === t.length ? '相等，继续往下建计数表。' : '不相等，不可能互为字母异位词。') + '\n' + tableTip
});

if (s.length !== t.length) {
  frames.push({
    rows: rowsView({}),
    line: L(8, 8),
    vars: { 返回: false },
    caption: `s.size() = ${s.length} ≠ t.size() = ${t.length}，直接短路返回`,
    title: `长度不同（${s.length} vs ${t.length}）：返回 false`,
    text: '第 8 行 `if (s.size() != t.size()) return false;` 条件成立，直接结束，后面的循环一次都不用跑。',
    tone: 'success'
  });
  return frames;
}

// 第一阶段：把 s 的字母放进表里
for (let i = 0; i < s.length; i++) {
  const ch = s[i];
  const prev = count[ch];
  count[ch]++;
  seen[ch] = true;
  frames.push({
    rows: rowsView({ sIdx: i, hotLetter: ch }),
    line: L(11, 11),
    vars: { letter: `'${ch}'`, '剩余数量': count[ch] },
    caption: `读到 s[${i}] = '${ch}'，${buggy ? `把 seen 中 '${ch}' 标成 ✓` : `把 '${ch}' 的剩余计数从 ${prev} 加 1 到 ${count[ch]}`}`,
    title: `第一轮：收到字母 '${ch}'`,
    text: `letter = '${ch}'，对应字母表下标 ${ch.charCodeAt(0) - 97}（a 是 0）。${buggy ? `错法执行 \`seen[index] = true\`，只记它出现过，之前已经是 ✓ 也不会累加。` : `执行 \`++remaining[index]\`，把计数加 1。现在 '${ch}' 累计收到 ${count[ch]} 次。`}`
  });
}

// 第二阶段：从表里取 t 需要的字母
let failed = false;
for (let i = 0; i < t.length; i++) {
  const ch = t[i];
  if (!buggy) {
    const before = count[ch];
    count[ch]--;
    const after = count[ch];
    const neg = after < 0;
    frames.push({
      rows: rowsView({ tIdx: i, hotLetter: ch, badLetter: neg ? ch : null, badT: neg }),
      lines: neg ? [15, 16] : [14, 15],
      vars: { letter: `'${ch}'`, 扣前: before, 扣后: after },
      caption: `取走 t[${i}] = '${ch}'：计数 ${before} − 1 = ${after}${neg ? '（小于 0，欠账了！）' : ''}`,
      title: neg ? `'${ch}' 不够用了（扣成 ${after}）：返回 false` : `扣减 '${ch}'：还剩 ${after}`,
      text: neg
        ? `取之前 remaining 里 '${ch}' 只剩 ${before} 个，t 这次仍要拿走一个，执行 --remaining 后变成 ${after}。负数说明 t 需要的 '${ch}' 比 s 提供的多，第 16 行立即 return false。`
        : `执行 --remaining[index]，'${ch}' 从 ${before} 减到 ${after}。${after === 0 ? '刚好减到 0 表示全部用完，完全合法（所以判断是 < 0 而不是 <= 0）。' : '数量不为负，继续取下一个。'}`,
      tone: neg ? 'success' : 'info'
    });
    if (neg) {
      failed = true;
      break;
    }
  } else {
    const has = !!seen[ch];
    frames.push({
      rows: rowsView({ tIdx: i, hotLetter: ch, badLetter: has ? null : ch, badT: !has }),
      line: L(14, 15),
      vars: { letter: `'${ch}'`, seen值: has },
      caption: `错法检查 t[${i}] = '${ch}' 在 seen 表里是否为 ✓ → ${has ? 'true（在，就放行）' : 'false（不在，返回 false）'}`,
      title: has ? `错法认为 '${ch}' 见过，放行` : `错法发现 '${ch}' 没见过：返回 false`,
      text: has
        ? `错法只看 seen 表里有没有 '${ch}' 这个键。它确实是 true，所以这一轮通过——但错法根本不知道这个字母已经被取走过几次！`
        : `'${ch}' 不在 seen 表里，返回 false。` + (correctAns ? '（注意本题正确结果其实是 true，错法若因其他原因返回 false 也是错的。）' : ''),
      tone: has ? 'info' : 'success'
    });
    if (!has) {
      failed = true;
      break;
    }
  }
}

if (!failed) {
  if (!buggy) {
    frames.push({
      rows: rowsView({ allDone: true }),
      line: 18,
      vars: { 结果: true },
      caption: '两串一样长，每格计数都没变负，所有字母恰好全部清零',
      title: '全部取完且无短缺：返回 true',
      text: '两串长度相等，而计数表从头到尾没出现过负数，说明每个字母取走的次数都不超过 s 里的次数。又因为总数相等，每格剩余之和是 0，非负数之和为 0 只能每格都是 0。两串字母及出现次数完全一致，返回 true。',
      tone: 'success'
    });
  } else if (correctAns) {
    frames.push({
      rows: rowsView({ allDone: true }),
      line: 17,
      vars: { 结果: true },
      caption: '这组输入里错法碰巧也得到了 true',
      title: '返回 true（本例碰巧答对，但逻辑仍有漏洞）',
      text: '这组输入里 t 需要的字母确实都在 s 里且次数也够，错法碰巧答对。切到「aab | abb」预设就能看到它把次数不够的字母也放过去。',
      tone: 'info'
    });
  } else {
    frames.push({
      rows: rowsView({ allDone: true }),
      line: 17,
      vars: { 错法结果: true, 正确答案: false },
      caption: '布尔表只记“出现过”，丢掉了字母出现次数',
      title: '错法结果：返回 true，正确答案应为 false',
      text: `s = "${s}"、t = "${t}" 长度虽相同，但 t 把某个字母多拿了一次。` + (() => {
        const a = {}; for (const c of s) a[c] = (a[c] || 0) + 1;
        const short = {};
        for (const c of t) { a[c] = (a[c] || 0) - 1; }
        const lack = Object.keys(a).filter(k => a[k] < 0).map(k => `'${k}' 缺 ${-a[k]} 个`);
        return `具体缺的是：${lack.join('、')}。错法用布尔值 seen 记“有没有”，把数量短缺漏掉了。`;
      })(),
      tone: 'warn'
    });
  }
}
return frames;
"""

PARSE_JS = r"""
const parts = text.split('|').map(p => p.trim());
if (parts.length !== 2) throw new Error('请用竖线分隔两串，格式如 anagram | nagaram');
const [s, t] = parts;
if (!s.length || !t.length) throw new Error('两串都不能为空');
if (!/^[a-z]+$/.test(s) || !/^[a-z]+$/.test(t)) throw new Error('按原题限制，请输入小写英文字母 a-z');
if (s.length > 12 || t.length > 12) throw new Error('每串最多 12 个字母，方便看清每一步');
return { s: s, t: t };
"""

SPEC = {
    "id": "242",
    "title": "力扣 242 有效的字母异位词（计数表）",
    "input_label": "选字符串对：",
    "mode_label": "写法对比：",
    "custom_placeholder": "格式: s | t（小写字母），如 aab | abb",
    "modes": [
        {"key": "main", "label": "与提交版一致（计数加 1 / 扣减）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：只记字母集合 true/false", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "示例1 anagram/nagaram", "input": {"s": "anagram", "t": "nagaram"}, "customText": "anagram | nagaram"},
        {"label": "示例2 rat/car", "input": {"s": "rat", "t": "car"}, "customText": "rat | car"},
        {"label": "手算例 aab/aba", "input": {"s": "aab", "t": "aba"}, "customText": "aab | aba"},
        {"label": "错法典型 aab/abb", "input": {"s": "aab", "t": "abb"}, "customText": "aab | abb"},
        {"label": "长度不同 ab/a", "input": {"s": "ab", "t": "a"}, "customText": "ab | a"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
