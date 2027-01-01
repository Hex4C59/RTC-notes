from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/ENG03.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "green", "text": "仍在窗口内、已放行的请求时刻"},
    {"type": "fill", "color": "orange", "text": "本轮刚判断过期或刚加入的时刻"},
    {"type": "badge", "color": "blue", "text": "front（最早未过期）"},
]

GENERATOR_JS = r"""
const limit = input.limit;
const win = input.window;
const reqs = input.reqs;
const dq = [];
let allowedCount = 0;
const frames = [];

frames.push({
  array: [],
  arrayLabel: 'accepted',
  line: 13,
  vars: { limit, window: `${win}ms`, accepted: 0 },
  caption: `规则：任意半开窗口 (${`now-${win}`}, now] 内最多放行 ${limit} 次`,
  title: `滑动窗口限流器（limit=${limit}, window=${win}ms）`,
  text: '每次调用 `allow(now)` 先弹出所有 `now - front >= window` 的过期记录，再判断当前队列长度是否 `< limit`。'
});

for (const now of reqs) {
  const expired = [];
  while (dq.length > 0 && now - dq[0] >= win) {
    expired.push(dq.shift());
  }
  if (expired.length > 0) {
    frames.push({
      array: dq.map(v => ({ v, cls: 'answer' })),
      arrayLabel: 'accepted',
      pointers: dq.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : [],
      lines: [16, 17, 18],
      vars: { now: `${now}ms`, popped: expired.join(','), size: dq.length },
      caption: `now=${now}：淘汰差值 ≥ ${win} 的旧时刻 [${expired.join(', ')}]`,
      title: `now=${now}ms：先弹出 ${expired.length} 条过期记录`,
      text: `满足半开窗口边界 \`now - t >= ${win}\`（恰好等于 \`${win}\` 也算过期！），弹出后剩 \`${dq.length}\` 条有效记录。`
    });
  }
  if (dq.length >= limit) {
    frames.push({
      array: dq.map(v => ({ v, cls: 'answer' })),
      arrayLabel: 'accepted',
      pointers: dq.length ? [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }] : [],
      line: 20,
      vars: { now: `${now}ms`, size: dq.length, limit, allow: 'false' },
      caption: `窗口内已满（${dq.length}/${limit}），拒绝 now=${now}（不入队）`,
      title: `allow(${now}) → 拒绝（false）`,
      text: `队列长度已达上限 \`${limit}\`，被拒绝的请求**不会**写入 \`acceptedTimes\`，因此不会挤占后续配额。`,
      tone: 'warn'
    });
  } else {
    dq.push(now);
    allowedCount++;
    frames.push({
      array: dq.map((v, i) => ({ v, cls: i === dq.length - 1 ? 'compare' : 'answer' })),
      arrayLabel: 'accepted',
      pointers: [{ idx: 0, label: 'front', pos: 'top', color: 'blue' }],
      lines: [21, 22],
      vars: { now: `${now}ms`, size: dq.length, limit, allow: 'true' },
      caption: `未满（${dq.length - 1} < ${limit}），记录 ${now} 并放行`,
      title: `allow(${now}) → 放行（true）`,
      text: `把当前时刻 \`${now}\` 追加到队尾，窗口内有效请求数变为 \`${dq.length}/${limit}\`。`
    });
  }
}

frames.push({
  array: dq.map(v => ({ v, cls: 'answer' })),
  arrayLabel: 'accepted',
  line: 22,
  vars: { totalReq: reqs.length, allowed: allowedCount, rejected: reqs.length - allowedCount },
  caption: `结束：共 ${reqs.length} 次请求，放行 ${allowedCount}，拒绝 ${reqs.length - allowedCount}`,
  title: `结束：放行 ${allowedCount} / ${reqs.length}`,
  text: '关键边界：判断过期用 `>= window`（不是 `>`），拒绝的请求不入队，所以时间恰好滑满一个窗口即可立刻恢复配额。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 3) throw new Error('请按“limit | window_ms | 请求时刻”输入，如：2 | 100 | 0 40 80 100 110');
const limit = Number(parts[0].trim());
const window = Number(parts[1].trim());
if (!Number.isInteger(limit) || limit < 0 || limit > 6) throw new Error('limit 需为 0~6 的整数');
if (!Number.isInteger(window) || window < 1 || window > 10000) throw new Error('window 需为 1~10000 的整数');
const reqs = parts[2].trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!reqs.length || reqs.some(x => !Number.isInteger(x) || x < 0)) throw new Error('请求时刻需为非负整数列表');
if (reqs.length > 12) throw new Error('请求时刻最多 12 个');
for (let i = 1; i < reqs.length; i++) {
  if (reqs[i] < reqs[i - 1]) throw new Error('steady_clock 请求时刻需单调不减');
}
return { limit, window, reqs };
"""

SPEC = {
    "id": "ENG03",
    "title": "ENG03 滑动窗口限流器（SlidingWindowLimiter）",
    "code": CODE,
    "input_label": "选场景：",
    "custom_placeholder": "limit | window | 时刻列表，如：2 | 100 | 0 40 80 100 110",
    "legend": LEGEND,
    "cases": [
        {
            "label": "半开边界（100ms 刚好过期）",
            "input": {"limit": 2, "window": 100, "reqs": [0, 40, 80, 100, 110]},
            "customText": "2 | 100 | 0 40 80 100 110",
        },
        {
            "label": "突发全压同一时刻",
            "input": {"limit": 3, "window": 50, "reqs": [10, 10, 10, 10, 60]},
            "customText": "3 | 50 | 10 10 10 10 60",
        },
        {
            "label": "被拒不挤占后续配额",
            "input": {"limit": 2, "window": 100, "reqs": [0, 50, 60, 70, 100, 150]},
            "customText": "2 | 100 | 0 50 60 70 100 150",
        },
        {
            "label": "limit=0 全部拒绝",
            "input": {"limit": 0, "window": 100, "reqs": [0, 50, 120]},
            "customText": "0 | 100 | 0 50 120",
        },
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
