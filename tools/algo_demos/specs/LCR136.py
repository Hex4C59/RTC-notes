from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR136.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "before（前驱探测指针，停在待查节点之前）"},
    {"type": "badge", "color": "rose", "text": "removed（命中的待删除节点）"},
    {"type": "fill", "color": "green", "text": "绕过 removed 后的新连接"},
]

GENERATOR_JS = r"""
const vals = input.vals.slice();
const target = input.val;
const n = vals.length;
const frames = [];

// nodes[0] 是 dummy，nodes[1..n] 是真实节点
const all = [{ id: 'd', label: 'D(0)' }].concat(vals.map((v, i) => ({ id: 'n' + i, label: String(v) })));
const gap = Math.min(110, Math.max(84, 540 / Math.max(all.length, 1)));
const startX = 64;

const makeGraph = (beforeIdx, removedIdx, bypassed) => {
  const nodes = all.map((nd, i) => {
    let cls = '';
    if (i === 0) cls = 'placeholder';
    if (i === beforeIdx) cls = 'active';
    if (i === removedIdx) cls = 'warn';
    const badges = [];
    if (i === beforeIdx) badges.push({ text: 'before', color: 'blue' });
    if (i === removedIdx) badges.push({ text: 'removed', color: 'rose' });
    return {
      id: nd.id,
      x: startX + i * gap,
      y: bypassed && i === removedIdx ? 118 : 68,
      w: i === 0 ? 58 : 48,
      h: 36,
      label: nd.label,
      cls,
      badges
    };
  });
  const edges = [];
  for (let i = 0; i < all.length; i++) {
    if (bypassed && i === removedIdx - 1) {
      edges.push({
        from: all[i].id,
        to: i + 2 < all.length ? all[i + 2].id : null,
        color: 'green',
        width: 2.3,
        curve: i + 2 < all.length ? -34 : 0,
        label: '新 next'
      });
      continue;
    }
    if (bypassed && i === removedIdx) {
      edges.push({
        from: all[i].id,
        to: i + 1 < all.length ? all[i + 1].id : null,
        color: 'slate',
        dashed: true,
        width: 1.3
      });
      continue;
    }
    edges.push({
      from: all[i].id,
      to: i + 1 < all.length ? all[i + 1].id : null,
      color: i === beforeIdx ? 'blue' : 'slate',
      width: i === beforeIdx ? 2.1 : 1.7
    });
  }
  return {
    width: Math.max(460, startX * 2 + (all.length - 1) * gap + 70),
    height: bypassed ? 168 : 132,
    nodes,
    edges
  };
};

frames.push({
  graph: makeGraph(0, -1, false),
  lines: [4, 5],
  vars: { val: target, before: 'dummy' },
  caption: '在 head 前加哨兵节点 dummy，令 before 指向 dummy，统一处理删头节点和删中间节点',
  title: '初始化哨兵 dummy',
  text: '只要永远从 `before->next` 检查值，删头节点时改的就是 `dummy.next`，不用写特判。'
});

let before = 0;
while (before < n && vals[before] !== target) {
  frames.push({
    graph: makeGraph(before, -1, false),
    lines: [6, 7],
    vars: { val: target, 'before->next': vals[before] },
    caption: `before->next 的值 ${vals[before]} ≠ ${target}，before 前进一格`,
    title: `跳过 ${vals[before]}`,
    text: `保持 \`before\` 停在下一个待检查节点的前驱位置。`
  });
  before++;
}

if (before < n) {
  const removedIdx = before + 1;
  frames.push({
    graph: makeGraph(before, removedIdx, false),
    lines: [9, 10],
    vars: { val: target, removed: vals[before] },
    caption: `命中目标：before->next 是 ${vals[before]}，记作 removed`,
    title: `找到目标节点 ${vals[before]}`,
    text: `第 9 行确认 \`before->next != nullptr\` 且值等于 \`${target}\`。`
  });
  frames.push({
    graph: makeGraph(before, removedIdx, true),
    line: 11,
    vars: { action: 'before->next = removed->next' },
    caption: `改接指针：让 ${before === 0 ? 'dummy' : vals[before - 1]} 的 next 直接指向 ${before + 1 < n ? vals[before + 1] : 'nullptr'}，绕过 ${vals[before]}`,
    title: `摘除节点 ${vals[before]}`,
    text: '原节点的 `next` 指针仍在，但从 `dummy.next` 出发已经不会经过它。'
  });
  const res = vals.filter((_, i) => i !== before);
  frames.push({
    graph: makeGraph(before, removedIdx, true),
    line: 13,
    vars: { retHead: res.length ? res[0] : 'nullptr', result: `[${res.join(',')}]` },
    caption: `返回 dummy.next，结果链表为 [${res.join(' → ')}]`,
    title: '结束：返回新头节点',
    text: '时间复杂度 O(n)，额外空间 O(1)。',
    tone: 'success'
  });
} else {
  frames.push({
    graph: makeGraph(before, -1, false),
    line: 9,
    vars: { val: target, 'before->next': 'nullptr' },
    caption: `遍历到链表末尾仍未找到 ${target}（before->next == nullptr），不做修改`,
    title: `未找到目标 ${target}`,
    text: '第 9 行守卫避免空指针解引用。',
    tone: 'warn'
  });
  frames.push({
    graph: makeGraph(before, -1, false),
    line: 13,
    vars: { retHead: vals.length ? vals[0] : 'nullptr', result: `[${vals.join(',')}]` },
    caption: `原样返回 dummy.next：[${vals.join(' → ')}]`,
    title: '结束：链表保持不变',
    text: '时间复杂度 O(n)，额外空间 O(1)。',
    tone: 'success'
  });
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('格式：节点值 | 要删的值，如：4 5 1 9 | 5');
const vals = parts[0].trim() ? parts[0].trim().split(/[\s,，]+/).filter(Boolean).map(Number) : [];
const val = Number(parts[1].trim());
if (vals.length > 6 || vals.some(x => !Number.isInteger(x)) || !Number.isInteger(val)) {
  throw new Error('最多 6 个整数节点，目标值也必须是整数');
}
return { vals, val };
"""

SPEC = {
    "id": "LCR136",
    "title": "LCR 136 删除链表的节点（哨兵 dummy 指针摘除）",
    "code": CODE,
    "input_label": "选案例：",
    "custom_placeholder": "节点 | 目标，如：4 5 1 9 | 5",
    "legend": LEGEND,
    "cases": [
        {"label": "删中间 5", "input": {"vals": [4, 5, 1, 9], "val": 5}, "customText": "4 5 1 9 | 5"},
        {"label": "删头节点 4", "input": {"vals": [4, 5, 1, 9], "val": 4}, "customText": "4 5 1 9 | 4"},
        {"label": "删尾节点 9", "input": {"vals": [4, 5, 1, 9], "val": 9}, "customText": "4 5 1 9 | 9"},
        {"label": "未找到 7", "input": {"vals": [4, 5, 1, 9], "val": 7}, "customText": "4 5 1 9 | 7"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
