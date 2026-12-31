from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/6.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "if (numRows == 1 || numRows >= static_cast<int>(s.size())) return s;",
    "if (numRows >= static_cast<int>(s.size())) return s;"
)
assert "numRows == 1" not in CODE_BUGGY and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "orange", "text": "橙底格：当前正从 s 取出的字母 letter"},
    {"type": "fill", "color": "green", "text": "绿底格：刚放进当前行桶 rows[row] 的字母"},
    {"type": "badge", "color": "blue", "text": "vars 里的 row / step：当前桶行号与移动方向（+1 向下，−1 向上）"},
]
LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "橙底格：当前正从 s 取出的字母 letter"},
    {"type": "fill", "color": "green", "text": "绿底格：刚放进行桶的字母"},
    {"type": "fill", "color": "rose", "text": "错法：numRows=1 时 row 变成 1，访问 rows[1] 越界"},
]

GENERATOR_JS = r"""
const s = String(input.s);
const numRows = input.numRows;
const buggy = modeKey === 'buggy';
const frames = [];

const refConvert = (str, nr) => {
  if (nr === 1 || nr >= str.length) return str;
  const b = Array.from({ length: nr }, () => '');
  let r = 0, st = 1;
  for (const ch of str) {
    b[r] += ch;
    if (r === 0) st = 1;
    else if (r === nr - 1) st = -1;
    r += st;
  }
  return b.join('');
};
const correctAns = refConvert(s, numRows);

const buckets = Array.from({ length: numRows }, () => []);
let row = 0, step = 1, curCharIdx = -1, lastPutRow = -1;

const makeRows = (opt = {}) => {
  const rows = [];
  const sCells = s.split('').map((ch, idx) => {
    let cls = '';
    if (idx < curCharIdx) cls = 'dim';
    if (idx === curCharIdx) cls = 'compare';
    return { v: ch, cls, ring: '' };
  });
  rows.push({
    label: 's',
    cells: sCells,
    pointers: (curCharIdx >= 0 && curCharIdx < s.length) ? [{ idx: curCharIdx, label: `取 s[${curCharIdx}]`, pos: 'top', color: 'orange' }] : [],
    boxes: []
  });
  for (let r = 0; r < numRows; r++) {
    const b = buckets[r];
    const cells = b.length
      ? b.map((ch, i) => ({ v: ch, cls: (opt.highlightLast && r === lastPutRow && i === b.length - 1) ? 'answer' : '', ring: (r === row && !opt.noRing) ? 'blue-solid' : '' }))
      : [{ v: '·', cls: (r === row && !opt.noRing) ? 'active' : 'placeholder', hideIndex: true }];
    rows.push({
      label: `rows[${r}]`,
      cells: cells,
      pointers: [],
      boxes: []
    });
  }
  return rows;
};

const condMain = numRows === 1 || numRows >= s.length;
const condBuggy = numRows >= s.length;
const earlyRet = buggy ? condBuggy : condMain;

frames.push({
  rows: makeRows({ noRing: true }),
  line: 8,
  vars: { s长度: s.length, numRows: numRows, 提前返回条件: earlyRet },
  caption: `第 8 行判断（${buggy ? '错法只判 numRows >= s.size()' : '正解判 numRows == 1 || numRows >= s.size()'}）：当前条件结果为 ${earlyRet}`,
  title: earlyRet ? '满足第 8 行提前返回条件：原样返回 s' : '不满足提前返回条件：建 numRows 个行桶模拟 Z 字走位',
  text: numRows === 1
    ? (buggy
      ? 'numRows = 1 本应该只有 1 行、Z 字根本排不开，所以正解在第 8 行直接返回原串。错法把 numRows == 1 删掉了，只要串长大于 1 就会闯过这个判断，进入按多行处理的代码，埋下越界隐患！'
      : '只有 1 行时，所有字符本来就排成一行，Z 字变换就是原串本身，直接返回 s。')
    : `numRows = ${numRows}，s 长度 ${s.length}。建 ${numRows} 个字符串桶，用 row 表示当前要放哪一行、step 表示每次放完往上还是往下走。`,
  tone: earlyRet && buggy ? 'warn' : 'info'
});

if (earlyRet) {
  frames.push({
    rows: makeRows({ noRing: true }),
    line: 8,
    vars: { 返回值: `"${s}"` },
    caption: `第 8 行直接 return s = "${s}" · 答案JSON：${JSON.stringify(s)}`,
    title: `提前返回原串 "${s}"`,
    text: earlyRet && buggy ? '注意本例 s 长度为 1，连 numRows = 1 的情况都因为串太短而安全返回了，错法在此例也碰巧给出正确结果。' : '直接把 s 原样返回。',
    tone: 'success'
  });
  return frames;
}

frames.push({
  rows: makeRows(),
  lines: [9, 10, 11],
  vars: { row: 0, step: 1, 'rows.size()': numRows },
  caption: `建好 ${numRows} 个空行桶；row = 0（先在第 0 行起笔），step = 1（先往下走）`,
  title: `初始化行桶：row = 0，step = +1`,
  text: 'Z 字从左上开始：第 1 个字母一定放在第 0 行，接着一路向下写到最底行（numRows − 1），到底后再一路向上写回第 0 行，如此往复。',
  tone: 'info'
});

for (let k = 0; k < s.length; k++) {
  const letter = s[k];
  curCharIdx = k;

  if (row < 0 || row >= numRows) {
    frames.push({
      rows: (() => {
        const rs = makeRows({ badRow: -1, noRing: true });
        rs[0].cells[k].cls = 'warn';
        if (numRows === 1) { rs[1].cells[0].cls = 'warn'; rs[1].cells[0].ring = 'rose-solid'; }
        rs[1].label = `错误访问 rows[${row}]：行桶只有下标 0..${numRows - 1}！`;
        return rs;
      })(),
      line: 13,
      vars: { row: row, numRows: numRows, letter: `'${letter}'`, 越界下标: row },
      caption: `第 13 行执行 rows[row].push_back('${letter}') 时 row = ${row}，而 rows 只有下标 0..${numRows - 1}：访问 rows[${row}] 越界！ · 答案JSON："越界未定义行为"`,
      title: `错法触发数组越界：访问不存在的 rows[${row}]（未定义行为）`,
      text: `numRows = 1 时 rows 容器里只有 rows[0] 这一行。错法省掉了第 8 行的 numRows == 1 保护，第一个字母放进 rows[0] 后，第 14 行 row == 0 成立把 step 设为 1（第 16 行 else if 不会执行），第 18 行 row 变成 1。到第 2 个字母再执行第 13 行时就要往 rows[1] 里塞字符——这一行根本不存在！真实 C++ 实测中这会读取越界 vector 内存，可能碰巧输出单字符、可能抛 std::bad_alloc，开启检查则直接报 vector operator[] 越界断言失败。`,
      tone: 'warn'
    });
    return frames;
  }

  buckets[row].push(letter);
  lastPutRow = row;

  frames.push({
    rows: makeRows({ highlightLast: true }),
    lines: [12, 13],
    vars: { letter: `'${letter}'`, row: row, 桶内已收: `"${buckets[row].join('')}"` },
    caption: `第 12–13 行：取出 letter = '${letter}'，放进 rows[${row}]（当前桶变为 "${buckets[row].join('')}"）`,
    title: `把 '${letter}' 放进第 ${row} 行`,
    text: `现在第 ${row} 行桶里已经有 ${buckets[row].length} 个字符。放完以后要看当前处在哪一行来决定下一步往上还是往下。`,
    tone: 'info'
  });

  const oldRow = row, oldStep = step;
  let reason = '';
  if (row === 0) {
    step = 1;
    reason = `第 14 行 row == 0 成立（在顶行）：step = 1，下一步向下走`;
  } else if (row === numRows - 1) {
    step = -1;
    reason = `第 16 行 row == numRows − 1(${numRows - 1}) 成立（在底行）：step = −1，下一步向上走`;
  } else {
    reason = `row = ${row} 既不在顶行 0 也不在底行 ${numRows - 1}：step 保持 ${step} 不变（继续沿原方向斜走）`;
  }
  const newRow = row + step;
  row = newRow;

  frames.push({
    rows: (() => { curCharIdx = k; return makeRows({}); })(),
    lines: [14, 16, 18],
    vars: { 原row: oldRow, 新row: row, 原step: oldStep, 新step: step },
    caption: `${reason}；第 18 行 row += step：row 从 ${oldRow} 变为 ${row}`,
    title: `更新方向与行号：下一步去第 ${row} 行`,
    text: `蓝框标出的就是下一个字母将要落入的行（rows[${row}]）。` + (k === s.length - 1 ? '这已经是最后一个字符，放完后就要把各行桶从上到下依次拼接起来。' : ''),
    tone: 'info'
  });
}

let merged = '';
for (let r = 0; r < numRows; r++) merged += buckets[r].join('');
frames.push({
  rows: makeRows({ noRing: true }),
  lines: [22, 23],
  vars: { 拼接结果: `"${merged}"` },
  caption: `第 22–23 行从上到下遍历每个行桶依次拼接：${buckets.map((b, r) => `第${r}行"${b.join('')}"`).join(' + ')} = "${merged}"`,
  title: `按行读出拼接：得到 "${merged}"`,
  text: 'Z 字形的读法不是斜着读，而是把第 0 行整行读完、再接第 1 行整行、再接第 2 行……直到最后一行。',
  tone: 'info'
});

frames.push({
  rows: makeRows({ noRing: true }),
  line: 24,
  vars: { result: `"${merged}"`, ...(buggy ? { 正确答案: `"${correctAns}"` } : {}) },
  caption: `第 24 行 return result = "${merged}" · 答案JSON：${JSON.stringify(merged)}`,
  title: `返回 "${merged}"`,
  text: buggy
    ? (numRows > 1
      ? `本例 numRows = ${numRows} > 1，即使删掉了 numRows == 1 那个条件，第 8 行也没机会靠它提前返回，后续走桶逻辑与正解完全相同，所以结果碰巧一致。想看笔记点名的错法请切到「AB（numRows=1）」。`
      : `本例错法结果与正确答案一致。`)
    : '字符按 Z 字轨迹分配到各行桶，再逐行拼接，就是题目要求的 Z 字形变换结果。',
  tone: buggy ? 'info' : 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按 “字符串 | 行数” 格式输入，例如 PAYPALISHIRING | 3');
const s = parts[0].trim();
const nrText = parts[1].trim();
if (!/^[A-Za-z]{1,16}$/.test(s)) throw new Error('字符串需为 1~16 个英文字母');
if (!/^\d+$/.test(nrText)) throw new Error('行数 numRows 必须是正整数');
const numRows = Number(nrText);
if (numRows < 1 || numRows > 8) throw new Error('为控制动画行数，numRows 请取 1~8');
return { s, numRows };
"""

SPEC = {
    "id": "6",
    "title": "力扣 6 Z 字形变换（行桶模拟往返）",
    "input_label": "选 (字符串, 行数)：",
    "mode_label": "写法对比：",
    "custom_placeholder": "字符串 | numRows，如 AB | 1",
    "modes": [
        {"key": "main", "label": "与提交版一致：判 numRows == 1 || ...", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：省掉 numRows == 1 判断", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方例 PAYPALISHIRING 行=3（展示 Z 轨迹）", "input": {"s": "PAYPALISHIRING", "numRows": 3}, "customText": "PAYPALISHIRING | 3"},
        {"label": "官方例2 PAYPALISHIRING 行=4", "input": {"s": "PAYPALISHIRING", "numRows": 4}, "customText": "PAYPALISHIRING | 4"},
        {"label": "笔记点名 AB 行=1（正 AB，错越界 UB）", "input": {"s": "AB", "numRows": 1}, "customText": "AB | 1"},
        {"label": "abc 行=1（正 abc，错越界 UB）", "input": {"s": "abc", "numRows": 1}, "customText": "abc | 1"},
        {"label": "碰巧一致 ABCD 行=5（>=串长提前返回）", "input": {"s": "ABCD", "numRows": 5}, "customText": "ABCD | 5"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
