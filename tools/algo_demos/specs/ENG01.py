# 展示版代码与 labs/algorithms/leetcode-cpp/submit/ENG01.hpp 等价（原文件压缩在 3 行，拆行便于逐行高亮；不改动 submit 原文件以保持哈希证据）
CODE = """\
#include <cstddef>
#include <vector>
class ByteRingBuffer {
    std::vector<unsigned char> data;
    std::size_t head = 0, tail = 0, size = 0;
public:
    explicit ByteRingBuffer(std::size_t capacity) : data(capacity) {}
    std::size_t readable() const { return size; }
    std::size_t writable() const { return data.size() - size; }
    bool push(unsigned char v) {
        if (data.empty() || size == data.size()) return false;
        data[tail] = v;
        tail = (tail + 1) % data.size();
        ++size;
        return true;
    }
    bool pop(unsigned char& v) {
        if (size == 0) return false;
        v = data[head];
        head = (head + 1) % data.size();
        --size;
        return true;
    }
};"""

LEGEND = [
    {"type": "fill", "color": "green", "text": "已存未读数据"},
    {"type": "badge", "color": "blue", "text": "head（下次读取位置）"},
    {"type": "badge", "color": "orange", "text": "tail（下次写入位置）"},
    {"type": "fill", "color": "orange", "text": "本轮刚写入/读取格"},
]

GENERATOR_JS = r"""
const cap = input.cap;
const ops = input.ops;
const buf = new Array(cap).fill(null);
let head = 0, tail = 0, size = 0;
const frames = [];

const makeCells = (focusIdx, focusCls) =>
  cap === 0
    ? []
    : buf.map((v, i) => {
        if (i === focusIdx) return { v: v, cls: focusCls };
        if (v !== null) return { v: v, cls: 'answer' };
        return { v: null, cls: 'placeholder' };
      });

const makePtrs = () => {
  if (cap === 0) return [];
  const ps = [];
  if (head === tail) {
    ps.push({ idx: head, label: `head=${head}`, pos: 'top', color: 'blue' });
    ps.push({ idx: tail, label: `tail=${tail}`, pos: 'bottom', color: 'orange' });
  } else {
    ps.push({ idx: head, label: `head=${head}`, pos: 'top', color: 'blue' });
    ps.push({ idx: tail, label: `tail=${tail}`, pos: 'bottom', color: 'orange' });
  }
  return ps;
};

frames.push({
  array: makeCells(-1, ''),
  arrayLabel: 'data',
  pointers: makePtrs(),
  line: 7,
  vars: { cap, head, tail, size },
  caption: cap === 0 ? '容量为 0：所有 push/pop 都会直接返回 false' : `初始化容量 ${cap}：head=0、tail=0、size=0（空）`,
  title: `创建容量为 ${cap} 的环形缓冲区`,
  text: '用 `size` 区分“空（size == 0）”和“满（size == cap）”，避免 head == tail 时二义。'
});

for (const op of ops) {
  if (op.type === 'push') {
    if (cap === 0 || size === cap) {
      frames.push({
        array: makeCells(-1, ''),
        arrayLabel: 'data',
        pointers: makePtrs(),
        line: 11,
        vars: { op: `push(${op.v})`, head, tail, size, ok: 'false' },
        caption: cap === 0 ? 'data.empty() 为真，拒绝写入' : `已满（size == ${cap}），拒绝写入 ${op.v}，不覆盖未读数据`,
        title: `push(${op.v}) 失败 → 返回 false`,
        text: cap === 0
          ? '容量为 0，没有任何槽位，`data.empty()` 直接返回 `false`。'
          : `当前 ` + '`size == data.size()`' + `，若继续写会覆盖 head 处尚未读取的数据，因此拒绝写入。`,
        tone: 'warn'
      });
    } else {
      const w = tail;
      buf[w] = op.v;
      tail = (tail + 1) % cap;
      size++;
      frames.push({
        array: makeCells(w, 'compare'),
        arrayLabel: 'data',
        pointers: makePtrs(),
        lines: [12, 13, 14, 15],
        vars: { op: `push(${op.v})`, writeAt: w, head, tail, size, ok: 'true' },
        caption: `写入 data[${w}] = ${op.v}，tail 回绕为 (${w}+1)%${cap}=${tail}，size=${size}`,
        title: `push(${op.v}) 成功 → 写入下标 ${w}`,
        text: `把字节 ${op.v} 放入 \`data[${w}]\`，\`tail\` 推进并取模到 \`${tail}\`，可读数量 \`size\` 变为 \`${size}\`。`
      });
    }
  } else {
    if (size === 0) {
      frames.push({
        array: makeCells(-1, ''),
        arrayLabel: 'data',
        pointers: makePtrs(),
        line: 18,
        vars: { op: 'pop()', head, tail, size, ok: 'false' },
        caption: '当前为空（size == 0），无数据可读',
        title: 'pop() 失败 → 返回 false',
        text: '缓冲区里没有任何未读字节，直接返回 `false`，不修改 `head` 和 `size`。',
        tone: 'warn'
      });
    } else {
      const r = head;
      const val = buf[r];
      buf[r] = null;
      head = (head + 1) % cap;
      size--;
      frames.push({
        array: makeCells(r, 'compare'),
        arrayLabel: 'data',
        pointers: makePtrs(),
        lines: [19, 20, 21, 22],
        vars: { op: 'pop()', got: val, head, tail, size, ok: 'true' },
        caption: `读出 data[${r}] = ${val}，head 回绕为 (${r}+1)%${cap}=${head}，size=${size}`,
        title: `pop() 取出 ${val}（下标 ${r}）`,
        text: `按先进先出顺序取出 \`data[${r}] = ${val}\`，\`head\` 推进并取模到 \`${head}\`，\`size\` 减为 \`${size}\`。`
      });
    }
  }
}

frames.push({
  array: makeCells(-1, ''),
  arrayLabel: 'data',
  pointers: makePtrs(),
  line: 8,
  vars: { readable: size, writable: cap - size, head, tail },
  caption: `操作结束：readable=${size}，writable=${cap - size}`,
  title: `结束：剩余 ${size} 字节可读`,
  text: `缓冲区当前可读 \`${size}\` 字节、可写 \`${cap - size}\` 字节；全程零内存搬移（每次操作 O(1)）。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按“容量 | 操作序列”输入，如：3 | +7 +8 - +9 +10');
const cap = Number(parts[0].trim());
if (!Number.isInteger(cap) || cap < 0 || cap > 8) throw new Error('容量需为 0~8 的整数');
const raw = parts[1].trim();
const toks = raw ? raw.split(/[\s,，]+/).filter(Boolean) : [];
if (toks.length === 0) throw new Error('请至少输入 1 个操作（+数字 表示写入，- 表示读取）');
if (toks.length > 14) throw new Error('操作数最多 14 个，便于逐步观察');
const ops = toks.map(tok => {
  if (tok === '-' || tok.toLowerCase() === 'pop') return { type: 'pop' };
  const m = tok.match(/^\+(\d+)$/);
  if (!m) throw new Error('无法识别操作：' + tok + '（写 +数字 或 -）');
  const v = Number(m[1]);
  if (v < 0 || v > 255) throw new Error('字节值需在 0~255 之间：' + v);
  return { type: 'push', v };
});
return { cap, ops };
"""

SPEC = {
    "id": "ENG01",
    "title": "ENG01 固定容量字节环形缓冲区（RingBuffer）",
    "code": CODE,
    "input_label": "选操作：",
    "custom_placeholder": "容量 | 操作（+x 写入，- 读取），如：3 | +7 +8 - +9 +10",
    "legend": LEGEND,
    "cases": [
        {
            "label": "回绕典型（cap=3）",
            "input": {"cap": 3, "ops": [{"type": "push", "v": 7}, {"type": "push", "v": 8}, {"type": "pop"}, {"type": "push", "v": 9}, {"type": "push", "v": 10}, {"type": "pop"}]},
            "customText": "3 | +7 +8 - +9 +10 -",
        },
        {
            "label": "写满拒写（cap=2）",
            "input": {"cap": 2, "ops": [{"type": "push", "v": 1}, {"type": "push", "v": 2}, {"type": "push", "v": 3}, {"type": "pop"}, {"type": "pop"}]},
            "customText": "2 | +1 +2 +3 - -",
        },
        {
            "label": "空读保护（cap=3）",
            "input": {"cap": 3, "ops": [{"type": "pop"}, {"type": "push", "v": 42}, {"type": "pop"}, {"type": "pop"}]},
            "customText": "3 | - +42 - -",
        },
        {
            "label": "零容量边界（cap=0）",
            "input": {"cap": 0, "ops": [{"type": "push", "v": 5}, {"type": "pop"}]},
            "customText": "0 | +5 -",
        },
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
