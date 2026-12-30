from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/141.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (slow == fast) return true;", "if (slow->val == fast->val) return true;")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LETTERS = "ABCDEFGH"

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "slow（每次走 1 步）"},
    {"type": "badge", "color": "orange", "text": "fast（每次走 2 步）"},
    {"type": "fill", "color": "blue", "text": "slow / fast 当前所在节点"},
    {"type": "fill", "color": "green", "text": "两者在同一个节点相遇（地址相等）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "slow（每次走 1 步）"},
    {"type": "badge", "color": "orange", "text": "fast（每次走 2 步）"},
    {"type": "fill", "color": "rose", "text": "错法只因数值相等就误判相遇的不同节点（且 fast 为 nullptr 时读 ->val 在真实 C++ 里会崩）"},
]

GENERATOR_JS = r"""
const LETTERS = 'ABCDEFGH';
const vals = input.vals.slice();
const n = vals.length;
const pos = input.pos;
const buggy = modeKey === 'buggy';

const nextIdx = vals.map((_, i) => (i + 1 < n ? i + 1 : (pos >= 0 && i === n - 1 ? pos : -1)));
const nameOf = i => LETTERS[i];
const idOf = i => 'n' + i;

const buildGraph = (opts = {}) => {
  const W = Math.max(560, 140 + n * 100);
  const H = n === 0 ? 160 : 264;
  const y = 166, step = 100;
  const nodes = [];
  for (let i = 0; i < n; i++) {
    let cls = '';
    if (opts.hlSlowFast && (slow === i || fast === i)) cls = opts.hitStyle || 'compare';
    else if (opts.movedSlow && slow === i) cls = 'active';
    const badges = [];
    if (slow === i) badges.push({ text: 'slow', color: 'blue', pos: 'bottom' });
    if (fast === i) badges.push({ text: 'fast', color: 'orange', pos: 'bottom' });
    nodes.push({ id: idOf(i), x: 70 + i * step, y, w: 58, h: 46, label: String(vals[i]), sub: nameOf(i), cls, badges });
  }
  if (!n) nodes.push({ id: 'nil', x: W / 2, y: 90, shape: 'circle', r: 20, label: '∅', cls: 'placeholder', sub: '' });
  const edges = [];
  for (let i = 0; i < n; i++) {
    const j = nextIdx[i];
    if (j === -1) {
      edges.push({ from: idOf(i), to: null, color: 'slate', label: '∅' });
    } else if (i === n - 1 && pos >= 0 && i !== j) {
      // 尾节点环回入口：上方折线箭头，避开下方 slow / fast 徽章
      edges.push({
        from: idOf(i), to: idOf(j),
        color: 'purple', width: 2.4, fromPort: 'top', toPort: 'top',
        via: [{ x: 70 + i * step, y: 48 }, { x: 70 + j * step, y: 48 }],
        label: '环回 pos=' + pos
      });
    } else {
      edges.push({ from: idOf(i), to: idOf(j), color: 'slate', curve: i === j ? 0 : 0 });
    }
  }
  return { width: W, height: H, nodes, edges };
};

let slow = n ? 0 : -1;
let fast = n ? 0 : -1;

const desc = idx => idx === -1 ? 'nullptr' : `节点${nameOf(idx)}(${vals[idx]})`;
const frames = [];
const hasCycleTruth = pos >= 0;
const jsonOf = b => (b ? 'true' : 'false');

frames.push({
  rows: [
    { label: '节点值', cells: n ? vals.map((v, i) => ({ v, cls: 'dim' })) : [{ v: '空', cls: 'placeholder' }], pointers: [], boxes: [] },
    { label: '下标/字母', cells: n ? vals.map((_, i) => nameOf(i)) : [{ v: '-', cls: 'placeholder' }], pointers: [], boxes: [] }
  ],
  graph: buildGraph({}),
  lines: [5, 6],
  vars: { slow: desc(slow), fast: desc(fast), pos },
  caption: 'slow 和 fast 都从头节点出发',
  title: '第 5–6 行：快慢指针都指向 head',
  text: `初始 slow 和 fast 都在 ${desc(0)}。如果有环，快指针 fast 每轮走 2 步、慢指针 slow 每轮走 1 步，两者一定会在环里某个同一个节点追上；如果无环，fast 或 fast->next 会先走到 nullptr。` + (n ? '' : '（当前输入为空链表。）'),
  tone: 'info'
});

if (n > 0) {
  let guard = 0, done = false;
  while (guard++ < 60 && !done) {
    const okCond = fast !== -1 && nextIdx[fast] !== -1;
    frames.push({
      rows: [
        { label: '快针检', cells: [
          { v: fast === -1 ? '∅' : nameOf(fast), cls: fast === -1 ? 'placeholder' : 'active' },
          { v: okCond ? nameOf(nextIdx[fast]) : '∅', cls: okCond ? '' : 'placeholder' }
        ], pointers: [{ idx: 0, label: 'fast', pos: 'top', color: 'blue' }, { idx: 1, label: 'next', pos: 'top', color: 'orange' }], boxes: [] }
      ],
      graph: buildGraph({}),
      line: 7,
      vars: { fast: desc(fast), 'fast->next': fast !== -1 && nextIdx[fast] !== -1 ? desc(nextIdx[fast]) : 'nullptr' },
      caption: `while 条件：fast != nullptr && fast->next != nullptr → ${okCond ? 'true' : 'false'}`,
      title: `第 7 行判断循环条件：${okCond ? '成立，继续走' : '不成立，准备返回 false'}`,
      text: okCond
        ? `fast 在 ${desc(fast)}，它的 next 是 ${desc(nextIdx[fast])}，两者都不是空，可以安全走两步（不会解引用空指针）。`
        : (fast === -1 ? 'fast 已经是空指针，第 7 行左侧条件 fast != nullptr 不成立（&& 短路，右边不会再求值），循环结束。' : `fast 在末尾节点 ${nameOf(fast)}，它的 next 是空，第 7 行右侧 fast->next != nullptr 不成立，循环结束。说明链尾没有指回前面，无环。`),
      tone: 'info'
    });
    if (!okCond) break;

    slow = nextIdx[slow];
    fast = nextIdx[nextIdx[fast]];
    frames.push({
      rows: [
        { label: '指针', cells: [
          { v: 's=' + nameOf(slow), cls: 'active' },
          { v: 'f=' + nameOf(fast), cls: 'compare' }
        ], pointers: [], boxes: [] }
      ],
      graph: buildGraph({ movedSlow: true, hlSlowFast: true, hitStyle: 'active' }),
      lines: [8, 9],
      vars: { slow: desc(slow), fast: desc(fast) },
      caption: `slow 走 1 步到 ${nameOf(slow)}，fast 走 2 步到 ${nameOf(fast)}`,
      title: '第 8–9 行：slow 前进一格，fast 前进两格',
      text: `slow = slow->next 走到 ${desc(slow)}；fast = fast->next->next 因为第 7 行已保证 fast->next 非空，再走一格到 ${desc(fast)}。`,
      tone: 'info'
    });

    const sameAddr = slow === fast;
    const hit = buggy ? (vals[slow] === vals[fast]) : sameAddr;
    frames.push({
      rows: [
        { label: '第10行', cells: [
          { v: vals[slow], cls: sameAddr ? 'answer' : (hit ? 'warn' : 'active') },
          { v: vals[fast], cls: sameAddr ? 'answer' : (hit ? 'warn' : 'compare') },
          { v: hit ? '判真' : '不等', cls: hit ? (sameAddr ? 'answer' : 'warn') : 'placeholder' }
        ], pointers: [{ idx: 0, label: 'slow值', pos: 'top', color: 'blue' }, { idx: 1, label: 'fast值', pos: 'top', color: 'orange' }], boxes: [] }
      ],
      graph: buildGraph({ hlSlowFast: true, hitStyle: hit ? (sameAddr ? 'answer' : 'warn') : 'compare' }),
      line: 10,
      vars: buggy ? { '错法比较 slow->val == fast->val': `${vals[slow]} == ${vals[fast]} → ${vals[slow] === vals[fast]}` } : { 'slow == fast（地址）': sameAddr },
      caption: buggy
        ? `错法比较数值：${vals[slow]} == ${vals[fast]} → ${vals[slow] === vals[fast]}（slow 是节点${nameOf(slow)}，fast 是节点${nameOf(fast)}）`
        : `提交版比较地址：slow(${nameOf(slow)}) == fast(${nameOf(fast)}) → ${sameAddr}`,
      title: hit ? (sameAddr ? '第 10 行成立：两者是同一个节点' : '错法第 10 行误判：只是数值碰巧相等！') : '第 10 行不成立：还没相遇',
      text: hit
        ? (sameAddr
          ? `slow 和 fast 此刻都指向节点 ${nameOf(slow)}（地址相同），说明链里确实有环，第 10 行直接返回 true。`
          : `slow 在节点 ${nameOf(slow)}、fast 在节点 ${nameOf(fast)}，它们是两个不同节点（地址不同），只是恰好都存着数值 ${vals[slow]}！错法把 \`slow == fast\` 写成 \`slow->val == fast->val\`，把“数值相等”误当成“指针相遇”，于是提前误报有环。`)
        : `节点 ${nameOf(slow)} 和节点 ${nameOf(fast)} ${sameAddr ? '地址相同但条件未进？' : '不是同一个节点，数值也' + (vals[slow] === vals[fast] ? '恰好相等' : '不相等')}，继续下一轮循环。`,
      tone: hit && !sameAddr ? 'warn' : 'info'
    });

    if (hit) {
      const wrong = buggy && !sameAddr;
      frames.push({
        rows: [
          { label: '判定结果', cells: [{ v: 'true', cls: wrong ? 'warn' : 'answer' }] },
          { label: '正确结果', cells: [{ v: jsonOf(hasCycleTruth), cls: wrong ? 'answer' : 'dim' }] }
        ],
        graph: buildGraph({ hlSlowFast: true, hitStyle: wrong ? 'warn' : 'answer' }),
        line: 10,
        vars: wrong ? { 错法结果: 'true', 正确答案: jsonOf(hasCycleTruth) } : { 结果: 'true' },
        caption: `返回 true · 答案JSON：` + JSON.stringify(true),
        title: wrong ? '错法结果：返回 true（误判有环）' : '返回 true：确认有环',
        text: wrong
          ? `错法在节点 ${nameOf(slow)} 和 ${nameOf(fast)} 之间因为数值都是 ${vals[slow]} 就返回 true，但这条链表尾节点的 next 是空，根本没有环。正确答案应为 false。`
          : `slow 和 fast 在节点 ${nameOf(slow)} 相遇（地址相等），第 10 行返回 true。`,
        tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
      });
      done = true;
    }
  }

  if (!done) {
    const wrong = buggy && hasCycleTruth !== false;
    frames.push({
      rows: [
        { label: '判定结果', cells: [{ v: 'false', cls: wrong ? 'warn' : 'answer' }] },
        { label: '正确结果', cells: [{ v: jsonOf(hasCycleTruth), cls: wrong ? 'answer' : 'dim' }] }
      ],
      graph: buildGraph({}),
      line: 12,
      vars: wrong ? { 错法结果: 'false', 正确答案: jsonOf(hasCycleTruth) } : { 结果: 'false' },
      caption: `循环退出，返回 false · 答案JSON：` + JSON.stringify(false),
      title: wrong ? '错法结果：返回 false，正确应为 true' : '返回 false：确认无环',
      text: wrong
        ? 'fast 走到了空指针，循环退出，但错法没能识别出环。'
        : (buggy
          ? `本例无环且没有出现让错法误报的同值错开相遇（或 fast 很快走到尾），错法返回 false 碰巧正确。点「错法典型 [2,2,2] 无环」就能看到数值相等导致的误报。`
          : 'fast 走到末尾空指针，说明链尾 next 为空、没有指回任何前面的节点，第 12 行返回 false。'),
      tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
    });
  }
}
return frames;
"""

PARSE_JS = r"""
const parts = String(text).split('|');
if (parts.length !== 2) throw new Error('请用 | 分隔节点数值和 pos，例如 3 2 0 -4 | 1（pos=-1 表示无环）');
const left = parts[0].replace(/[\[\]]/g, '').trim();
const vals = left ? left.split(/[\s,，]+/).filter(Boolean).map(Number) : [];
if (vals.length < 1 || vals.length > 8) throw new Error('请给 1~8 个节点数值（链表题演示需至少 1 个节点）');
if (vals.some(v => !Number.isInteger(v) || v < -1000 || v > 1000)) throw new Error('节点数值需为 -1000~1000 的整数');
const pos = Number(parts[1].trim());
if (!Number.isInteger(pos) || pos < -1 || pos >= vals.length) throw new Error(`pos 需满足 -1 <= pos < ${vals.length}（-1 表示无环）`);
return { vals, pos };
"""

SPEC = {
    "id": "141",
    "title": "力扣 141 环形链表（快慢指针：比地址还是比数值）",
    "modes": [
        {"key": "main", "label": "与提交版一致（slow == fast 比地址）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：slow->val == fast->val 比数值", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选链表：",
    "custom_placeholder": "格式：节点值 空格分隔 | pos（-1 无环），如 3 2 0 -4 | 1",
    "cases": [
        {"label": "手算 [3,8,5,9] pos=1", "input": {"vals": [3, 8, 5, 9], "pos": 1}, "customText": "3 8 5 9 | 1"},
        {"label": "示例1 [3,2,0,-4] pos=1", "input": {"vals": [3, 2, 0, -4], "pos": 1}, "customText": "3 2 0 -4 | 1"},
        {"label": "示例3 [1] pos=-1", "input": {"vals": [1], "pos": -1}, "customText": "1 | -1"},
        {"label": "错法典型 [2,2,2] 无环", "input": {"vals": [2, 2, 2], "pos": -1}, "customText": "2 2 2 | -1"},
        {"label": "自环 [5] pos=0", "input": {"vals": [5], "pos": 0}, "customText": "5 | 0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
