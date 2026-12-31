from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/150.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("                result = left - right;", "                result = right - left;", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：刚读入的数字，或先弹出的右操作数 right（值栈最右一格）"},
    {"type": "fill", "color": "blue", "text": "蓝框格 + 蓝「左」徽章：后弹出的左操作数 left（值栈倒数第二格）；计算顺序是 left 运算 right"},
    {"type": "fill", "color": "green", "text": "绿底格：刚压回值栈的计算结果；灰底 token 为已经消费完的符号"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：先取出的值（真实是右操作数 right）；蓝「左」徽章指向后取出的值 left"},
    {"type": "fill", "color": "rose", "text": "红底格：错法算出的值与正确后缀栈不一致的位置（减法被写成了 right - left）"},
    {"type": "fill", "color": "green", "text": "绿底格：与正确计算一致的结果格（加减乘除中 + 和 * 交换律让它俩看不出错）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const tokens = input.slice();
const n = tokens.length;
const isOp = (t) => t === '+' || t === '-' || t === '*' || t === '/';

// 独立暴力参考解：每次找最左边的运算符，把它与前两个数约简成一项，直到只剩一个数
const refReduce = (arr) => {
  const a = arr.slice();
  while (a.length > 1) {
    let idx = -1;
    for (let i = 0; i < a.length; i++) if (isOp(a[i])) { idx = i; break; }
    const l = Number(a[idx - 2]), r = Number(a[idx - 1]), op = a[idx];
    const res = op === '+' ? l + r : op === '-' ? l - r : op === '*' ? l * r : Math.trunc(l / r);
    a.splice(idx - 2, 3, String(res));
  }
  return Number(a[0]);
};
const refAns = refReduce(tokens);

// 参考栈序列（用标准左右顺序）用于标出错法已算错的格子
const refStTrace = [[]];
{
  const rs = [];
  for (const t of tokens) {
    if (!isOp(t)) rs.push(Number(t));
    else {
      const r = rs.pop(), l = rs.pop();
      rs.push(t === '+' ? l + r : t === '-' ? l - r : t === '*' ? l * r : Math.trunc(l / r));
    }
    refStTrace.push(rs.slice());
  }
}

const st = [];
const frames = [];
const fmtN = (v) => {
  const s = String(v);
  return s.length > 7 ? (v < 0 ? s.slice(0, 4) + '…' : s.slice(0, 5) + '…') : v;
};

const makeRows = (k, opFrameMode) => {
  const cells0 = tokens.map((t, i) => {
    let cls = i < k ? 'dim' : '';
    if (i === k) cls = 'compare';
    return { v: t, cls };
  });
  const p0 = (k >= 0 && k < n) ? [{ idx: k, label: '读', color: 'blue' }] : [];
  const cells1 = st.map((v, i) => {
    const refStack = opFrameMode === 'calc' ? refStTrace[k + 1] : refStTrace[k];
    const mismatch = buggy && (i >= refStack.length || v !== refStack[i]);
    let cls = mismatch ? 'warn' : (i === st.length - 1 ? 'answer' : '');
    return { v: fmtN(v), cls };
  });
  // 指针标注：弹操作数阶段把左右操作数同时指出来（不同下标不重叠）
  const pointers = p0.slice();
  const row1Ptrs = [];
  if (opFrameMode === 'pop' && st.length >= 2) {
    row1Ptrs.push({ idx: st.length - 2, label: '左', color: 'blue' });
    row1Ptrs.push({ idx: st.length - 1, label: '右', color: 'orange' });
  } else if (st.length) {
    row1Ptrs.push({ idx: st.length - 1, label: '顶', color: 'green' });
  }
  // 弹操作数展示帧：左右操作数临时高亮
  if (opFrameMode === 'pop' && st.length >= 2) {
    cells1[st.length - 2].cls = 'active';
    cells1[st.length - 1].cls = 'compare';
  }
  return [
    { label: '算式', cells: cells0, pointers: p0, boxes: [] },
    { label: '值栈', cells: cells1, pointers: row1Ptrs, boxes: [] },
  ];
};

frames.push({
  rows: [
    { label: '算式', cells: tokens.map(t => ({ v: t, cls: '' })), pointers: [{ idx: 0, label: '读', color: 'blue' }], boxes: [] },
    { label: '值栈', cells: [], pointers: [], boxes: [] },
  ],
  lines: [6, 7, 8],
  vars: { token数: n, 参考结果: refAns },
  caption: `后缀表达式共 ${n} 张卡，数字进栈，运算符弹出右、左两个数计算后压回`,
  title: '后缀表达式用栈存还没用掉的数，遇到运算符立刻结算',
  text: '注意 C++ 里的取出顺序：第 13 行先取的 back() 是右操作数 right（靠后的数），第 15 行再取的 back() 才是左操作数 left（靠前的数）。算完一定是 left 运算 right。',
});

for (let k = 0; k < n; k++) {
  const tok = tokens[k];
  if (!isOp(tok)) {
    st.push(Number(tok));
    frames.push({
      rows: makeRows(k, 'push'),
      lines: [9, 10, 11],
      vars: { 当前token: tok, 值栈内容: st.join(' ') },
      caption: `读到数字 ${tok} → 压入值栈（第 10 行 stoi 后 push_back）`,
      title: `数字 ${tok} 入栈`,
      text: `第 9 行判断 ${tok} 不是 +、-、*、/，第 10 行 std::stoi 把它转成整数 ${Number(tok)} 压栈，第 11 行 continue 处理下一张卡。`,
    });
  } else {
    const right = st[st.length - 1], left = st[st.length - 2];
    frames.push({
      rows: makeRows(k, 'pop'),
      lines: [13, 14, 15, 16],
      vars: { 运算符: tok, right: right, left: left },
      caption: `运算符 ${tok}：先取 right = ${right}（后弹），再取 left = ${left}（先弹）`,
      title: `先弹出的 right = ${right}，后弹出的 left = ${left}`,
      text: `栈顶是后入栈的数，所以先 back() 再 pop_back() 拿到的是右边操作数 right = ${right}，接着拿到的才是左边操作数 left = ${left}。下一步做 ${tok} 时顺序必须是 left ${tok} right。`,
    });
    let res, branchLines;
    if (tok === '+') { res = left + right; branchLines = [18, 19, 26]; }
    else if (tok === '-') { res = buggy ? right - left : left - right; branchLines = [20, 21, 26]; }
    else if (tok === '*') { res = left * right; branchLines = [22, 23, 26]; }
    else { res = Math.trunc(left / right); branchLines = [24, 25, 26]; }
    st.pop(); st.pop(); st.push(res);
    const correctRes = tok === '+' ? left + right : tok === '-' ? left - right : tok === '*' ? left * right : Math.trunc(left / right);
    const isWrongRes = buggy && res !== correctRes;
    const divNote = tok === '/' ? `（C++ 整数除法向零取整，${left}/${right} 舍去小数部分得 ${res}）` : '';
    frames.push({
      rows: makeRows(k, 'calc'),
      lines: branchLines,
      vars: { left, right, result: res },
      caption: isWrongRes
        ? `错法算成 ${right} - ${left} = ${res}（正确应为 ${left} - ${right} = ${correctRes}），压回值栈`
        : `${left} ${tok} ${right} = ${res}，结果压回值栈`,
      title: isWrongRes
        ? `减法顺序写反了：得到 ${res}，正确是 ${correctRes}`
        : `计算 ${left} ${tok} ${right} = ${res} 并压回栈`,
      text: isWrongRes
        ? `错法第 21 行写的是 result = right - left（即 ${right} - ${left}），而正确是第 21 行 result = left - right（${left} - ${right} = ${correctRes}）。加法交换律让 + 看不出问题，减法立刻暴露。`
        : `把刚才弹出的 left(${left}) 和 right(${right}) 做 ${tok} 运算得到 ${res}${divNote}，第 26 行压回 values 栈，供后面的运算符继续使用。`,
      tone: isWrongRes ? 'warn' : 'info',
    });
  }
}

const ans = st[st.length - 1];
const same = ans === refAns;
frames.push({
  rows: makeRows(n, 'done'),
  lines: [28],
  vars: { 最终栈: st.join(' '), 返回值: ans, 正确答案: refAns },
  caption: `栈中只剩最终结果 ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: same ? `最终返回 ${ans}${buggy ? '（碰巧与正解一致）' : ''}` : `错法返回 ${ans}，正确结果应为 ${refAns}`,
  text: !buggy
    ? `所有 token 处理完后 values 恰好剩一项，第 28 行返回 values.back() = ${ans}。`
    : (same
      ? '这条表达式里的减法都是左减右但恰好没触发顺序差异，或中间步骤抵消了误差；换 4 2 - 或 20 5 / 2 - 看看。'
      : '后缀表达式减法的被减数是先入栈的数（后弹出），错法把两个操作数顺序颠倒导致结果符号或数值错误。'),
  tone: same ? 'success' : 'warn',
});

return frames;
"""

PARSE_JS = r"""
const toks = text.trim().split(/[\s,，]+/).filter(Boolean);
if (!toks.length || (toks.length === 1 && !toks[0])) throw new Error('请输入空格分隔的后缀表达式，如 4 2 -');
if (toks.length < 1 || toks.length > 13) throw new Error('token 个数需在 1~13 之间');
const st = [];
for (const t of toks) {
  if (t === '+' || t === '-' || t === '*' || t === '/') {
    if (st.length < 2) throw new Error(`运算符 ${t} 前有效操作数不足两个，表达式不合法`);
    const r = st.pop(), l = st.pop();
    if (t === '/' && r === 0) throw new Error('除数为 0，不符合题面约定');
    const res = t === '+' ? l + r : t === '-' ? l - r : t === '*' ? l * r : Math.trunc(l / r);
    if (!Number.isInteger(res) || res < -2147483648 || res > 2147483647) throw new Error('中间运算结果超出 32 位整数范围');
    st.push(res);
  } else {
    if (!/^[+-]?\d+$/.test(t)) throw new Error(`token "${t}" 既不是整数也不是 +、-、*、/`);
    const v = Number(t);
    if (v < -200 || v > 200) throw new Error(`输入整数卡 ${t} 超出题面 -200~200 范围`);
    st.push(v);
  }
}
if (st.length !== 1) throw new Error(`表达式读完栈里剩了 ${st.length} 个数，不是合法后缀表达式`);
return toks.slice();
"""

SPEC = {
    "id": "150",
    "title": "力扣 150 逆波兰表达式求值（右先左后弹栈）",
    "modes": [
        {"key": "main", "label": "与提交版一致：先取 right 再取 left，算 left - right", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：减法写成 result = right - left", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选后缀式：",
    "custom_placeholder": "空格分隔 token（如 4 2 - 或 7 2 3 * -，数字 -200~200，最多 13 张）",
    "cases": [
        {"label": "笔记最小反例 4 2 -（正 2 错 -2）", "input": ["4", "2", "-"], "customText": "4 2 -"},
        {"label": "笔记手算 7 2 3 * -（正 1 错 -1）", "input": ["7", "2", "3", "*", "-"], "customText": "7 2 3 * -"},
        {"label": "向零取整除法 -7 3 /（正 -2 错碰巧 -2）", "input": ["-7", "3", "/"], "customText": "-7 3 /"},
        {"label": "连续两次减法 10 2 - 3 -（正 5 错 11）", "input": ["10", "2", "-", "3", "-"], "customText": "10 2 - 3 -"},
        {"label": "加减交换顺序 2 1 + 3 *（正 9 错碰巧 9）", "input": ["2", "1", "+", "3", "*"], "customText": "2 1 + 3 *"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
