from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/13.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("current < value(s[i + 1])", "current <= value(s[i + 1])")
assert "current <= value(s[i + 1])" in CODE_BUGGY and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "绿底格：该字符被累加进 total（total += current）"},
    {"type": "fill", "color": "orange", "text": "橙底格：该字符从 total 中减去（total -= current）"},
    {"type": "badge", "color": "purple", "text": "紫色 next 指针：右边相邻字符 s[i+1]"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "绿底格：该字符被累加进 total"},
    {"type": "fill", "color": "orange", "text": "橙底格：该字符被减去（错法把「相等」也算成减法）"},
    {"type": "badge", "color": "purple", "text": "紫色 next 指针：右边相邻字符 s[i+1]"},
]

GENERATOR_JS = r"""
const s = String(input);
const buggy = modeKey === 'buggy';
const frames = [];

const valueOf = ch => ({ I: 1, V: 5, X: 10, L: 50, C: 100, D: 500, M: 1000 })[ch] || 1000;

const refRoman = str => {
  let t = 0;
  for (let k = 0; k < str.length; k++) {
    const cur = valueOf(str[k]);
    if (k + 1 < str.length && cur < valueOf(str[k + 1])) t -= cur;
    else t += cur;
  }
  return t;
};
const correctAns = refRoman(s);

let total = 0;
const charCls = s.split('').map(() => '');

const makeArr = (curI, highlightNext = false, doneUpto = -1) => {
  const cells = s.split('').map((ch, idx) => {
    let cls = charCls[idx] || '';
    if (idx === curI) cls = cls === 'compare' ? 'compare' : 'active';
    return { v: ch, cls, ring: '' };
  });
  const ptrs = [];
  if (curI >= 0 && curI < s.length) ptrs.push({ idx: curI, label: `i=${curI}`, pos: 'top', color: 'blue' });
  if (highlightNext && curI + 1 < s.length) ptrs.push({ idx: curI + 1, label: 'next', pos: 'bottom', color: 'purple' });
  return cells;
};

frames.push({
  array: makeArr(-1), arrayLabel: 's',
  line: 25,
  vars: { total: 0 },
  caption: `total 初始化为 0；从左到右看 s 的每个字符，规则是「当前值 < 右边相邻值」才减，否则加`,
  title: '罗马数字转整数：大部分加，小部分在前面才减',
  text: '罗马数字正常写法是从大到小排（如 XII = 10+1+1）。只有表示 4、9、40、90、400、900 这类「小面值站在大面值左边」的组合时，小面值才要减掉。代码用 current < value(s[i+1]) 来识别这种情形。',
  tone: 'info'
});

for (let i = 0; i < s.length; i++) {
  const current = valueOf(s[i]);
  const hasNext = i + 1 < s.length;
  const nextVal = hasNext ? valueOf(s[i + 1]) : null;
  const subMain = hasNext && current < nextVal;
  const subNow = buggy ? (hasNext && current <= nextVal) : subMain;

  let condText = '';
  if (!hasNext) {
    condText = `i + 1 = ${i + 1} 已经等于 s.size() = ${s.length}（右边没有相邻字符，&& 后半截短路不执行），条件为 false`;
  } else {
    const cmpOp = current < nextVal ? '<' : (current === nextVal ? '==' : '>');
    const condEval = buggy ? (current <= nextVal) : (current < nextVal);
    condText = `i + 1 < s.size() 成立；current(${current}) ${cmpOp} value(s[i+1])(${nextVal})，错法/正解所用判断为 ${buggy ? '<=' : '<'}，整体得 ${condEval}`;
  }

  frames.push({
    array: makeArr(i, true), arrayLabel: 's',
    lines: [27, 28],
    vars: { i: i, current: current, 右边相邻值: hasNext ? nextVal : '无', total: total },
    caption: `第 27–28 行：current = ${current}，${condText}`,
    title: subNow ? `准备执行减法：total 要减去 ${current}` : `准备执行加法：total 要加上 ${current}`,
    text: subNow
      ? (buggy && !subMain && hasNext && current === nextVal
        ? `注意错法处！这里 current(${current}) 和右边相邻值(${nextVal}) 相等。正确写法 < 判为 false（两个相等面值的罗马符号应当各自累加，如 II = 1+1=2），但错法写成 <= 判为 true，把它误当成「小在前大在后」执行了减法！`
        : `当前值比右边相邻值小，说明它属于「前缀小面值」（例如 IV 里的 I、CM 里的 C），要执行第 29 行 total -= current。`)
      : `条件不成立，进入 else 分支执行第 31 行 total += current。${hasNext && current > nextVal ? `这里 ${current} > ${nextVal}（如 VI 里的 V），本来就是大在前小在后，正常累加即可。` : ''}`,
    tone: (buggy && subNow !== subMain) ? 'warn' : 'info'
  });

  const before = total;
  if (subNow) { total -= current; charCls[i] = 'compare'; }
  else { total += current; charCls[i] = 'answer'; }

  const finalCells = s.split('').map((ch, idx) => ({ v: ch, cls: charCls[idx] || '', ring: '' }));
  finalCells[i].ring = subNow ? 'orange-solid' : 'green-solid';
  frames.push({
    array: finalCells, arrayLabel: 's',
    line: subNow ? 29 : 31,
    pointers: i < s.length ? [{ idx: i, label: `i=${i}`, pos: 'top', color: subNow ? 'orange' : 'green' }] : [],
    vars: { i: i, current: current, 本轮前total: before, 本轮后total: total },
    caption: `${subNow ? `total -= ${current}` : `total += ${current}`}：total 从 ${before} 变为 ${total}`,
    title: subNow ? `total = ${before} − ${current} = ${total}` : `total = ${before} + ${current} = ${total}`,
    text: subNow
      ? `执行第 29 行 total -= current，减去 ${current} 后 total = ${total}。${charCls[i] === 'compare' ? '橙底表示这一格走的是减法分支。' : ''}`
      : `执行第 31 行 total += current，加上 ${current} 后 total = ${total}。绿底表示这一格走的是加法分支。`,
    tone: 'info'
  });
}

const endCells = s.split('').map((ch, idx) => ({ v: ch, cls: charCls[idx] || '', ring: '' }));
frames.push({
  array: endCells, arrayLabel: 's',
  line: 34,
  vars: { total: total, ...(buggy ? { 正确答案: correctAns } : {}) },
  caption: `for 循环结束，第 34 行 return total = ${total}` + (buggy && total !== correctAns ? `（正确答案应为 ${correctAns}）` : '') + ` · 答案JSON：${JSON.stringify(total)}`,
  title: buggy
    ? (total !== correctAns ? `错法返回 ${total}，正确答案是 ${correctAns}` : `错法碰巧也返回 ${total}`)
    : `循环走完，返回 total = ${total}`,
  text: buggy
    ? (total !== correctAns
      ? `错法把第 28 行的 < 改成了 <=，导致「相邻两个字符面值相等」时也进入减法分支（例如 II、III、XX、XXI 里的等值相邻符号被先减了，而本应都是加法）。本题正确答案是 ${correctAns}，错法返回了 ${total}。`
      : '本例错法没有触发「相邻且相等」的误判（或者虽然触发但最终结果仍碰巧相同），最终返回值与正确结果一致。想看笔记点名的错法请切到预设「II」或「III」。')
    : '每个字符根据它与右边相邻字符的大小关系各加或减一次，最终 total 就是该罗马数字代表的整数。',
  tone: buggy ? (total !== correctAns ? 'warn' : 'info') : 'success'
});
return frames;
"""

PARSE_JS = r"""
const s = String(text).trim();
if (!s) throw new Error('请输入非空罗马数字字符串，例如 IV 或 MCMXCIV');
if (s.length > 15) throw new Error('最多演示 15 个字符');
if (!/^[IVXLCDM]+$/.test(s)) throw new Error('只能包含大写罗马字母 I、V、X、L、C、D、M');
return s;
"""

SPEC = {
    "id": "13",
    "title": "力扣 13 罗马数字转整数（左小右大则减）",
    "input_label": "选罗马数字：",
    "mode_label": "写法对比：",
    "custom_placeholder": "大写罗马字符，如 MCMXCIV",
    "modes": [
        {"key": "main", "label": "与提交版一致：current < 右邻", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：current <= 右邻", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记点名 II（正确 2，错法 0）", "input": "II", "customText": "II"},
        {"label": "笔记点名 III（正确 3，错法 -1）", "input": "III", "customText": "III"},
        {"label": "XLIV（44，碰巧一致）", "input": "XLIV", "customText": "XLIV"},
        {"label": "官方例 MCMXCIV（1994，碰巧一致）", "input": "MCMXCIV", "customText": "MCMXCIV"},
        {"label": "单个字符 I（1，碰巧一致）", "input": "I", "customText": "I"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
