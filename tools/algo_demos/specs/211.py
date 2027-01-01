# -*- coding: utf-8 -*-
"""力扣 211 —— 动画 spec（第 21 组：添加与搜索单词 / 带通配符的前缀树回溯）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/211.hpp").read_text(encoding="utf-8").strip()
# 错法：点号时一看到第一个非空孩子就 return，不再试后面的孩子（用 7 行替换 18–21 行的 4 行，另补 3 行等价行保持总行数不变）
# 直接用紧凑同行数写法：替换第 18–21 行（4 行）为 4 行，其余行完全不动
_old_lines = CODE_MAIN.splitlines()
_new_block = [
    "        for (int next : nodes[current].child) {",
    "            if (next != 0) return match(next, word, index + 1); // 错法：只试第一个非空孩子",
    "        }",
    "        return false;",
]
assert len(_new_block) == 4
assert _old_lines[17] == "        for (int next : nodes[current].child) {"
CODE_BUGGY = "\n".join(_old_lines[:17] + _new_block + _old_lines[21:])
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底节点：当前 match(current, index) 所在节点；徽章标当前模式下标"},
    {"type": "fill", "color": "blue", "text": "蓝底节点 / 蓝粗边：当前递归栈（尚未返回）走过的匹配路径"},
    {"type": "fill", "color": "green", "text": "绿框节点：ends=true（完整单词结尾）或本次匹配成功的路径"},
    {"type": "fill", "color": "rose", "text": "红框节点 / 红虚边：刚返回 false 的死路分支（失败不影响兄弟分支继续尝试）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底节点：当前 match 所在节点"},
    {"type": "fill", "color": "rose", "text": "红底 / 红虚框：错法在点号处「只试第一个非空孩子」提前 return 掉、没机会被试的兄弟分支"},
    {"type": "fill", "color": "green", "text": "绿框节点：ends=true（完整单词结尾）或成功路径"},
]

PARSE_JS = r"""
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入操作序列，如 add car, add dog, search .og, search c.');
const parts = raw.split(/[,，;；\n]+/).map(s => s.trim()).filter(Boolean);
const ops = [];
for (const p of parts) {
  const m = p.match(/^(addWord|add|search|find)\s+([a-z.]+)$/i);
  if (!m) throw new Error(`无法解析操作 "${p}"，请写成 add 单词 或 search 模式`);
  const cmd = /^(addWord|add)$/i.test(m[1]) ? 'add' : 'search';
  const w = m[2];
  if (!/^[a-z]+$/.test(w) && !(cmd === 'search' && /^[a-z.]+$/.test(w))) {
    throw new Error(cmd === 'add' ? `add 的单词 "${w}" 只能含小写字母` : `search 的模式 "${w}" 只能含小写字母或点号 .`);
  }
  if (w.length < 1 || w.length > 6) throw new Error(`单词/模式 "${w}" 长度需为 1~6（演示规模上限）`);
  ops.push([cmd, w]);
}
if (!ops.length || ops.length > 12) throw new Error('操作条数需为 1~12 条');
// 控制点号组合爆炸：所有 search 中点号总数 <= 10 且单条模式点号 <= 3
let dotTotal = 0;
for (const [c, w] of ops) {
  if (c === 'search') {
    const d = (w.match(/\./g) || []).length;
    if (d > 3) throw new Error(`模式 "${w}" 的点号太多（每条最多 3 个点号）`);
    dotTotal += d;
  }
}
if (dotTotal > 8) throw new Error('点号总数过多（最多 8 个），动画分支会太密');
return ops;
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const ops = input.map(op => op.slice());
const child = [new Array(26).fill(0)];
const ends = [false];
const parentOf = {}, parentCh = {};
const addedWords = new Set();
const colIdx = ch => ch.charCodeAt(0) - 97;
const colName = c => String.fromCharCode(97 + c);

function prefixOf(id) {
  if (id === 0) return '';
  let cur = id, s = '';
  while (cur !== 0 && parentOf[cur] !== undefined) { s = parentCh[cur] + s; cur = parentOf[cur]; }
  return s;
}

const makeGraph = (opts = {}) => {
  const sub = [];
  (function collect(u) { sub.push(u); for (let s = 0; s < 26; s++) if (child[u][s] !== 0) collect(child[u][s]); })(0);
  let leafX = 0;
  const xOf = {}, yOf = {};
  (function layout(u, depth) {
    let hasKid = false, sum = 0, cnt = 0;
    for (let s = 0; s < 26; s++) {
      const v = child[u][s];
      if (v !== 0) { hasKid = true; layout(v, depth + 1); sum += xOf[v]; cnt++; }
    }
    xOf[u] = hasKid ? sum / cnt : leafX++;
    yOf[u] = depth;
  })(0, 0);
  const nLeaves = Math.max(1, leafX);
  const gapX = nLeaves <= 6 ? 108 : (nLeaves <= 9 ? 90 : 76);
  const gapY = 94;
  let minX = Infinity, maxX = -Infinity, maxDepth = 0;
  sub.forEach(u => { minX = Math.min(minX, xOf[u]); maxX = Math.max(maxX, xOf[u]); maxDepth = Math.max(maxDepth, yOf[u]); });
  const W = Math.max(460, (maxX - minX) * gapX + 140);
  const H = (maxDepth + 1) * gapY + 50;
  const pos = {};
  sub.forEach(u => { pos[u] = { x: 70 + (xOf[u] - minX) * gapX, y: 58 + yOf[u] * gapY }; });

  const toSet = v => (v instanceof Set ? v : new Set(v || []));
  const stackSet = toSet(opts.stack);
  const failSet = toSet(opts.failSet);
  const prunedSet = toSet(opts.prunedSet); // 错法跳过没试的孩子
  const deadEdge = opts.deadEdge || null;        // 'u->v' 刚失败返回的子分支边
  const goodSet = toSet(opts.goodSet);     // 成功路径
  const curId = opts.curId !== undefined ? opts.curId : -1;

  const nodes = sub.map(u => {
    const pref = prefixOf(u);
    let label = u === 0 ? '根' : (pref.length <= 5 ? pref : '…' + pref.slice(-4));
    let cls = '';
    if (ends[u]) cls = 'answer';
    if (stackSet.has(u)) cls = 'active';
    if (failSet.has(u)) cls = 'dim';
    if (prunedSet.has(u)) cls = 'warn';
    if (goodSet.has(u)) cls = 'answer';
    if (u === curId) cls = opts.curCls || 'compare';
    if (opts.failHere === u) cls = 'warn';
    const badges = [];
    if (u === curId && opts.badgeText) badges.push({ text: opts.badgeText, color: opts.badgeColor || 'orange' });
    else if (prunedSet.has(u)) badges.push({ text: '未试', color: 'rose' });
    else if (failHereMatch(u, opts)) badges.push({ text: opts.failBadge || 'false', color: 'rose' });
    return { id: 'n' + u, x: Math.round(pos[u].x), y: pos[u].y, w: 64, h: 40, label, sub: `id ${u}${ends[u] ? '·尾' : ''}`, fontSize: 13, cls, badges };
  });

  const edges = [];
  for (let u = 0; u < child.length; u++) {
    for (let s = 0; s < 26; s++) {
      const v = child[u][s];
      if (!v) continue;
      const key = u + '->' + v;
      const onStack = stackSet.has(u) && stackSet.has(v);
      const onGood = goodSet.has(u) && goodSet.has(v);
      const isFailEdge = deadEdge === key;
      const isPrunedEdge = prunedSet.has(v);
      let color = 'slate', width = 1.2, dashed = false;
      if (onStack) { color = 'blue'; width = 2.4; }
      if (onGood) { color = 'green'; width = 2.6; }
      if (isFailEdge) { color = 'rose'; width = 2; dashed = true; }
      if (isPrunedEdge) { color = 'rose'; width = 1.5; dashed = true; }
      edges.push({
        from: 'n' + u, to: 'n' + v, color, width, dashed,
        fromPort: 'bottom', toPort: 'top',
        label: (v === curId || isPrunedEdge) ? '' : colName(s)
      });
    }
  }
  return { width: Math.round(W), height: Math.round(H), nodes, edges };
};

function failHereMatch(u, opts) { return opts.failHere === u; }

const frames = [];
const retCells = [], opCells = [];
const opRow = () => ({
  label: '操作',
  cells: opCells.length ? opCells.map(s => ({ v: s, text: s, cls: '' })) : [{ v: '尚未执行', cls: 'placeholder' }],
  pointers: [], boxes: []
});
const retRow = () => ({
  label: '返回值',
  cells: retCells.length ? retCells.map(c => ({ v: c.v, text: c.text, cls: c.cls })) : [{ v: '暂无查询', cls: 'placeholder' }],
  pointers: [], boxes: []
});
const pushRet = (cmd, pat, val, refVal) => {
  const wrong = buggy && val !== refVal;
  retCells.push({ v: String(val), text: String(val), cls: wrong ? 'warn' : (val ? 'answer' : 'dim') });
  opCells.push(`${cmd === 'add' ? '加' : '查'}:${pat}`);
  return wrong;
};

// 参考解：在 addedWords 上直接暴力匹配 '.'（一个点恰换一个字母）
const refMatch = (pat) => {
  for (const w of addedWords) {
    if (w.length !== pat.length) continue;
    let ok = true;
    for (let i = 0; i < pat.length; i++) if (pat[i] !== '.' && pat[i] !== w[i]) { ok = false; break; }
    if (ok) return true;
  }
  return false;
};

frames.push({
  graph: makeGraph({}),
  rows: [opRow(), retRow()],
  lines: [25],
  vars: { 节点数: child.length, 已加单词: addedWords.size || 0, 操作数: ops.length },
  caption: `WordDictionary() 建好 0 号根节点；接下来执行 ${ops.length} 条 add / search 操作`,
  title: '带通配点号 . 的词典：插入仍走普通前缀树，查找遇点号分多叉',
  text: '普通字母只对应 26 格里的一个槽位（一条边）；遇到点号 `.` 时要依次试所有非空孩子，每试一个孩子模式下标也只加 1（`.` 恰好替代 1 个字母，不能替代 0 个或多个）。只要有一条分支走到 `ends=true` 就立刻返回 true。',
  tone: 'info'
});

function doAdd(word) {
  let current = 0;
  const path = [0];
  const newNodes = new Set();
  for (let k = 0; k < word.length; k++) {
    const ch = word[k], slot = colIdx(ch);
    const existed = child[current][slot] !== 0;
    let next;
    if (!existed) {
      next = child.length;
      child.push(new Array(26).fill(0));
      ends.push(false);
      child[current][slot] = next;
      parentOf[next] = current;
      parentCh[next] = ch;
      newNodes.add(next);
    } else {
      next = child[current][slot];
    }
    current = next;
    path.push(current);
    frames.push({
      graph: makeGraph({ stack: path, badgeText: '' , hl: current }),
      rows: [opRow(), retRow()],
      lines: existed ? [35] : [31, 32, 33, 35],
      vars: { 单词: `"${word}"`, 字母: `'${ch}'`, 节点: current, 是否新建: String(!existed) },
      caption: `addWord("${word}")：处理 '${ch}' → ${existed ? '复用' : '新建'} ${next} 号节点`,
      title: `addWord("${word}")：${existed ? '复用前缀边' : '缺边建新节点'}走到 ${next} 号`,
      text: existed ? `'${ch}' 边已存在（通向 ${next} 号），直接复用，不新建节点。` : `'${ch}' 槽原本为空，新建 ${next} 号节点并把编号写回父节点的 child[${slot}]。`,
      tone: 'info'
    });
    // 标记当前帧当前节点橙底
    frames[frames.length - 1].graph = makeGraph({ stack: path.slice(0, -1), curId: current, badgeText: `第${k + 1}字`, curCls: newNodes.has(current) ? 'answer' : 'compare' });
  }
  ends[current] = true;
  addedWords.add(word);
  opCells.push(`加:${word}`);
  frames.push({
    graph: makeGraph({ stack: [], goodSet: new Set(path), curId: current, badgeText: 'ends=true', badgeColor: 'green', curCls: 'answer' }),
    rows: [opRow(), retRow()],
    lines: [37],
    vars: { 单词: `"${word}"`, 词尾节点: current, 当前词数: addedWords.size },
    caption: `addWord("${word}") 完成：nodes[${current}].ends = true`,
    title: `完整词 "${word}" 入库：${current} 号 ends 标为 true`,
    text: `树上一共有 ${addedWords.size} 个不同完整单词。查找时会检查 ` + '`ends`' + `，所以只走到中间节点并不算匹配完整词。`,
    tone: 'success'
  });
}

// 递归 match，返回 { val, okPath: [...节点id] }
function matchRec(cur, pat, idx, stack) {
  const callLabel = `match(${cur}, ${idx})`;
  // 1. 模式用完：看 ends
  if (idx === pat.length) {
    const val = ends[cur];
    frames.push({
      graph: makeGraph({ stack: stack.concat([cur]).filter((v, i, a) => a.indexOf(v) === i), failHere: val ? undefined : cur, failBadge: 'ends=F', curId: val ? cur : undefined, badgeText: val ? 'ends=T' : '', curCls: 'answer' }),
      rows: [opRow(), retRow()],
      line: 12,
      vars: { 调用: callLabel, 模式剩余: 0, 节点ends: String(ends[cur]), 子返回: String(val) },
      caption: `${callLabel}：index==word.size()（${idx}==${pat.length}），返回 nodes[${cur}].ends = ${val}`,
      title: `模式字符用完，检查 ${cur} 号是不是完整词尾：ends=${val}`,
      text: val
        ? `当前位置恰好是某个已加单词的结尾，这条分支匹配成功！`
        : `${cur} 号节点只是某个更长单词的前缀，ends=false。点号不能「少配一个字母」，所以返回 false。`,
      tone: val ? 'success' : 'info'
    });
    return { val, okPath: val ? stack.concat([cur]) : null };
  }

  const letter = pat[idx];
  // 2. 普通字母：只沿一条边
  if (letter !== '.') {
    const next = child[cur][colIdx(letter)];
    if (next === 0) {
      frames.push({
        graph: makeGraph({ stack, curId: cur, failHere: cur, failBadge: '缺边F', curCls: 'warn' }),
        rows: [opRow(), retRow()],
        lines: [15, 16],
        vars: { 调用: callLabel, 字母: `'${letter}'`, next: 0, 子返回: 'false' },
        caption: `${callLabel}：字母 '${letter}' 在 ${cur} 号没有边（next=0），短路返回 false`,
        title: `${callLabel}：固定字母 '${letter}' 缺边，直接失败（不进子递归）`,
        text: `第 15 行 next = child[${colIdx(letter)}] = 0，第 16 行 \`next != 0 && match(...)\` 左边不成立短路返回 false，根本不会调用下一层 match。`,
        tone: 'info'
      });
      return { val: false, okPath: null };
    }
    // 有边：递归子调用
    const sub = matchRec(next, pat, idx + 1, stack.concat([cur]));
    if (sub.val) {
      return { val: true, okPath: sub.okPath }; // 成功路径由上层统一在成功帧展示
    }
    frames.push({
      graph: makeGraph({ stack, deadEdge: cur + '->' + next, failHere: cur, failBadge: 'false', curId: cur, curCls: 'compare' }),
      rows: [opRow(), retRow()],
      line: 16,
      vars: { 调用: callLabel, 下一节点: next, 子调用结果: 'false', 本层返回: 'false' },
      caption: `${callLabel}：沿 '${letter}' 到 ${next} 号的子调用返回 false，本层也返回 false`,
      title: `${callLabel}：唯一边 '${letter}' 的子分支失败 → 本层 false`,
      text: `普通字母没有选择余地：唯一的孩子 ${next} 号没能匹配完剩余模式，所以本层第 16 行返回 false，交回上一层继续处理。`,
      tone: 'info'
    });
    return { val: false, okPath: null };
  }

  // 3. 点号 '.'：按 child 数组顺序（字母 a→z 顺序）遍历非空孩子
  const kids = [];
  for (let s = 0; s < 26; s++) if (child[cur][s] !== 0) kids.push({ slot: s, ch: colName(s), next: child[cur][s] });
  if (!kids.length) {
    frames.push({
      graph: makeGraph({ stack, curId: cur, failHere: cur, failBadge: '无孩子', curCls: 'warn' }),
      rows: [opRow(), retRow()],
      lines: [18, 21],
      vars: { 调用: callLabel, 非空孩子数: 0, 本层返回: 'false' },
      caption: `${callLabel}：遇到 '.' 但 ${cur} 号没有任何非空孩子，循环空转后返回 false`,
      title: `点号也无路可走：${cur} 号是叶子，没有孩子可代`,
      text: '点号必须恰好替代一个字母，所以节点必须有一个现存孩子。第 18 行 for 循环没有可遍历的非零项，执行第 21 行 return false。',
      tone: 'info'
    });
    return { val: false, okPath: null };
  }

  frames.push({
    graph: makeGraph({ stack, curId: cur, badgeText: `点·试${kids.length}孩`, badgeColor: 'blue' }),
    rows: [opRow(), retRow()],
    lines: [18, 19],
    vars: { 调用: callLabel, 模式下标: idx, 非空孩子: kids.map(k => `${k.ch}→${k.next}`).join(', '), 点号含义: '每个点恰好替1个字母' },
    caption: `${callLabel} 遇到点号 '.'：按 a→z 槽位顺序依次试 ${kids.length} 个孩子（${kids.map(k => k.ch).join('、')}）`,
    title: `点号分叉：在 ${cur} 号依次尝试孩子 ${kids.map(k => k.next).join('、')}`,
    text: buggy
      ? '错法在循环里写成 `if (next != 0) return match(...);`：只看第一个非空孩子就直接把结果返回了！如果第一个孩子失败，后面的孩子连试的机会都没有。'
      : '正解第 19 行写成 `if (next != 0 && match(...)) return true;`：只有当孩子非空**并且**它的子递归成功时才 return true；子递归失败则继续循环试下一个孩子。',
    tone: buggy ? 'warn' : 'info'
  });

  const failedKids = [];
  for (let ki = 0; ki < kids.length; ki++) {
    const k = kids[ki];
    const sub = matchRec(k.next, pat, idx + 1, stack.concat([cur]));
    if (sub.val) {
      const untried = buggy ? kids.slice(ki + 1).map(x => x.next) : [];
      if (buggy && untried.length) {
        // 错法如果第一个就成功，不会漏；此处正常不会走到（因为 buggy 第一次循环就会 return）
      }
      return { val: true, okPath: stack.concat([cur], sub.okPath || []) };
    }
    failedKids.push(k.next);
    // buggy：第一次失败就直接 return false，后面所有非空孩子标为「未试」
    if (buggy) {
      const untried = kids.slice(ki + 1).map(x => x.next);
      frames.push({
        graph: makeGraph({ stack, prunedSet: untried, deadEdge: cur + '->' + k.next, curId: cur, curCls: 'warn', badgeText: '错法return' , badgeColor: 'rose' }),
        rows: [opRow(), retRow()],
        line: 19,
        vars: { 调用: callLabel, 第一个试的孩子: `${k.ch}→${k.next}`, 子返回: 'false', 错法动作: untried.length ? `直接 return false，不再试 ${untried.map(u => 'id' + u).join('/')}（字母 ${kids.slice(ki + 1).map(x => x.ch).join('、')}）` : '直接 return false' },
        caption: `错法第 19 行：第一个非空孩子 ${k.next} 返回 false，立刻执行 return match(...) 把 false 交上去${untried.length ? '，后面的孩子根本没试！' : '（本节点后面也没有其他孩子了）'}`,
        title: untried.length ? `错法漏试兄弟分支：${untried.map(u => `'${prefixOf(u)}'`).join('、')} 根本没被尝试` : `本例只有 1 个孩子，错法与正解此处行为相同`,
        text: untried.length
          ? `点号本来允许选 ${kids.map(x => `'${x.ch}'`).join('、')} 中任何一个字母，但错法把循环里的判断写成「非空就 return match(...)」，第一次子调用失败就把 false 直接返回了。请观察标「未试」红虚框的孩子子树。`
          : '本节点只有这一个非空孩子，因此错法与正解在这一步都会返回 false（如果全局出错，说明上层别处还有分叉点被错法截断）。',
        tone: untried.length ? 'warn' : 'info'
      });
      return { val: false, okPath: null };
    }
  }

  frames.push({
    graph: makeGraph({ stack, curId: cur, curCls: 'dim', badgeText: '全失败', badgeColor: 'slate' }),
    rows: [opRow(), retRow()],
    line: 21,
    vars: { 调用: callLabel, 试过的孩子: failedKids.join(', '), 本层返回: 'false' },
    caption: `${callLabel}：所有非空孩子（${failedKids.join(', ')}）的子调用都返回 false，走到第 21 行 return false`,
    title: `正解点号分支全部试完：确实没有匹配，返回 false`,
    text: `正解只有在所有非空孩子都试过且全部失败后才执行第 21 行 return false。父调用收到 false 后可以继续试它自己的其他兄弟分支。`,
    tone: 'info'
  });
  return { val: false, okPath: null };
}

for (const [cmd, w] of ops) {
  if (cmd === 'add') {
    doAdd(w);
  } else {
    const refVal = refMatch(w);
    const r = matchRec(0, w, 0, [0]);
    const val = r.val;
    const wrong = pushRet('search', w, val, refVal);
    const goodSet = new Set(r.okPath || []);
    frames.push({
      graph: makeGraph({ stack: [], goodSet, curId: goodSet.length ? goodSet[goodSet.length - 1] : 0, curCls: wrong ? 'warn' : (val ? 'answer' : 'dim'), badgeText: wrong ? '误报' : `返回${val}`, badgeColor: wrong ? 'rose' : (val ? 'green' : 'slate') }),
      rows: [opRow(), retRow()],
      line: 39,
      vars: { 模式: `"${w}"`, search返回: String(val), 正确结果: String(refVal), 匹配词: val && r.okPath ? `"${prefixOf(r.okPath[r.okPath.length - 1])}"` : '无' },
      caption: `search("${w}") 返回 ${val}（正确答案 ${refVal}）${wrong ? ' —— 错法漏掉了合法匹配！' : ''}`,
      title: wrong ? `错法 search("${w}") 漏报：正确应为 true，错法给出 false` : `search("${w}") = ${val}`,
      text: wrong
        ? `错法因为点号处只试第一个非空孩子，提前返回 false，漏掉了后面真正成立的匹配分支。词典里实际存在能匹配的模式单词，暴力参考解返回 ${refVal}。`
        : (val
          ? `找到一条从根到词尾的匹配路线（绿边），单词 "${w}" 的每个点号都只替代了一个字母。`
          : `所有分支都没能走到完整词尾，词典里没有能匹配 "${w}" 的等长完整单词。`),
      tone: wrong ? 'warn' : (val ? 'success' : 'info')
    });
  }
}

const finalReturns = retCells.map(c => c.v === 'true');
const refReturns = [];
const refSet2 = new Set();
for (const [cmd, w] of ops) {
  if (cmd === 'add') refSet2.add(w);
  else {
    let f = false;
    for (const x of refSet2) {
      if (x.length === w.length && x.split('').every((ch, i) => w[i] === '.' || w[i] === ch)) { f = true; break; }
    }
    refReturns.push(f);
  }
}
const allSame = finalReturns.length === refReturns.length && finalReturns.every((v, i) => v === refReturns[i]);

frames.push({
  graph: makeGraph({}),
  rows: [opRow(), retRow()],
  lines: [39],
  vars: { 节点数: child.length, 已加单词数: addedWords.size, 返回序列: JSON.stringify(finalReturns), 正确序列: JSON.stringify(refReturns) },
  caption: `全部操作完成，search 返回序列 ${JSON.stringify(finalReturns)} · 答案JSON：` + JSON.stringify(finalReturns),
  title: !buggy ? `正解 search 序列 ${JSON.stringify(finalReturns)} 完全正确` : (allSame ? `错法这组操作碰巧全对：${JSON.stringify(finalReturns)}` : `错法 search 序列 ${JSON.stringify(finalReturns)} 出错（正确为 ${JSON.stringify(refReturns)}）`),
  text: !buggy
    ? '固定字母用一条边剪枝，点号把每个现存孩子都试一遍且只前进一位，索引通过传值传给子调用所以回溯时不需要 index--。'
    : (allSame ? '这组操作里，每个点号的第一个非空孩子恰好都能成功（或根本没有其他能成功的孩子），所以错法没暴露漏分支的毛病。试试「错法典型」预设。' : '错法在点号处一看到非空孩子就 return match(...)，一旦第一个孩子匹配失败就放弃了后面所有可能成功的孩子。'),
  tone: !buggy ? 'success' : (allSame ? 'info' : 'warn')
});
return frames;
"""

SPEC = {
    "id": "211",
    "title": "力扣 211 添加与搜索单词（前缀树上的回溯：普通字母走单线，点号依次试所有非空孩子）",
    "modes": [
        {"key": "main", "label": "与提交版一致：点号在循环中试完全部非空孩子才返回 false", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：点号处遇到第一个非空孩子就 return match(...)", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选操作序列：",
    "custom_placeholder": "如 add car, add dog, search .og, search c.（点号最多 8 个，最多 12 步）",
    "cases": [
        {"label": "官方 bad/dad/mad（正 [false,true,true,true] / 错碰巧同）", "input": [
            ["add", "bad"], ["add", "dad"], ["add", "mad"], ["search", "pad"], ["search", "bad"], ["search", ".ad"], ["search", "b.."]
        ], "customText": "add bad, add dad, add mad, search pad, search bad, search .ad, search b.."},
        {"label": "错法典型 car/dog 查 .og（正 [true,false,true] / 错 [false,false,true]）", "input": [
            ["add", "car"], ["add", "dog"], ["search", ".og"], ["search", "c."], ["search", "ca."]
        ], "customText": "add car, add dog, search .og, search c., search ca."},
        {"label": "双点号前缀非词（正 [true] / 错 [false]）", "input": [
            ["add", "abc"], ["add", "de"], ["search", ".."]
        ], "customText": "add abc, add de, search .."},
        {"label": "点号不能代表0或2字母（正 [false,false,false] / 错碰巧同）", "input": [
            ["add", "car"], ["add", "dog"], ["search", "c."], ["search", "c..s"], ["search", "c..."]
        ], "customText": "add car, add dog, search c., search c..s, search c..."},
        {"label": "点号恰好配一字（正 [true,true,false] / 错碰巧同）", "input": [
            ["add", "aa"], ["add", "ab"], ["search", "a."], ["search", ".b"], ["search", "b."]
        ], "customText": "add aa, add ab, search a., search .b, search b."},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
