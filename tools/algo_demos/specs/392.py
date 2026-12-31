from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/392.hpp").read_text(encoding="utf-8").strip()

# 笔记指定的错法：只检查 s 的每个字符是否在 t 中出现过（t.find(c) != npos），不管顺序与次数。
CODE_BUGGY = """#include <string>

class Solution {
public:
    bool isSubsequence(std::string s, std::string t) {
        for (char c : s) {
            if (t.find(c) == std::string::npos) {
                return false;
            }
        }
        return true;
    }
};"""

LEGEND_MAIN = [
    {"type": "badge", "color": "green", "text": "wanted 指针：s 中下一个还在等的字符下标"},
    {"type": "badge", "color": "blue", "text": "蓝色 index 指针：t 中当前扫描的字符"},
    {"type": "fill", "color": "green", "text": "绿底格：s 中已经按顺序匹配上的前缀"},
    {"type": "fill", "color": "orange", "text": "橙底格：t 中刚刚用来匹配成功的那个字符"},
]
LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "紫色 found 框：t.find(c) 第一次找到的位置"},
    {"type": "fill", "color": "green", "text": "绿底格：s 中已经能在 t 里找到对应字符的位置"},
    {"type": "fill", "color": "rose", "text": "红底格：在 t 里找不到该字符"},
]

GENERATOR_JS = r"""
const s = String(input.s);
const t = String(input.t);
const buggy = modeKey === 'buggy';
const frames = [];

const makeRows = (matchedCount, tIdx = -1, foundIdx = -1, curS = -1, badS = -1, finished = false) => {
  const sCells = s.length
    ? s.split('').map((ch, idx) => {
      let cls = idx < matchedCount ? 'answer' : '';
      if (idx === curS && idx >= matchedCount) cls = 'compare';
      if (idx === badS) cls = 'warn';
      const ring = (idx === curS || idx === badS) ? (idx === badS ? 'rose-solid' : 'green-solid') : '';
      return { v: ch, cls, ring };
    })
    : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  const sPtrs = [];
  if (s.length > 0) {
    if (matchedCount < s.length) sPtrs.push({ idx: matchedCount, label: `wanted=${matchedCount}`, pos: 'bottom', color: 'green' });
    else sPtrs.push({ idx: s.length, label: `wanted=${s.length}（全匹配）`, pos: 'bottom', color: 'green' });
  }

  const tCells = t.length
    ? t.split('').map((ch, idx) => {
      let cls = '';
      if (idx === tIdx) cls = 'active';
      if (idx === foundIdx) cls = 'answer';
      return { v: ch, cls, ring: idx === foundIdx ? 'green-solid' : '' };
    })
    : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  const tPtrs = (tIdx >= 0 && tIdx < t.length) ? [{ idx: tIdx, label: 't 扫描处', pos: 'top', color: 'blue' }] : [];

  return [
    { label: 's', cells: sCells, pointers: sPtrs, boxes: [] },
    { label: 't', cells: tCells, pointers: tPtrs, boxes: [] }
  ];
};

if (!buggy) {
  let wanted = 0;
  frames.push({
    rows: makeRows(0),
    line: 7,
    vars: { wanted: 0, 's.size()': s.length },
    caption: `wanted = 0：从 s 的第 0 个字符开始等匹配；外层指针沿 t 从左到右只前进不回头`,
    title: '双指针思路：在 t 的顺序里依次认领 s 的字符',
    text: 'wanted 表示「s 里下一个想匹配的字符下标」。扫描 t 时，一旦遇到和 s[wanted] 相同的字符就让 wanted 加 1。这样 s 被匹配到的字符下标必然严格递增，顺序天然不会乱。',
    tone: 'info'
  });

  let brokeEarly = false;
  for (let idxT = 0; idxT < t.length; idxT++) {
    const letter = t[idxT];
    if (wanted === s.length) {
      frames.push({
        rows: makeRows(wanted, idxT),
        line: 9,
        vars: { wanted: wanted, letter: `'${letter}'`, 条件: true },
        caption: `第 9 行 wanted(${wanted}) == s.size()(${s.length})：s 已经全部匹配完了，直接 break 不再往后扫 t`,
        title: 's 的所有字符都已按顺序找到，提前收工',
        text: `此时再往后看 t 的剩余字符已经没有意义，第 9 行 break 跳出循环去执行第 12 行返回 true。`,
        tone: 'success'
      });
      brokeEarly = true;
      break;
    }

    const hit = letter === s[wanted];
    const targetCh = s[wanted];
    const beforeW = wanted;
    if (hit) wanted++;

    frames.push({
      rows: makeRows(wanted, idxT, hit ? idxT : -1, hit ? -1 : wanted),
      lines: hit ? [8, 10] : [8, 10],
      vars: { letter: `'${letter}'`, wanted: wanted, '目标s[wanted]': hit ? `'${targetCh}'` : `'${s[wanted]}'` },
      caption: hit
        ? `t[${idxT}] = '${letter}' == s[${beforeW}]：匹配成功！wanted 从 ${beforeW} 加到 ${wanted}`
        : `t[${idxT}] = '${letter}' ≠ s[${wanted}]('${s[wanted]}')：不是我们要等的字符，wanted 停在 ${wanted} 不动`,
      title: hit ? `在 t 里认领了 s[${beforeW}] = '${letter}'` : `t 的 '${letter}' 用不上，跳过`,
      text: hit
        ? `第 10 行 if (letter == s[wanted]) 成立，执行 ++wanted。s 的前 ${wanted} 个字符已经按顺序在 t 里找到了（绿底标出），现在 s 还在等的下一个字符是 ${wanted < s.length ? `"${s[wanted]}"（下标 ${wanted}）` : '没有了（s 已全齐）'}。`
        : `当前 t 的这个字符不是 s 目前想要的 '${s[wanted]}'。绝不能先拿后面的字符去凑，否则会打乱 s 的先后顺序，所以直接看 t 的下一个字符。`,
      tone: 'info'
    });
  }

  const ans = wanted === s.length;
  frames.push({
    rows: makeRows(wanted, -1),
    line: 12,
    vars: { wanted: wanted, 's.size()': s.length, 返回值: ans },
    caption: `第 12 行 return (wanted == s.size())：wanted = ${wanted}，s.size() = ${s.length}，返回 ${ans} · 答案JSON：${ans}`,
    title: ans ? `返回 true：s = "${s}" 是 t 的子序列` : `返回 false：s 还剩 ${s.length - wanted} 个字符没匹配上`,
    text: ans
      ? `s 的所有 ${s.length} 个字符都按原顺序在 t 中依次出现了，所以返回 true。`
      : `t 从头到尾扫完了（${brokeEarly ? '' : 't 已遍历结束'}），wanted 停在 ${wanted}，说明 s 的第 ${wanted} 个字符 '${s[wanted]}' 以及它后面的部分没能按顺序在 t 中全部出现，返回 false。`,
    tone: ans ? 'success' : 'info'
  });
} else {
  // 错法：只查每个字符是否在 t 中出现过，不管顺序也不管是否重复使用同一个位置。
  frames.push({
    rows: makeRows(0),
    line: 6,
    vars: { s: `"${s}"`, t: `"${t}"` },
    caption: '错法思路：对 s 的每一个字符 c，只判断 t.find(c) != npos（t 里有没有出现过 c），完全不查先后顺序与位置复用',
    title: '错法开始：把「子序列」误当成「字符都出现过」',
    text: '子序列必须满足两点：① s 的每个字符都在 t 里；② 它们在 t 中出现的先后顺序要和 s 一致（而且两个字符位置不能共用同一个 t 下标）。错法只检查了条件①。',
    tone: 'warn'
  });

  let matchedCount = 0;
  let failed = false;
  for (let k = 0; k < s.length; k++) {
    const c = s[k];
    const pos = t.indexOf(c);
    const found = pos !== -1;
    frames.push({
      rows: makeRows(matchedCount, -1, found ? pos : -1, k, found ? -1 : k),
      lines: [6, 7],
      vars: { c: `'${c}'`, 't.find(c)': found ? pos : 'npos（没找到）' },
      caption: `错法检查 s[${k}] = '${c}'：t.find('${c}') = ${found ? '下标 ' + pos : 'npos'} → ${found ? '认为通过' : '判定不存在，准备 return false'}`,
      title: found ? `错法：t 里有 '${c}'（首次出现在下标 ${pos}）` : `错法：t 里找不到 '${c}'`,
      text: found
        ? `t 中第一次出现 '${c}' 的下标是 ${pos}（绿色框出）。注意错法每次都只找「第一次出现的位置」，既不关心它是否在上一轮找到的位置之后，也不关心前面是不是已经用过了它。`
        : `t.find('${c}') 返回 npos，错法第 8 行直接 return false。`,
      tone: found ? 'info' : 'warn'
    });
    if (!found) {
      failed = true;
      frames.push({
        rows: makeRows(matchedCount, -1, -1, -1, k),
        line: 8,
        vars: { 返回值: false },
        caption: `错法第 8 行 return false · 答案JSON：false`,
        title: '错法返回 false',
        text: `字符 '${c}' 在 t 里根本没出现，这次错法和正确解法结论一致（都不是子序列）。`,
        tone: 'info'
      });
      return frames;
    }
    matchedCount++;
  }

  frames.push({
    rows: makeRows(matchedCount, -1, -1),
    line: 11,
    vars: { 返回值: true },
    caption: `错法循环走完：s 的每个字符都能在 t 里找到（哪怕顺序反了或复用了同一个字符），错法 return true · 答案JSON：true`,
    title: `错法返回 true：但 s = "${s}" 未必是 t 的子序列`,
    text: `错法只确认了每个字母都在 t 里露过脸，就返回了 true。如果 s 的字符顺序和 t 不一致（例如 s="ca", t="abc"），或者 s 需要的重复次数多于 t 提供的次数（例如 s="aa", t="a"，两次都拿同一个 t[0] 去充数），错法都会误判成 true。`,
    tone: 'warn'
  });
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按 “s | t” 格式输入，例如 ca | abc（空串可留空，如 a|）');
const s = parts[0].trim(), t = parts[1].trim();
if (s.length > 8) throw new Error('s 最多 8 个字符');
if (t.length > 16) throw new Error('t 最多 16 个字符');
if (!/^[a-z]*$/.test(s) || !/^[a-z]*$/.test(t)) throw new Error('s 和 t 只能包含小写英文字母 a-z');
return { s, t };
"""

SPEC = {
    "id": "392",
    "title": "力扣 392 判断子序列（顺序双指针 vs 只查字符存在）",
    "input_label": "选 (s, t)：",
    "mode_label": "写法对比：",
    "custom_placeholder": "s | t，如 ca | abc",
    "modes": [
        {"key": "main", "label": "与提交版一致：按顺序双指针匹配", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只判断每个字符在 t 中出现过", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 s=ca t=abc（正 false，错 true）", "input": {"s": "ca", "t": "abc"}, "customText": "ca | abc"},
        {"label": "复用同字符 s=aa t=a（正 false，错 true）", "input": {"s": "aa", "t": "a"}, "customText": "aa | a"},
        {"label": "官方例 ace | abcde（碰巧一致 true）", "input": {"s": "ace", "t": "abcde"}, "customText": "ace | abcde"},
        {"label": "官方例 axc | ahbgdc（碰巧一致 false）", "input": {"s": "axc", "t": "ahbgdc"}, "customText": "axc | ahbgdc"},
        {"label": "空 s 与空 t（碰巧一致 true）", "input": {"s": "", "t": ""}, "customText": " | "},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
