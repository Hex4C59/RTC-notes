from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR190.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "当前 a（无进位和）低 8 位"},
    {"type": "fill", "color": "orange", "text": "当前 b（待叠加的进位）中的 1 位"},
    {"type": "fill", "color": "green", "text": "b == 0 时的最终结果 a"},
]

GENERATOR_JS = r"""
const dataA = input.dataA, dataB = input.dataB;
let a = dataA >>> 0;
let b = dataB >>> 0;
const toInt32 = u => u | 0;
const low8 = u => (u & 0xff).toString(2).padStart(8, '0').split('');
const hex32 = u => '0x' + (u >>> 0).toString(16).padStart(8, '0');
const bitRow = (label, u, clsFn) => ({
  label,
  cells: low8(u).map((bit, i) => ({ v: bit, hideIndex: true, cls: clsFn ? clsFn(bit, i) : '' }))
});
const frames = [];

frames.push({
  rows: [
    bitRow('a 低8位', a, bit => bit === '1' ? 'active' : ''),
    bitRow('b 低8位', b, bit => bit === '1' ? 'compare' : '')
  ],
  lines: [5, 6],
  vars: { dataA, dataB, 'a (32位hex)': hex32(a), 'b (32位hex)': hex32(b) },
  caption: '将输入转为 32 位无符号位模式（避免负数左移未定义行为）；表格展示低 8 位',
  title: `初始化 a=${dataA}, b=${dataB}`,
  text: '二进制加法拆成两部分：`a ^ b`（不带进位的和）与 `(a & b) << 1`（同为 1 产生的进位），反复叠加直到进位 `b == 0`。'
});

let round = 0;
let skipped = false;
while (b !== 0 && round < 35) {
  round++;
  const carry = ((a & b) << 1) >>> 0;
  const xorVal = (a ^ b) >>> 0;
  const showDetail = round <= 6 || carry === 0;
  if (showDetail) {
    frames.push({
      rows: [
        bitRow('a 低8位', a, bit => bit === '1' ? 'active' : 'dim'),
        bitRow('b 低8位', b, bit => bit === '1' ? 'compare' : 'dim'),
        bitRow('a ^ b', xorVal, bit => bit === '1' ? 'active' : ''),
        bitRow('carry', carry, bit => bit === '1' ? 'compare' : '')
      ],
      line: 7,
      vars: { round, 'a(hex)': hex32(a), 'b(hex)': hex32(b), 'a^b(hex)': hex32(xorVal), 'carry(hex)': hex32(carry) },
      caption: `第 ${round} 轮：a ← a^b，b ← (a&b)<<1${carry === 0 ? '（进位已归零！）' : ''}`,
      title: `第 ${round} 轮传播进位`,
      text: `真实运算按完整 32 位无符号整数进行：\`carry = (${hex32(a)} & ${hex32(b)}) << 1 = ${hex32(carry)}\`，\`a = ${hex32(xorVal)}\`。`
    });
  } else if (!skipped) {
    skipped = true;
    frames.push({
      rows: [
        bitRow('a 低8位', xorVal, bit => bit === '1' ? 'active' : ''),
        bitRow('b 低8位', carry, bit => bit === '1' ? 'compare' : '')
      ],
      line: 7,
      vars: { round, '说明': '高位连续进位折叠展示', '当前 a(hex)': hex32(xorVal), '当前 b(hex)': hex32(carry) },
      caption: '高位 1 产生的进位继续向左逐位推进（第 7~31 位），直到最高位自然截断',
      title: '高位进位继续向左传播...',
      text: '负数补码高位全是 `1`，进位会一路推过第 31 位并按 32 位无符号语义自然回绕归零（请留意 `vars` 中的 32 位十六进制）。'
    });
  }
  a = xorVal;
  b = carry;
}

const ans = toInt32(a);
frames.push({
  rows: [
    bitRow('最终 a', a, bit => bit === '1' ? 'answer' : '')
  ],
  line: 8,
  vars: { '总轮数': round, 'a(hex)': hex32(a), '返回 int32': ans },
  caption: `b == 0，循环结束，将 a 转回有符号 32 位整数返回 ${ans}`,
  title: `结束：${dataA} + (${dataB}) = ${ans}`,
  text: `全程没有使用任何 \`+\` \`-\` \`*\` \`/\` 运算符，结果 \`${ans}\` 与直接相加完全一致。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：dataA | dataB，如：5 | -1');
const dataA = Number(parts[0].trim());
const dataB = Number(parts[1].trim());
if (!Number.isInteger(dataA) || !Number.isInteger(dataB)) {
  throw new Error('dataA 和 dataB 必须是整数');
}
return { dataA, dataB };
"""

SPEC = {
    "id": "LCR190",
    "title": "LCR 190 加密运算（位运算加法）",
    "code": CODE,
    "input_label": "选两数：",
    "custom_placeholder": "dataA | dataB，如：5 | -1",
    "legend": LEGEND,
    "cases": [
        {"label": "正数进位 (5 + 3 = 8)", "input": {"dataA": 5, "dataB": 3}, "customText": "5 | 3"},
        {"label": "示例 1 (5 + -1 = 4)", "input": {"dataA": 5, "dataB": -1}, "customText": "5 | -1"},
        {"label": "边界含 0 (0 + 7 = 7)", "input": {"dataA": 0, "dataB": 7}, "customText": "0 | 7"},
        {"label": "两负数 (-3 + -2 = -5)", "input": {"dataA": -3, "dataB": -2}, "customText": "-3 | -2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
