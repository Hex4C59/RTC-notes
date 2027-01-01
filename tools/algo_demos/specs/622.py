from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/622.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "有效元素槽位"},
    {"type": "badge", "color": "blue", "text": "head（队头下标）"},
    {"type": "badge", "color": "orange", "text": "tail=(head+count)%k（写入/队尾）"},
]

GENERATOR_JS = r"""
const k = input.k, ops = input.ops;
const slots = new Array(k).fill(null);
let head = 0, count = 0;
const frames = [];

const makeCells = hi =>
  slots.map((v, i) => ({
    v,
    cls: i === hi ? 'compare' : (v !== null ? 'answer' : 'placeholder')
  }));

const ptrs = () => {
  const ps = [{ idx: head, label: `head=${head}`, pos: 'top', color: 'blue' }];
  if (count > 0) {
    const rear = (head + count - 1) % k;
    ps.push({ idx: rear, label: `rear=${rear}`, pos: 'bottom', color: 'orange' });
  }
  return ps;
};

frames.push({
  array: makeCells(-1),
  arrayLabel: 'slots',
  pointers: ptrs(),
  line: 10,
  vars: { capacity: k, head, count },
  caption: `不单独存 tail，直接用 (head + count) % k 计算写入槽位，(head + count - 1) % k 取队尾`,
  title: `创建循环队列（k=${k}）`,
  text: '用 `count` 记录元素个数，`count == 0` 为空、`count == capacity` 为满，无需浪费一个空槽。'
});

for (const op of ops) {
  if (op.type === 'enq') {
    if (count === k) {
      frames.push({
        array: makeCells(-1),
        arrayLabel: 'slots',
        pointers: ptrs(),
        line: 12,
        vars: { op: `enQueue(${op.v})`, count, k, ret: 'false' },
        caption: `队列已满（${count}/${k}），拒绝入队 ${op.v}`,
        title: `enQueue(${op.v}) → false`,
        text: '`isFull()` 为真，直接返回 `false`。',
        tone: 'warn'
      });
    } else {
      const idx = (head + count) % k;
      slots[idx] = op.v;
      count++;
      frames.push({
        array: makeCells(idx),
        arrayLabel: 'slots',
        pointers: ptrs(),
        lines: [13, 14, 15],
        vars: { op: `enQueue(${op.v})`, index: idx, head, count, ret: 'true' },
        caption: `写入 slots[(${head}+${count - 1})%${k}] = slots[${idx}] = ${op.v}，count=${count}`,
        title: `enQueue(${op.v}) → 下标 ${idx}`,
        text: `通过取模实现循环复用数组槽位，无需搬移元素。`
      });
    }
  } else if (op.type === 'deq') {
    if (count === 0) {
      frames.push({
        array: makeCells(-1),
        arrayLabel: 'slots',
        pointers: ptrs(),
        line: 19,
        vars: { op: 'deQueue()', count: 0, ret: 'false' },
        caption: '队列为空，deQueue 返回 false',
        title: 'deQueue() → false',
        text: '`isEmpty()` 为真，直接返回 `false`。',
        tone: 'warn'
      });
    } else {
      const oldH = head;
      slots[oldH] = null;
      head = (head + 1) % k;
      count--;
      frames.push({
        array: makeCells(oldH),
        arrayLabel: 'slots',
        pointers: ptrs(),
        lines: [20, 21],
        vars: { op: 'deQueue()', oldHead: oldH, head, count, ret: 'true' },
        caption: `弹出原队头下标 ${oldH}，head 推进到 (${oldH}+1)%${k}=${head}`,
        title: `deQueue() → true`,
        text: `队头指针取模前移，\`count\` 减 1。`
      });
    }
  } else if (op.type === 'front') {
    const val = count === 0 ? -1 : slots[head];
    frames.push({
      array: makeCells(count === 0 ? -1 : head),
      arrayLabel: 'slots',
      pointers: ptrs(),
      line: 24,
      vars: { op: 'Front()', ret: val },
      caption: `Front() → ${val}`,
      title: `Front() → ${val}`,
      text: count === 0 ? '队空返回 `-1`。' : `返回 \`slots[${head}] = ${val}\`。`
    });
  } else {
    const rearIdx = count === 0 ? -1 : (head + count - 1) % k;
    const val = count === 0 ? -1 : slots[rearIdx];
    frames.push({
      array: makeCells(rearIdx),
      arrayLabel: 'slots',
      pointers: ptrs(),
      line: 27,
      vars: { op: 'Rear()', rearIdx, ret: val },
      caption: `Rear() → ${val}`,
      title: `Rear() → ${val}`,
      text: count === 0 ? '队空返回 `-1`。' : `队尾下标 \`(${head}+${count}-1)%${k} = ${rearIdx}\`，值为 \`${val}\`。`
    });
  }
}

frames.push({
  array: makeCells(-1),
  arrayLabel: 'slots',
  pointers: ptrs(),
  line: 29,
  vars: { head, count, capacity: k },
  caption: `结束：count=${count}/${k}，head=${head}`,
  title: '结束：循环队列状态汇总',
  text: '全部操作均为 O(1) 时间、O(k) 固定空间。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：k | 操作（+x 入队，- 出队，f 队头，r 队尾），如：3 | +1 +2 +3 +4 r - +4 r');
const k = Number(parts[0].trim());
if (!Number.isInteger(k) || k < 1 || k > 6) throw new Error('容量 k 需为 1~6');
const toks = parts[1].trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length || toks.length > 12) throw new Error('操作数需为 1~12 个');
const ops = toks.map(t => {
  if (t === '-') return { type: 'deq' };
  if (t === 'f') return { type: 'front' };
  if (t === 'r') return { type: 'rear' };
  const m = t.match(/^\+(-?\d+)$/);
  if (!m) throw new Error('无法识别操作：' + t);
  return { type: 'enq', v: Number(m[1]) };
});
return { k, ops };
"""

SPEC = {
    "id": "622",
    "title": "力扣 622 设计循环队列（head + count 无浪费槽）",
    "code": CODE,
    "input_label": "选时序：",
    "custom_placeholder": "k | 操作（+x/- /f/r），如：3 | +1 +2 +3 +4 r - +4 r",
    "legend": LEGEND,
    "cases": [
        {"label": "经典回绕示例（k=3）", "input": {"k": 3, "ops": [{"type": "enq", "v": 1}, {"type": "enq", "v": 2}, {"type": "enq", "v": 3}, {"type": "enq", "v": 4}, {"type": "rear"}, {"type": "deq"}, {"type": "enq", "v": 4}, {"type": "rear"}]}, "customText": "3 | +1 +2 +3 +4 r - +4 r"},
        {"label": "空队保护", "input": {"k": 2, "ops": [{"type": "deq"}, {"type": "front"}, {"type": "rear"}, {"type": "enq", "v": 7}, {"type": "front"}]}, "customText": "2 | - f r +7 f"},
        {"label": "连续入出回绕", "input": {"k": 2, "ops": [{"type": "enq", "v": 1}, {"type": "enq", "v": 2}, {"type": "deq"}, {"type": "enq", "v": 3}, {"type": "deq"}, {"type": "enq", "v": 4}]}, "customText": "2 | +1 +2 - +3 - +4"},
        {"label": "单槽容量 k=1", "input": {"k": 1, "ops": [{"type": "enq", "v": 9}, {"type": "enq", "v": 8}, {"type": "front"}, {"type": "deq"}]}, "customText": "1 | +9 +8 f -"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
