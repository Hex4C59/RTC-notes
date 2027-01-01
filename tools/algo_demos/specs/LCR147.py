from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR147.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "values 主栈（栈顶在右侧）"},
    {"type": "fill", "color": "green", "text": "minima 辅助栈（非递增，栈顶即当前最小值）"},
    {"type": "fill", "color": "orange", "text": "本步刚压入/弹出或查询的栈顶"},
]

GENERATOR_JS = r"""
const ops = input.ops;
const values = [];
const minima = [];
const frames = [];

const makeRows = (hiVal, hiMin) => [
  {
    label: 'values',
    cells: values.map((v, i) => ({ v, cls: i === hiVal ? 'compare' : 'active' })),
    pointers: values.length ? [{ idx: values.length - 1, label: 'top', pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'minima',
    cells: minima.map((v, i) => ({ v, cls: i === hiMin ? 'compare' : 'answer' })),
    pointers: minima.length ? [{ idx: minima.length - 1, label: 'min', pos: 'bottom', color: 'green' }] : []
  }
];

frames.push({
  rows: makeRows(-1, -1),
  line: 8,
  vars: { valuesSize: 0, minimaSize: 0 },
  caption: '双栈协作：push 时仅当 x <= minima.top() 才同步压入 minima（注意是 <= 而非 <）',
  title: '初始化 MinStack',
  text: '允许重复最小值同时压入 `minima`，这样 `pop()` 时只需比较 `values.top() == minima.top()` 即可同步弹出，不会误删另一个相同最小值。'
});

for (const op of ops) {
  if (op.type === 'push') {
    const x = op.v;
    values.push(x);
    const pushMin = minima.length === 0 || x <= minima[minima.length - 1];
    if (pushMin) minima.push(x);
    frames.push({
      rows: makeRows(values.length - 1, pushMin ? minima.length - 1 : -1),
      lines: pushMin ? [10, 11] : [10],
      vars: { op: `push(${x})`, pushMin: pushMin ? '是' : '否', getMin: minima[minima.length - 1] },
      caption: pushMin
        ? `push(${x})：${minima.length === 1 ? 'minima 原为空' : x + ' ≤ 原栈顶'}，同步压入 minima`
        : `push(${x})：${x} > minima.top()(${minima[minima.length - 1]})，minima 不变`,
      title: `push(${x})`,
      text: pushMin ? `新的（或并列的）最小值 \`${x}\` 入辅助栈。` : `\`minima\` 栈顶仍为 \`${minima[minima.length - 1]}\`。`
    });
  } else if (op.type === 'pop') {
    if (!values.length) {
      frames.push({
        rows: makeRows(-1, -1),
        line: 13,
        vars: { op: 'pop()', error: '空栈忽略' },
        caption: '当前为空栈，跳过 pop()',
        title: '边界：空栈',
        text: '本题约定调用 `pop` 时栈非空；演示跳过此操作。',
        tone: 'warn'
      });
      continue;
    }
    const vTop = values[values.length - 1];
    const popMin = vTop === minima[minima.length - 1];
    values.pop();
    if (popMin) minima.pop();
    frames.push({
      rows: makeRows(-1, -1),
      lines: popMin ? [14, 15] : [15],
      vars: { op: `pop()→${vTop}`, popMin: popMin ? '同步弹出' : '保留', getMin: minima.length ? minima[minima.length - 1] : '空' },
      caption: popMin
        ? `弹出 ${vTop}：与 minima.top() 相等，两个栈一起弹出`
        : `弹出 ${vTop}：大于 minima.top()，仅弹出 values`,
      title: `pop() 移除 ${vTop}`,
      text: minima.length ? `弹出后当前最小值为 \`${minima[minima.length - 1]}\`。` : '双栈现已清空。'
    });
  } else if (op.type === 'top') {
    const vTop = values[values.length - 1];
    frames.push({
      rows: makeRows(values.length - 1, -1),
      line: 17,
      vars: { op: 'top()', ret: vTop },
      caption: `top() 直接返回 values 栈顶 ${vTop}`,
      title: `top() → ${vTop}`,
      text: '时间 **O(1)**。'
    });
  } else if (op.type === 'min') {
    const mTop = minima[minima.length - 1];
    frames.push({
      rows: makeRows(-1, minima.length - 1),
      line: 18,
      vars: { op: 'getMin()', ret: mTop },
      caption: `getMin() 直接返回 minima 栈顶 ${mTop}`,
      title: `getMin() → ${mTop}`,
      text: '无需遍历主栈，时间 **O(1)**。'
    });
  }
}

frames.push({
  rows: makeRows(-1, -1),
  line: 18,
  vars: { valuesSize: values.length, minimaSize: minima.length, getMin: minima.length ? minima[minima.length - 1] : '空' },
  caption: `全部操作完成：values 剩 ${values.length} 项，minima 剩 ${minima.length} 项`,
  title: '结束：双栈状态核对',
  text: '`push` / `pop` / `top` / `getMin` 均摊和最坏时间都是 **O(1)**。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const toks = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length || toks.length > 10) throw new Error('请输入 1~10 个操作（+x 压栈，- 弹栈，t 看栈顶，m 查最小）');
const ops = toks.map(t => {
  if (t === '-' || t === 'pop') return { type: 'pop' };
  if (t === 't' || t === 'top') return { type: 'top' };
  if (t === 'm' || t === 'min') return { type: 'min' };
  const m = t.match(/^\+(-?\d+)$/);
  if (!m) throw new Error('无法识别操作：' + t + '（用 +整数、-、t 或 m）');
  return { type: 'push', v: Number(m[1]) };
});
return { ops };
"""

SPEC = {
    "id": "LCR147",
    "title": "LCR147 最小栈（values + minima 双栈）",
    "code": CODE,
    "input_label": "选操作：",
    "custom_placeholder": "+x 入栈 - 出栈 t 栈顶 m 最小，如：+-2 +0 +-3 m - t m",
    "legend": LEGEND,
    "cases": [
        {
            "label": "经典示例 -2, 0, -3",
            "input": {"ops": [{"type": "push", "v": -2}, {"type": "push", "v": 0}, {"type": "push", "v": -3}, {"type": "min"}, {"type": "pop"}, {"type": "top"}, {"type": "min"}]},
            "customText": "+-2 +0 +-3 m - t m"
        },
        {
            "label": "重复最小值 2, 1, 1, pop",
            "input": {"ops": [{"type": "push", "v": 2}, {"type": "push", "v": 1}, {"type": "push", "v": 1}, {"type": "pop"}, {"type": "min"}, {"type": "pop"}, {"type": "min"}]},
            "customText": "+2 +1 +1 - m - m"
        },
        {
            "label": "单调递增 1, 3, 5",
            "input": {"ops": [{"type": "push", "v": 1}, {"type": "push", "v": 3}, {"type": "push", "v": 5}, {"type": "min"}, {"type": "pop"}, {"type": "min"}]},
            "customText": "+1 +3 +5 m - m"
        },
        {
            "label": "单元素进出",
            "input": {"ops": [{"type": "push", "v": 7}, {"type": "min"}, {"type": "top"}, {"type": "pop"}]},
            "customText": "+7 m t -"
        },
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
