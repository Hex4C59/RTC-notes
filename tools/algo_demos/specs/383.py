from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/383.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("            --left[index];", "            // 错法：漏掉了 --left[index] 扣减")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "漏掉了 --left[index]" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在读的字符 / 正在增减的字母库存"},
    {"type": "fill", "color": "green", "text": "绿底格：已成功扣减库存的 ransomNote 字符"},
    {"type": "badge", "color": "blue", "text": "蓝实线圈：当前字母 left[index] 那一格"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在检查的字母 / 被查看的库存格"},
    {"type": "fill", "color": "rose", "text": "红底格：库存其实已不够用却被错法放行的位置"},
    {"type": "fill", "color": "green", "text": "绿底格：已通过检查的 ransomNote 字符（但库存未扣减）"},
]

GENERATOR_JS = r"""
const ransomNote = String(input.ransomNote);
const magazine = String(input.magazine);
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：逐个用掉 magazine 下标，判断 ransomNote 能否拼出
const refCanConstruct = (r, m) => {
  const used = Array(m.length).fill(false);
  for (const ch of r) {
    let found = -1;
    for (let j = 0; j < m.length; j++) {
      if (!used[j] && m[j] === ch) { found = j; break; }
    }
    if (found < 0) return false;
    used[found] = true;
  }
  return true;
};
const correctAns = refCanConstruct(ransomNote, magazine);

const letters = Array.from(new Set((ransomNote + magazine).split(''))).sort();
const count = {};
letters.forEach(ch => { count[ch] = 0; });

const buildRows = (opt = {}) => {
  const mIdx = opt.mIdx;
  const rIdx = opt.rIdx;
  const mDone = !!opt.mDone;
  const rDone = !!opt.rDone;

  const mCells = magazine.split('').map((ch, i) => {
    let cls = '';
    if (i === mIdx) cls = 'compare';
    else if (mDone || i < (mIdx === undefined ? 0 : mIdx)) cls = 'dim';
    return { v: ch, cls, ring: '' };
  });
  const rCells = ransomNote.split('').map((ch, i) => {
    let cls = '';
    if (i === rIdx) cls = opt.fail ? 'warn' : 'compare';
    else if (i < (rIdx === undefined ? 0 : rIdx) || rDone) cls = opt.fail && i === rIdx ? 'warn' : 'answer';
    return { v: ch, cls, ring: '' };
  });

  const lCells = letters.map(ch => {
    let cls = '';
    let ring = '';
    if (opt.hotCh === ch) {
      cls = opt.hotKind || 'compare';
      ring = 'blue-solid';
    } else if (opt.zeroCh === ch) {
      cls = 'warn';
    }
    return { v: count[ch], text: `${ch}:${count[ch]}`, cls, ring, hideIndex: true };
  });

  return [
    { label: 'magazine', cells: mCells.length ? mCells : [{ v: '空', cls: 'placeholder' }], pointers: mIdx !== undefined ? [{ idx: mIdx, label: `m[${mIdx}]`, pos: 'top', color: 'orange' }] : [], boxes: [] },
    { label: 'ransomNote', cells: rCells.length ? rCells : [{ v: '空', cls: 'placeholder' }], pointers: rIdx !== undefined ? [{ idx: rIdx, label: `r[${rIdx}]`, pos: 'top', color: 'blue' }] : [], boxes: [] },
    { label: 'left', cells: lCells, pointers: [], boxes: [] }
  ];
};

frames.push({
  rows: buildRows({}),
  line: 8,
  vars: { 字母种数: letters.length },
  caption: 'left 数组按字母 a..z 记库存，初始全为 0（图中只展示本题出现的字母）',
  title: '先建 26 格字母库存表',
  text: '左下第三行用 `字母:剩余张数` 展示库存（例如 `a:2` 表示字母 a 还剩 2 张）。'
});

for (let j = 0; j < magazine.length; j++) {
  const ch = magazine[j];
  ++count[ch];
  frames.push({
    rows: buildRows({ mIdx: j, hotCh: ch, hotKind: 'written' }),
    line: 10,
    vars: { letter: ch, [`left[${ch}]`]: count[ch] },
    caption: `读完 magazine[${j}] = '${ch}'，第 10 行 ++left['${ch}' - 'a']，${ch} 的库存变为 ${count[ch]}`,
    title: `原料入账：${ch} 多了一张（现库存 ${count[ch]}）`,
    text: `第 10 行把 ${ch} 对应的计数加 1。material 里有多少张同样的纸片，这里就记多少。`
  });
}

for (let i = 0; i < ransomNote.length; i++) {
  const ch = ransomNote[i];
  const stock = count[ch];
  if (stock === 0) {
    frames.push({
      rows: buildRows({ rIdx: i, hotCh: ch, hotKind: 'warn', zeroCh: ch, fail: true }),
      line: 13,
      tone: 'warn',
      vars: { letter: ch, [`left[${ch}]`]: 0, 返回值: false },
      caption: `第 13 行 left['${ch}' - 'a'] == 0 成立，没有剩余纸片，return false · 答案JSON：false`,
      title: `第 ${i} 个字符 '${ch}' 没有库存，返回 false`,
      text: `检查到 ransomNote[${i}] = '${ch}' 时，left 表里 ${ch} 的计数已经是 0，第 13 行直接 return false。`
    });
    frames.push({
      rows: buildRows({ rIdx: i, hotCh: ch, hotKind: 'warn', fail: true, rDone: true }),
      line: 13,
      tone: 'warn',
      vars: { 错法返回: false, 正确解: correctAns },
      caption: `${buggy ? '错法同样在第 13 行被拦住（第一张就缺货）' : '函数提前终止，未走完的字符不再检查'} · 答案JSON：false`,
      title: '两张卡在同一处失败：开始就缺货',
      text: '说明：错法只漏掉了扣减，并没有改掉第 13 行的判零。如果某个字母一开始库存就是 0，错法和正解一样会在第 13 行立刻返回 false。'
    });
    return frames;
  }

  // 库存 > 0：先给检查帧
  frames.push({
    rows: buildRows({ rIdx: i, hotCh: ch, hotKind: 'compare' }),
    line: 13,
    vars: { letter: ch, [`left[${ch}]`]: stock, 判断结果: `${stock} == 0 不成立` },
    caption: `第 13 行检查 left['${ch}' - 'a'] = ${stock} != 0，本轮还能拿出纸片`,
    title: `检查 '${ch}'：还剩 ${stock} 张，够拿`,
    text: buggy
      ? '错法同样通过第 13 行检查——但注意下一步它**不会把库存减 1**，这一张纸片会被留在表里下次继续用。'
      : '第 13 行发现库存不为 0，可以拿一张；紧接着第 14 行必须把库存减 1，表示这张纸片已经被用掉。'
  });

  if (buggy) {
    // 错法不扣减
    frames.push({
      rows: buildRows({ rIdx: i, hotCh: ch, hotKind: 'answer' }),
      line: 14,
      vars: { letter: ch, [`left[${ch}] 未变`]: count[ch], '正确库存应为': Math.max(0, count[ch] - 1) },
      caption: `错法第 14 行没有执行 --left[index]，${ch} 的库存仍是 ${count[ch]}（本应为 ${count[ch] - 1}）`,
      title: `错法漏扣库存：'${ch}' 还是 ${count[ch]} 张`,
      text: `这一帧原本应该执行 \`--left[index]\` 把 ${ch} 从 ${count[ch]} 减到 ${count[ch] - 1}。错法把它注释掉了，纸片没减少，下一轮如果还需要 ${ch} 就会误以为自己还有货。`,
      tone: 'warn'
    });
  } else {
    --count[ch];
    frames.push({
      rows: buildRows({ rIdx: i, hotCh: ch, hotKind: 'answer' }),
      line: 14,
      vars: { letter: ch, [`扣减后 left[${ch}]`]: count[ch] },
      caption: `第 14 行 --left['${ch}' - 'a']，${ch} 库存从 ${stock} 减到 ${count[ch]}`,
      title: `用掉一张：${ch} 库存减为 ${count[ch]}`,
      text: `扣减后库存立刻反映真实剩余纸片数；一旦某个字母被用光（变成 0），后续再需要它时就会被第 13 行拦下。`
    });
  }
}

// 正常走完循环到第 16 行
const buggyAns = true; // 走到这里说明所有字符都通过了检查，错法/正解在此分支都 return true
const lastFrameCaption = buggy
  ? (correctAns
      ? `错法走完循环执行第 16 行 return true，与正确结果碰巧一致 true · 答案JSON：true`
      : `错法走完循环执行第 16 行 return true，但正确解应为 false！库存只看不扣让同一张纸片被重复利用 · 答案JSON：true`)
  : `所有需求字母都成功从库存中扣减，第 16 行 return true · 答案JSON：true`;

frames.push({
  rows: buildRows({ rDone: true, mDone: true }),
  line: 16,
  tone: buggy && !correctAns ? 'warn' : 'success',
  vars: { 返回值: true, 正确解: correctAns },
  caption: lastFrameCaption,
  title: buggy
    ? (correctAns ? '错法碰巧返回 true（本例库存确实够）' : '错法错误返回 true：纸片被重复用了！')
    : '库存扣减全部成功，返回 true',
  text: buggy
    ? (correctAns
        ? '本例即使把需求字母真正扣减一遍，原料也完全够用，所以错法虽然漏了减一，最终结果仍碰巧与正确解一致。'
        : `正解逐个扣减后，某个字母会出现不够用而提前返回 false；错法因为从不扣减 left，left 里永远保持着初始原料库存，最终一路绿灯走到第 16 行返回 true（正确答案应为 ${correctAns}）。`)
    : '每个需求字母都在扣减前确认了库存大于 0，且扣减后其余字母的计数没有受影响，所以可以拼出 ransomNote。',
});

return frames;
"""

PARSE_JS = r"""
const raw = String(text);
const bar = raw.indexOf('|');
if (bar < 0) throw new Error('请按 “ransomNote | magazine” 格式输入，例如 aa | a');
const ransomNote = raw.slice(0, bar).trim();
const magazine = raw.slice(bar + 1).trim();
if (!ransomNote.length || !magazine.length) throw new Error('两个字符串都不能为空');
if (ransomNote.length > 14 || magazine.length > 14) throw new Error('为控制动画帧数，每个字符串最多 14 个字母');
if (!/^[a-z]+$/.test(ransomNote) || !/^[a-z]+$/.test(magazine)) throw new Error('按题面只能包含小写英文字母 a-z');
return { ransomNote, magazine };
"""

SPEC = {
    "id": "383",
    "title": "力扣 383 赎金信（字母库存计数与扣减）",
    "input_label": "选需求与原料：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 aa | a（需求 | 原料）",
    "modes": [
        {"key": "main", "label": "与提交版一致：扣减 left[index]", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：忘记 --left[index]", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 aa | a（正 false，错 true）", "input": {"ransomNote": "aa", "magazine": "a"}, "customText": "aa | a"},
        {"label": "自测 aba | abb（正 false，错 true）", "input": {"ransomNote": "aba", "magazine": "abb"}, "customText": "aba | abb"},
        {"label": "开局缺货 a | b（错法也拦住 false）", "input": {"ransomNote": "a", "magazine": "b"}, "customText": "a | b"},
        {"label": "顺序打乱 cab | abc（碰巧一致 true）", "input": {"ransomNote": "cab", "magazine": "abc"}, "customText": "cab | abc"},
        {"label": "末尾字母 z | z（碰巧一致 true）", "input": {"ransomNote": "z", "magazine": "z"}, "customText": "z | z"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
