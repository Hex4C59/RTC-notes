from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/139.hpp").read_text(encoding="utf-8").strip()
_new_main = "if (possible[start] && s.compare(start, word.size(), word) == 0) {"
_new_buggy = "if (s.compare(start, word.size(), word) == 0) {"
assert _new_main in CODE_MAIN
CODE_BUGGY = CODE_MAIN.replace(_new_main, _new_buggy)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "橙色指针 end：当前要判断的切分终点（s[0..end-1]）"},
    {"type": "fill", "color": "active", "text": "蓝框格：候选切分缝 start（检查 s[start..end-1] 是否在词典）"},
    {"type": "fill", "color": "green", "text": "绿底格：possible[i]=true，前缀 s[0..i-1] 可拆成词典单词"},
    {"type": "fill", "color": "rose", "text": "错法：不看 possible[start]，只看后缀是否命中词典"},
]
LEGEND_BUGGY = LEGEND_MAIN

GENERATOR_JS = r"""
const s = String(input.s);
const wordDict = input.wordDict.map(String);
const buggy = modeKey === 'buggy';
const frames = [];
const n = s.length;

// 独立参考解：记忆化 DFS 从位置 pos 往后搜
const refMemo = new Array(n + 1).fill(null);
const refDfs = (pos) => {
  if (pos === n) return true;
  if (refMemo[pos] !== null) return refMemo[pos];
  for (const w of wordDict) {
    if (s.startsWith(w, pos) && refDfs(pos + w.length)) return refMemo[pos] = true;
  }
  return refMemo[pos] = false;
};
const refAns = refDfs(0);

const possible = new Array(n + 1).fill(false);
possible[0] = true;
let endCur = -1, startCur = -1, activeWord = '';

const makeRows = (opt = {}) => {
  // 字符行
  const chCells = s.split('').map((ch, idx) => {
    let cls = '';
    if (endCur > 0 && idx < endCur) cls = 'dim';
    if (startCur >= 0 && endCur > startCur && idx >= startCur && idx < endCur) cls = 'compare';
    return { v: ch, cls, hideIndex: true };
  });
  // 缝行（0..n，共 n+1 格）
  const seamCells = possible.map((ok, i) => {
    let cls = ok ? 'answer' : '';
    if (i === endCur) cls = opt.badSet ? 'warn' : 'compare';
    if (opt.srcSeam === i) cls = 'active';
    if (i === n && opt.ansMode) cls = ok ? (ok === refAns ? 'answer' : 'warn') : 'dim';
    return { v: ok ? 'T' : 'F', cls };
  });
  const ptrs = [];
  if (endCur >= 0 && endCur <= n) ptrs.push({ idx: endCur, label: `end=${endCur}`, pos: 'top', color: 'orange' });
  if (startCur >= 0 && startCur <= n && startCur !== endCur) {
    ptrs.push({ idx: startCur, label: `start=${startCur}`, pos: 'bottom', color: 'blue' });
  }
  const rowLabelCh = n > 12 ? 's(字符)' : 's';
  return [
    { label: rowLabelCh, cells: chCells, pointers: [], boxes: [] },
    { label: '缝隙表', cells: seamCells, pointers: ptrs, boxes: [] },
  ];
};

const pushF = (opt) => {
  frames.push({
    rows: makeRows(opt),
    lines: opt.lines,
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushF({
  endCur: -1, lines: [7, 8],
  vars: { s: `"${s}"`, wordDict: '[' + wordDict.map(w => `"${w}"`).join(', ') + ']', possible: 'T, F, F, ...（长度 ' + (n + 1) + '）' },
  caption: `第 7–8 行 possible 开 ${n + 1} 个“缝隙格”（0..${n}），possible[0] = true（空串天然可拆），其余全 false`,
  title: '建立缝隙 DP 表：possible[i] 表示前 i 个字符能否被词典拼出',
  text: '把字符串看成一排字符，字符之间以及首尾共有 n+1 条缝，编号 0 到 n。possible[end] 为真，当且仅当存在某条缝 start < end，使得 possible[start] 已经为真（左段已解决），并且 s[start..end-1] 这段子串正好等于词典里的某个单词。词典里的单词可以重复使用。',
});

for (let end = 1; end <= n; end++) {
  endCur = end; startCur = -1; activeWord = '';
  let found = false;
  let triedText = [];
  for (const word of wordDict) {
    if (word.length > end) {
      triedText.push(`${word}(太长跳过)`);
      pushF({
        endCur: end, lines: [10, 11],
        vars: { end, 当前单词: `"${word}"`, 单词长度: word.length, 原因: `长度 ${word.length} > end ${end}，continue` },
        caption: `end = ${end}，单词 "${word}" 长 ${word.length} > ${end}：第 11 行 continue 跳过`,
        title: `单词 "${word}" 比当前前缀还长，跳过`,
        text: `当前要填的是前 ${end} 个字符能否拼出。候选词 "${word}" 长度 ${word.length} 比 ${end} 大，连位置都放不下，直接试下一个词。`,
      });
      continue;
    }
    const start = end - word.length;
    startCur = start; activeWord = word;
    const match = s.slice(start, end) === word;
    const prefixOk = possible[start];
    const take = buggy ? match : (prefixOk && match);
    triedText.push(`${word}@[${start},${end})`);

    if (take) {
      possible[end] = true;
      found = true;
      pushF({
        endCur: end, startCur: start, srcSeam: start, badSet: buggy && !prefixOk,
        lines: [12, 13, 14, 15],
        vars: {
          end, 单词: `"${word}"`, start,
          子串: `"${s.slice(start, end)}"`, 词典匹配: '是',
          ['possible[' + start + ']']: prefixOk, 检查前缀: buggy ? '错法未检查' : '已检查',
          ['possible[' + end + ']']: true,
        },
        caption: buggy && !prefixOk
          ? `错法第 14 行：s[${start}..${end - 1}] = "${s.slice(start, end)}" 命中 "${word}"，但不看 possible[${start}]=false，强写 possible[${end}] = true`
          : `第 12–15 行：子串 "${s.slice(start, end)}" == "${word}" 且 possible[${start}] = true → possible[${end}] = true，break`,
        title: buggy && !prefixOk
          ? `错法：后缀命中 "${word}"，但前缀 [0..${start - 1}] 根本没解决！`
          : `找到合法切分：possible[${start}] + "${word}" ⇒ possible[${end}] = true`,
        text: buggy && !prefixOk
          ? `词典里确实有 "${word}"，且 s 末尾这段正好是 "${s.slice(start, end)}"。但切分点左边剩下的 s[0..${start - 1}] = "${s.slice(0, start)}" 对应 possible[${start}] = false，说明前半截根本拼不出来！错法删掉了 possible[start] 条件，只看后缀，导致孤立的尾巴也能让整串被误判为可拆分。`
          : `左段 s[0..${start - 1}]（长度 ${start}）已经确认可拼（possible[${start}] = true），末段 "${s.slice(start, end)}" 又正好是词典单词 "${word}"，两段拼起来就是 s[0..${end - 1}]。于是 possible[${end}] = true，内层 break 不用再试其他词。`,
        tone: buggy && !prefixOk ? 'warn' : 'info',
      });
      break;
    } else {
      pushF({
        endCur: end, startCur: start, srcSeam: start,
        lines: [12, 13],
        vars: {
          end, 单词: `"${word}"`, start,
          子串: `"${s.slice(start, end)}"`, 词典匹配: match ? '是' : '否',
          ['possible[' + start + ']']: prefixOk,
        },
        caption: `end = ${end} 试 "${word}"：start=${start}，子串"${s.slice(start, end)}"${match ? '匹配' : '不匹配'}，possible[${start}]=${prefixOk} → 本轮不成立`,
        title: `候选 "${word}" 不能完成切分（${match ? '前缀不可拆' : '子串不在词典'}）`,
        text: match
          ? `虽然后缀 "${s.slice(start, end)}" 等于 "${word}"，但切缝左侧 possible[${start}] = false，左段没法用词典拼出，所以不能切在这里。`
          : `s[${start}..${end - 1}] = "${s.slice(start, end)}" 与单词 "${word}" 不同，这条缝不可用。继续试下一个单词。`,
      });
    }
  }
  endCur = end;
  pushF({
    endCur: end, startCur: -1,
    lines: found ? [] : [9, 10, 19],
    vars: { end, 已试候选: triedText.join('，'), ['possible[' + end + ']']: possible[end] },
    caption: found ? `end = ${end} 已确定为 true` : `end = ${end}：所有能放进来的单词都试完仍不成立，possible[${end}] 保持 false`,
    title: `前缀 s[0..${end - 1}] 判定为 ${possible[end] ? '可拆分 (true)' : '不可拆分 (false)'}`,
    text: possible[end]
      ? `possible[${end}] 已标记为 true，后面更长的前缀可以把 ${end} 当作可靠的中途切缝。`
      : `没有任何一个单词能接在一个“已可拆的前缀缝”后面拼出前 ${end} 个字符，所以 possible[${end}] = false。`,
  });
}

const ans = possible[n];
const wrong = buggy && ans !== refAns;
pushF({
  ansMode: true, endCur: n, startCur: -1,
  lines: [19],
  vars: buggy ? { 错法返回: ans, 正确答案: refAns, 是否一致: wrong ? '否（错判为 true）' : '碰巧一致' } : { 返回: ans },
  caption: `第 19 行 return possible[${n}] = ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: wrong ? `错法返回 true，但正确答案是 false` : `返回 possible[${n}] = ${ans}`,
  text: wrong
    ? `s = "${s}" 无法被词典 ${wordDict.map(w => `"${w}"`).join('、')} 完整拼出，因为开头的 "${s.slice(0, s.lastIndexOf(wordDict.find(w => s.endsWith(w))) || '')}" 没有任何单词能覆盖。错法删掉了 possible[start] 检查，只要结尾撞上词典词就返回 true，属于“只管尾巴、不管前缀”的典型错误。`
    : (buggy
      ? `虽然错法漏掉了 possible[start] 条件，但在本例 s = "${s}" 上最终的返回值恰好与正确答案 ${refAns} 一致（例如确实可从起点完整切分，或末尾本来就不含词典词）。试试 s="xyz" 词典 ["yz"] 看分歧。`
      : `从 possible[0] = true 出发，只有每一步左段都已验证可拆时才向右传递 true，因此 possible[${n}] = ${ans} 严格对应存在一种完整单词切分。`),
  tone: wrong ? 'warn' : 'success',
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按 “字符串 | 词典单词（空格分隔）” 输入，例如 xyz | yz');
const s = parts[0].trim();
const dictPart = parts[1].trim();
if (!/^[a-z]{1,16}$/.test(s)) throw new Error('字符串 s 需为 1~16 个小写英文字母');
const words = dictPart ? dictPart.split(/\s+/) : [];
if (words.length < 1 || words.length > 10) throw new Error('词典需包含 1~10 个单词，用空格分隔');
for (const w of words) {
  if (!/^[a-z]{1,16}$/.test(w)) throw new Error('每个词典单词需为 1~16 个小写字母：' + w);
}
return { s, wordDict: words };
"""

SPEC = {
    "id": "139",
    "title": "力扣 139 单词拆分（前缀缝 DP 与后缀匹配）",
    "input_label": "选 (字符串, 词典)：",
    "mode_label": "写法对比：",
    "custom_placeholder": "s | 单词1 单词2，如 xyz | yz",
    "modes": [
        {"key": "main", "label": "与提交版一致：possible[start] && 子串匹配", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只判 s.compare(...) == 0 漏掉前缀", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 xyz | yz（正 false 错 true）", "input": {"s": "xyz", "wordDict": ["yz"]}, "customText": "xyz | yz"},
        {"label": "官方例1 leetcode | leet code（碰巧一致：正错同 true）", "input": {"s": "leetcode", "wordDict": ["leet", "code"]}, "customText": "leetcode | leet code"},
        {"label": "abc | a ab bc（碰巧一致：正错同 true）", "input": {"s": "abc", "wordDict": ["a", "ab", "bc"]}, "customText": "abc | a ab bc"},
        {"label": "catsandog | cats dog sand and cat（正 false 错 true）", "input": {"s": "catsandog", "wordDict": ["cats", "dog", "sand", "and", "cat"]}, "customText": "catsandog | cats dog sand and cat"},
        {"label": "abab | ab（碰巧一致：正错同 true）", "input": {"s": "abab", "wordDict": ["ab"]}, "customText": "abab | ab"},
        {"label": "a | b（正 false 错 false 碰巧）", "input": {"s": "a", "wordDict": ["b"]}, "customText": "a | b"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
