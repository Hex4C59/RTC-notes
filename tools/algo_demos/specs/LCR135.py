from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR135.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "阶段 1：累加位权构建上界 last"},
    {"type": "fill", "color": "green", "text": "阶段 2：按 index+1 填入 values"},
    {"type": "fill", "color": "rose", "text": "超出 int 上限，抛出 overflow_error"},
]

GENERATOR_JS = r"""
const cnt = input.cnt;
const INT_MAX = 2147483647;
const SAFE_LIMIT = Math.floor((INT_MAX - 9) / 10);
const frames = [];

if (cnt === 0) {
  frames.push({
    array: [{ v: 0, cls: 'active' }],
    arrayLabel: 'last',
    line: 8,
    vars: { cnt: 0, last: 0 },
    caption: 'cnt == 0，不进入构建 last 的循环',
    title: '边界：cnt = 0',
    text: '`last` 保持为 `0`。'
  });
  frames.push({
    array: [{ v: '[]', cls: 'answer' }],
    arrayLabel: 'values',
    lines: [15, 19],
    vars: { size: 0, ret: '[]' },
    caption: '构造空 vector<int>(0) 并返回',
    title: '结束：返回 []',
    text: '时间 O(1)，空间 O(1)。',
    tone: 'success'
  });
  return frames;
}

let last = 0;
const steps = [];
for (let place = 0; place < cnt; place++) {
  if (last > SAFE_LIMIT) {
    frames.push({
      array: steps.map(v => ({ v, cls: 'active' })).concat([{ v: '溢出!', cls: 'warn' }]),
      arrayLabel: 'last',
      lines: [10, 11],
      vars: { place, last, SAFE_LIMIT },
      caption: `place=${place}：last=${last} > (INT_MAX-9)/10 (${SAFE_LIMIT})，触发 overflow_error！`,
      title: '溢出守卫生效：抛出异常',
      text: '第 10 行在真正执行 `last * 10 + 9` **之前**就判断上界，避免有符号整数未定义溢出。',
      tone: 'warn'
    });
    frames.push({
      array: [{ v: 'throw', cls: 'warn' }],
      arrayLabel: 'error',
      line: 11,
      vars: { exception: 'std::overflow_error' },
      caption: '抛出 std::overflow_error("result cannot fit in int")',
      title: '结束：已拦截溢出',
      text: '若要打印更大的位数（如 100 位），必须改用字符串表示大数。',
      tone: 'warn'
    });
    return frames;
  }
  last = last * 10 + 9;
  steps.push(last);
  frames.push({
    array: steps.map((v, i) => ({ v, cls: i === steps.length - 1 ? 'active' : 'dim' })),
    arrayLabel: 'last',
    pointers: [{ idx: steps.length - 1, label: `p=${place}`, pos: 'top', color: 'blue' }],
    lines: [9, 13],
    vars: { cnt, place, last },
    caption: `place=${place}：last = last * 10 + 9 = ${last}`,
    title: `计算 ${place + 1} 位最大值：${last}`,
    text: `当前没有超过安全上限 \`${SAFE_LIMIT}\`，继续推进位数。`
  });
}

if (last <= 9) {
  const values = [];
  for (let i = 0; i < last; i++) {
    values.push(i + 1);
    frames.push({
      array: values.map((v, k) => ({ v, cls: k === i ? 'answer' : 'dim' })),
      arrayLabel: 'values',
      pointers: [{ idx: i, label: `i=${i}`, pos: 'bottom', color: 'green' }],
      lines: [16, 17],
      vars: { index: i, val: i + 1, last },
      caption: `写入 values[${i}] = ${i + 1}`,
      title: `填充 ${i + 1} / ${last}`,
      text: `顺序填充 \`1\` 到 \`${last}\`。`
    });
  }
  frames.push({
    array: values.map(v => ({ v, cls: 'answer' })),
    arrayLabel: 'return',
    line: 19,
    vars: { size: last },
    caption: `填充完成，返回 [1..${last}]`,
    title: `结束：共 ${last} 个数`,
    text: '时间 O(10^cnt)，输出空间 O(10^cnt)。',
    tone: 'success'
  });
} else {
  const preview = [1, 2, 3, 4, '…', last - 2, last - 1, last];
  frames.push({
    array: preview.map(v => ({ v, cls: v === '…' ? 'placeholder' : 'answer' })),
    arrayLabel: 'values',
    lines: [15, 16, 17],
    vars: { size: last, first: 1, last },
    caption: `分配 vector<int>(${last})，顺序写入 1, 2, …, ${last}（界面仅折叠展示首尾）`,
    title: `顺序填充 1..${last}`,
    text: `数组总长为 \`${last}\`，第 \`i\` 项的值直接是 \`i + 1\`。`
  });
  frames.push({
    array: preview.map(v => ({ v, cls: v === '…' ? 'placeholder' : 'answer' })),
    arrayLabel: 'return',
    line: 19,
    vars: { size: last },
    caption: `返回长度为 ${last} 的数组`,
    title: `结束：返回 [1..${last}]`,
    text: '时间 O(10^cnt)，空间 O(10^cnt)。',
    tone: 'success'
  });
}
return frames;
"""

PARSE_JS = r"""
const cnt = Number(String(text).trim());
if (!Number.isInteger(cnt) || cnt < 0 || cnt > 12) {
  throw new Error('请输入 0~12 的整数 cnt（如：1、2 或 10 看溢出守卫）');
}
return { cnt };
"""

SPEC = {
    "id": "LCR135",
    "title": "LCR 135 报数（安全计算 10^cnt-1 + 顺序填充）",
    "code": CODE,
    "input_label": "选位数：",
    "custom_placeholder": "输入 cnt（0~12），如：1 或 10",
    "legend": LEGEND,
    "cases": [
        {"label": "cnt = 1（1..9）", "input": {"cnt": 1}, "customText": "1"},
        {"label": "cnt = 2（1..99 折叠）", "input": {"cnt": 2}, "customText": "2"},
        {"label": "边界 cnt = 0（[]）", "input": {"cnt": 0}, "customText": "0"},
        {"label": "溢出守卫 cnt = 10", "input": {"cnt": 10}, "customText": "10"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
