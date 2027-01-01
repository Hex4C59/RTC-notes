from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/232.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "incoming（入栈区，栈顶在右侧）"},
    {"type": "fill", "color": "green", "text": "outgoing（出栈区，栈顶即队头）"},
    {"type": "fill", "color": "orange", "text": "本轮刚入栈/搬移/弹出元素"},
]

GENERATOR_JS = r"""
const ops = input.ops;
const inc = [], out = [];
const frames = [];

const makeRows = (hiInc, hiOut) => [
  {
    label: 'incoming',
    cells: inc.map((v, i) => ({ v, cls: i === hiInc ? 'compare' : 'active' })),
    pointers: inc.length ? [{ idx: inc.length - 1, label: 'top', pos: 'top', color: 'blue' }] : []
  },
  {
    label: 'outgoing',
    cells: out.map((v, i) => ({ v, cls: i === hiOut ? 'compare' : 'answer' })),
    pointers: out.length ? [{ idx: out.length - 1, label: '队头', pos: 'top', color: 'green' }] : []
  }
];

frames.push({
  rows: makeRows(-1, -1),
  line: 15,
  vars: { incoming: 0, outgoing: 0 },
  caption: '双栈模拟队列：push 只压 incoming；pop/peek 在 outgoing 空时才整体倒入',
  title: '初始化双栈 MyQueue',
  text: '每个元素最多经历 1 次入 `incoming`、1 次倒入 `outgoing`、1 次弹出，均摊时间 **O(1)**。'
});

for (const op of ops) {
  if (op.type === 'push') {
    inc.push(op.v);
    frames.push({
      rows: makeRows(inc.length - 1, -1),
      line: 16,
      vars: { op: `push(${op.v})`, incSize: inc.length, outSize: out.length },
      caption: `push(${op.v}) 直接压入 incoming 栈顶`,
      title: `push(${op.v})`,
      text: `入队无需搬移 \`outgoing\`，直接压入 \`incoming\`。`
    });
  } else {
    if (out.length === 0) {
      while (inc.length > 0) {
        const x = inc.pop();
        out.push(x);
      }
      frames.push({
        rows: makeRows(-1, out.length - 1),
        lines: [8, 9, 10],
        vars: { action: 'prepareFront()', moved: out.length, outTop: out.length ? out[out.length - 1] : '空' },
        caption: `outgoing 为空：把 incoming 全部倒进 outgoing，顺序反转后队头就在栈顶！`,
        title: 'prepareFront() 整体搬移',
        text: '只有在 `outgoing` 完全空时才搬移；反序压栈后，最早入队的元素正好位于 `outgoing` 栈顶。'
      });
    }
    if (op.type === 'peek') {
      const top = out[out.length - 1];
      frames.push({
        rows: makeRows(-1, out.length - 1),
        line: 25,
        vars: { op: 'peek()', ret: top },
        caption: `peek() 返回 outgoing 栈顶 ${top}（不弹出）`,
        title: `peek() → ${top}`,
        text: `\`outgoing\` 非空，直接返回栈顶 \`${top}\`。`
      });
    } else {
      const top = out.pop();
      frames.push({
        rows: makeRows(-1, -1),
        lines: [19, 20, 21],
        vars: { op: 'pop()', ret: top, empty: inc.length === 0 && out.length === 0 },
        caption: `pop() 弹出 outgoing 栈顶 ${top}`,
        title: `pop() → ${top}`,
        text: `先进先出弹出 \`${top}\`，剩余 \`${inc.length + out.length}\` 个元素。`
      });
    }
  }
}

frames.push({
  rows: makeRows(-1, -1),
  line: 27,
  vars: { empty: inc.length === 0 && out.length === 0, incSize: inc.length, outSize: out.length },
  caption: `操作完成：incoming 剩 ${inc.length} 个，outgoing 剩 ${out.length} 个`,
  title: '结束：双栈状态核对',
  text: '只要保证“不为空绝不倒入”，先入队的元素永远排在后入队之前。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const toks = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length || toks.length > 10) throw new Error('请输入 1~10 个操作（+x 入队，- 出队，? 看队头）');
const ops = toks.map(t => {
  if (t === '-' || t === 'pop') return { type: 'pop' };
  if (t === '?' || t === 'peek') return { type: 'peek' };
  const m = t.match(/^\+(-?\d+)$/);
  if (!m) throw new Error('无法识别：' + t + '（用 +数字、- 或 ?）');
  return { type: 'push', v: Number(m[1]) };
});
return { ops };
"""

SPEC = {
    "id": "232",
    "title": "力扣 232 用栈实现队列（双栈惰性倒换）",
    "code": CODE,
    "input_label": "选操作：",
    "custom_placeholder": "+x 入队 - 出队 ? 队头，如：+1 +2 ? - +3 - -",
    "legend": LEGEND,
    "cases": [
        {"label": "经典交错 +1 +2 ? - +3 - -", "input": {"ops": [{"type": "push", "v": 1}, {"type": "push", "v": 2}, {"type": "peek"}, {"type": "pop"}, {"type": "push", "v": 3}, {"type": "pop"}, {"type": "pop"}]}, "customText": "+1 +2 ? - +3 - -"},
        {"label": "批量入再批量出", "input": {"ops": [{"type": "push", "v": 10}, {"type": "push", "v": 20}, {"type": "push", "v": 30}, {"type": "pop"}, {"type": "pop"}, {"type": "pop"}]}, "customText": "+10 +20 +30 - - -"},
        {"label": "outgoing 未空继续 push", "input": {"ops": [{"type": "push", "v": 5}, {"type": "push", "v": 6}, {"type": "pop"}, {"type": "push", "v": 7}, {"type": "peek"}]}, "customText": "+5 +6 - +7 ?"},
        {"label": "单元素进出", "input": {"ops": [{"type": "push", "v": 9}, {"type": "peek"}, {"type": "pop"}]}, "customText": "+9 ? -"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
