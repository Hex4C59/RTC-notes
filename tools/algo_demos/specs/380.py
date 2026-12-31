from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/380.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("        position[last] = index;", "", 1)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert CODE_BUGGY.splitlines()[26] == ""  # 第 27 行留空，直观对应被漏掉的 position[last] = index

LEGEND_MAIN = [
    {"type": "fill", "color": "blue", "text": "蓝框 / 蓝底格：被删位置 index 或查表目标；黄底 written 格：被末值 last 填入的新位置"},
    {"type": "fill", "color": "orange", "text": "橙底格：数组当前末值 last（删中间元素时拿它补坑，补完 pop_back 弹掉末尾重复）"},
    {"type": "fill", "color": "green", "text": "绿底格：刚插入的新元素、刚修正下标的哈希项（格内 k→idx 表示值 k 存在数组下标 idx）、或抽中的随机元素"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底格：错法「哈希表」里 k→idx 的 idx 已经指向错误的数组格子（或超出长度），或越界写入的影子格"},
    {"type": "fill", "color": "orange", "text": "橙底格：末值 last；数组下方下标 0,1,2… 为实际位置（注意搬动后位置变了但错法表里的旧下标没改）"},
    {"type": "fill", "color": "green", "text": "绿底格：暂时与参考集合一致的格子或返回值（位置表失配后，后续删除/插入可能删错元素）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const ops = input;
const values = [];
const pos = new Map();

// 固定种子 PRNG（mulberry32），让预设每次播放 getRandom 都可复现
let seedState = 20261231;
const nextRand = () => {
  seedState |= 0; seedState = (seedState + 0x6D2B79F5) | 0;
  let t = Math.imul(seedState ^ (seedState >>> 15), 1 | seedState);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const fmtV = (v) => (v <= -1000000000 || v >= 1000000000) ? (v < 0 ? '-2.1e9' : '2.1e9') : String(v);
const refSet = new Set(); // 独立暴力参考：纯 Set 语义

const detR = [];      // insert / remove 的有序布尔返回序列
const retCells = [];  // 所有可观察返回（含 getRandom 抽到的值）的展示记录 { text, ok }
const frames = [];
let ghost = null;     // { index, val } 越界写的影子位置（仅展示一帧）
let movedIdx = -1, hiHashKey = null, hiVal = null;

const hashEntries = () => Array.from(pos.entries()).sort((a, b) => a[0] - b[0]);

const buildRows = (modeTag, opt) => {
  opt = opt || {};
  let cellsLen = values.length;
  if (ghost && ghost.index >= cellsLen) cellsLen = ghost.index + 1;
  const cells0 = [];
  for (let i = 0; i < cellsLen; i++) {
    if (ghost && i === ghost.index && i >= values.length) {
      cells0.push({ v: fmtV(ghost.val), cls: 'warn' });
    } else if (i >= values.length) {
      cells0.push({ v: '·', cls: 'placeholder' });
    } else {
      const v = values[i];
      let cls = '';
      if (opt.highlightLast && i === values.length - 1) cls = 'compare';
      else if (i === movedIdx) cls = 'written';
      if (buggy && pos.get(v) !== i) cls = 'warn';
      cells0.push({ v: fmtV(v), cls });
    }
  }
  const p0 = [];
  if (ghost && ghost.index >= values.length && ghost.index - values.length <= 3) {
    p0.push({ idx: ghost.index, label: '越界', color: 'rose' });
  } else if (values.length) {
    p0.push({ idx: values.length - 1, label: '末', color: 'blue' });
  }

  const cells1 = hashEntries().map(([k, idx]) => {
    const bad = idx < 0 || idx >= values.length || values[idx] !== k;
    let cls = '';
    if (buggy && bad) cls = 'warn';
    else if (hiHashKey !== null && k === hiHashKey) cls = 'answer';
    else if (opt.hiTargetKey !== undefined && k === opt.hiTargetKey) cls = 'compare';
    return { v: `${fmtV(k)}→${idx}`, cls };
  });

  const cells2 = retCells.map(r => ({ v: r.text, cls: r.cls }));
  return [
    { label: '数组', cells: cells0, pointers: p0, boxes: [] },
    { label: '哈希表', cells: cells1, pointers: [], boxes: [] },
    { label: '返回值', cells: cells2, pointers: [], boxes: [] },
  ];
};

frames.push({
  rows: [
    { label: '数组', cells: [], pointers: [], boxes: [] },
    { label: '哈希表', cells: [], pointers: [], boxes: [] },
    { label: '返回值', cells: [], pointers: [], boxes: [] },
  ],
  lines: [5, 6, 7, 10],
  vars: { 操作数: ops.length, 随机种子: 20261231, 当前元素: 0 },
  caption: `空集合开始：values 紧凑数组按下标存元素，position 哈希表记「值 → 当前下标」`,
  title: '两个容器必须永远同步：数组第 i 格是 v 当且仅当 position[v] = i',
  text: '「数组」行从左到右下标 0、1、2…；「哈希表」行每格写成 k→idx（值 k 记在数组下标 idx）。插入 O(1) 靠哈希查重，删除 O(1) 靠末值补坑，随机抽取直接按下标在 0..size-1 里抽。',
});

for (let k = 0; k < ops.length; k++) {
  const cmd = ops[k][0], v = ops[k][1];
  ghost = null; movedIdx = -1; hiHashKey = null; hiVal = null;

  if (cmd === 'insert') {
    const dup = pos.has(v);
    refSet.add(v);
    if (dup) {
      detR.push(false);
      retCells.push({ text: 'false', cls: 'answer' });
      frames.push({
        rows: buildRows('ins', { hiTargetKey: v }),
        lines: [14, 15],
        vars: { 操作: `insert(${fmtV(v)})`, 结果: 'false（已存在）' },
        caption: `insert(${fmtV(v)})：position 里已经有它了，直接返回 false 不重复插入`,
        title: `重复插入 ${fmtV(v)}：查哈希发现已存在，返回 false`,
        text: `第 15 行 if (position.count(val)) return false; 保证每个值在紧凑数组里只占一格，这样 getRandom 按下标均匀抽才等价于按元素均匀抽。`,
      });
    } else {
      pos.set(v, values.length);
      values.push(v);
      hiHashKey = v; movedIdx = values.length - 1;
      detR.push(true);
      retCells.push({ text: 'true', cls: 'answer' });
      frames.push({
        rows: buildRows('ins', {}),
        lines: [15, 16, 17, 18],
        vars: { 操作: `insert(${fmtV(v)})`, 新下标: values.length - 1, 结果: 'true' },
        caption: `insert(${fmtV(v)})：position[${fmtV(v)}] = ${values.length - 1}，追加到数组末尾返回 true`,
        title: `新值 ${fmtV(v)} 放进数组下标 ${values.length - 1}，并登记哈希`,
        text: `第 16 行记录 position[val] = values.size()，第 17 行 values.push_back(val) 把值追加到数组尾部，两个容器同步多了一项（T 表示返回 true）。`,
      });
    }
  } else if (cmd === 'remove') {
    const inPos = pos.has(v);
    if (!inPos) {
      refSet.delete(v);
      detR.push(false);
      retCells.push({ text: 'false', cls: 'answer' });
      frames.push({
        rows: buildRows('remMiss', {}),
        lines: [21, 22, 23],
        vars: { 操作: `remove(${fmtV(v)})`, 结果: 'false（不存在）' },
        caption: `remove(${fmtV(v)})：position.find 没找到，返回 false`,
        title: `删除 ${fmtV(v)}：表里根本没有，返回 false`,
        text: `第 22 行 find 返回 end()，第 23 行返回 false，数组和哈希表都不动。`,
      });
      continue;
    }

    const index = pos.get(v);
    const last = values[values.length - 1];
    const oob = index < 0 || index >= values.length;
    frames.push({
      rows: buildRows('remFind', { hiTargetKey: v }),
      lines: [21, 22, 23, 24, 25],
      vars: { 待删值: fmtV(v), 'position 查到的下标 index': index, 当前末值last: fmtV(last), 数组长度: values.length },
      caption: `remove(${fmtV(v)})：查到旧记录 index = ${index}，当前数组末值 last = ${fmtV(last)}（下标 ${values.length - 1}）`,
      title: oob
        ? `危险：哈希表说 ${fmtV(v)} 在下标 ${index}，但数组长度只有 ${values.length}！`
        : `查到下标 index = ${index}，末值是 last = ${fmtV(last)}`,
      text: oob
        ? `因为前面搬动过元素却忘了更新 position，position[${fmtV(v)}] 还停在上一次的位置 ${index}（橙底高亮末格在最后，而真实要删的值位置见哈希表红格）。第 24 行拿到这个过期下标，马上第 26 行就要越界访问！`
        : `position.find(val) 找到下标 ${index}。为了 O(1) 删除不搬动后面一长串元素，下一步用数组最后一个元素 last = ${fmtV(last)} 去填这个坑（末值补坑）。`,
      tone: (oob || (buggy && index !== values.findIndex(x => x === v))) ? 'warn' : 'info',
    });

    // 第 26 行 values[index] = last
    const prevCellAtIdx = index < values.length ? values[index] : null;
    if (index < values.length) {
      values[index] = last;
    } else {
      ghost = { index, val: last };
    }
    refSet.delete(v);
    frames.push({
      rows: buildRows('remStore', {}),
      lines: [25, 26],
      vars: { 'values[index] = last': `${fmtV(index)} ← ${fmtV(last)}`, 是否越界写: oob ? '是（越出数组末尾）' : '否', 被覆盖格原值: prevCellAtIdx === null ? '(越界无有效格)' : fmtV(prevCellAtIdx) },
      caption: oob
        ? `第 26 行 values[${index}] = ${fmtV(last)}：下标 ${index} ≥ 数组长度 ${values.length}，发生越界写！`
        : `第 26 行 values[${index}] = ${fmtV(last)}：末值填进下标 ${index}`,
      title: oob ? `越界写入 values[${index}]（红底影子格即 C++ 未定义行为发生处）` : `把末值 ${fmtV(last)} 填到被删位置 ${index}`,
      text: oob
        ? `数组有效下标只有 0 ~ ${values.length - 1}，values[${index}] 已经超出末尾。图中在右端用红底影子格画出这次越界写（下标 ${index}）。紧接着 pop_back() 只会按原长度减 1 删掉末尾那一格，填坑动作因此落错了地方。`
        : `下标 ${index} 原来的元素被 last(${fmtV(last)}) 覆盖（黄底格）。注意现在 last 在数组里暂时出现了两次：新位置 ${index} 和末尾原位置，下一帧把末尾弹掉就只剩一份。`,
      tone: oob ? 'warn' : 'info',
    });

    // 第 27~29 行：更新 position[last]、pop_back、erase(found)
    values.pop();
    if (!buggy) pos.set(last, index);
    pos.delete(v);
    hiHashKey = buggy ? null : last;
    ghost = null;
    movedIdx = index < values.length ? index : -1;

    // 检查最终一致性（参考集合只需在删除时移除 v 本身，last 仍在集合里）
    let consistent = pos.size === values.length;
    if (consistent) {
      for (let i = 0; i < values.length; i++) if (pos.get(values[i]) !== i) { consistent = false; break; }
    }

    detR.push(true);
    retCells.push({ text: 'true', cls: 'answer' });
    frames.push({
      rows: buildRows('remEnd', {}),
      lines: buggy ? [28, 29] : [27, 28, 29],
      vars: {
        '数组 values': '[' + values.map(fmtV).join(', ') + ']',
        表与数组一致: consistent ? '是' : '否（错位）',
        操作: `remove(${fmtV(v)}) → true`,
      },
      caption: buggy
        ? `错法弹尾 + 删键 ${fmtV(v)}，但漏了第 27 行 position[last] = index（代码第 27 行空着）· 当前${consistent ? '碰巧一致' : '表与数组错位'}`
        : `修正 position[${fmtV(last)}] = ${index}，pop_back 弹掉末尾，erase 删掉键 ${fmtV(v)} · 两容器同步`,
      title: !buggy
        ? '同步修正搬动元素的哈希下标，再弹尾、删键，保持一一对应'
        : (consistent ? '错法这一步后碰巧暂时自洽（但前面若越界写仍是未定义行为）' : `错法删完留下了「错位现场」：哈希表记的地址和数组真实位置对不上`),
      text: !buggy
        ? `第 27 行 position[last] = index 把刚搬家的 ${fmtV(last)} 的新地址改掉（若删的就是末项本身，随后第 29 行 erase 会把这个临时写回的键一并删掉，依然正确）。第 28、29 行弹掉数组末尾重复项并删除键 ${fmtV(v)}。`
        : (consistent
          ? `这次删的元素要么本来就在末尾，要么后续操作还没踩到旧地址，暂时没出错。但删掉中间的 ${fmtV(v)} 且 last 与 v 不同时，position[${fmtV(last)}] 仍记着旧位置。`
          : `values 现在是 [${values.map(fmtV).join(', ')}]，但「哈希表」行里红格指向的下标已经不是这些值真正的位置了。继续做后面的插入/删除或 getRandom 就会删错、插错或抽到不该在集合里的数！`),
      tone: (!buggy || consistent) ? (buggy ? 'warn' : 'info') : 'warn',
    });
  } else if (cmd === 'getRandom') {
    const pickIdx = values.length ? Math.floor(nextRand() * values.length) : -1;
    const picked = pickIdx >= 0 ? values[pickIdx] : 0;
    const inRef = refSet.has(picked);
    movedIdx = pickIdx;
    retCells.push({ text: fmtV(picked), cls: inRef ? 'answer' : 'warn' });
    frames.push({
      rows: buildRows('rand', {}),
      lines: [33, 34, 35],
      vars: { 抽中下标: pickIdx, 抽中值: fmtV(picked), 在正确集合中: inRef ? '是' : '否（数组里残留了错误元素）' },
      caption: `getRandom() 在 0~${values.length - 1} 中均匀抽到 ${pickIdx}，返回 values[${pickIdx}] = ${fmtV(picked)}`,
      title: `按下标随机抽取：这次返回 ${fmtV(picked)}`,
      text: `第 34 行 uniform_int_distribution 在 [0, values.size()-1] 上取均匀下标，每个存活元素占一格所以概率相等（动画用固定种子 20261231 复现）。抽出的值${inRef ? '属于当前集合' : '不在正确集合里——因为前面删错了元素！'}。`,
      tone: inRef ? 'info' : 'warn',
    });
  }
}

const sortedVals = values.slice().sort((a, b) => a - b);
const refSorted = Array.from(refSet).sort((a, b) => a - b);
const ans = { r: detR, s: sortedVals };

// 独立的正解布尔返回序列（来自纯 Set 模拟）
const refR = [];
{
  const s2 = new Set();
  for (const op of ops) {
    if (op[0] === 'insert') {
      if (s2.has(op[1])) refR.push(false); else { s2.add(op[1]); refR.push(true); }
    } else if (op[0] === 'remove') {
      if (!s2.has(op[1])) refR.push(false); else { s2.delete(op[1]); refR.push(true); }
    }
  }
}
const boolSame = detR.length === refR.length && detR.every((x, i) => x === refR[i]);
const setSame = sortedVals.length === refSorted.length && sortedVals.every((v, i) => v === refSorted[i]);
const allGood = boolSame && setSame;

frames.push({
  rows: buildRows('final', {}),
  lines: [33, 35],
  vars: { insert_remove返回: JSON.stringify(detR), 最终剩余集合: '[' + sortedVals.map(fmtV).join(', ') + ']', 正确剩余集合: '[' + refSorted.map(fmtV).join(', ') + ']' },
  caption: `操作结束：剩余元素集合 [${sortedVals.map(fmtV).join(', ')}]，最终数组内容即集合状态 · 答案JSON：${JSON.stringify(ans)}`,
  title: !buggy
    ? `正解最终集合 [${refSorted.map(fmtV).join(', ')}] 与独立 Set 完全一致`
    : (allGood ? '这组操作错法最终集合碰巧与正解一致' : `错法剩余集合变成 [${sortedVals.map(fmtV).join(', ')}]，正确应为 [${refSorted.map(fmtV).join(', ')}]`),
  text: !buggy
    ? '每次删除都同时修正了末值的哈希下标，所以数组和 position 表始终保持 position[values[i]] == i 的不变量，getRandom 也只在真实存活元素中均匀抽样。'
    : (allGood
      ? '这组序列里位置表虽然一度错位，但最终剩下的元素恰好还是正确那批；换成「加 5、7、9 后删 5 再删 9」或「加 1、2 删 1 再加 1 删 2」就能看到剩余集合直接变错。'
      : '漏写 position[last] = index 让搬动后的元素在哈希表里仍挂着旧门牌号，后续删除按旧门牌号改格、pop_back 删尾，最后留下的元素就错了（答案 JSON 中的 r 为 insert/remove 布尔序列，s 为最终剩余值排序）。'),
  tone: !buggy ? 'success' : (allGood ? 'info' : 'warn'),
});

return frames;
"""

PARSE_JS = r"""
const raw = text.trim();
if (!raw) throw new Error('请输入操作序列，如 insert 8, insert 3, insert 5, remove 3');
let parts;
if (/[,，;；\n]/.test(raw)) {
  parts = raw.split(/[,，;；\n]+/).map(s => s.trim()).filter(Boolean);
} else {
  const toks = raw.split(/\s+/).filter(Boolean);
  parts = [];
  for (let i = 0; i < toks.length;) {
    const c = toks[i].toLowerCase();
    if (c === 'getrandom') { parts.push('getRandom'); i++; }
    else if (c === 'insert' || c === 'remove') {
      if (i + 1 >= toks.length) throw new Error(`${toks[i]} 后需要一个整数`);
      parts.push(`${c} ${toks[i + 1]}`); i += 2;
    } else throw new Error(`不认识的操作 "${toks[i]}"（支持 insert/remove/getRandom）`);
  }
}
if (parts.length < 1 || parts.length > 12) throw new Error('操作次数需在 1~12 次之间');
const ops = [];
// 同时校验正解集合和错法数组在 getRandom 时都非空
const refSet = new Set();
const bugVals = [], bugPos = new Map();
for (const p of parts) {
  const m = p.match(/^(insert|remove|getRandom)(?:\s+([+-]?\d+))?$/i);
  if (!m) throw new Error(`无法解析 "${p}"，格式如 insert 8、remove 3 或 getRandom（多条用逗号分隔）`);
  const cmd = m[1].toLowerCase() === 'getrandom' ? 'getRandom' : m[1].toLowerCase();
  if (cmd === 'getRandom') {
    if (m[2] !== undefined) throw new Error('getRandom 不带参数');
    if (refSet.size === 0 || bugVals.length === 0) throw new Error('getRandom 时集合必须非空（题面约定只在非空时抽取）');
    ops.push(['getRandom']);
  } else {
    if (m[2] === undefined) throw new Error(`${cmd} 后面必须跟一个整数`);
    const v = Number(m[2]);
    if (!Number.isInteger(v) || v < -2147483648 || v > 2147483647) throw new Error(`数值 ${m[2]} 超出 32 位整数范围`);
    ops.push([cmd, v]);
    if (cmd === 'insert') {
      if (!refSet.has(v)) {
        refSet.add(v);
        bugPos.set(v, bugVals.length); bugVals.push(v);
      }
    } else {
      if (refSet.has(v)) {
        refSet.delete(v);
        const idx = bugPos.get(v);
        const last = bugVals[bugVals.length - 1];
        if (idx < bugVals.length) bugVals[idx] = last;
        bugVals.pop();
        bugPos.delete(v);
      }
    }
  }
}
return ops;
"""

SPEC = {
    "id": "380",
    "title": "力扣 380 O(1) 插入删除随机元素（紧凑数组 + 位置哈希表）",
    "modes": [
        {"key": "main", "label": "与提交版一致：补坑后同步 position[last] = index", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只覆盖 values[index]，忘记更新 position[last]", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选操作序列：",
    "custom_placeholder": "如 insert 8, insert 3, insert 5, remove 3, remove 5, getRandom（最多 12 步）",
    "cases": [
        {"label": "笔记例 8,3,5 删 3 再删 5（错法删 5 越界写）", "input": [["insert",8],["insert",3],["insert",5],["remove",3],["remove",5],["getRandom"]], "customText": "insert 8, insert 3, insert 5, remove 3, remove 5, getRandom"},
        {"label": "加 5,7,9 删 5 再删 9（正剩 [7] 错剩 [9]）", "input": [["insert",5],["insert",7],["insert",9],["remove",5],["remove",9],["getRandom"]], "customText": "insert 5, insert 7, insert 9, remove 5, remove 9, getRandom"},
        {"label": "加 1,2 删 1 加 1 再删 2（正剩 [1] 错剩 [2]）", "input": [["insert",1],["insert",2],["remove",1],["insert",1],["remove",2]], "customText": "insert 1, insert 2, remove 1, insert 1, remove 2"},
        {"label": "删末项再重插（正 T,T,F,T,F 错碰巧同）", "input": [["insert",4],["remove",4],["remove",4],["insert",4],["insert",4]], "customText": "insert 4, remove 4, remove 4, insert 4, insert 4"},
        {"label": "int 极值与 0 共存后抽一个（均来自三者）", "input": [["insert",-2147483648],["insert",0],["insert",2147483647],["getRandom"]], "customText": "insert -2147483648, insert 0, insert 2147483647, getRandom"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
