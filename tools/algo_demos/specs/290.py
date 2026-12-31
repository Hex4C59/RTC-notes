from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/290.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("return !(input >> word);", "return true; // 错法：直接 true，不查剩余词")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "return true; // 错法" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮 pattern 中的字母或正在配对的单词"},
    {"type": "fill", "color": "green", "text": "绿底格：已完成配对的字母/单词，或已写入的映射条目"},
    {"type": "fill", "color": "rose", "text": "红底格：冲突项 / 多出来无人对应的单词（return false）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在配对的字母或单词"},
    {"type": "fill", "color": "green", "text": "绿底格：已成功配对的映射条目"},
    {"type": "fill", "color": "rose", "text": "红底格：正解应拒绝的冲突/剩余项（注意错法忽略了剩余单词）"},
]

GENERATOR_JS = r"""
const pattern = String(input.pattern);
const rawS = String(input.s);
const words = rawS.trim().length ? rawS.trim().split(/\s+/) : [];
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：拆词后检查一一对应（含词数必须相等）
const refWordPattern = (p, ws) => {
  if (p.length !== ws.length) return false;
  const l2w = new Map(), w2l = new Map();
  for (let k = 0; k < p.length; k++) {
    const ch = p[k], w = ws[k];
    if (l2w.has(ch) && l2w.get(ch) !== w) return false;
    if (w2l.has(w) && w2l.get(w) !== ch) return false;
    l2w.set(ch, w);
    w2l.set(w, ch);
  }
  return true;
};
const correctAns = refWordPattern(pattern, words);

const byLetter = new Map();
const byWord = new Map();

const mapCells = (mapObj, hiKey, hiKind) => {
  const entries = Array.from(mapObj.entries());
  if (!entries.length) return [{ v: '空表', cls: 'placeholder', hideIndex: true }];
  return entries.map(([k, v]) => ({
    v: `${k}→${v}`,
    text: `${k}→${v}`,
    cls: k === hiKey ? (hiKind || 'compare') : '',
    ring: k === hiKey ? 'blue-solid' : '',
    hideIndex: true
  }));
};

const buildRows = (opt = {}) => {
  const pIdx = opt.pIdx;
  const wIdx = opt.wIdx;
  const pCells = pattern.split('').map((ch, k) => {
    let cls = '';
    if (k === pIdx) cls = opt.badP ? 'warn' : 'compare';
    else if (opt.allDone || (pIdx !== undefined && k < pIdx)) cls = 'answer';
    return { v: ch, cls, ring: '' };
  });
  const wCells = words.map((w, k) => {
    let cls = '';
    if (k === wIdx) cls = opt.badW ? 'warn' : 'compare';
    else if (opt.remainBad && k >= words.length - (opt.remainCount || 0)) cls = 'warn';
    else if (opt.allDone || (wIdx !== undefined && k < wIdx)) cls = 'answer';
    else if (opt.remainDim && k >= opt.consumed) cls = 'dim';
    return { v: w, cls, ring: '' };
  });
  const wPtrs = [];
  if (wIdx !== undefined && wIdx >= 0 && wIdx <= words.length) {
    wPtrs.push({ idx: wIdx, label: wIdx < words.length ? `读词${wIdx}` : '词已读完', pos: 'top', color: 'orange' });
  }
  return [
    { label: 'pattern', cells: pCells.length ? pCells : [{ v: '空', cls: 'placeholder' }], pointers: (pIdx !== undefined && pIdx >= 0 && pIdx < pattern.length) ? [{ idx: pIdx, label: `i=${pIdx}`, pos: 'top', color: 'blue' }] : [], boxes: [] },
    { label: 'words', cells: wCells.length ? wCells : [{ v: '无词', cls: 'placeholder', hideIndex: true }], pointers: words.length ? wPtrs : [], boxes: [] },
    { label: '字母→词', cells: mapCells(byLetter, opt.hiL, opt.hiLKind), pointers: [], boxes: [] },
    { label: '词→字母', cells: mapCells(byWord, opt.hiW, opt.hiWKind), pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  line: 10,
  lines: [10, 11],
  vars: { pattern长: pattern.length, 词数: words.length },
  caption: `pattern 共 ${pattern.length} 个字母；句子按空白分词后共 ${words.length} 个单词`,
  title: '为什么要同时存「字母→词」和「词→字母」两张表？',
  text: '只存「字母→词」能防止一个字母换词（一对多），却挡不住两个不同字母同时指向同一个词（多对一）。所以要双向查表：第 15 行查 byLetter，第 16 行查 byWord。'
});

let ended = false;
for (let i = 0; i < pattern.length; i++) {
  const ch = pattern[i];
  if (i >= words.length) {
    frames.push({
      rows: buildRows({ pIdx: i, wIdx: words.length, badP: true, remainDim: true, consumed: i }),
      line: 14,
      tone: 'warn',
      vars: { i, letter: ch, 剩余可读词: 0, 返回值: false },
      caption: `第 14 行 input >> word 读不到新词（句子只有 ${words.length} 个词），return false · 答案JSON：false`,
      title: `缺词：第 ${i + 1} 个字母 '${ch}' 没有词可分`,
      text: `输入流已经读到了末尾，第 14 行 !(input >> word) 为真，函数立刻返回 false（正确答案也是 false）。后面还没读的字母不再需要处理。`
    });
    ended = true;
    break;
  }

  const w = words[i];
  const lExist = byLetter.has(ch), lMatch = lExist && byLetter.get(ch) === w;
  const wExist = byWord.has(w), wMatch = wExist && byWord.get(w) === ch;

  if (lExist && byLetter.get(ch) !== w) {
    frames.push({
      rows: buildRows({ pIdx: i, wIdx: i, badP: true, badW: true, hiL: ch, hiLKind: 'warn', hiW: w, hiWKind: 'warn', remainDim: true, consumed: i }),
      line: 15,
      tone: 'warn',
      vars: { letter: ch, word: w, 旧映射词: byLetter.get(ch), 返回值: false },
      caption: `第 15 行 byLetter['${ch}'] 已是 "${byLetter.get(ch)}" ≠ "${w}"，一对多冲突 return false · 答案JSON：false`,
      title: `一对多冲突：字母 '${ch}' 换词了`,
      text: `字母 '${ch}' 之前已经和单词 "${byLetter.get(ch)}" 绑定，第 15 行发现当前要配对的词却是 "${w}"，两张表里的旧对应不容更改，返回 false。`
    });
    ended = true;
    break;
  }

  if (wExist && byWord.get(w) !== ch) {
    frames.push({
      rows: buildRows({ pIdx: i, wIdx: i, badP: true, badW: true, hiW: w, hiWKind: 'warn', hiL: ch, hiLKind: 'warn', remainDim: true, consumed: i }),
      line: 16,
      tone: 'warn',
      vars: { word: w, letter: ch, 旧映射字母: byWord.get(w), 返回值: false },
      caption: `第 16 行 byWord["${w}"] 已是 '${byWord.get(w)}' ≠ '${ch}'，多对一冲突 return false · 答案JSON：false`,
      title: `多对一冲突：单词 "${w}" 被两个字母共用`,
      text: `单词 "${w}" 之前已经对应字母 '${byWord.get(w)}'，现在字母 '${ch}' 也想来对应它。第 16 行反向查表发现不一致，返回 false。`
    });
    ended = true;
    break;
  }

  frames.push({
    rows: buildRows({ pIdx: i, wIdx: i, hiL: ch, hiLKind: 'compare', hiW: w, hiWKind: 'compare' }),
    lines: [14, 15, 16],
    vars: { i, letter: ch, word: w, byLetter检查: lExist ? '已有且相同' : '未出现(新)', byWord检查: wExist ? '已有且相同' : '未出现(新)' },
    caption: `第 14–16 行：读到词 "${w}"，双向查表均无冲突（${lExist ? `旧配对 ${ch}→${w} 沿用` : '新字母首次绑定'}）`,
    title: `检查 '${ch}' ↔ "${w}"：双向一致`,
    text: lExist || wExist
      ? `这对组合以前出现过，两张表里存的还是彼此（byLetter['${ch}'] = "${w}"，byWord["${w}"] = '${ch}'），第 15、16 行都不会触发 return false。`
      : `字母 '${ch}' 和单词 "${w}" 都是第一次出现，两张表里都还没有它们的记录，可以放心建立新配对。`
  });

  byLetter.set(ch, w);
  byWord.set(w, ch);
  frames.push({
    rows: buildRows({ pIdx: i, wIdx: i, hiL: ch, hiLKind: 'written', hiW: w, hiWKind: 'written' }),
    lines: [17, 18],
    vars: { letter: ch, word: w, 已消耗词数: i + 1, 总词数: words.length },
    caption: `第 17–18 行写入双向表：byLetter['${ch}'] = "${w}"，byWord["${w}"] = '${ch}'`,
    title: `写入配对：'${ch}' → "${w}"`,
    text: `两张表同步更新后，下一对要么复用这对关系，要么开启全新的互斥对应。`
  });
}

if (!ended) {
  const hasLeftover = words.length > pattern.length;
  const leftoverN = words.length - pattern.length;
  if (!buggy) {
    // 正解第 20 行：!(input >> word)
    const ans = !hasLeftover;
    frames.push({
      rows: buildRows({ allDone: true, wIdx: pattern.length, badW: hasLeftover, remainBad: hasLeftover, remainCount: leftoverN }),
      line: 20,
      tone: ans ? 'success' : 'warn',
      vars: { 已读词数: pattern.length, 总词数: words.length, 剩余词数: leftoverN, 返回值: ans },
      caption: ans
        ? `第 20 行 input >> word 读不到第 ${pattern.length + 1} 个词，!(false) = true，return true · 答案JSON：true`
        : `第 20 行 input >> word 还能读到剩余词 "${words[pattern.length]}"，!true = false，return false · 答案JSON：false`,
      title: ans ? '词数恰好相等：返回 true' : `多出 ${leftoverN} 个词没人对应：返回 false`,
      text: ans
        ? `所有字母用完时输入流也恰好读完，没有剩余单词，第 20 行返回 true。`
        : `字母 ${pattern.length} 个已经全部配完，但句子里还剩 ${leftoverN} 个词（红底格）。第 20 行再尝试读一次 input >> word 能读成功，取反后返回 false。`
    });
  } else {
    // 错法直接 return true
    const ans = true;
    const diff = hasLeftover && !correctAns;
    frames.push({
      rows: buildRows({ allDone: !hasLeftover, remainBad: hasLeftover, remainCount: leftoverN }),
      line: 20,
      tone: diff ? 'warn' : 'success',
      vars: { 错法返回值: true, 正确答案: correctAns, 被忽略剩余词: leftoverN },
      caption: diff
        ? `错法第 20 行直接 return true，忽略了句子里剩下的 ${leftoverN} 个词！正确解应为 false · 答案JSON：true`
        : `错法第 20 行直接 return true，本例词数与字母数一致，碰巧与正确结果一致 true · 答案JSON：true`,
      title: diff ? '错法漏查末尾剩余词：错误返回 true' : '错法返回 true（本例碰巧一致）',
      text: diff
        ? `错法只把循环后的第 20 行改成了 return true。循环内的缺词、一对多、多对一检查其实都还在正常工作；它漏掉的只有最后这一句「确认没有多出来的词」。这里句子里还剩 ${leftoverN} 个红底单词无人对应，正解会在第 20 行返回 false，错法却直接返回了 true。`
        : `因为句子里没有多出来的词，循环内又拦住了所有缺词和映射冲突，所以错法直接 return true 也得到正确结果。`,
    });
  }
}

return frames;
"""

PARSE_JS = r"""
const raw = String(text);
const bar = raw.indexOf('|');
if (bar < 0) throw new Error('请按 “pattern | 单词句子” 格式输入，例如 ab | x y');
const pattern = raw.slice(0, bar).trim();
const s = raw.slice(bar + 1).trim();
if (!/^[a-z]+$/.test(pattern)) throw new Error('pattern 只能包含 1~8 个小写英文字母');
if (pattern.length > 8) throw new Error('为控制动画帧数，pattern 最多 8 个字母');
if (!/^[a-z]+( [a-z]+)*$/.test(s)) throw new Error('句子 s 需为 1~9 个小写单词，单词之间用单个空格分隔（无首尾空格）');
const ws = s.length ? s.split(/\s+/) : [];
if (ws.length > 9) throw new Error('为控制动画帧数，句子最多 9 个单词');
if (ws.some(w => w.length > 8)) throw new Error('每个单词最多 8 个字母');
return { pattern, s: ws.join(' ') };
"""

SPEC = {
    "id": "290",
    "title": "力扣 290 单词规律（双向映射与末尾词数检查）",
    "input_label": "选字母串与句子：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 a | x y（pattern | 空格分隔单词）",
    "modes": [
        {"key": "main", "label": "与提交版一致：末尾查剩余词", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：循环后直接 return true", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记点名 a | x y（正 false，错 true）", "input": {"pattern": "a", "s": "x y"}, "customText": "a | x y"},
        {"label": "多词 ab | x y z（正 false，错 true）", "input": {"pattern": "ab", "s": "x y z"}, "customText": "ab | x y z"},
        {"label": "一对多 aa | x y（错法第15行也拦 false）", "input": {"pattern": "aa", "s": "x y"}, "customText": "aa | x y"},
        {"label": "多对一 ab | x x（错法第16行也拦 false）", "input": {"pattern": "ab", "s": "x x"}, "customText": "ab | x x"},
        {"label": "碰巧一致 aba | sun sea sun（true）", "input": {"pattern": "aba", "s": "sun sea sun"}, "customText": "aba | sun sea sun"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
