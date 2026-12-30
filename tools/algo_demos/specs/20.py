from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/20.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = """#include <string>

class Solution {
public:
    bool isValid(std::string s) {
        int round = 0, square = 0, curly = 0;
        for (char bracket : s) {
            if (bracket == '(') ++round;
            else if (bracket == ')') --round;
            else if (bracket == '[') ++square;
            else if (bracket == ']') --square;
            else if (bracket == '{') ++curly;
            else --curly;
            if (round < 0 || square < 0 || curly < 0) return false;
        }
        return round == 0 && square == 0 && curly == 0;
    }
};"""

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "当前读到的字符位置"},
    {"type": "fill", "color": "orange", "text": "本轮正在检查的括号"},
    {"type": "fill", "color": "green", "text": "刚匹配完成 / 栈中已配对的期望括号"},
    {"type": "fill", "color": "rose", "text": "不匹配的括号（直接返回 false）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "当前读到的字符位置"},
    {"type": "fill", "color": "orange", "text": "本轮计数发生变化的计数器"},
    {"type": "fill", "color": "rose", "text": "计数变成负数（计数器认为非法）"},
]

GENERATOR_JS = r"""
const s = String(input);
const chars = s.split('');
const n = chars.length;
const buggy = modeKey === 'buggy';
const L = (m, b) => buggy ? b : m;

const correctValid = () => {
  const st = [];
  const map = { ')': '(', ']': '[', '}': '{' };
  for (const ch of chars) {
    if (ch === '(' || ch === '[' || ch === '{') st.push(ch);
    else {
      if (!st.length || st[st.length - 1] !== map[ch]) return false;
      st.pop();
    }
  }
  return st.length === 0;
};
const correctAns = correctValid();

const frames = [];
const chLabel = ch => ch;

const stackRow = (pending, opts = {}) => ({
  label: '栈',
  cells: pending.map((c, i) => {
    let cls = '';
    if (opts.topWarn && i === pending.length - 1) cls = 'warn';
    else if (opts.topHi && i === pending.length - 1) cls = 'compare';
    else if (opts.pushed && i === pending.length - 1) cls = 'written';
    return { v: c, cls: cls };
  }),
  pointers: pending.length
    ? [{ idx: pending.length - 1, label: '栈顶', pos: 'bottom', color: 'orange' }]
    : [],
  boxes: []
});

const counterRow = (r, sq, c, hiIdx) => ({
  label: '计数器',
  cells: [
    { text: '():' + r, hideIndex: true, cls: hiIdx === 0 ? (r < 0 ? 'warn' : 'compare') : (r < 0 ? 'warn' : '') },
    { text: '[]:' + sq, hideIndex: true, cls: hiIdx === 1 ? (sq < 0 ? 'warn' : 'compare') : (sq < 0 ? 'warn' : '') },
    { text: '{}:' + c, hideIndex: true, cls: hiIdx === 2 ? (c < 0 ? 'warn' : 'compare') : (c < 0 ? 'warn' : '') }
  ],
  pointers: [],
  boxes: []
});

if (!buggy) {
  const pending = [];
  frames.push({
    rows: [
      { label: 's', cells: chars.map(ch => ({ v: ch })), pointers: n ? [{ idx: 0, label: 'i=0', pos: 'top', color: 'blue' }] : [], boxes: [] },
      stackRow(pending)
    ],
    line: 8,
    vars: { 栈大小: 0 },
    caption: '栈里存的是“后面期望出现的右括号”，不是左括号本身',
    title: '初始化空栈 pending',
    text: '读到左括号 `(`、`[`、`{` 时，把它对应的右括号 `)`、`]`、`}` 放进栈。读到右括号时，栈顶必须正好是这个右括号。'
  });

  for (let i = 0; i < n; i++) {
    const ch = chars[i];
    const baseCells = () => chars.map((c, j) => ({ v: c, cls: j === i ? 'compare' : (j < i ? 'dim' : '') }));
    if (ch === '(' || ch === '[' || ch === '{') {
      const close = ch === '(' ? ')' : (ch === '[' ? ']' : '}');
      pending.push(close);
      const ln = ch === '(' ? [10, 11] : (ch === '[' ? [12, 13] : [14, 15]);
      frames.push({
        rows: [
          { label: 's', cells: baseCells(), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
          stackRow(pending, { pushed: true })
        ],
        lines: ln,
        vars: { bracket: `'${ch}'`, 栈顶期望: `'${close}'`, 栈大小: pending.length },
        caption: `读到左括号 '${ch}'，把期望的右括号 '${close}' 压入栈`,
        title: `压栈：期待 '${close}'`,
        text: `第 ${ln[0]}–${ln[1]} 行执行 \`pending.push_back('${close}')\`。现在栈顶是 '${close}'，下一个右括号如果跟它不一样，就说明顺序错了。`
      });
    } else {
      const top = pending.length ? pending[pending.length - 1] : null;
      const bad = pending.length === 0 || top !== ch;
      if (bad) {
        frames.push({
          rows: [
            { label: 's', cells: baseCells().map((c, j) => j === i ? { v: ch, cls: 'warn' } : c), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
            stackRow(pending, { topWarn: true })
          ],
          line: 17,
          vars: { bracket: `'${ch}'`, 栈顶: top === null ? '空' : `'${top}'`, 结果: 'false' },
          caption: pending.length === 0 ? '栈是空的，没有任何左括号能和这个右括号配对' : `栈顶期望 '${top}'，却读到了 '${ch}'`,
          title: '第 17 行命中：返回 false',
          text: pending.length === 0
            ? `读到右括号 '${ch}' 时 \`pending.empty()\` 为真（\`||\` 短路，右边不再判断），直接 return false。前面计数器或别的方法在这里也会判错。`
            : `栈顶是 \`${top}\`，而 \`pending.back() != bracket\` 比较的是 '${top}' 与 '${ch}'，两者不同。当前这个右括号关错了对象，直接返回 false。`,
          tone: 'info'
        });
        return frames;
      }
      pending.pop();
      frames.push({
        rows: [
          { label: 's', cells: baseCells(), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
          stackRow(pending)
        ],
        lines: [17, 18],
        vars: { bracket: `'${ch}'`, 栈大小: pending.length },
        caption: `栈顶正好是 '${ch}'，条件不成立，执行 pop_back 弹掉它`,
        title: `匹配成功：弹出栈顶，剩余 ${pending.length} 个期望`,
        text: `第 17 行两个条件都不满足：栈非空，且栈顶期望就是 '${ch}'。第 18 行执行 \`pending.pop_back()\`，这一对括号配对完毕。`
      });
    }
  }
  frames.push({
    rows: [
      { label: 's', cells: chars.map(ch => ({ v: ch, cls: 'answer' })), pointers: [], boxes: [] },
      stackRow(pending)
    ],
    line: 21,
    vars: { 栈大小: pending.length, 结果: String(pending.length === 0) },
    caption: pending.length === 0 ? '所有字符读完，栈也空了' : `读完仍有 ${pending.length} 个左括号没等到右括号`,
    title: pending.length === 0 ? '循环结束：返回 true' : '循环结束：返回 false',
    text: `第 21 行返回 \`pending.empty()\`：${pending.length === 0 ? '栈内没有剩余期望，括号全部一一配对，返回 true。' : '还有 ' + pending.map(x => `'${x}'`).join('、') + ' 未被闭合，返回 false。'}`,
    tone: pending.length === 0 ? 'success' : 'info'
  });
} else {
  let r = 0, sq = 0, c = 0;
  frames.push({
    rows: [
      { label: 's', cells: chars.map(ch => ({ v: ch })), pointers: n ? [{ idx: 0, label: 'i=0', pos: 'top', color: 'blue' }] : [], boxes: [] },
      counterRow(r, sq, c, -1)
    ],
    line: 6,
    vars: { round: 0, square: 0, curly: 0 },
    caption: '错法只记三种括号的个数，不记先后顺序',
    title: '错法：只用三个整数计数器',
    text: '圆括号、方括号、花括号各用一个计数器：见左括号 +1，见右括号 −1。只要过程中不出现负数、最后全为 0 就返回 true。这个规则能发现「数量不对」，却看不出「顺序交叉」。'
  });

  for (let i = 0; i < n; i++) {
    const ch = chars[i];
    let hi = -1, updLine = 8;
    if (ch === '(') { r++; hi = 0; updLine = 8; }
    else if (ch === ')') { r--; hi = 0; updLine = 9; }
    else if (ch === '[') { sq++; hi = 1; updLine = 10; }
    else if (ch === ']') { sq--; hi = 1; updLine = 11; }
    else if (ch === '{') { c++; hi = 2; updLine = 12; }
    else { c--; hi = 2; updLine = 13; }

    const neg = r < 0 || sq < 0 || c < 0;
    frames.push({
      rows: [
        { label: 's', cells: chars.map((x, j) => ({ v: x, cls: j === i ? (neg ? 'warn' : 'compare') : (j < i ? 'dim' : '') })), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
        counterRow(r, sq, c, hi)
      ],
      lines: [updLine, 14],
      vars: { round: r, square: sq, curly: c },
      caption: `读到 '${ch}' 后：() 差值 ${r}，[] 差值 ${sq}，{} 差值 ${c}`,
      title: neg ? '错法计数变负提前返回 false（本例碰巧答对）' : `更新计数器（第 ${updLine} 行）`,
      text: neg
        ? `第 14 行 ` + '`round < 0 || square < 0 || curly < 0`' + ` 成立，错法也在这里返回 false，本例结果碰巧正确。`
        : `三个计数器都不为负，继续往后读。注意：计数器只看总数差值，不知道刚才开的是哪一类括号。`,
      tone: 'info'
    });
    if (neg) return frames;
  }

  const buggyResult = r === 0 && sq === 0 && c === 0;
  const wrong = buggyResult !== correctAns;
  frames.push({
    rows: [
      { label: 's', cells: chars.map((ch, i) => ({ v: ch, cls: wrong && (ch === '(' || ch === ')' || ch === '[' || ch === ']') && s === '([)]' ? 'warn' : 'compare' })), pointers: [], boxes: [] },
      counterRow(r, sq, c, -1)
    ],
    line: 16,
    vars: { 错法结果: String(buggyResult), 正确答案: String(correctAns) },
    caption: wrong ? '错法只核对数量，漏掉了交叉嵌套的顺序错误' : (buggyResult ? '本例返回 true（碰巧正确或数量顺序都合规）' : '三个计数器不全为 0，错法返回 false'),
    title: wrong ? `错法结果：返回 ${buggyResult}，正确答案应为 ${correctAns}` : `本例返回 ${buggyResult}（碰巧与正确答案一致）`,
    text: wrong
      ? `s = "${s}" 的三个括号计数最终都是 0，错法据此认为合法。但第 3 个字符 '${chars[2] || ''}' 想关闭的是最近打开的 '['，中间却先关了 '('，括号顺序交叉了，必须返回 false。`
      : `本例错法结果 ${buggyResult} 与正确结果一致。切到预设「手算 ([)]」可以看到计数全对、顺序却交叉的反例。`,
    tone: wrong ? 'warn' : 'info'
  });
}
return frames;
"""

PARSE_JS = r"""
const t = String(text);
if (!t.length) throw new Error('请输入非空括号串，例如 ([)]');
if (t.length > 20) throw new Error('最多演示 20 个字符');
for (const ch of t) { if (!'()[]{}'.includes(ch)) throw new Error('只能包含 ( ) [ ] { } 六种括号'); }
return t;
"""

SPEC = {
    "id": "20",
    "title": "力扣 20 有效的括号（栈存期望右括号）",
    "modes": [
        {"key": "main", "label": "与提交版一致（栈存期望）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：只用计数器", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选字符串：",
    "custom_placeholder": "格式: 只含 ()[]{} 的串，如 ([)]",
    "cases": [
        {"label": "示例1 ()", "input": "()", "customText": "()"},
        {"label": "示例2 ()[]{}", "input": "()[]{}", "customText": "()[]{}"},
        {"label": "示例3 (]", "input": "(]", "customText": "(]"},
        {"label": "手算 ([)]（错法典型）", "input": "([)]", "customText": "([)]"},
        {"label": "未闭合 ((()", "input": "((()", "customText": "((()"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
