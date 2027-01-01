from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR125.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "returned（入队接收栈，栈顶在右）"},
    {"type": "fill", "color": "green", "text": "ready（待借出栈，栈顶即队头）"},
    {"type": "fill", "color": "orange", "text": "本步刚压入/倒换的元素"},
]

GENERATOR_JS = r"""
const ops = input.ops;
const returned = [];
const ready = [];
const frames = [];

const makeRows = (hiRet, hiRdy) => [
  {
    label: 'ret栈',
    cells: returned.length
      ? returned.map((v, i) => ({ v, cls: i === hiRet ? 'compare' : 'active' }))
      : [{ v: '空', cls: 'placeholder' }],
    pointers: returned.length ? [{ idx: returned.length - 1, label: 'top', pos: 'top', color: 'blue' }] : [],
    boxes: []
  },
  {
    label: 'rdy栈',
    cells: ready.length
      ? ready.map((v, i) => ({ v, cls: i === hiRdy ? 'compare' : 'answer' }))
      : [{ v: '空', cls: 'placeholder' }],
    pointers: ready.length ? [{ idx: ready.length - 1, label: '队头', pos: 'bottom', color: 'green' }] : [],
    boxes: []
  }
];

frames.push({
  rows: makeRows(-1, -1),
  line: 8,
  vars: { returned: 0, ready: 0 },
  caption: '双栈实现先入先出队列：还书压 returned，借书从 ready 栈顶取',
  title: '初始化 CQueue',
  text: '只在 `ready` 空时把 `returned` 全部倒过去，反序两次正好恢复先入先出。'
});

for (const op of ops) {
  if (op.type === 'push') {
    returned.push(op.v);
    frames.push({
      rows: makeRows(returned.length - 1, -1),
      line: 9,
      vars: { op: `appendTail(${op.v})`, returned: returned.length, ready: ready.length },
      caption: `appendTail(${op.v})：直接压入 returned 栈顶`,
      title: `还书 ${op.v}`,
      text: `无需动 \`ready\`，时间 O(1)。`
    });
  } else {
    if (!ready.length) {
      if (returned.length) {
        let moved = 0;
        while (returned.length) {
          ready.push(returned.pop());
          moved++;
        }
        frames.push({
          rows: makeRows(-1, ready.length - 1),
          lines: [11, 12, 13, 14, 15],
          vars: { action: 'pour', moved, readyTop: ready[ready.length - 1] },
          caption: `ready 为空：把 returned 全部 ${moved} 项倒入 ready，最早入队的 ${ready[ready.length - 1]} 到栈顶`,
          title: `整体倒栈（搬移 ${moved} 项）`,
          text: '反序压入 `ready` 后，队列头部正好位于 `ready.top()`。'
        });
      }
    }
    if (!ready.length) {
      frames.push({
        rows: makeRows(-1, -1),
        line: 17,
        vars: { op: 'deleteHead()', ret: -1 },
        caption: '两栈都为空，deleteHead() 返回 -1',
        title: '空队借书 → -1',
        text: '第 17 行返回 `-1`，表示当前没有可取的书。',
        tone: 'warn'
      });
    } else {
      const book = ready.pop();
      frames.push({
        rows: makeRows(-1, -1),
        lines: [18, 19, 20],
        vars: { op: 'deleteHead()', ret: book, left: returned.length + ready.length },
        caption: `deleteHead() 弹出 ready 栈顶 ${book}`,
        title: `借出 ${book}`,
        text: `先进先出返回 \`${book}\`，队中剩余 \`${returned.length + ready.length}\` 项。`
      });
    }
  }
}

frames.push({
  rows: makeRows(-1, -1),
  line: 21,
  vars: { returned: returned.length, ready: ready.length },
  caption: `全部操作完成：returned 剩 ${returned.length} 项，ready 剩 ${ready.length} 项`,
  title: '结束：操作完成',
  text: '每本书最多入 `returned` 1 次、倒入 `ready` 1 次、弹出 1 次，均摊 O(1)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const toks = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length || toks.length > 10) throw new Error('请输入 1~10 个操作（+x 还书入队，- 借书出队）');
const ops = toks.map(t => {
  if (t === '-' || t === 'pop') return { type: 'pop' };
  const m = t.match(/^\+(-?\d+)$/);
  if (!m) throw new Error('无法识别：' + t + '（用 +数字 或 -）');
  return { type: 'push', v: Number(m[1]) };
});
return { ops };
"""

SPEC = {
    "id": "LCR125",
    "title": "LCR 125 图书整理 II（双栈队列 CQueue）",
    "code": CODE,
    "input_label": "选操作：",
    "custom_placeholder": "+x 入队 - 出队，如：+1 +2 - +3 - -",
    "legend": LEGEND,
    "cases": [
        {"label": "交错 +1 +2 - +3 - -", "input": {"ops": [{"type": "push", "v": 1}, {"type": "push", "v": 2}, {"type": "pop"}, {"type": "push", "v": 3}, {"type": "pop"}, {"type": "pop"}]}, "customText": "+1 +2 - +3 - -"},
        {"label": "空队出队 - +5 - -", "input": {"ops": [{"type": "pop"}, {"type": "push", "v": 5}, {"type": "pop"}, {"type": "pop"}]}, "customText": "- +5 - -"},
        {"label": "批量倒栈 +10 +20 +30 - - -", "input": {"ops": [{"type": "push", "v": 10}, {"type": "push", "v": 20}, {"type": "push", "v": 30}, {"type": "pop"}, {"type": "pop"}, {"type": "pop"}]}, "customText": "+10 +20 +30 - - -"},
        {"label": "单元素 +9 -", "input": {"ops": [{"type": "push", "v": 9}, {"type": "pop"}]}, "customText": "+9 -"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
