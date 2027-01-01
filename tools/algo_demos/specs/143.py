from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/143.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "slow / first（前半段）"},
    {"type": "badge", "color": "orange", "text": "fast / reversed（后半段）"},
    {"type": "fill", "color": "green", "text": "已完成重排的节点"},
]

GENERATOR_JS = r"""
const orig = input.vals.slice();
const frames = [];

const makeRow = (label, arr, ptrs, clsFn) => ({
  label,
  cells: arr.map((v, i) => ({ v, cls: clsFn ? clsFn(i) : '' })),
  pointers: ptrs
});

frames.push({
  rows: [makeRow('list', orig, orig.length ? [{ idx: 0, label: 'head', pos: 'top', color: 'blue' }] : [], () => '')],
  line: 4,
  vars: { n: orig.length },
  caption: '三步法：① 快慢指针找中点 ② 反转后半段 ③ 交替合并两半',
  title: `开始重排链表 [${orig.join(' → ')}]`,
  text: '原地改变指针关系即可完成，空间复杂度 **O(1)**。'
});

if (orig.length <= 2) {
  frames.push({
    rows: [makeRow('result', orig, [], () => 'answer')],
    line: 4,
    vars: { result: `[${orig.join('→')}]` },
    caption: '长度 ≤ 2 时重排结果与原链表相同',
    title: '结束：无需修改',
    text: '边界情况直接返回。',
    tone: 'success'
  });
  return frames;
}

// Stage 1: find mid
let slow = 0, fast = 0;
while (fast + 1 < orig.length && fast + 2 < orig.length) {
  slow++;
  fast += 2;
  frames.push({
    rows: [makeRow('list', orig, [
      { idx: slow, label: `slow=${slow}`, pos: 'top', color: 'blue' },
      { idx: fast, label: `fast=${fast}`, pos: 'bottom', color: 'orange' }
    ], i => i === slow ? 'active' : (i === fast ? 'compare' : ''))],
    lines: [8, 9],
    vars: { slow, fast, 'vals[slow]': orig[slow] },
    caption: `slow 走 1 步到下标 ${slow}，fast 走 2 步到下标 ${fast}`,
    title: '步骤 1：快慢指针找中点',
    text: '循环结束时 `slow` 正好停在前半段的最后一个节点。'
  });
}

const left = orig.slice(0, slow + 1);
const rightOrig = orig.slice(slow + 1);
frames.push({
  rows: [
    makeRow('first', left, [{ idx: left.length - 1, label: '断链', pos: 'top', color: 'blue' }], () => 'active'),
    makeRow('second', rightOrig, [{ idx: 0, label: 'cur', pos: 'top', color: 'orange' }], () => 'compare')
  ],
  lines: [11, 12],
  vars: { first: `[${left.join(',')}]`, second: `[${rightOrig.join(',')}]` },
  caption: `从 slow=${slow} 处断开，得到前半 [${left.join(',')}] 与后半 [${rightOrig.join(',')}]`,
  title: '切分前后两半',
  text: '把 `slow->next` 设为 `nullptr`，防止反转与合并时形成环。'
});

// Stage 2: reverse right
const rev = rightOrig.slice().reverse();
frames.push({
  rows: [
    makeRow('first', left, [], () => 'active'),
    makeRow('reversed', rev, [{ idx: 0, label: 'head2', pos: 'top', color: 'orange' }], () => 'compare')
  ],
  lines: [14, 15, 16, 17, 18],
  vars: { reversed: `[${rev.join(',')}]` },
  caption: `原地头插反转后半段：[${rightOrig.join(',')}] → [${rev.join(',')}]`,
  title: '步骤 2：反转后半段',
  text: '反转后 `reversed` 指向原链表的尾节点，正好可以与 `first` 交替穿插。'
});

// Stage 3: merge alternating
const merged = [];
let i = 0, j = 0;
while (i < left.length || j < rev.length) {
  if (i < left.length) merged.push(left[i++]);
  if (j < rev.length) merged.push(rev[j++]);
  frames.push({
    rows: [
      makeRow('first', left.slice(i), [], () => 'dim'),
      makeRow('reversed', rev.slice(j), [], () => 'dim'),
      makeRow('merged', merged, [], k => k >= merged.length - 2 ? 'compare' : 'answer')
    ],
    lines: [24, 25, 26, 27],
    vars: { merged: `[${merged.join('→')}]` },
    caption: `交替接入一对节点，已重排：[${merged.join(' → ')}]`,
    title: '步骤 3：交替合并两半',
    text: '先记下 `nextFirst` 与 `nextSecond`，再把 `reversed` 节点插在 `first` 和 `nextFirst` 之间。'
  });
}

frames.push({
  rows: [makeRow('result', merged, [], () => 'answer')],
  line: 29,
  vars: { result: `[${merged.join('→')}]` },
  caption: `重排完成：[${merged.join(' → ')}]`,
  title: '结束：链表重排完成',
  text: '三阶段各线性扫一遍，总时间 O(n)、额外空间 O(1)。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const vals = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!vals.length || vals.length > 8 || vals.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 1~8 个整数，如：1 2 3 4 5');
}
return { vals };
"""

SPEC = {
    "id": "143",
    "title": "力扣 143 重排链表（找中点 + 反转 + 交替合并）",
    "code": CODE,
    "input_label": "选链表：",
    "custom_placeholder": "空格分隔整数（1~8 个），如：1 2 3 4 5",
    "legend": LEGEND,
    "cases": [
        {"label": "奇数长度 [1,2,3,4,5]", "input": {"vals": [1, 2, 3, 4, 5]}, "customText": "1 2 3 4 5"},
        {"label": "偶数长度 [1,2,3,4]", "input": {"vals": [1, 2, 3, 4]}, "customText": "1 2 3 4"},
        {"label": "6 节点 [1..6]", "input": {"vals": [1, 2, 3, 4, 5, 6]}, "customText": "1 2 3 4 5 6"},
        {"label": "双节点边界 [1,2]", "input": {"vals": [1, 2]}, "customText": "1 2"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
