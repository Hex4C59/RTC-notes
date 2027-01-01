from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/ENG04.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "小根堆中待触发任务（due 已排序预览）"},
    {"type": "fill", "color": "orange", "text": "本轮刚入队或即将触发执行的任务"},
    {"type": "badge", "color": "blue", "text": "堆顶 top（最早到期）"},
]

GENERATOR_JS = r"""
const ops = input.ops;
const heap = [];
let nextId = 1;
const fired = [];
const frames = [];

const sortedView = () => heap.slice().sort((a, b) => a.due - b.due || a.id - b.id);
const makeCells = (focusId, focusCls) =>
  sortedView().map(it => ({
    v: `${it.due}#${it.id}`,
    cls: it.id === focusId ? focusCls : 'answer'
  }));

frames.push({
  array: [],
  arrayLabel: 'timers',
  line: 14,
  vars: { pending: 0, nextId: 1 },
  caption: '用小根堆按 due 维护定时器（展示按到期时间升序，格式为 due#id）',
  title: '创建可测试定时器队列（ManualTimerQueue）',
  text: '不依赖真实 `sleep`：通过手动传入 `now` 调用 `runDue(now)`，让到期判断变得 100% 确定可测。'
});

for (const op of ops) {
  if (op.type === 'sched') {
    const id = nextId++;
    heap.push({ due: op.due, id });
    frames.push({
      array: makeCells(id, 'compare'),
      arrayLabel: 'timers',
      pointers: [{ idx: 0, label: 'top', pos: 'top', color: 'blue' }],
      lines: [18, 19, 20],
      vars: { op: `schedule(${op.due})`, id, pending: heap.length },
      caption: `插入任务 #${id}（due=${op.due}），当前堆顶 due=${sortedView()[0].due}`,
      title: `schedule(${op.due}) → 分配 id=${id}`,
      text: `不管添加顺序是否乱序，小根堆都保证最早到期（\`due=${sortedView()[0].due}\`）的任务始终位于堆顶。`
    });
  } else {
    const now = op.now;
    let exec = 0;
    while (heap.length > 0) {
      heap.sort((a, b) => a.due - b.due || a.id - b.id);
      if (heap[0].due > now) break;
      const top = heap[0];
      frames.push({
        array: makeCells(top.id, 'compare'),
        arrayLabel: 'timers',
        pointers: [{ idx: 0, label: `≤${now}`, pos: 'top', color: 'blue' }],
        lines: [25, 26, 27, 28, 29],
        vars: { now, fire: `${top.due}#${top.id}`, executed: exec + 1 },
        caption: `due=${top.due} ≤ now=${now}：弹出并执行任务 #${top.id}`,
        title: `runDue(${now}) 执行 #${top.id}（due=${top.due}）`,
        text: `堆顶任务到期时间 \`${top.due} <= ${now}\`，先弹出再调用回调，\`executed\` 增至 \`${exec + 1}\`。`
      });
      fired.push(`#${top.id}(${top.due})`);
      heap.shift();
      exec++;
    }
    if (exec === 0) {
      const topStr = heap.length ? `${sortedView()[0].due}` : '空';
      frames.push({
        array: makeCells(-1, ''),
        arrayLabel: 'timers',
        pointers: heap.length ? [{ idx: 0, label: 'top', pos: 'top', color: 'blue' }] : [],
        line: 25,
        vars: { now, topDue: topStr, executed: 0 },
        caption: heap.length ? `堆顶 due=${topStr} > now=${now}，暂无任务到期` : '队列为空，无任务执行',
        title: `runDue(${now}) → 执行 0 个任务`,
        text: heap.length ? `最早到期时间 \`${topStr}\` 仍晚于 \`${now}\`，直接退出 while 循环。` : '当前没有任何待触发任务，返回 `0`。'
      });
    }
  }
}

frames.push({
  array: makeCells(-1, ''),
  arrayLabel: 'timers',
  line: 34,
  vars: { pending: heap.length, fired: fired.length },
  caption: `已触发：${fired.length ? fired.join(', ') : '无'}；待触发：${heap.length}`,
  title: `结束：共触发 ${fired.length} 个任务`,
  text: `剩余 \`${heap.length}\` 个未到期任务仍在堆中等待后续 \`runDue(now)\` 推进时间。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const toks = String(text).trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length) throw new Error('请输入操作（s:数字 调度，r:数字 执行到 now），如：s:30 s:10 s:20 r:15 r:30');
if (toks.length > 10) throw new Error('操作数最多 10 个');
const ops = toks.map(tok => {
  const ms = tok.match(/^s:(\d+)$/i);
  if (ms) return { type: 'sched', due: Number(ms[1]) };
  const mr = tok.match(/^r:(\d+)$/i);
  if (mr) return { type: 'run', now: Number(mr[1]) };
  throw new Error('无法识别：' + tok + '（请用 s:到期时间 或 r:当前时间）');
});
return { ops };
"""

SPEC = {
    "id": "ENG04",
    "title": "ENG04 可测试定时器队列（ManualTimerQueue）",
    "code": CODE,
    "input_label": "选时间线：",
    "custom_placeholder": "s:到期时间 r:推进now，如：s:30 s:10 s:20 r:15 r:30",
    "legend": LEGEND,
    "cases": [
        {
            "label": "乱序注册按序触发",
            "input": {"ops": [{"type": "sched", "due": 30}, {"type": "sched", "due": 10}, {"type": "sched", "due": 20}, {"type": "run", "now": 15}, {"type": "run", "now": 30}]},
            "customText": "s:30 s:10 s:20 r:15 r:30",
        },
        {
            "label": "未到期不执行",
            "input": {"ops": [{"type": "sched", "due": 50}, {"type": "run", "now": 49}, {"type": "run", "now": 50}]},
            "customText": "s:50 r:49 r:50",
        },
        {
            "label": "同刻多任务一次排空",
            "input": {"ops": [{"type": "sched", "due": 10}, {"type": "sched", "due": 10}, {"type": "sched", "due": 25}, {"type": "run", "now": 10}]},
            "customText": "s:10 s:10 s:25 r:10",
        },
        {
            "label": "空队列运行 runDue",
            "input": {"ops": [{"type": "run", "now": 100}, {"type": "sched", "due": 120}, {"type": "run", "now": 120}]},
            "customText": "r:100 s:120 r:120",
        },
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
