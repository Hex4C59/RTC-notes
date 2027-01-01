from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/ENG02.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "队列中的待消费元素"},
    {"type": "fill", "color": "orange", "text": "本轮入队/出队元素"},
    {"type": "badge", "color": "blue", "text": "队头 front"},
    {"type": "badge", "color": "purple", "text": "关闭/拒绝状态"},
]

GENERATOR_JS = r"""
const cap = input.cap;
const ops = input.ops;
const q = [];
let closed = false;
const frames = [];

const snap = (focusIdx, focusCls) =>
  q.map((v, i) => ({ v, cls: i === focusIdx ? focusCls : 'answer' }));

frames.push({
  array: [],
  arrayLabel: 'queue',
  line: 16,
  vars: { capacity: cap, size: 0, closed: 'false' },
  caption: `队列容量 ${cap}，初始为空且未关闭`,
  title: `创建有界可关闭阻塞队列（capacity=${cap}）`,
  text: '核心不变量：所有读写和 `closed` 修改都在 `mutex` 保护下进行；`close()` 后拒绝新写入，但仍允许消费完残留元素。'
});

for (const op of ops) {
  if (op.type === 'push') {
    if (closed) {
      frames.push({
        array: snap(-1, ''),
        arrayLabel: 'queue',
        pointers: q.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : [],
        line: 23,
        vars: { op: `push(${op.v})`, closed: 'true', size: q.length, ok: 'false' },
        caption: 'closed == true：唤醒等待并立即拒绝新写入',
        title: `push(${op.v}) 被拒（队列已关闭）`,
        text: '条件谓词 `closed || queue.size() < capacity` 满足后，第 23 行检测到 `closed`，直接返回 `false`。',
        tone: 'warn'
      });
    } else if (q.length >= cap) {
      frames.push({
        array: snap(-1, ''),
        arrayLabel: 'queue',
        pointers: q.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : [],
        lines: [20, 21, 23],
        vars: { op: `push(${op.v})`, closed: 'false', size: q.length, ok: 'false(超时)' },
        caption: `队列已满（${q.length}/${cap}）：wait_for 超时后返回 false`,
        title: `push(${op.v}) 等待超时 → 返回 false`,
        text: '没有消费者取出元素、也未收到 `close()`，达到 `waitTime` 后 `ready == false`，返回 `false` 防止无限阻塞。',
        tone: 'warn'
      });
    } else {
      q.push(op.v);
      frames.push({
        array: snap(q.length - 1, 'compare'),
        arrayLabel: 'queue',
        pointers: [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }],
        lines: [24, 25, 26],
        vars: { op: `push(${op.v})`, size: q.length, closed: 'false', ok: 'true' },
        caption: `入队 ${op.v}（${q.length}/${cap}），调用 notify_all() 唤醒消费者`,
        title: `push(${op.v}) 成功入队`,
        text: `在持锁状态下把 \`${op.v}\` 压入队尾，并通知等待条件变量的线程，随后返回 \`true\`。`
      });
    }
  } else if (op.type === 'pop') {
    if (q.length === 0) {
      frames.push({
        array: [],
        arrayLabel: 'queue',
        line: 34,
        vars: { op: 'pop()', closed: String(closed), size: 0, ret: 'nullopt' },
        caption: closed ? '已关闭且队列已排空 → 返回 nullopt' : '未关闭但等待超时仍为空 → 返回 nullopt',
        title: 'pop() → std::nullopt',
        text: closed
          ? '第 32 行因 `closed` 被唤醒，但第 34 行发现 `queue.empty()`，安全结束消费并返回 `std::nullopt`。'
          : '在 `waitTime` 内没有新数据也没有关闭信号，返回 `std::nullopt`。',
        tone: closed ? 'info' : 'warn'
      });
    } else {
      const val = q[0];
      frames.push({
        array: snap(0, 'compare'),
        arrayLabel: 'queue',
        pointers: [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }],
        lines: [35, 36, 37, 38],
        vars: { op: 'pop()', got: val, afterSize: q.length - 1, closed: String(closed) },
        caption: closed ? `虽已关闭但仍有旧数据，先弹出 ${val}` : `弹出队头 ${val}，notify_all() 唤醒生产者`,
        title: `pop() 取出 ${val}`,
        text: closed
          ? `队列关闭后不丢弃已入队的 \`${val}\`；条件 \`queue.empty()\` 为假，正常取出并返回。`
          : `取出队头 \`${val}\` 后剩余 \`${q.length - 1}\` 个元素，通知可能正在等空位的生产者。`
      });
      q.shift();
    }
  } else {
    closed = true;
    frames.push({
      array: snap(-1, ''),
      arrayLabel: 'queue',
      pointers: q.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : [],
      lines: [42, 43, 44],
      vars: { op: 'close()', closed: 'true', size: q.length },
      caption: '置 closed=true 并 notify_all()：唤醒全部阻塞线程',
      title: 'close() 关闭队列',
      text: '必须加锁修改 `closed` 并调用 `notify_all()`；若残留元素未取完，消费者仍可继续 `pop()` 排空。',
      tone: 'info'
    });
  }
}

frames.push({
  array: snap(-1, ''),
  arrayLabel: 'queue',
  line: 49,
  vars: { remaining: q.length, closed: String(closed) },
  caption: `模拟结束：残留 ${q.length} 项，closed=${closed}`,
  title: `结束：队列状态 closed=${closed}`,
  text: `队列剩余 \`${q.length}\` 个元素。关闭后拒绝新写、允许排空旧数据，是音视频管线优雅停机的关键语义。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请按“容量 | 操作”输入，如：2 | +10 +20 close +30 - - -');
const cap = Number(parts[0].trim());
if (!Number.isInteger(cap) || cap < 1 || cap > 6) throw new Error('容量需为 1~6 的整数');
const toks = parts[1].trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length) throw new Error('请至少输入 1 个操作（+数字 / - / close）');
if (toks.length > 12) throw new Error('操作数最多 12 个');
const ops = toks.map(tok => {
  if (tok === '-' || tok.toLowerCase() === 'pop') return { type: 'pop' };
  if (tok.toLowerCase() === 'close' || tok === 'x') return { type: 'close' };
  const m = tok.match(/^\+(-?\d+)$/);
  if (!m) throw new Error('无法识别操作：' + tok + '（写 +数字、- 或 close）');
  return { type: 'push', v: Number(m[1]) };
});
return { cap, ops };
"""

SPEC = {
    "id": "ENG02",
    "title": "ENG02 可关闭有界阻塞队列（CloseableBlockingQueue）",
    "code": CODE,
    "input_label": "选时序：",
    "custom_placeholder": "容量 | 操作（+x 入队，- 出队，close 关闭），如：2 | +10 +20 close +30 - - -",
    "legend": LEGEND,
    "cases": [
        {
            "label": "关闭后排空旧数据",
            "input": {"cap": 2, "ops": [{"type": "push", "v": 10}, {"type": "push", "v": 20}, {"type": "close"}, {"type": "push", "v": 30}, {"type": "pop"}, {"type": "pop"}, {"type": "pop"}]},
            "customText": "2 | +10 +20 close +30 - - -",
        },
        {
            "label": "满队列超时拒写",
            "input": {"cap": 2, "ops": [{"type": "push", "v": 1}, {"type": "push", "v": 2}, {"type": "push", "v": 3}, {"type": "pop"}, {"type": "push", "v": 4}]},
            "customText": "2 | +1 +2 +3 - +4",
        },
        {
            "label": "空队列超时/关闭",
            "input": {"cap": 2, "ops": [{"type": "pop"}, {"type": "close"}, {"type": "pop"}]},
            "customText": "2 | - close -",
        },
        {
            "label": "正常读写交替",
            "input": {"cap": 3, "ops": [{"type": "push", "v": 5}, {"type": "push", "v": 6}, {"type": "pop"}, {"type": "push", "v": 7}, {"type": "pop"}]},
            "customText": "3 | +5 +6 - +7 -",
        },
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
