from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/155.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = """#include <algorithm>
#include <stack>

class MinStack {
    std::stack<int> items;
    std::stack<int> mins;

public:
    MinStack() = default;

    void push(int value) {
        if (mins.empty() || value < mins.top()) mins.push(value);
        items.push(value);
    }
    void pop() {
        if (!items.empty() && items.top() == mins.top()) mins.pop();
        items.pop();
    }
    int top() { return items.top(); }
    int getMin() { return mins.top(); }
};"""

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝框格 / 绿顶徽章：当前值栈栈顶；「最小值」行每一格与上方同一位置的 Entry.minimum 一一对应"},
    {"type": "fill", "color": "green", "text": "绿底格：刚入栈的 Entry 或本次查询的返回值（返回值与独立暴力参考一致时为绿底）"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮 getMin / pop 正在读取或对照的最小值记录"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "blue", "text": "蓝框格：值栈栈顶；「最小栈」行是独立的辅助栈，只存严格更小的值，长度可能比值栈短"},
    {"type": "fill", "color": "rose", "text": "红底格：错法返回的错误值——最小值重复入栈只记了一次，弹掉一个后最小值栈被提前掏空"},
    {"type": "fill", "color": "green", "text": "绿底格：本次返回值与正确答案一致；注意「碰巧一致」不代表机制正确"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const ops = input;
const fmtV = (v) => (v <= -1000000000 || v >= 1000000000) ? (v < 0 ? '-2.1e9' : '2.1e9') : String(v);

// 正解状态：Entry { value, minimum } 两个平行数组
const vals = [];
const entryMins = [];
// 错法状态：items + 独立 mins 辅助栈（共用 vals 存 items，buggy 分支下 entryMins 存辅助 mins 栈）
const auxMins = [];

// 独立暴力参考解：纯数组模拟题目语义，getMin 每次线性扫最小值
const refStack = [];
const refOut = [];
const simRef = [];
for (const op of ops) {
  const cmd = op[0], v = op[1];
  if (cmd === 'push') refStack.push(v);
  else if (cmd === 'pop') refStack.pop();
  else if (cmd === 'top') refOut.push(refStack[refStack.length - 1]);
  else if (cmd === 'getMin') refOut.push(Math.min(...refStack));
  simRef.push(refOut.slice());
}

const out = [];
const frames = [];
let lastReturnIdx = -1;
let lastMinPop = 0; // 模拟 std::stack 底层容器弹走后残留的槽值，仅用于错法最小栈被弹空后的安全演示

const buildRows = (modeTag, highlightMinTop) => {
  const minsRow = buggy ? auxMins : entryMins;
  const cells0 = vals.map((v, i) => {
    let cls = i === vals.length - 1 ? 'active' : '';
    if (modeTag === 'pop' && i === vals.length - 1) cls = 'dim';
    return { v: fmtV(v), cls };
  });
  const p0 = vals.length ? [{ idx: vals.length - 1, label: '顶', color: 'green' }] : [];
  const cells1 = minsRow.map((m, i) => {
    let cls = '';
    if (highlightMinTop && i === minsRow.length - 1) cls = 'compare';
    else if (!buggy && i === vals.length - 1) cls = 'active';
    return { v: fmtV(m), cls };
  });
  const p1 = (buggy && minsRow.length) ? [{ idx: minsRow.length - 1, label: 'min顶', color: 'orange' }] : [];
  const cells2 = out.map((r, idx) => {
    let cls = '';
    if (idx < refOut.length) cls = r === refOut[idx] ? 'answer' : 'warn';
    if (idx === lastReturnIdx && cls !== 'warn') cls = 'answer';
    return { v: fmtV(r), cls };
  });
  return [
    { label: '值栈', cells: cells0, pointers: p0, boxes: [] },
    { label: buggy ? '最小栈' : '最小值', cells: cells1, pointers: p1, boxes: [] },
    { label: '返回值', cells: cells2, pointers: [], boxes: [] },
  ];
};

const introRows = [
  { label: '值栈', cells: [], pointers: [], boxes: [] },
  { label: buggy ? '最小栈' : '最小值', cells: [], pointers: [], boxes: [] },
  { label: '返回值', cells: [], pointers: [], boxes: [] },
];

frames.push({
  rows: introRows,
  lines: buggy ? [8, 9] : [4, 9, 12],
  vars: { 操作步数: ops.length, 模式: buggy ? '独立最小值辅助栈' : '每个 Entry 自带 minimum' },
  caption: `准备依次执行 ${ops.length} 个操作（左为栈底，右为栈顶）`,
  title: buggy ? '错法：另开一摞最小值栈，只在严格更小时压入' : '正解：每个入栈值随身带一份「到我这为止的最小值」',
  text: buggy
    ? '值栈在「值栈」行；独立最小值栈在「最小栈」行。注意最小栈短于值栈时两行的下标不再对齐。下方「返回值」按顺序收集所有 top / getMin 的返回结果。'
    : '值栈每个位置 i 对应一个 Entry：「值栈」行显示 Entry.value，「最小值」行显示同一 Entry 的 minimum。下方「返回值」收集所有 top / getMin 的结果，并与线性扫描暴力解实时核对。',
});

for (let k = 0; k < ops.length; k++) {
  const op = ops[k];
  const cmd = op[0], v = op[1];
  let lns = [], caption = '', title = '', text = '', modeTag = '';

  if (cmd === 'push') {
    if (!buggy) {
      const m = entryMins.length ? Math.min(v, entryMins[entryMins.length - 1]) : v;
      vals.push(v); entryMins.push(m);
      lns = [14, 15, 16];
      title = `push(${v})：计算本层 minimum = ${m} 一起入栈`;
      text = `第 15 行：栈非空时取 min(value, items.top().minimum)，${entryMins.length > 1 ? `与上一层 minimum 比较后得到 ${m}` : `栈原本为空所以 minimum 就是 ${v}`}；第 16 行把 {value=${v}, minimum=${m}} 压入。每个值都自带当时的最小值快照。`;
    } else {
      const willPushMin = !auxMins.length || v < auxMins[auxMins.length - 1];
      vals.push(v);
      if (willPushMin) auxMins.push(v);
      lns = willPushMin ? [11, 12, 13] : [12, 13];
      title = `错法 push(${v})：${willPushMin ? '严格小于旧最小值，压入最小栈' : '不小于最小栈顶，只进值栈不进最小栈'}`;
      text = willPushMin
        ? `值栈压入 ${v}，同时 ${auxMins.length <= 1 ? '最小栈为空' : v + ' < 旧最小栈顶'} 成立，最小栈也压入 ${v}。`
        : `值栈压入 ${v}，但第 12 行要求 value < mins.top()（严格小于）：${v} 不小于当前最小值 ${auxMins[auxMins.length - 1]}，最小栈没有新增记录！如果后面重复最小值被弹掉，这里就少记了一份。`;
    }
    caption = `执行 push(${v}) · 值栈顶 ${vals[vals.length - 1]}，当前最小 ${buggy ? auxMins[auxMins.length - 1] : entryMins[entryMins.length - 1]}`;
  } else if (cmd === 'pop') {
    modeTag = 'pop';
    if (!buggy) {
      const removed = vals.pop(); entryMins.pop();
      lns = [18];
      title = `pop()：弹掉 Entry(value=${removed})，旧最小值记录自动回来`;
      text = `第 18 行 items.pop() 把栈顶整条 {value, minimum} 一起弹掉。剩下的栈顶 Entry 里仍然保存着它那一层的最小值${vals.length ? `（当前为 ${entryMins[entryMins.length - 1]}）` : '（栈已空）'}，不需要额外恢复步骤。`;
      caption = `执行 pop() 弹走 ${removed} · 新栈顶 minimum = ${entryMins.length ? entryMins[entryMins.length - 1] : '无'}`;
    } else {
      const hadAuxEmpty = auxMins.length === 0;
      const effMinTop = hadAuxEmpty ? lastMinPop : auxMins[auxMins.length - 1];
      const itemsTop = vals[vals.length - 1];
      const popMin = !hadAuxEmpty && itemsTop === effMinTop;
      vals.pop();
      if (popMin) { lastMinPop = auxMins[auxMins.length - 1]; auxMins.pop(); }
      lns = popMin ? [15, 16, 17, 18] : [15, 16, 17];
      if (hadAuxEmpty) {
        title = `错法最小栈已被弹空，C++ 此时执行 pop() 是未定义行为！`;
        text = `值栈里还有 ${vals.length + 1} 个元素（弹的是 ${itemsTop}），但最小栈已经是空的了——重复最小值只有一条记录，早先那一弹就把最小栈清空了。真实 C++ 第 16 行对空 stack 调 mins.top() 和可能触发的 mins.pop() 属于未定义行为（可能崩溃）。动画与 C++ 校验统一按「残留槽值 ${effMinTop}、空栈不再弹」安全规则模拟继续往后走。`;
      } else {
        title = popMin ? `错法 pop()：栈顶等于最小栈顶，两摞一起弹！` : `错法 pop()：栈顶不等于最小栈顶，只弹值栈`;
        text = popMin
          ? `第 16 行判断 items.top()(${itemsTop}) == mins.top()(${effMinTop}) 成立，最小栈和值栈各弹一次。注意最小栈现在剩 ${auxMins.length} 项${!auxMins.length && vals.length ? '——最小栈已被弹空，但值栈还没空，下一次查询就要读空栈了！' : `，最小栈顶变成 ${auxMins[auxMins.length - 1]}`}。`
          : `items.top()(${itemsTop}) 不等于 mins.top()(${effMinTop})，只弹值栈，最小栈顶保持 ${effMinTop}。`;
      }
      caption = hadAuxEmpty
        ? `执行 pop() 弹走 ${itemsTop} · 最小栈原本已空（UB 模拟不弹，最小栈仍为空）`
        : `执行 pop() 弹走 ${itemsTop} · 最小栈${popMin ? '同步弹出' : '不变'}，当前最小栈大小 ${auxMins.length}`;
    }
  } else if (cmd === 'top') {
    const r = vals[vals.length - 1];
    out.push(r);
    lastReturnIdx = out.length - 1;
    lns = [19];
    title = `top() 返回栈顶 value = ${r}`;
    text = `直接读取栈顶元素的 value 字段，返回 ${r}（top() 读的是值栈，不受最小栈是否为空影响）。`;
    caption = `执行 top() → 返回 ${r}`;
  } else if (cmd === 'getMin') {
    const auxEmpty = buggy && auxMins.length === 0;
    const r = buggy ? (auxEmpty ? lastMinPop : auxMins[auxMins.length - 1]) : entryMins[entryMins.length - 1];
    out.push(r);
    lastReturnIdx = out.length - 1;
    lns = [20];
    const refR = refOut[refOut.length - 1];
    title = auxEmpty
      ? `最小栈已空！getMin() 在真实 C++ 里是未定义行为`
      : (buggy && r !== refR ? `错法 getMin() 返回 ${r}，正确应为 ${refR}！` : `getMin() 返回 ${r}`);
    text = !buggy
      ? `第 20 行只读 items.top().minimum 这一个字段就拿到当前全栈最小值 ${r}，O(1) 完成。`
      : (auxEmpty
        ? `辅助最小栈 mins 已经空了，第 20 行 return mins.top() 对空栈取顶在 C++ 中属未定义行为（程序可能直接崩溃）。为了让演示和自动校验能确定地继续，这里与 C++ 校验统一用上次弹出的残留槽值 ${lastMinPop} 模拟（本格标红提醒你此处不可依赖），真正要修的是「重复最小值少记份数」这个根因。`
        : (r !== refR
          ? `错法读辅助最小栈顶得到 ${r}，但值栈里实际还有 ${refR}！原因是最小值重复入栈时只记了一份，刚才 pop 把这份唯一记录弹掉了（「返回值」行红格即错误结果）。`
          : `返回最小栈顶 ${r}，这次与正确答案一致。`));
    caption = auxEmpty
      ? `执行 getMin() → 最小栈已空（UB 残留槽模拟值 ${r}，参考值 ${refR}）`
      : `执行 getMin() → 返回 ${r}（参考值 ${refR}）`;
  }

  const vars = {
    第几步: `${k + 1}/${ops.length}`,
    当前操作: cmd === 'push' ? `push(${v})` : `${cmd}()`,
  };
  if (!buggy) vars['栈顶minimum'] = entryMins.length ? entryMins[entryMins.length - 1] : '空';
  else vars['最小栈顶'] = auxMins.length ? auxMins[auxMins.length - 1] : '空';

  frames.push({
    rows: buildRows(modeTag, cmd === 'getMin'),
    lines: lns,
    vars,
    caption,
    title, text,
    tone: (buggy && ((cmd === 'getMin' && (auxMins.length === 0 || out[out.length - 1] !== refOut[out.length - 1])) || (cmd === 'top' && out.length && out[out.length - 1] !== refOut[out.length - 1]) || (modeTag === 'pop' && auxMins.length === 0 && vals.length > 0))) ? 'warn' : 'info',
  });
}

const ans = out.slice();
const allSame = ans.length === refOut.length && ans.every((v, i) => v === refOut[i]);
frames.push({
  rows: buildRows('final', false),
  lines: buggy ? [19, 20] : [19, 20],
  vars: { 查询返回序列: JSON.stringify(out), 正确返回序列: JSON.stringify(refOut) },
  caption: `全部操作执行完毕，查询返回序列 ${JSON.stringify(ans)} · 答案JSON：${JSON.stringify(ans)}`,
  title: !buggy ? `正解全部查询结果 ${JSON.stringify(ans)} 正确` : (allSame ? '这组操作错法碰巧没暴露问题' : `错法查询序列 ${JSON.stringify(ans)} 出错（正确为 ${JSON.stringify(refOut)}）`),
  text: !buggy
    ? '每个 Entry 保存当时局部最小值，出栈即恢复上一层最小值，所以重复最小值永远不会漏记。'
    : (allSame
      ? '这组操作里没有「重复最小值入栈后再弹掉其中一个」的过程，换第一或第二个预设对比就能看出最小栈被提前掏空。'
      : '上方「返回值」行的红格是与暴力参考解不一致的答案：辅助最小栈在严格小于时才压入，导致重复最小值少记了份数。'),
  tone: !buggy || allSame ? (buggy ? 'info' : 'success') : 'warn',
});

return frames;
"""

PARSE_JS = r"""
const raw = text.trim();
if (!raw) throw new Error('请输入操作序列，如 push 5, push 2, getMin, pop, getMin');
let parts;
if (/[,，;；\n]/.test(raw)) {
  parts = raw.split(/[,，;；\n]+/).map(s => s.trim()).filter(Boolean);
} else {
  const toks = raw.split(/\s+/).filter(Boolean);
  parts = [];
  for (let i = 0; i < toks.length;) {
    const c = toks[i].toLowerCase();
    if (c === 'push') {
      if (i + 1 >= toks.length) throw new Error('push 后面需要一个整数');
      parts.push(`push ${toks[i + 1]}`); i += 2;
    } else if (c === 'pop' || c === 'top' || c === 'getmin') {
      parts.push(c === 'getmin' ? 'getMin' : c); i += 1;
    } else throw new Error(`不认识的操作 "${toks[i]}"（支持 push/pop/top/getMin）`);
  }
}
if (parts.length < 1 || parts.length > 14) throw new Error('操作个数需在 1~14 之间');
const ops = [];
const depthSt = [];
for (const p of parts) {
  const m = p.match(/^(push|pop|top|getMin|getmin)(?:\s+([+-]?\d+))?$/i);
  if (!m) throw new Error(`无法解析操作 "${p}"，格式如 push 5 或 getMin`);
  const cmdRaw = m[1].toLowerCase();
  const cmd = cmdRaw === 'getmin' ? 'getMin' : cmdRaw;
  if (cmd === 'push') {
    if (m[2] === undefined) throw new Error('push 必须带一个整数参数');
    const v = Number(m[2]);
    if (!Number.isInteger(v) || v < -2147483648 || v > 2147483647) throw new Error(`push 的值 ${m[2]} 超出 32 位整数范围`);
    ops.push(['push', v]);
    depthSt.push(v);
  } else {
    if (m[2] !== undefined) throw new Error(`${cmd} 不需要参数`);
    if (!depthSt.length) throw new Error(`${cmd} 在空栈上不能执行（题面保证非空时才取栈顶/弹栈/查最小）`);
    if (cmd === 'pop') depthSt.pop();
    ops.push([cmd]);
  }
}
return ops;
"""

SPEC = {
    "id": "155",
    "title": "力扣 155 最小栈（每个 Entry 自带 minimum）",
    "modes": [
        {"key": "main", "label": "与提交版一致：value 与 minimum 成对存进同一栈", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：辅助最小栈只在严格更小时压入", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选操作序列：",
    "custom_placeholder": "如 push 5, push 2, push 2, getMin, pop, getMin（空格分隔连写也可，最多 14 步）",
    "cases": [
        {"label": "笔记例 5、2、2（正 [2,2,5] 错 [2,5,5]）", "input": [["push",5],["push",2],["push",2],["getMin"],["pop"],["getMin"],["pop"],["top"]], "customText": "push 5, push 2, push 2, getMin, pop, getMin, pop, top"},
        {"label": "双 3 双 1 连续压栈（正 [1,1] 错 [1,3]）", "input": [["push",3],["push",3],["push",1],["push",1],["getMin"],["pop"],["getMin"]], "customText": "push 3, push 3, push 1, push 1, getMin, pop, getMin"},
        {"label": "最小 int 重复两次（正最小不变 错回 5）", "input": [["push",5],["push",-2147483648],["push",-2147483648],["getMin"],["pop"],["getMin"]], "customText": "push 5, push -2147483648, push -2147483648, getMin, pop, getMin"},
        {"label": "放 2、9 先看顶再查最小（正 [9,2] 错碰巧 [9,2]）", "input": [["push",2],["push",9],["top"],["getMin"]], "customText": "push 2, push 9, top, getMin"},
        {"label": "双 -2 弹空最小栈再压 5（正 [-2,-2,-2] 错 [-2,-2,5]）", "input": [["push",-2],["push",-2],["getMin"],["pop"],["getMin"],["push",5],["getMin"]], "customText": "push -2, push -2, getMin, pop, getMin, push 5, getMin"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
