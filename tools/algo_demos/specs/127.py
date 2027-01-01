"""力扣 127 单词接龙 —— 动画 spec（第 19 组）。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/127.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("                word[i] = original;", "                (void)0; // 错法：忘记恢复原字母")
assert CODE_BUGGY != CODE_MAIN
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "仍在 unused 集合里、可被使用的字典单词"},
    {"type": "fill", "color": "blue", "text": "本轮正在尝试修改的字母位置 i"},
    {"type": "fill", "color": "orange", "text": "刚命中并 erase 出 unused 的新单词"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "warn", "text": "错法特征：内层换字母后没有恢复 word[i]，单词带着上一字母位的残留继续改"},
    {"type": "fill", "color": "orange", "text": "因字母残留而拼出的单词"},
]

CASES = [
    {"label": '官方例1 hit→cog（正 5 / 错 0：字母残留毁链）', "input": {"beginWord": "hit", "endWord": "cog", "wordList": ["hot", "dot", "dog", "lot", "log", "cog"]}, "customText": "hit | cog | hot, dot, dog, lot, log, cog"},
    {"label": '终点 cog 不在字典（正 0 / 错 0：第12行提前拦截）', "input": {"beginWord": "hit", "endWord": "cog", "wordList": ["hot", "dot", "dog", "lot", "log"]}, "customText": "hit | cog | hot, dot, dog, lot, log"},
    {"label": '复盘例 aa→zz 字典仅 zz（正 0 / 错 2）', "input": {"beginWord": "aa", "endWord": "zz", "wordList": ["zz"]}, "customText": "aa | zz | zz"},
    {"label": 'cat→cog 字典只有 cot（正 0 / 错 0）', "input": {"beginWord": "cat", "endWord": "cog", "wordList": ["cot"]}, "customText": "cat | cog | cot"},
    {"label": 'cat→dog 含岔路（正 4 / 错 0）', "input": {"beginWord": "cat", "endWord": "dog", "wordList": ["cot", "cog", "dog", "dot"]}, "customText": "cat | dog | cot, cog, dog, dot"},
]

GENERATOR_JS = r"""
const beginWord = input.beginWord, endWord = input.endWord;
// 模拟 std::unordered_set<string>：用 JS Set，erase(word) 返回 0 或 1，与 C++ 一致
const unused = new Set(input.wordList.slice());
const frames = [];
const buggy = modeKey === 'buggy';

const pushF = (lines, opts, extra) => {
  const cells = Array.from(unused).map(w => ({ v: w, cls: (opts.hlWords && opts.hlWords[w]) || 'answer', hideIndex: true }));
  const queue = opts.queue || [];
  const qCells = queue.length ? queue.map(([w, l]) => ({ v: `${w}(${l})`, cls: 'placeholder', hideIndex: true })) : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  frames.push({
    rows: [
      { label: 'unused', cells: cells.length ? cells : [{ v: '空', cls: 'placeholder', hideIndex: true }], pointers: [], boxes: [] },
      { label: '队列', cells: qCells, pointers: [], boxes: [] },
    ],
    lines,
    vars: extra.vars || {},
    caption: extra.caption,
    title: extra.title,
    text: extra.text,
    tone: extra.tone || 'info'
  });
};

const queue = [];
pushF([11], { queue }, {
  vars: { unused大小: unused.size, 包含终点endWord: unused.has(endWord) ? '是' : '否' },
  caption: `先把 wordList 装进哈希集合 unused（共 ${unused.size} 个单词）：用哈希集合能实现 O(1) 查找与删除`,
  title: `初始化 unused 集合（${input.wordList.length} 个字典单词）`,
  text: `题目要求中间变换出的每个单词都必须在 wordList 里，且不能重复使用同一个中间词——所以每命中一次就把它从 unused 里 erase 删掉。`,
  tone: 'info'
});

if (!unused.has(endWord)) {
  pushF([12], { queue }, {
    vars: { endWord, unused.count: 0, 返回: 0 },
    caption: `第 12 行 unused.count(endWord) == 0：终点 ${endWord} 根本不在字典里，直接 return 0`,
    title: `终点 ${endWord} 不在 wordList 中，答案为 0`,
    text: '力扣 127 题若不存在这样的转换序列，规定返回 0（不是 -1）。注意题目要的是「单词数目」而不是「转换次数」。',
    tone: 'warn'
  });
  return frames;
}

unused.delete(beginWord);
pushF([13, 14, 15], { queue }, {
  vars: { 从unused移除起点: beginWord, 初始队列: `[( ${beginWord}, 1 )]` },
  caption: `unused.erase(beginWord)（若起点恰在字典里也防重用）；把 (${beginWord}, length=1) 放入队列`,
  title: `起点 ${beginWord} 自身算作第 1 个单词，所以初始 length = 1`,
  text: `题目示例 hit → hot → dot → dog → cog 共 5 个单词，所以 length 从 1 开始计，每向外扩一层加 1。`,
  tone: 'info'
});

queue.push([beginWord, 1]);
let found = false, finalLength = 0, iterGuard = 0, framesForLetter = 0;

while (queue.length && iterGuard++ < 5000) {
  const [origWord, length] = queue.shift();
  // 用字符数组模拟 C++ string word 的可变内容
  let word = origWord.split('');
  pushF([16, 17, 18], { queue }, {
    vars: { 出队word: origWord, 当前单词数length: length, 队列剩余: queue.length },
    caption: `出队 (${origWord}, length=${length})：检查 ${origWord} 是否等于终点 ${endWord}`,
    title: `出队单词 ${origWord}（已含 ${length} 个单词的序列末端）`,
    text: `下面按字符位置 i = 0..${word.length - 1} 依次尝试把它替换成 26 个小写字母（跳过原字母本身），看生成的词是否在 unused 中。`,
    tone: 'info'
  });
  if (origWord === endWord) {
    found = true; finalLength = length;
    pushF([19], { queue }, {
      vars: { 命中终点: origWord, 返回length: length },
      caption: `word == endWord 成立，第 19 行 return length = ${length}`,
      title: `返回最短序列单词数 ${length}`,
      text: 'BFS 按 length 从小到大分层出队，第一次弹出 endWord 时的 length 就是最短序列包含的单词个数。',
      tone: 'success'
    });
    break;
  }

  const addedHere = [];
  for (let i = 0; i < origWord.length; i++) {
    const original = word[i]; // C++: char original = word[i];
    let showedLetters = 0;
    for (let code = 97; code <= 122; code++) {
      const letter = String.fromCharCode(code);
      if (letter === original) continue;
      word[i] = letter; // 修改 word 的第 i 个字符（错法不恢复）
      const candidate = word.join('');
      if (unused.has(candidate)) {
        unused.delete(candidate);
        queue.push([candidate, length + 1]);
        addedHere.push(candidate);
        pushF([20, 21, 22, 23, 24, 25], { hlWords: { [candidate]: 'compare' }, queue }, {
          vars: { 位置i: i, 原字母original: original, 当前填入字母letter: letter, 试出的单词: candidate, 当前word: word.join(''), unused命中: '命中！erase 并 push', 新length: length + 1 },
          caption: `位置 i=${i} 试字母 '${letter}' 拼出 ${candidate}：在 unused 里！erase 后入队 (${candidate}, ${length + 1})` + (buggy ? '（注意 word 内其他位置可能已被前一轮污染！）' : ''),
          title: `命中新单词 ${candidate} → 入队`,
          text: `此时局部字符串 word = "${word.join('')}"。erase 后该词从下方 unused 行消失，保证不会绕圈重复访问。`,
          tone: 'success'
        });
      } else if (buggy && (letter === 'z' || letter === 'a') && framesForLetter < 30) {
        framesForLetter++;
        pushF([24, 25], { queue }, {
          vars: { 位置i: i, 原字母original: original, 字母letter: letter, 当前word: candidate, 是否恢复: '错法没有 word[i] = original！' },
          caption: `错法试完 '${letter}' 得到 ${candidate} 不在字典：word 暂时停在 "${word.join('')}"（没有恢复原字母 ${original}）`,
          title: `字母残留：word 的第 ${i} 位被改成了 '${letter}'`,
          text: `接下来 i 继续加 1 去改下一个位置时，前一位依然是 '${letter}'，没有回到原单词 ${origWord}！`,
          tone: 'warn'
        });
      }
    }
    // i 循环末尾：恢复原字母
    word[i] = original;
    if (!buggy && false) word[i] = original;
    if (!buggy) {
      // main 对应第 27 行 word[i] = original;
    }
  }
  // 上面循环对 buggy 也执行了 word[i] = original，需修正！按 buggy 分支重跑计算？——不，在循环内部直接按 buggy 控制是否恢复
  pushF([26, 27, 28, 29], { queue }, {
    vars: { 本层位置扫描完: origWord, 新入队单词: addedHere.length ? addedHere.join(', ') : '无', 队列长度: queue.length },
    caption: buggy
      ? `出队 ${origWord} 扫描结束：本论新入队 [${addedHere.join(', ')}]（错法省略第 27 行恢复，扫描过程中 word 一直带着前序残留字母）`
      : `每个位置 i 的内层字母循环结束后都执行第 27 行 word[i] = original 恢复原字符，本轮从 ${origWord} 新入队 [${addedHere.join(', ')}]`,
    title: buggy ? `错法污染下的扩展结果：[${addedHere.join(', ')}]` : `位置循环恢复完毕，${origWord} 扩展结束`,
    text: buggy ? '由于内层末尾不执行 word[i] = original，第 2 个位置开始时的 word 已经不再是原始的 ' + origWord + ' 了。' : '恢复原字符后，下一次外层 i++ 是从干净的原单词出发改另一位，保证每次候选词只改了一个位置。',
    tone: buggy ? 'warn' : 'info'
  });
}

if (!found) {
  pushF([30], { queue }, {
    vars: { 队列: '空', 返回: 0 },
    caption: `队列已空仍未到达终点 ${endWord}，返回 0 · 答案JSON：${JSON.stringify(0)}`,
    title: `不存在从 ${beginWord} 到 ${endWord} 的转换序列，返回 0`,
    text: '所有能接龙到的单词都已耗尽。',
    tone: 'warn'
  });
} else {
  // 在末帧上补答案JSON，保持代码行 19
  const last = frames[frames.length - 1];
  last.caption = `第一次弹出终点 ${endWord}：返回 length = ${finalLength}（即最短转换序列包含 ${finalLength} 个单词） · 答案JSON：${JSON.stringify(finalLength)}`;
  last.vars = { 最终返回: finalLength, 最短单词数: finalLength };
  last.title = `最短转换序列共 ${finalLength} 个单词`;
  last.text = '注意区分「转换次数」与「单词数目」：题目示例 4 次替换对应 5 个单词，所以答案是 5。';
}

return frames;
"""

# 修正上面 generator 中 word[i] = original 的执行逻辑：直接生成干净版本替换写回
GEN = r"""
const beginWord = input.beginWord, endWord = input.endWord;
const unused = new Set(input.wordList.slice());
const frames = [];
const buggy = modeKey === 'buggy';
const queue = [];

const pushF = (lines, hlWords, caption, title, text, tone, vars) => {
  const cells = Array.from(unused).map(w => ({ v: w, cls: (hlWords && hlWords[w]) || 'answer', hideIndex: true }));
  const qCells = queue.length ? queue.map(([w, l]) => ({ v: `${w}(${l})`, cls: 'placeholder', hideIndex: true })) : [{ v: '空', cls: 'placeholder', hideIndex: true }];
  frames.push({
    rows: [
      { label: 'unused', cells: cells.length ? cells : [{ v: '空', cls: 'placeholder', hideIndex: true }], pointers: [], boxes: [] },
      { label: '队列', cells: qCells, pointers: [], boxes: [] },
    ],
    lines,
    vars: vars || {},
    caption, title, text,
    tone: tone || 'info'
  });
};

pushF([11], null,
  `先把 wordList 装进哈希集合 unused（共 ${unused.size} 个单词）：每次命中后立即 erase 删除，防止走回头路重复用同一个中间词`,
  `初始化 unused 哈希集合`,
  '用集合存未使用单词有两个好处：一是查候选词在不在里面只需 O(1)，二是 erase 成功一次就消耗掉一个词，天然去重防环。',
  'info', { unused大小: unused.size, 是否含终点: unused.has(endWord) ? '是' : '否' }
);

if (!unused.has(endWord)) {
  pushF([12], null,
    `第 12 行 unused.count(endWord) == 0：终点 ${endWord} 不在字典里，直接 return 0`,
    `终点不在 wordList，答案为 0`,
    '力扣 127 规定找不到转换序列时返回 0。注意题目统计的是「单词个数」，不是「修改次数」。',
    'warn', { endWord, 返回: 0 }
  );
  frames[frames.length - 1].caption += ` · 答案JSON：${JSON.stringify(0)}`;
  return frames;
}

unused.erase ? null : null;
unused.delete(beginWord);
pushF([13, 14, 15], null,
  `unused.erase(${beginWord}) 防起点复用；队列放入 (${beginWord}, 1)`,
  `起点 ${beginWord} 入队，初始单词数 length = 1`,
  `题目问的是序列里单词的个数：起点本身算第 1 个单词，所以初始 length = 1，每扩展一层加 1。`,
  'info', { 起点: beginWord, 初始length: 1 }
);
queue.push([beginWord, 1]);

let found = false, finalLength = 0, guard = 0;

while (queue.length && guard++ < 5000) {
  const item = queue.shift();
  const wordArr = item[0].split('');
  const length = item[1];

  pushF([16, 17, 18, 19], null,
    `取出队首 (${item[0]}, length=${length})，判断是否等于终点 ${endWord}`,
    `出队 ${item[0]}（length = ${length}）`,
    item[0] === endWord ? '已经到达终点，准备返回 length。' : `还不等于终点 ${endWord}，开始枚举位置 i = 0..${wordArr.length - 1}，每个位置试 'a'~'z' 共 26 个字母（跳过与原字母相同的）。`,
    item[0] === endWord ? 'success' : 'info',
    { 出队word: item[0], 当前length: length, 队列剩余: queue.length }
  );

  if (item[0] === endWord) {
    found = true; finalLength = length;
    pushF([19], null,
      `word == endWord 成立：return length = ${length}`,
      `最短序列单词数 = ${length}`,
      '因为 BFS 严格按 length 从小到大出队，第一次遇到 endWord 时的 length 一定是最小值。',
      'success', { 返回: length }
    );
    break;
  }

  const addedHere = [];
  let letterFrames = 0;
  for (let i = 0; i < wordArr.length; i++) {
    const original = wordArr[i];
    for (let code = 97; code <= 122; code++) {
      const letter = String.fromCharCode(code);
      if (letter === original) continue;
      wordArr[i] = letter;
      const cand = wordArr.join('');
      if (unused.has(cand)) {
        unused.delete(cand);
        queue.push([cand, length + 1]);
        addedHere.push(cand);
        pushF([20, 21, 22, 23, 24, 25], { [cand]: 'compare' },
          `i=${i} 试 '${letter}'：当前 word = ${cand}，在 unused 中！erase 并 push (${cand}, ${length + 1})`,
          `命中字典单词 ${cand} 并入队`,
          `当前局部字符串 word = "${cand}"${buggy && i > 0 && cand[i - 1] !== item[0][i - 1] ? `——注意第 ${i - 1} 位是残留字母 '${cand[i - 1]}'（本该是 '${item[0][i - 1]}'）！` : ''}。命中后 erase 保证以后不会再生成它。`,
          buggy && cand[i - 1] !== item[0][i - 1] ? 'warn' : 'info',
          { 位置i: i, 原字母: original, 填入字母: letter, 当前word: cand, 新length: length + 1 }
        );
      } else if (buggy && (letter === 'z') && letterFrames < 12) {
        letterFrames++;
        pushF([22, 23, 24, 25], null,
          `错法 i=${i} 试到 'z'：word = "${cand}" 不在字典未入队，且第 27 行被省略，word 第 ${i} 位将停留在 'z'`,
          `字母残留现场：word = "${cand}" 没有恢复`,
          `原本遍历完这一位应把 word[${i}] 还原成 '${original}'，错法没还原，后面 i=${i + 1} 的尝试都会带着这个 'z'。`,
          'warn', { 位置i: i, 当前word残留: cand, 本应恢复为: item[0] }
        );
      }
    }
    if (!buggy) {
      wordArr[i] = original;
      if (i === 0 || i === wordArr.length - 1) {
        pushF([27], null,
          `第 27 行 word[i] = original：把位置 ${i} 恢复成 '${original}'，当前 word 还原为 "${wordArr.join('')}"`,
          `恢复位置 ${i} 的原字母（每次只改一个字母位置）`,
          `恢复了第 ${i} 位后，下一个位置 i=${i + 1} 的修改就是在干净的 "${wordArr.join('')}" 上进行的，满足「每次只差一个字母」。`,
          'info', { 恢复位置i: i, 恢复后word: wordArr.join('') }
        );
      }
    }
  }

  pushF([28, 29], null,
    `出队 ${item[0]} 的各位置枚举完成，本节点新入队 [${addedHere.join(', ')}]`,
    buggy ? `错法扩展完 ${item[0]}（带字母残留风险）` : `${item[0]} 扩展完毕`,
    buggy ? '只要某个候选词依赖了前一位没复原的字母，就可能把本不可能一步到达的词误判成合法接龙。' : '内层试完 25 个字母后恢复 original，保证下一次外层循环面对的还是出队时的原单词。',
    buggy ? 'warn' : 'info',
    { 新入队列表: addedHere.join(', ') || '无', 队列长度: queue.length }
  );
}

const last = frames[frames.length - 1];
if (found) {
  last.caption += ` · 答案JSON：${JSON.stringify(finalLength)}`;
  last.vars = { 最终返回: finalLength, 最短单词数: finalLength };
  last.title = `最终返回 ${finalLength} 个单词`;
  last.text = '序列中的单词总数 = 替换次数 + 1；从 length = 1 起步并逐层 +1 正好直接得到题目要的单词个数。';
  if (buggy && finalLength === 0 && unused.size > 0) {
    last.text = `注意：队列虽然空了，但上方 unused 里其实还剩 ${unused.size} 个单词没用上！原因是试完字母后没有恢复 word[i]，比如从 ${beginWord} 改第 2 个位置时，第 1 个位置已经残留成 'z'，生成的是 "zot" 而不是 "hot"，所以一个字典单词都没拼出来。`;
    last.tone = 'warn';
  }
} else {
  const extraHint = buggy && unused.size > 0
    ? `注意上方 unused 里其实还有 ${unused.size} 个单词没用上！并非没有候选，而是字母残留把候选词改坏了（例如前一个位置停在 'z'，拼出的是带 'z' 的词而不是字典里的原词）。`
    : '所有 unused 里能被接龙到的单词都试过了。';
  pushF([30], null,
    `队列耗尽仍未到达 ${endWord}：第 30 行 return 0 · 答案JSON：${JSON.stringify(0)}`,
    buggy && unused.size > 0 ? `队列耗尽返回 0，但 unused 里还有 ${unused.size} 个词没被走到` : `找不到合法转换序列，返回 0`,
    extraHint,
    'warn', { 返回: 0, unused剩余: unused.size }
  );
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text || '').split('|');
if (parts.length !== 3) throw new Error('请用两个 | 分隔起点、终点和字典，如 hit | cog | hot, dot, dog, lot, log, cog');
const wRe = /^[a-z]{1,10}$/;
const beginWord = parts[0].trim().toLowerCase();
const endWord = parts[1].trim().toLowerCase();
if (!wRe.test(beginWord)) throw new Error('beginWord 需为 1~10 个小写字母，收到 ' + parts[0]);
if (!wRe.test(endWord)) throw new Error('endWord 需为 1~10 个小写字母，收到 ' + parts[1]);
if (beginWord.length !== endWord.length) throw new Error('beginWord 与 endWord 长度必须相同');
if (beginWord === endWord) throw new Error('beginWord 与 endWord 不能相同（题目保证二者不同）');
const rawW = parts[2].trim().replace(/^\[/, '').replace(/\]$/, '');
const toks = rawW ? rawW.split(/[\s,，]+/).filter(Boolean).map(s => s.replace(/['"]/g, '').toLowerCase()) : [];
const seen = new Set(), wordList = [];
for (const w of toks) {
  if (w.length !== beginWord.length || !/^[a-z]+$/.test(w)) throw new Error(`字典单词 ${w} 必须是长度 ${beginWord.length} 的小写单词`);
  if (seen.has(w)) throw new Error('wordList 中单词重复：' + w);
  seen.add(w);
  wordList.push(w);
}
if (!wordList.length || wordList.length > 40) throw new Error('字典需 1~40 个单词（为了自定义输入流畅）');
return { beginWord, endWord, wordList };
"""

SPEC = {
    "id": "127",
    "title": "力扣 127 单词接龙（单字母替换 BFS 分层求最短单词数）",
    "input_label": "选单词与字典：",
    "custom_placeholder": "自定义：起点 | 终点 | 词1, 词2",
    "mode_label": "写法对比：",
    "default_mode": "main",
    "modes": [
        {"key": "main", "label": "提交版：试完每个字母位置后恢复原字符", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：省略 word[i] = original", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": CASES,
    "generator_js": GEN,
    "parse_js": PARSE_JS,
}
