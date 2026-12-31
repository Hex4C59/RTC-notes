from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/205.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("lastS[a] = i + 1;", "lastS[a] = i;").replace("lastT[b] = i + 1;", "lastT[b] = i;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "lastS[a] = i;" in CODE_BUGGY and "lastT[b] = i;" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前下标 i 正在比较的 s[i] 和 t[i]"},
    {"type": "fill", "color": "green", "text": "绿底格：刚写入 lastS / lastT 的旧位置（值为下标+1）"},
    {"type": "fill", "color": "rose", "text": "红底格：lastS[a] != lastT[b] 触发 return false 的位置"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前下标 i 正在比较的字符"},
    {"type": "fill", "color": "green", "text": "绿底格：刚写入的旧位置（错法存的是 i，首次出现会写成 0）"},
    {"type": "fill", "color": "rose", "text": "红底格：本例正解应在这里 return false，但错法误放行了"},
]

GENERATOR_JS = r"""
const s = String(input.s);
const t = String(input.t);
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：双向映射检查
const refIsomorphic = (str1, str2) => {
  const m12 = new Map(), m21 = new Map();
  for (let k = 0; k < str1.length; k++) {
    const a = str1[k], b = str2[k];
    if (m12.has(a) && m12.get(a) !== b) return false;
    if (m21.has(b) && m21.get(b) !== a) return false;
    m12.set(a, b);
    m21.set(b, a);
  }
  return true;
};
const correctAns = refIsomorphic(s, t);

const lastS = {}, lastT = {};
const keysS = [], keysT = [];

const tableRow = (label, mapObj, keysArr, hiChar, hiKind) => {
  const cells = keysArr.map(ch => {
    const isHi = ch === hiChar;
    return {
      v: mapObj[ch],
      text: `${ch}→${mapObj[ch]}`,
      cls: isHi ? (hiKind || 'compare') : '',
      ring: isHi ? 'blue-solid' : '',
      hideIndex: true
    };
  });
  if (!cells.length) cells.push({ v: '空表', cls: 'placeholder', hideIndex: true });
  return { label, cells, pointers: [], boxes: [] };
};

const buildRows = (opt = {}) => {
  const i = opt.i;
  const sc = s.split('').map((ch, k) => ({
    v: ch,
    cls: k === i ? (opt.bad ? 'warn' : 'compare') : (i !== undefined && k < i ? 'answer' : (opt.allDone ? 'answer' : '')),
    ring: ''
  }));
  const tc = t.split('').map((ch, k) => ({
    v: ch,
    cls: k === i ? (opt.bad ? 'warn' : 'compare') : (i !== undefined && k < i ? 'answer' : (opt.allDone ? 'answer' : '')),
    ring: ''
  }));
  return [
    { label: 's', cells: sc.length ? sc : [{ v: '空', cls: 'placeholder' }], pointers: i !== undefined && i < s.length ? [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }] : [], boxes: [] },
    { label: 't', cells: tc.length ? tc : [{ v: '空', cls: 'placeholder' }], pointers: i !== undefined && i < t.length ? [{ idx: i, label: `i=${i}`, pos: 'top', color: 'purple' }] : [], boxes: [] },
    tableRow('lastS', lastS, keysS, opt.hiS, opt.hiSKind),
    tableRow('lastT', lastT, keysT, opt.hiT, opt.hiTKind)
  ];
};

frames.push({
  rows: buildRows({}),
  line: 8,
  lines: [8, 9],
  vars: { 记录值规则: '存 下标+1（0 表示未见过）' },
  caption: 'lastS 和 lastT 都存「上次出现的下标 + 1」，用 0 专门表示从未出现过',
  title: '为什么要存「下标 + 1」而不是直接存下标 i？',
  text: '初始时表里全是 0。如果第一次出现时记下标 0，就会和「从来没见过」的初始值 0 混在一起。正解存 `i + 1`（第一次出现记 1，第二次在同一位置复查时对应关系仍然成立），而错法直接存 `i` 就会把首次出现也写成 0。'
});

let finished = false;
for (let i = 0; i < s.length; i++) {
  const a = s[i], b = t[i];
  const oldS = lastS[a] || 0;
  const oldT = lastT[b] || 0;

  if (oldS !== oldT) {
    const extraBug = buggy ? '' : `正解在这里返回 false，正确答案 ${correctAns}。`;
    frames.push({
      rows: buildRows({ i, hiS: a, hiT: b, hiSKind: 'warn', hiTKind: 'warn', bad: true }),
      line: 13,
      tone: 'warn',
      vars: { i, a, b, 'lastS[a](旧)': oldS, 'lastT[b](旧)': oldT, 相等吗: false },
      caption: `第 13 行 lastS['${a}'] = ${oldS} != lastT['${b}'] = ${oldT}，return false · 答案JSON：false`,
      title: `旧位置不一致：${oldS} ≠ ${oldT}，返回 false`,
      text: `${buggy ? '本例错法也在第 13 行失败返回 false。' : ''}字符 '${a}' 上次出现在 ${oldS - 1 < 0 ? '未出现' : '下标 ' + (oldS - 1)}（存值 ${oldS}），字符 '${b}' 上次出现在 ${oldT - 1 < 0 ? '未出现' : '下标 ' + (oldT - 1)}（存值 ${oldT}）。两边上次出现的时机对不上，说明对应关系冲突。${extraBug}`
    });
    finished = true;
    break;
  }

  // 旧值相等，可以继续（先画比较通过帧）
  const passNote = (oldS === 0)
    ? `两边当前值都是 0： '${a}' 和 '${b}' ${buggy ? '在错法表里可能都是 0（要么真没见过，要么第 0 下标写入的就是 0！）' : '都从未出现过（初始值都是 0）'}，满足「都没见过或上次同时出现」。`
    : `两边旧记录都是 ${oldS}（对应下标 ${oldS - 1}）：说明 '${a}' 和 '${b}' 上一次正好在同一个位置一起出现。`;

  frames.push({
    rows: buildRows({ i, hiS: a, hiT: b, hiSKind: 'compare', hiTKind: 'compare' }),
    line: 13,
    vars: { i, a, b, 'lastS[a]': oldS, 'lastT[b]': oldT, 判断: '相等，通过' },
    caption: `第 13 行 lastS['${a}'] = ${oldS} == lastT['${b}'] = ${oldT}，本轮配对通过`,
    title: `i = ${i}：比较旧记录 ${oldS} 与 ${oldT}，相等`,
    text: passNote
  });

  // 写入更新
  const writeVal = buggy ? i : i + 1;
  if (!(a in lastS)) keysS.push(a);
  if (!(b in keysT)) keysT.push(b);
  lastS[a] = writeVal;
  lastT[b] = writeVal;

  frames.push({
    rows: buildRows({ i, hiS: a, hiT: b, hiSKind: 'written', hiTKind: 'written' }),
    lines: [14, 15],
    vars: { i, a, b, [`lastS[${a}]`]: writeVal, [`lastT[${b}]`]: writeVal },
    caption: `第 14–15 行写入：lastS['${a}'] = lastT['${b}'] = ${writeVal}${buggy ? '（错法直接写 i，首次出现写的是 0）' : '（写 i + 1）'}`,
    title: `更新两张表的旧位置为 ${writeVal}`,
    text: buggy
      ? (i === 0 ? `错法把 ${a} 和 ${b} 的旧位置都记成了 0。这会和「从未出现过的初始 0」完全一样——下一轮如果来一个没见过的字符，它的 lastS/lastT 也是 0，就会被误认为「和它们上次一起出现过」！` : `错法把 ${a} 和 ${b} 的位置记成 i = ${i}。`)
      : `正解写入 ${i} + 1 = ${writeVal}。+1 把「第 0 个位置出现过」编码成非零的 1，永远不会和表示「没见过」的 0 混淆。`
  });
}

if (!finished) {
  frames.push({
    rows: buildRows({ allDone: true }),
    line: 17,
    tone: buggy && correctAns === false ? 'warn' : 'success',
    vars: { 返回值: true, 正确解应为: correctAns },
    caption: buggy
      ? (correctAns ? '错法循环全部走完返回 true，与正确解碰巧一致 true · 答案JSON：true' : '错法循环全部走完返回 true，但正确答案应为 false（错位对应被放行） · 答案JSON：true')
      : '所有位置都配对成功，第 17 行 return true · 答案JSON：true',
    title: buggy ? (correctAns ? '错法碰巧一致：返回 true' : '错法误判为 true：本应 false！') : '双向配对关系全部成立，返回 true',
    text: buggy && !correctAns
      ? `原因：错法在第 1 个位置把首次出现的字符写成了 0，而 0 又代表「从未见过」。后面的新字符查表时也拿到 0，两边 0 == 0 相等就通过了检查（本例正确答案应为 false）。`
      : `所有 i 位置都满足「lastS[a] == lastT[b]」，映射既不会一对多也不会多对一，返回 true。`
  });
}

return frames;
"""

PARSE_JS = r"""
const raw = String(text);
const bar = raw.indexOf('|');
if (bar < 0) throw new Error('请按 “s | t” 格式输入，例如 ab | cc');
const s = raw.slice(0, bar).trim();
const t = raw.slice(bar + 1).trim();
if (!s.length || !t.length) throw new Error('s 和 t 都不能为空');
if (s.length !== t.length) throw new Error('按题面 s 与 t 必须等长（提交代码未单独判断长度差）');
if (s.length > 12) throw new Error('为控制动画帧数，字符串长度最多 12');
if (!/^[\x21-\x7e]+$/.test(s) || !/^[\x21-\x7e]+$/.test(t)) throw new Error('请输入可见 ASCII 字符（字母、数字、常见标点，不含空格）');
return { s, t };
"""

SPEC = {
    "id": "205",
    "title": "力扣 205 同构字符串（双向最近位置表）",
    "input_label": "选两串 s 与 t：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 ab | cc（s | t，等长可见 ASCII）",
    "modes": [
        {"key": "main", "label": "与提交版一致：记录 i + 1", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：记录 i（0 代表未出现）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 ab | cc（正 false，错 true）", "input": {"s": "ab", "t": "cc"}, "customText": "ab | cc"},
        {"label": "换结果 aa | bc（正 false，错 true）", "input": {"s": "aa", "t": "bc"}, "customText": "aa | bc"},
        {"label": "官方例 egg | add（碰巧一致 true）", "input": {"s": "egg", "t": "add"}, "customText": "egg | add"},
        {"label": "符号配对 abca | 1.#1（碰巧一致 true）", "input": {"s": "abca", "t": "1.#1"}, "customText": "abca | 1.#1"},
        {"label": "含 $ 最短例 a | $（碰巧一致 true）", "input": {"s": "a", "t": "$"}, "customText": "a | $"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
