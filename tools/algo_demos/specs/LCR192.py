from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR192.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "dim", "text": "已跳过的前导空格或已忽略的后缀字符"},
    {"type": "fill", "color": "orange", "text": "读取的正负号 '+' / '-'"},
    {"type": "fill", "color": "green", "text": "正在累加进 value 的数字字符"},
    {"type": "fill", "color": "warn", "text": "超出 32 位范围，触发截断"},
]

GENERATOR_JS = r"""
const s = input.str;
const chars = s.split('');
const n = chars.length;
const INT_MAX = 2147483647n;
const INT_MIN = -2147483648n;
const frames = [];
const clsArr = new Array(n).fill('');

const makeFrame = (i, line, vars, caption, title, text, tone) => ({
  array: chars.map((ch, k) => ({ v: ch, cls: clsArr[k] })),
  arrayLabel: 'str',
  pointers: i >= 0 && i <= n ? [{ idx: i, label: `i=${i}`, pos: 'top', color: tone === 'warn' ? 'rose' : 'blue' }] : [],
  line,
  vars,
  caption,
  title,
  text,
  tone: tone || 'info'
});

let i = 0;
let sign = 1n;
frames.push(makeFrame(0, 6, { i: 0, n, sign: 1, value: 0 }, '按三步解析：跳过前导空格 → 读正负号 → 读连续数字并检查溢出', '开始解析字符串', `输入 \`"${s}"\`（长度 \`${n}\`）。`));

const spStart = i;
while (i < n && chars[i] === ' ') {
  clsArr[i] = 'dim';
  i++;
}
if (i > spStart) {
  frames.push(makeFrame(i, 6, { i, '跳过空格': i - spStart, sign: 1 }, `跳过 ${i - spStart} 个前导空格，i 停在 ${i}`, `跳过前导空格 → i=${i}`, `只有前导空格 \`' '\` 被忽略；之后遇到非数字字符就立刻停止。`));
}

if (i < n && (chars[i] === '+' || chars[i] === '-')) {
  sign = chars[i] === '-' ? -1n : 1n;
  clsArr[i] = 'compare';
  const sym = chars[i];
  i++;
  frames.push(makeFrame(i, 7, { i, '符号': sym, sign: sign.toString(), value: 0 }, `读到符号 '${sym}' → sign = ${sign.toString()}`, `读取符号 '${sym}'`, `最多只读取一个正负号，随后 \`i\` 移到 \`${i}\`。`));
}

let value = 0n;
while (i < n && chars[i] >= '0' && chars[i] <= '9') {
  const d = BigInt(chars[i].charCodeAt(0) - 48);
  const nextVal = value * 10n + d;
  const signed = sign * nextVal;
  if (signed > INT_MAX) {
    clsArr[i] = 'warn';
    frames.push(makeFrame(i, 9, { i, digit: d.toString(), 'signed': signed.toString(), '返回': '2147483647' }, `累加后 ${signed.toString()} > INT_MAX(2147483647)，立即截断返回`, '发生正溢出！截断为 INT_MAX', `在循环内部实时检查 \`sign * value > INT_MAX\`，立即返回 \`2147483647\`。`, 'warn'));
    return frames;
  }
  if (signed < INT_MIN) {
    clsArr[i] = 'warn';
    frames.push(makeFrame(i, 9, { i, digit: d.toString(), 'signed': signed.toString(), '返回': '-2147483648' }, `累加后 ${signed.toString()} < INT_MIN(-2147483648)，立即截断返回`, '发生负溢出！截断为 INT_MIN', `在循环内部实时检查 \`sign * value < INT_MIN\`，立即返回 \`-2147483648\`。`, 'warn'));
    return frames;
  }
  value = nextVal;
  clsArr[i] = 'answer';
  frames.push(makeFrame(i, 9, { i, digit: d.toString(), sign: sign.toString(), value: value.toString(), '当前带符号': signed.toString() }, `读入数字 '${chars[i]}' → value = ${value.toString()}`, `累加数字 '${chars[i]}'`, `\`value = value * 10 + ${d.toString()} = ${value.toString()}\`，未超过 32 位有符号整数范围。`));
  i++;
}

if (i < n) {
  for (let k = i; k < n; k++) clsArr[k] = 'dim';
  frames.push(makeFrame(i, 9, { i, '遇非数字': `'${chars[i]}'`, sign: sign.toString(), value: value.toString() }, `遇到非数字字符 '${chars[i]}'，停止解析并忽略后续内容`, `停止于非数字 '${chars[i]}'`, `连续数字部分已结束，剩余子串 \`"${s.slice(i)}"\` 全部忽略。`));
}

const ans = (sign * value).toString();
frames.push(makeFrame(i, 10, { sign: sign.toString(), value: value.toString(), '返回': ans }, `返回 sign * value = ${ans}`, `结束：返回 ${ans}`, `解析完成，最终 32 位整数结果为 \`${ans}\`。`, 'success'));
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length > 20) throw new Error('请输入不超过 20 个字符的字符串');
return { str: s };
"""

SPEC = {
    "id": "LCR192",
    "title": "LCR 192 把字符串转换成整数（状态机 / 逐字符解析）",
    "code": CODE,
    "input_label": "选字符串：",
    "custom_placeholder": "任意字符串，如：   -42",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 2 \"   -42\"", "input": {"str": "   -42"}, "customText": "   -42"},
        {"label": "示例 1 \"42\"", "input": {"str": "42"}, "customText": "42"},
        {"label": "后缀截断 \"4193 with\"", "input": {"str": "4193 with"}, "customText": "4193 with"},
        {"label": "正溢出 \"9999999999\"", "input": {"str": "9999999999"}, "customText": "9999999999"},
        {"label": "负溢出 \"-91283472332\"", "input": {"str": "-91283472332"}, "customText": "-91283472332"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
