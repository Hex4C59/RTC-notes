from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/394.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "pending.push_back({std::move(current), count});",
    'pending.push_back({"", count});',
    1,
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前读到的字符（数字累乘进 count，字母拼进 current）"},
    {"type": "fill", "color": "blue", "text": "蓝框格：刚压入「前缀栈」的外层现场（格内文字是保存的前缀，∅ 表示空前缀）"},
    {"type": "fill", "color": "green", "text": "绿底格：刚写入或刚合并完成的当前层字符串 current（栈顶下方同格配合查看）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底格：「前缀栈」里保存的前缀是 ∅（空），但正解在同一层这里明明存了非空前缀——被错法弄丢了"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前读到的字符；蓝框格为正常入栈的位置"},
    {"type": "fill", "color": "green", "text": "绿底格：当前层字符串 current；右括号合并后就能看到少了哪段前缀"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const s = input;
const chars = s.split('');
const pending = []; // { prefix, times }
let current = '', count = 0;

// 参考状态：正解逐字符同步走一遍，用于精准定位错法在第几步、哪一层丢了前缀
const refPending = [];
let refCurrent = '', refCount = 0;

const shortStr = (str) => {
  if (str === '') return '∅';
  return str.length > 5 ? str.slice(0, 4) + '…' : str;
};

const frames = [];
const makeRows = (curIdx, hiRow2, hiRow1Last) => {
  const cells0 = chars.map((c, i) => {
    let cls = i < curIdx ? 'dim' : '';
    if (i === curIdx) cls = 'compare';
    return { v: c, cls };
  });
  const p0 = (curIdx >= 0 && curIdx < chars.length) ? [{ idx: curIdx, label: '读', color: 'blue' }] : [];
  const cells1 = pending.map((f, i) => {
    let cls = (hiRow1Last && i === pending.length - 1) ? 'active' : '';
    if (buggy && refPending[i] && f.prefix !== refPending[i].prefix) cls = 'warn';
    return { v: shortStr(f.prefix), cls };
  });
  const cells2 = current.split('').map((ch, i) => ({
    v: ch,
    cls: hiRow2 ? (i >= Math.max(0, current.length - (hiRow2 === 'all' ? current.length : 1)) ? 'answer' : '') : '',
  }));
  return [
    { label: '编码', cells: cells0, pointers: p0, boxes: [] },
    { label: '前缀栈', cells: cells1, pointers: [], boxes: [] },
    { label: '当前串', cells: cells2, pointers: [], boxes: [] },
  ];
};

const pendingDesc = () => pending.length
  ? pending.map(f => `{前缀"${f.prefix}", 次数${f.times}}`).join('，')
  : '空';

frames.push({
  rows: [
    { label: '编码', cells: chars.map(c => ({ v: c, cls: '' })), pointers: [{ idx: 0, label: '读', color: 'blue' }], boxes: [] },
    { label: '前缀栈', cells: [], pointers: [], boxes: [] },
    { label: '当前串', cells: [], pointers: [], boxes: [] },
  ],
  lines: [12, 13, 14],
  vars: { 编码长度: chars.length, current: '(空)', count: 0 },
  caption: '当前层字符串 current 为空，次数 count = 0，外层现场栈 pending 为空',
  title: '每一层括号都有自己的 current 和 count，进内层前必须把外层现场打包存栈',
  text: '「前缀栈」每个格子对应一个 Frame，格内文字是该帧保存的前缀字符串（∅ 表示空串），对应的重复次数显示在右侧变量区。到右括号时把当前层展开后接回保存的前缀。',
});

for (let i = 0; i < chars.length; i++) {
  const ch = chars[i];

  // 先同步推参考状态（与错法在括号深度上永远一致）
  if (ch >= '0' && ch <= '9') refCount = refCount * 10 + Number(ch);
  else if (ch === '[') { refPending.push({ prefix: refCurrent, times: refCount }); refCurrent = ''; refCount = 0; }
  else if (ch === ']') {
    const rf = refPending.pop();
    let rp = rf.prefix;
    for (let c = 0; c < rf.times; c++) rp += refCurrent;
    refCurrent = rp;
  } else refCurrent += ch;

  if (ch >= '0' && ch <= '9') {
    count = count * 10 + (ch.charCodeAt(0) - 48);
    frames.push({
      rows: makeRows(i, false, false),
      lines: [16, 17],
      vars: { 读到的字符: ch, count, current, 栈内次数: pending.map(f => f.times).join(', ') || '(空)' },
      caption: `读数字 ${ch}：count = count * 10 + ${ch.charCodeAt(0) - 48} = ${count}（支持多位数）`,
      title: `读数字 ${ch}，累积次数 count 变成 ${count}`,
      text: `多位数不能读一位就重复一次，要一直在 count 上乘 10 加新数字。当前层的 count = ${count}，外层栈里的次数不受影响。`,
    });
  } else if (ch === '[') {
    const savedPrefix = current;
    pending.push({ prefix: buggy ? '' : current, times: count });
    current = ''; count = 0;
    frames.push({
      rows: makeRows(i, true, true),
      lines: [18, 19, 20, 21],
      vars: { 保存的外层前缀: buggy ? '(错法丢成空串)' : savedPrefix, 保存的次数: count, current: '(空)', 栈内次数: pending.map(f => f.times).join(', ') },
      caption: buggy
        ? `进 [：错法只存次数 ${count}，前缀直接存成空串，current 清空`
        : `进 [：把外层 {前缀"${savedPrefix}", 次数${count}} 压栈，再清空 current 和 count`,
      title: buggy && savedPrefix !== ''
        ? `错法把已经拼好的 "${savedPrefix}" 扔掉了！`
        : `左括号 [：保存外层现场，开启新的一层`,
      text: buggy
        ? `错法第 19 行写的是 pending.push_back({"", count})：外层已经积累的字符串 current="${savedPrefix}" 没有放进 Frame.prefix，紧接着第 20 行 current.clear() 又把它清空了。红底格就是正解存有非空前缀、错法却存成 ∅ 的位置。`
        : `第 19 行把 {std::move(current), count} 一起压入 pending（外层前缀 "${savedPrefix}" 和重复次数 ${count} 绑定保存），第 20、21 行清空 current 和 count，内层从干净状态开始拼。`,
      tone: buggy && savedPrefix !== '' ? 'warn' : 'info',
    });
  } else if (ch === ']') {
    const outer = pending.pop();
    const inner = current;
    let merged = outer.prefix;
    for (let copy = 0; copy < outer.times; copy++) merged += inner;
    current = merged;
    frames.push({
      rows: makeRows(i, 'all', false),
      lines: [23, 24, 25, 26, 27, 28],
      vars: { 取出的外层前缀: outer.prefix || '(空)', 重复次数: outer.times, 内层串: inner, 合并后current: current },
      caption: `遇 ]：外层前缀 "${outer.prefix}" + "${inner}" 重复 ${outer.times} 次 → current = "${current}"`,
      title: `右括号 ]：把内层展开 ${outer.times} 次，接回外层前缀 "${outer.prefix}"`,
      text: `先弹出栈顶 Frame（保存的前缀是 "${outer.prefix || '空'}"、"times" 是 ${outer.times}），循环 times 次把当前内层串 "${inner}" 接到它后面。注意重复的对象只是内层 current="${inner}"，不包括再后面的字符。`,
      tone: (buggy && current !== refCurrent) ? 'warn' : 'info',
    });
  } else {
    current += ch;
    frames.push({
      rows: makeRows(i, 'all', false),
      lines: [29, 30],
      vars: { 读到的字母: ch, current, 栈深: pending.length },
      caption: `读字母 "${ch}"：拼到当前层末尾，current = "${current}"`,
      title: `普通字母 "${ch}" 直接加进当前层 current`,
      text: `它只属于当前这一层：${pending.length ? '正处在外层 [' + pending[pending.length - 1].prefix + '] 的内层里，等遇到配对的 ] 才会被一起重复' : '不在任何括号里，直接成为最终答案的一部分'}。`,
    });
  }
}

const ans = current;
const same = ans === refCurrent;
frames.push({
  rows: makeRows(chars.length, 'all', false),
  lines: [33],
  vars: { 返回值: ans, 正确结果: refCurrent },
  caption: `全部字符读完返回 current = "${ans}" · 答案JSON：${JSON.stringify(ans)}`,
  title: same ? `返回 "${ans}"${buggy ? '（碰巧与正解一致）' : ''}` : `错法返回 "${ans}"，正确应为 "${refCurrent}"`,
  text: same
    ? (buggy ? '这个输入每个左括号前都没有已写好的字母前缀（例如纯数字开头的简单串），丢掉空前缀看不出来。换 a2[b] 或 2[a2[b]]c 就能看清。' : '每个左括号都把外层前缀与次数配对保存，右括号完整还原并接回，所以展开结果正确。')
    : '展开结果里丢了括号前面的字母，因为错法进左括号时给 Frame.prefix 存了空字符串，把外层已积累的字符丢掉了。',
  tone: same ? 'success' : 'warn',
});

return frames;
"""

PARSE_JS = r"""
const s = text.trim();
if (!s) throw new Error('编码串不能为空');
if (s.length > 30) throw new Error('编码串长度需在 30 个字符以内（与题面一致）');
if (!/^[a-z0-9\[\]]+$/.test(s)) throw new Error('编码串只能包含小写字母、数字 0~9 和方括号 [ ]');
const st = []; // 存每层 count
let curCount = 0, hasDigits = false;
for (const ch of s) {
  if (ch >= '0' && ch <= '9') {
    curCount = curCount * 10 + Number(ch);
    if (curCount > 300) throw new Error('重复次数 k 需在 1~300 之间');
    hasDigits = true;
  } else if (ch === '[') {
    if (!hasDigits || curCount < 1) throw new Error('每个左括号 [ 前面必须紧跟 1~300 的重复次数');
    st.push(curCount);
    curCount = 0; hasDigits = false;
  } else if (ch === ']') {
    if (!st.length || hasDigits || curCount !== 0) throw new Error('右括号位置不匹配（如括号前孤立数字或多余 ]）');
    st.pop();
    curCount = 0; hasDigits = false;
  } else {
    if (hasDigits) throw new Error(`数字后面必须紧跟 [，不能直接跟字母 ${ch}`);
  }
}
if (st.length || hasDigits) throw new Error('括号未闭合或末尾残留未使用的重复数字');
// 估算展开长度，防止当前串行过长
expanded = 0;
const stackL = [];
for (const ch of s) {
  if (ch >= '0' && ch <= '9') curCount = curCount * 10 + Number(ch);
  else if (ch === '[') { stackL.push([expanded, curCount]); expanded = 0; curCount = 0; }
  else if (ch === ']') { const [p, t] = stackL.pop(); expanded = p + expanded * t; }
  else expanded += 1;
}
if (expanded > 60) throw new Error(`展开结果长度 ${expanded} 过长，请控制在 60 个字符以内方便看格子`);
return s;
"""

SPEC = {
    "id": "394",
    "title": "力扣 394 字符串解码（前缀 + 次数一起压栈）",
    "modes": [
        {"key": "main", "label": "与提交版一致：Frame 同时保存外层前缀与次数", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：进内层只存次数，丢掉外层前缀", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选编码串：",
    "custom_placeholder": "自定义编码（如 2[a2[b]]c 或 a2[b]3[c]d，≤30 字符，展开≤60 字符）",
    "cases": [
        {"label": "笔记手算 2[a2[b]]c（正 abbabbc 错 bbbbc）", "input": "2[a2[b]]c", "customText": "2[a2[b]]c"},
        {"label": "笔记反例 a2[b]（正 abb 错 bb）", "input": "a2[b]", "customText": "a2[b]"},
        {"label": "相邻括号 a2[b]3[c]d（正 abbcccd 错 cccd）", "input": "a2[b]3[c]d", "customText": "a2[b]3[c]d"},
        {"label": "无括号纯字母 xyz（正 xyz 错碰巧 xyz）", "input": "xyz", "customText": "xyz"},
        {"label": "多位次数 10[x]（正 10 个 x 错碰巧同）", "input": "10[x]", "customText": "10[x]"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
