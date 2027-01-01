from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/17.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        for (char letter : keys[key]) {",
    "        for (int j = 0; j < 3; ++j) { char letter = keys[key][j];"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "正在决定的按键下标 index"},
    {"type": "outline", "color": "orange", "text": "当前数字按键字母表 keys[key]"},
    {"type": "fill", "color": "green", "text": "已选入 path 的字母 / 已存下的完整组合"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "错法固定 j=0,1,2 取到的前三个字母"},
    {"type": "fill", "color": "rose", "text": "键 7/9 的第 4 个字母 s / z（错法漏掉）"},
    {"type": "fill", "color": "green", "text": "错法已保存的字母组合"},
]

PARSE_JS = r"""
const t = String(text).trim().replace(/[\[\]"']/g, '');
if (!/^[2-9]+$/.test(t)) throw new Error('请输入只由 2~9 组成的数字串（不含 0、1）');
if (t.length < 1 || t.length > 3) throw new Error('为看清搜索树，自定义数字串限 1~3 位');
const fourCount = t.split('').filter(c => c === '7' || c === '9').length;
if (fourCount > 2 || (fourCount === 2 && t.length > 2)) throw new Error('为控制帧数，最多 2 个四字母键 7/9；3 位时请最多含 1 个 7 或 9（如 272）');
return { digits: t };
"""

GENERATOR_JS = r"""
const digits = String(input.digits);
const keys = ["", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"];
const n = digits.length;
const buggy = modeKey === 'buggy';

// 静态完整映射树（main 与 buggy 共用布局），被错法剪掉的分支用 rose 标识
const fullNodes = [], leaves = [];
let seq = 0;
const buildFull = (idx, parentId, prefix) => {
  const id = 'n' + (seq++);
  const nd = { id, parentId, idx, prefix, kids: [] };
  fullNodes.push(nd);
  if (idx === n) { leaves.push(nd); return nd; }
  const key = Number(digits[idx]);
  for (const ch of keys[key]) {
    nd.kids.push(buildFull(idx + 1, id, prefix + ch));
  }
  return nd;
};
const root = buildFull(0, null, '');
const leafGap = 96;
const span = Math.max(0, (leaves.length - 1) * leafGap);
const W = Math.max(440, span + 120);
const startX = (W - span) / 2;
leaves.forEach((lf, i) => { lf.x = startX + i * leafGap; });
const placeX = nd => {
  if (!nd.kids.length) return nd.x;
  const xs = nd.kids.map(placeX);
  nd.x = (xs[0] + xs[xs.length - 1]) / 2;
  return nd.x;
};
placeX(root);
fullNodes.forEach(nd => { nd.y = 58 + nd.idx * 74; });
const H = 58 + n * 74 + 56;

const idByPrefix = {};
fullNodes.forEach(nd => { idByPrefix[nd.prefix] = nd.id; });

const makeGraph = opts => {
  opts = Object.assign({ showPruned: true }, opts || {});
  const curPrefix = opts.prefix || '';
  const stackPrefixes = new Set(opts.stackPrefixes || []);
  const doneIds = new Set(opts.doneIds || []);
  const savedIds = new Set(opts.savedIds || []);
  const prunedEdges = opts.prunedEdges || new Set();

  const gn = fullNodes.map(nd => {
    let cls = '';
    if (nd.prefix === curPrefix && opts.hlCurrent !== false) cls = opts.curCls || 'compare';
    else if (stackPrefixes.has(nd.prefix)) cls = 'active';
    else if (savedIds.has(nd.id)) cls = 'answer';
    else if (doneIds.has(nd.id)) cls = 'dim';
    const label = nd.idx === 0 ? (digits[0] || '') : nd.prefix[nd.prefix.length - 1];
    const badges = [];
    const isPrunedRoot = buggy && opts.showPruned && prunedBranchIds.has(nd.id) && !savedIds.has(nd.id);
    if (isPrunedRoot && cls === '') cls = 'warn';
    if (isPrunedRoot && opts.hlCurrent !== false) badges.push({ text: '漏', color: 'rose' });
    if (nd.prefix === curPrefix && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    return {
      id: nd.id, x: nd.x, y: nd.y, w: 52, h: 38,
      label, sub: nd.depthLabel || (nd.idx < n ? `键${digits[nd.idx]}` : '词'),
      fontSize: 16, cls, badges
    };
  });
  const ge = [];
  fullNodes.forEach(nd => {
    if (nd.parentId === null) return;
    const parent = fullNodes.find(p => p.id === nd.parentId);
    const isPruned = prunedEdges.has(nd.id);
    const onStack = stackPrefixes.has(nd.prefix) && stackPrefixes.has(parent.prefix);
    let color = isPruned ? 'rose' : (onStack ? 'blue' : (savedIds.has(nd.id) ? 'green' : 'slate'));
    ge.push({
      from: nd.parentId, to: nd.id, color,
      width: onStack || isPruned ? 2.3 : 1.3,
      dashed: isPruned, fromPort: 'bottom', toPort: 'top'
    });
  });
  return { width: W, height: H, nodes: gn, edges: ge };
};

const makeRows = (index, path, result, opts = {}) => [
  {
    label: 'digits',
    cells: digits.split('').map((ch, i) => ({
      v: ch,
      cls: i === index ? (opts.indexCls || 'compare') : (i < index ? 'dim' : '')
    })),
    pointers: index < n ? [{ idx: index, label: `index=${index}`, pos: 'bottom', color: 'blue' }] : [],
    boxes: []
  },
  {
    label: index < n ? `键${digits[index]}` : '字母池',
    cells: index < n
      ? keys[Number(digits[index])].split('').map((ch, ci) => {
          const isCut = buggy && ci === 3;
          return { v: ch, cls: isCut ? 'warn' : (opts.hlLetter === ch ? 'compare' : '') };
        })
      : [{ v: '已到末尾', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: 'path',
    cells: path.length
      ? path.split('').map((ch, i) => ({ v: ch, cls: 'active' }))
      : [{ v: '空', cls: 'placeholder' }],
    pointers: [], boxes: []
  },
  {
    label: `结果${result.length}`,
    cells: result.length
      ? result.map(w => ({ v: w, text: w, cls: opts.resultWarn && opts.resultWarn(w) ? 'warn' : 'answer' }))
      : [{ v: '暂无', cls: 'placeholder' }],
    pointers: [], boxes: []
  }
];

const pathArr = [];
const pathStr = () => pathArr.join('');
const result = [];
const frames = [];
const stackPrefixes = [];
const doneIds = new Set();
const savedIds = new Set();
const prunedEdges = new Set();
const prunedBranchIds = new Set();

// 把错法会走到、但因固定 3 次而漏掉的字母对应的节点标出来
(function markPruned(nd) {
  if (nd.idx < n) {
    const letters = keys[Number(digits[nd.idx])];
    if (letters.length > 3) {
      const child = nd.kids[3];
      if (child) prunedBranchIds.add(child.id);
    }
    nd.kids.forEach(markPruned);
  }
})(root);

const expectedTotal = digits.split('').reduce((acc, d) => acc * keys[Number(d)].length, 1);

frames.push({
  rows: makeRows(0, '', result),
  graph: makeGraph({ prefix: '', stackPrefixes: [], savedIds, doneIds }),
  lines: [23, 24, 25, 26, 27],
  vars: { 位数n: n, 预期组合数: expectedTotal, 键7键9: '各有 4 个字母 (pqrs / wxyz)' },
  caption: `letterCombinations("${digits}")：每位数字对应一组固定字母，从 index=0 开始逐位选`,
  title: '电话号码组合：每个按键位置选 1 个字母',
  text: `每个按键位置对应树的一层：键 2~9 分别对应 ${["abc","def","ghi","jkl","mno","pqrs","tuv","wxyz"].map((s,i)=>`${i+2}→${s}`).join('，')}。到 index=${n} 时 path 长度正好等于按键数，保存一份字符串。注意：7 和 9 有 4 个字母，其余键是 3 个。`,
  tone: 'info'
});

function extend(index) {
  const curPrefix = pathStr();
  stackPrefixes.push(curPrefix);
  if (index === n) {
    const w = pathStr();
    result.push(w);
    savedIds.add(idByPrefix[w]);
    doneIds.add(idByPrefix[curPrefix]);
    stackPrefixes.pop();
    frames.push({
      rows: makeRows(n, pathStr(), result),
      graph: makeGraph({ prefix: w, stackPrefixes, savedIds, doneIds, curCls: 'answer', badgeText: '存词', badgeColor: 'green' }),
      lines: [8, 9, 10],
      vars: { index, 本次保存: w, 'result.size()': result.length },
      caption: `index == ${n}：所有按键已用完，result.push_back("${w}")`,
      title: `保存字母组合 "${w}"（第 ${result.length} 个）`,
      text: `path 当前为 "${w}"，长度正好 ${n} 位（每位都来自对应按键的字母表）。第 9 行把这份字符串副本存进 result，第 10 行 return 返回上一层。`,
      tone: 'info'
    });
    return;
  }

  const key = Number(digits[index]);
  const letters = keys[key];
  frames.push({
    rows: makeRows(index, pathStr(), result, { hlLetter: '' }),
    graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds }),
    line: 12,
    vars: { index, digits字符: digits[index], 转换key: key, keys下标串: letters },
    caption: `key = digits[${index}] - '0' = ${key}，取字母表 keys[${key}] = "${letters}"`,
    title: `第 12 行：第 ${index} 位是按键 ${key}，本轮字母池为 "${letters}"`,
    text: `字符 digits[${index}] 是 '${digits[index]}'，减去字符 '0' 得到整数 ${key}，用它在 keys 表里查到 "${letters}"。后面就从这几个字母里挑一个，递归去拼 index+1 位。`,
    tone: 'info'
  });

  const effectiveLetters = buggy ? letters.slice(0, 3) : letters;
  for (let li = 0; li < letters.length; li++) {
    const letter = letters[li];
    if (buggy && li === 3) {
      // 错法只循环 j<3，第 4 个字母对应的子树整棵被剪掉（只把直接第 4 边标红）
      const parentId = idByPrefix[curPrefix];
      const childId = idByPrefix[curPrefix + letter];
      prunedEdges.add(childId);
      frames.push({
        rows: makeRows(index, pathStr(), result, { indexCls: 'warn' }),
        graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds }),
        line: 13,
        vars: { 循环条件: 'j < 3', 当前j: 3, 被漏掉字母: letter },
        caption: `错法第 13 行固定循环 j=0,1,2 已结束：键 ${key} 的第 4 个字母 '${letter}' 完全没被循环到`,
        title: `错法只循环 3 次：漏掉 "${letters}" 里的第 4 个字母 '${letter}'`,
        text: `提交版写的是范围循环 for (char letter : keys[key])，键 ${key} 有 ${letters.length} 个字母就会循环 ${letters.length} 次；错法写死 j=0、1、2，键 ${key}（以及键 9）的第 4 个字母 '${letter}' 永远进不了循环，所以凡是第一位/这一位选 '${letter}' 的组合全丢了。图中红色虚线边就是被剪掉的 "${letter}" 分支。`,
        tone: 'warn'
      });
      continue;
    }

    pathArr.push(letter);
    frames.push({
      rows: makeRows(index, pathStr(), result, { hlLetter: letter }),
      graph: makeGraph({ prefix: pathStr(), stackPrefixes, savedIds, doneIds, badgeText: '选' + letter }),
      lines: [13, 14, 15],
      vars: { letter, path: pathStr(), 递归index: index + 1 },
      caption: `path.push_back('${letter}') → "${pathStr()}"，进入 extend(index=${index + 1})`,
      title: `第 14–15 行：选字母 '${letter}'，去决定下一位`,
      text: `把 '${letter}' 追加到 path 末尾得到 "${pathStr()}"，接着递归 extend(index = ${index + 1}) 处理第 ${index + 1} 位按键。path 是引用共享的，进下一层前它已经包含了这个字母。`,
      tone: 'info'
    });
    extend(index + 1);
    pathArr.pop();
    const retId = idByPrefix[pathStr()];
    doneIds.add(retId);
    frames.push({
      rows: makeRows(index, pathStr(), result),
      graph: makeGraph({ prefix: curPrefix, stackPrefixes, savedIds, doneIds, badgeText: '退' }),
      line: 16,
      vars: { 弹出字母: letter, path: pathStr() || '(空)' },
      caption: `path.pop_back() 删掉末字母 '${letter}'，path 恢复为 "${pathStr() || '(空)'}"`,
      title: `第 16 行：删掉末字母 '${letter}'，试本层的下一个字母`,
      text: `下一层返回后，path 末尾正是刚加进去的 '${letter}'。执行 pop_back 把它删掉，path 恢复为本层循环开始前的 "${pathStr() || '(空)'}"，这样下一个兄弟字母加进去时不会叠加在 '${letter}' 后面。`,
      tone: 'info'
    });
  }
  stackPrefixes.pop();
}

extend(0);

// 独立参考字母组合
const refWords = [];
(function refGen(i, cur) {
  if (i === n) { refWords.push(cur); return; }
  for (const ch of keys[Number(digits[i])]) refGen(i + 1, cur + ch);
})(0, '');
const canon = list => list.slice().sort().join('|');
const wrong = buggy && canon(result) !== canon(refWords);
const missingWords = wrong ? refWords.filter(w => !result.includes(w)) : [];

frames.push({
  rows: [
    makeRows(n, pathStr(), result)[0],
    makeRows(n, pathStr(), result)[1],
    makeRows(n, pathStr(), result)[2],
    {
      label: `结果${result.length}`,
      cells: result.length
        ? result.map(w => ({ v: w, text: w, cls: wrong ? 'warn' : 'answer' }))
        : [{ v: '空', cls: wrong ? 'warn' : 'placeholder' }],
      pointers: [], boxes: []
    }
  ],
  graph: makeGraph({ hlCurrent: false, savedIds, doneIds, prunedEdges }),
  line: 28,
  vars: wrong
    ? { 错法词数: result.length, 正确词数: refWords.length }
    : { 组合总数: result.length, 预期总数: expectedTotal },
  caption: `letterCombinations 返回 ${result.length} 个组合（正确应为 ${refWords.length} 个） · 答案JSON：` + JSON.stringify(result),
  title: wrong
    ? `错法返回 ${result.length} 个组合，漏掉 ${missingWords.length} 个含第 4 字母的词`
    : (buggy ? `本例错法返回 ${result.length} 个组合（碰巧同正确答案）` : `字母组合完成：共 ${result.length} 个词，长度均为 ${n}`),
  text: wrong
    ? `错法返回 ${JSON.stringify(result)}。漏掉的词是 ${JSON.stringify(missingWords)}，它们的首位或某一位恰好是键 7/9 的第 4 个字母 s 或 z（或输入含其他 4 字母键）。`
    : (buggy
      ? `本次输入 "${digits}" 只包含 3 字母键（2、3、4、5、6、8），每个键恰好只有 a~c 这类 3 个字母，固定循环 3 次正好不多不少。点「单键7 漏s」或输入含 7/9 的数字串可看到漏项。`
      : `每一位严格在 keys[digits[index]-'0'] 的字母表里选择，8 种映射各取所需，恰好覆盖全部 ${expectedTotal} 种拼法。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

SPEC = {
    "id": "17",
    "title": "力扣 17 电话号码的字母组合（逐位按键递归选择）",
    "modes": [
        {"key": "main", "label": "与提交版一致（遍历 keys[key] 全部字母）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：固定循环 3 次漏掉 s / z", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数字串：",
    "custom_placeholder": "1~3 位 2~9 的数字（可含 7/9），如 23 或 27",
    "cases": [
        {"label": "示例1 \"23\"", "input": {"digits": "23"}, "customText": "23"},
        {"label": "示例2 \"2\" 碰巧同", "input": {"digits": "2"}, "customText": "2"},
        {"label": "错法典型 \"7\" 漏s", "input": {"digits": "7"}, "customText": "7"},
        {"label": "\"27\" 第二位漏s", "input": {"digits": "27"}, "customText": "27"},
        {"label": "两位混合 \"29\"", "input": {"digits": "29"}, "customText": "29"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
