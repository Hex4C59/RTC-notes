from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/97.hpp").read_text(encoding="utf-8").strip()

# 笔记错法：两叠顶部都符合时贪心固定优先第一叠（写成与提交版同为 21 行的对照类）
CODE_BUGGY = "\n".join([
    "#include <string>",
    "",
    "// 错法对照：两叠顶部都能匹配时固定先拿 s1（贪心，不保留分支）",
    "class Solution {",
    "public:",
    "    bool isInterleave(std::string s1, std::string s2, std::string s3) {",
    "        if (s1.size() + s2.size() != s3.size()) return false;",
    "        std::size_t i = 0, j = 0;",
    "        for (char target : s3) {",
    "            if (i < s1.size() && s1[i] == target) {",
    "                ++i; // 错法：只要 s1 顶部匹配就固定先消耗 s1",
    "            } else if (j < s2.size() && s2[j] == target) {",
    "                ++j;",
    "            } else {",
    "                return false;",
    "            }",
    "        }",
    "        return i == s1.size() && j == s2.size();",
    "    }",
    "};",
    "// 与提交版保持 21 行，仅作错法代码展示",
])
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前要拼接的目标字符 s3[row+col−1]"},
    {"type": "fill", "color": "green", "text": "绿底格：possible[col] 为 true（该前缀组合可达）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：可达且来源字母匹配（fromFirst / fromSecond 候选）"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：贪心当前要匹配的目标字符"},
    {"type": "fill", "color": "rose", "text": "错法贪心：s1 顶部匹配就固定消耗 s1，消耗掉的卡不能撤回"},
    {"type": "fill", "color": "green", "text": "绿底格：当前指针 i（s1 消耗位置）或 j（s2 消耗位置）"},
]

GENERATOR_JS = r"""
const s1 = String(input.a), s2 = String(input.b), s3 = String(input.c);
const buggy = modeKey === 'buggy';
const n1 = s1.length, n2 = s2.length, n3 = s3.length;
const frames = [];

// 独立参考解：BFS 可达状态集合 (i, j)
const seen = new Set(['0,0']);
const q = [[0, 0]];
while (q.length) {
  const [i, j] = q.shift();
  if (i === n1 && j === n2) break;
  if (i < n1 && s1[i] === s3[i + j] && !seen.has((i + 1) + ',' + j)) { seen.add((i + 1) + ',' + j); q.push([i + 1, j]); }
  if (j < n2 && s2[j] === s3[i + j] && !seen.has(i + ',' + (j + 1))) { seen.add(i + ',' + (j + 1)); q.push([i, j + 1]); }
}
const refAns = n1 + n2 === n3 && seen.has(n1 + ',' + n2);

const lenMismatch = n1 + n2 !== n3;

if (buggy) {
  let i = 0, j = 0;
  pushF_Greedy(null, 0, 0, false);
  if (lenMismatch) {
    // 长度不符直接返回
  } else {
    for (let k = 0; k < n3; k++) {
      const target = s3[k];
      const m1 = i < n1 && s1[i] === target;
      const m2 = j < n2 && s2[j] === target;
      let branch = '';
      if (m1) { i++; branch = `s1[${i - 1}]='${target}' 匹配 → 固定先拿第一叠 ++i（i=${i}）`; }
      else if (m2) { j++; branch = `s1 顶部不匹配，改拿第二叠 ++j（j=${j}）`; }
      else {
        pushF_Greedy(target, i, j, true, `目标第 ${k} 个字符 '${target}' 两边顶部都配不上！i=${i}, j=${j}，贪心提前 return false`, 'else', k);
        break;
      }
      pushF_Greedy(target, i, j, false, branch + (m1 && m2 ? '（⚠️ 注意：刚才两叠顶部其实都能匹配这个字符，贪心却直接放弃了选 s2 的分支！）' : ''), m1 ? 'take1' : 'take2', k, m1 && m2);
      if (i > n1 || j > n2) break;
    }
  }
  const ans = !lenMismatch && i === n1 && j === n2;
  emitGreedyFinal(ans);

  function pushF_Greedy(target, i, j, dead, msg, kind, k, bothMatch) {
    const rows = [];
    rows.push({
      label: 's1 来源',
      cells: (s1 || ' ').split('').map((ch, idx) => ({ v: s1.length ? ch : '∅', cls: idx < i ? 'dim' : (idx === i ? 'compare' : ''), hideIndex: false })),
      pointers: idxIn(i, n1, `i=${i}`, 'top', 'orange'),
      boxes: [],
    });
    rows.push({
      label: 's2 来源',
      cells: (s2 || ' ').split('').map((ch, idx) => ({ v: s2.length ? ch : '∅', cls: idx < j ? 'dim' : (idx === j ? 'compare' : ''), hideIndex: false })),
      pointers: idxIn(j, n2, `j=${j}`, 'top', 'blue'),
      boxes: [],
    });
    rows.push({
      label: 's3 目标',
      cells: s3.split('').map((ch, idx) => ({ v: ch, cls: idx === k ? (dead ? 'warn' : 'compare') : (idx < (k || 0) ? 'dim' : ''), hideIndex: false })),
      pointers: (k !== undefined && k >= 0 && k < n3) ? [{ idx: k, label: `第${k}位`, pos: 'top', color: 'orange' }] : [],
      boxes: [],
    });
    frames.push({
      rows,
      lines: kind === 'take1' ? [10, 11] : (kind === 'take2' ? [12, 13] : (kind === 'else' ? [14, 15] : [7, 8])),
      vars: { i, j, 目标进度: target === null ? 0 : k + 1, 当前目标字符: target === null ? '—' : target, ...(bothMatch ? { 警告: '两叠顶部都匹配，贪心只走了 s1' } : {}) },
      caption: msg || `错法贪心初始化：两指针对齐 s1[0] 和 s2[0]，逐个字符扫描 s3`,
      title: kind === 'take1' ? `贪心取 s1：i 前进到 ${i}` : kind === 'take2' ? `贪心取 s2：j 前进到 ${j}` : kind === 'else' ? '贪心卡死：两个栈顶都接不上目标字符' : '错法思路：不存 DP 表，只靠两个栈顶指针贪心往下走',
      text: msg
        ? (kind === 'take1'
          ? `当前 s1 顶部 '${s1[i - 1]}' 等于目标 '${target}'，错法立刻执行 ++i 消耗 s1。` + (bothMatch ? ` 危险信号：此时 s2 顶部 '${s2[j]}' 其实也是 '${target}'，同样能合法拼接！但贪心只保留了一条路，把「先用 s2」这条路直接丢弃了。一旦后面 s1 剩余部分接不上，错法就会误判 false。` : ` 本次只有 s1 顶部能匹配，取它是当前唯一可行的动作。`)
          : kind === 'take2'
            ? `s1 顶部（${i < n1 ? "'" + s1[i] + "'" : '已用完'}）不匹配目标 '${target}'，错法只能走 s2（s2[${j - 1}]='${s2[j - 1]}'），j 前进到 ${j}。`
            : kind === 'else'
              ? `走到这里时，s1 剩下的是 ${i < n1 ? "'" + s1.substring(i) + "'" : '空'}，s2 剩下的是 ${j < n2 ? "'" + s2.substring(j) + "'" : '空'}，没有任何一个顶部字符等于目标 '${target}'。贪心只有这一条路径，没路可走就只能判 false——但 DP 表里其实还存着另一条分支的路径！`
              : '初始化两个栈顶指针 i=0、j=0。')
        : (lenMismatch ? `长度检查：s1(${n1}) + s2(${n2}) = ${n1 + n2} ≠ s3 长度 ${n3}，直接返回 false（第 7 行）。` : '错法用两个栈顶指针贪心匹配目标 s3：只要 s1[i] 等于当前目标字符，就优先消耗 s1；否则才看 s2。'),
      tone: dead ? 'warn' : (bothMatch ? 'warn' : 'info'),
    });
  }


  function emitGreedyFinal(val) {
    if (lenMismatch) {
      frames.push({
        rows: simpleGreedyRows(0, 0, false),
        lines: [7, 16],
        vars: { 长度和: n1 + n2, 目标长度: n3, 错法返回: false, 正确结果: refAns },
        caption: `第 7 行长度不等返回 false · 答案JSON：${JSON.stringify(val)}`,
        title: `长度不符返回 false（正确也是 ${refAns ? 'true' : 'false'}）`,
        text: 's1 和 s2 的字符总数必须等于 s3 的长度，否则不可能构成交错串。错法和提交版在第 7 行判断一致。',
        tone: 'info',
      });
    } else {
      const wrong = val !== refAns;
      frames.push({
        rows: simpleGreedyRows(i, j, true, wrong),
        lines: [17, 18],
        vars: buggy ? { 贪心i: i, 贪心j: j, 错法返回: val, 正确结果: refAns } : {},
        caption: `贪心最终 i=${i}, j=${j}，返回 ${val} · 答案JSON：${JSON.stringify(val)}`,
        title: wrong ? `错法返回 ${val ? 'true' : 'false'}，正确答案却是 ${refAns ? 'true' : 'false'}` : `贪心返回 ${val}（碰巧与正确答案一致）`,
        text: wrong
          ? `因为两叠顶部出现相同字母时，贪心强行固定先消耗第一叠 s1，把另一条本可成功的拼接顺序永久丢掉了。以 s1="ab"、s2="ac"、s3="acab" 为例：正确拼法是先拿 s2 的 "ac"（拼出前两个字母 ac），再拿 s1 的 "ab"（接出后两个字母 ab），刚好组成 "acab"。错法第 1 个 'a' 就先拿了 s1 的 a，导致下一步需要 'c' 时 s1 顶部是 'b'，虽然拿了 s2 的 a（不等 c）卡死。DP 表通过「同时记录所有可能状态」避开了这种贪心陷阱。`
          : '本例贪心的单一路径恰好也走到了终点（或本就无法拼接），结果与 DP 正确答案一致。试试 s1=ab, s2=ac, s3=acab 看分歧。',
        tone: wrong ? 'warn' : 'success',
      });
    }
  }

  function simpleGreedyRows(iNow, jNow, finalF, badF) {
    return [
      { label: 's1 来源', cells: (s1 || ' ').split('').map((ch, idx) => ({ v: s1.length ? ch : '∅', cls: idx < iNow ? 'dim' : '', hideIndex: false })), pointers: idxIn(iNow, n1, `i=${iNow}`, 'top', 'orange'), boxes: [] },
      { label: 's2 来源', cells: (s2 || ' ').split('').map((ch, idx) => ({ v: s2.length ? ch : '∅', cls: idx < jNow ? 'dim' : '', hideIndex: false })), pointers: idxIn(jNow, n2, `j=${jNow}`, 'top', 'blue'), boxes: [] },
      { label: '结果', cells: [{ v: finalF ? (valBoolText(iNow, jNow)) : '…', cls: badF ? 'warn' : 'answer', hideIndex: true }], pointers: [], boxes: [] },
    ];
  }
  function valBoolText(a, b) { return (a === n1 && b === n2) ? 'true' : 'false'; }
  return frames;
}

function idxIn(pos, len, label, posSide, color) {
  return pos >= 0 && pos <= len ? [{ idx: Math.min(pos, Math.max(0, len - 1)), label, pos: posSide, color }] : [];
}

// ===== 正解：二维 possible 压成一行 =====
const possible = new Array(n2 + 1).fill(false);
possible[0] = true;
let curR = 0, curC = -1, pCur = -1, pLeft = -1, pAboveBad = false;

const makeRowsMain = (opt = {}) => {
  const rows = [];
  // 用 (row, col) 网格概要展示 reachable 矩阵（与 possible 同步）
  rows.push({
    label: 's1 消耗',
    cells: Array.from({ length: n1 + 1 }, (_, i) => ({ v: i === 0 ? '0' : i, cls: i === curR ? 'compare' : (i < curR ? 'dim' : ''), hideIndex: true })),
    pointers: curR <= n1 ? [{ idx: curR, label: `row=${curR}`, pos: 'top', color: 'orange' }] : [],
    boxes: [],
  });
  rows.push({
    label: 's2 消耗',
    cells: Array.from({ length: n2 + 1 }, (_, j) => ({ v: j === 0 ? '0' : j, cls: j === curC ? 'compare' : '', hideIndex: true })),
    pointers: curC >= 0 && curC <= n2 ? [{ idx: curC, label: `col=${curC}`, pos: 'top', color: 'blue' }] : [],
    boxes: [],
  });
  const pCells = possible.map((v, j) => {
    let cls = v ? 'answer' : '';
    if (j === pLeft) cls = 'active';
    if (j === pCur) cls = 'compare';
    return { v: v ? 1 : 0, cls };
  });
  const pPtrs = [];
  if (pCur >= 0) pPtrs.push({ idx: pCur, label: `列${pCur}`, pos: 'top', color: 'orange' });
  if (pLeft >= 0 && pLeft !== pCur) pPtrs.push({ idx: pLeft, label: `左${pLeft}`, pos: 'bottom', color: 'blue' });
  rows.push({ label: 'possible', cells: pCells, pointers: pPtrs, boxes: [] });
  return rows;
};

const pushMain = (opt) => {
  frames.push({
    rows: makeRowsMain(opt),
    lines: opt.lines || [],
    vars: opt.vars || {},
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
};

pushMain({
  lines: [7, 8, 9],
  vars: { '长度检查 s1+s2 == s3': lenMismatch ? `不满足 (${n1 + n2} ≠ ${n3})` : `满足 (${n3})`, possible: '[' + possible.map(v => v ? 1 : 0).join(', ') + ']' },
  caption: `possible 长度 ${n2 + 1} 全 false，possible[0] = true（空+空可以拼出空前缀）` + (lenMismatch ? '（长度不等在第 7 行已返回 false）' : ''),
  title: '交错字符串 DP：possible[col] 表示「s1 用了 row 个、s2 用了 col 个」能否拼出 s3 前 row+col 个字符',
  text: '二维状态表 dp[row][col] 表示：取 s1 的前 row 个字符和 s2 的前 col 个字符，能否按某种交错顺序拼出 s3 的前 row+col 个字符。因为已经消耗的字符总数永远是 row+col，下一个要拼的字符就固定是 s3[row+col−1]！要把整张表压成一行，外层 row 从 0 到 n1、内层 col 从 0 到 n2 正序更新：possible[col] 的旧值就是「上方来源」（s1 刚多用一个字符），possible[col−1] 的新值就是「左方来源」（s2 刚多用一个字符）。',
});

if (!lenMismatch) {
  for (let row = 0; row <= n1; row++) {
    for (let col = 0; col <= n2; col++) {
      curR = row; curC = col; pCur = col; pLeft = col - 1;
      if (row === 0 && col === 0) {
        pushMain({
          lines: [10, 11, 12],
          vars: { row: 0, col: 0, possible0: true },
          caption: '起点 (0, 0) 已在第 9 行置为 true，第 12 行 continue 跳过自身覆盖',
          title: '起点 (0, 0)：空前缀拼接状态已在初始化时设为 true',
          text: 'row=0 且 col=0 时还没消耗任何字符，possible[0]=true 已经在第 9 行写好。如果继续往下算会把它覆盖掉，所以第 12 行显式 continue 保留原点。',
        });
        continue;
      }
      const target = s3[row + col - 1];
      const oldSelf = possible[col];
      const fromFirst = row > 0 && oldSelf && s1[row - 1] === target;
      const leftNow = possible[col - 1];
      const fromSecond = col > 0 && leftNow && s2[col - 1] === target;
      possible[col] = fromFirst || fromSecond;

      pushMain({
        lines: [13, 14, 15, 16],
        vars: {
          row, col, 当前目标字符: target,
          'fromFirst (上方 s1)': fromFirst ? `true (possible旧值=${oldSelf}, s1[${row - 1}]='${s1[row - 1]}')` : `false (上方可达=${oldSelf}, 字母需='${row > 0 ? s1[row - 1] : '-'}')`,
          'fromSecond (左方 s2)': fromSecond ? `true (左邻新值=${leftNow}, s2[${col - 1}]='${s2[col - 1]}')` : `false (左方可达=${leftNow}, 字母需='${col > 0 ? s2[col - 1] : '-'}')`,
          ['新 possible[' + col + ']']: possible[col] ? 'true' : 'false',
        },
        caption: `(${row}, ${col}) 拼到 s3[${row + col - 1}]='${target}'：来自s1=${fromFirst ? '✓' : '✗'}（旧 possible[${col}]=${oldSelf ? 1 : 0}），来自s2=${fromSecond ? '✓' : '✗'}（左 possible[${col - 1}]=${leftNow ? 1 : 0}） → ${possible[col] ? 'true' : 'false'}`,
        title: `检查两条来源：上方（来自 s1）${fromFirst ? '可行' : '不可行'}，左方（来自 s2）${fromSecond ? '可行' : '不可行'}，或运算得 ${possible[col] ? 'true' : 'false'}`,
        text: `当前状态对应「s1 用 ${row} 个、s2 用 ${col} 个」，要拼接的目标字符是 s3[${row + col - 1}] = '${target}'。` +
          (fromFirst
            ? `来源一（上方）：如果最后这个 '${target}' 是从 s1 拿来的（s1[${row - 1}]），字母确实相等，而且拿它之前的状态 (row−1, col) 必须可达——possible[${col}] 在被覆盖前的旧值正是 ${oldSelf}，条件成立！`
            : `来源一（上方）：要么 row=0（s1 没得拿），要么 s1 上一个字符 '${row > 0 ? s1[row - 1] : '-'}' ≠ '${target}'，要么上方旧状态 possible[${col}] 本来就是 false，所以 fromFirst=false。`) +
          (fromSecond
            ? ` 来源二（左方）：如果最后这个 '${target}' 是从 s2 拿来的（s2[${col - 1}]），字母相等，而且左邻本行刚更新的状态 (row, col−1) 为 true（possible[${col - 1}]=${leftNow}），条件也成立！`
            : ` 来源二（左方）：col=0 无左邻，或 s2 字符 '${col > 0 ? s2[col - 1] : '-'}' ≠ '${target}'，或左方本行新值 possible[${col - 1}] 为 false，所以 fromSecond=false。`) +
          ` 两个来源只要有一个可行，当前格子就为 true：${possible[col] ? 'true' : 'false'}。这正是把 DP 状态全保留下来，不会像贪心那样只押注一条路。`,
        tone: possible[col] ? 'info' : 'dim',
      });
    }
  }
}

const ans = !lenMismatch && possible[n2];
curR = n1; curC = n2; pCur = n2; pLeft = -1;
pushFMainFinal(ans);
function pushFMainFinal(val) {
  frames.push({
    rows: makeRowsMain(),
    lines: [19],
    vars: { 返回: val, 最终possible: '[' + possible.map(v => v ? 1 : 0).join(', ') + ']' },
    caption: `第 19 行 return possible.back() = ${val} · 答案JSON：${JSON.stringify(val)}`,
    title: `返回 possible.back() = ${val ? 'true' : 'false'}`,
    text: `最后一格 possible[${n2}] 表示「s1 全部 ${n1} 个字符 + s2 全部 ${n2} 个字符」能否拼出完整目标串 s3 = "${s3}"，结果为 ${val ? 'true（可以交错拼出）' : 'false（不存在这样的交错顺序）'}。`,
    tone: 'success',
  });
}
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
let parts = raw.split(/\s+/);
if (parts.length !== 3 && raw.includes('/')) parts = raw.split('/').map(x => x.trim());
if (parts.length !== 3) throw new Error('请输入三个字符串 s1 s2 s3，用空格分隔，空串写 -，例如 ab ac acab');
const a = parts[0] === '-' ? '' : parts[0];
const b = parts[1] === '-' ? '' : parts[1];
const c = parts[2] === '-' ? '' : parts[2];
if (a.length > 7 || b.length > 7 || c.length > 14) throw new Error('s1、s2 请各不超过 7 个字符，s3 不超过 14 个字符，以控制表格宽度');
if (!/^[A-Za-z]*$/.test(a) || !/^[A-Za-z]*$/.test(b) || !/^[A-Za-z]*$/.test(c)) throw new Error('字符串请只包含英文字母（空串用 - 表示）');
return { a, b, c };
"""

SPEC = {
    "id": "97",
    "title": "力扣 97 交错字符串（二维可达 DP 压一行 vs 固定优先第一叠贪心）",
    "input_label": "选 s1、s2、s3（空格分隔）：",
    "mode_label": "写法对比：",
    "custom_placeholder": "三个字符串空格分隔，如 ab ac acab",
    "modes": [
        {"key": "main", "label": "与提交版一致：一维 possible 记录全部可达来源", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：贪心固定优先第一叠 s1", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记反例 ab, ac → acab（正 true 错 false）", "input": {"a": "ab", "b": "ac", "c": "acab"}, "customText": "ab ac acab"},
        {"label": "官方例 aabcc, dbbca → aadbbcbcac（正 true 错 false）", "input": {"a": "aabcc", "b": "dbbca", "c": "aadbbcbcac"}, "customText": "aabcc dbbca aadbbcbcac"},
        {"label": "同源 ab, ac → aabc（碰巧一致：正错同 true）", "input": {"a": "ab", "b": "ac", "c": "aabc"}, "customText": "ab ac aabc"},
        {"label": "长度不符 ab, c → ac（碰巧一致：正错同 false）", "input": {"a": "ab", "b": "c", "c": "ac"}, "customText": "ab c ac"},
        {"label": "顺序错误 ab, cd → adbc（碰巧一致：正错同 false）", "input": {"a": "ab", "b": "cd", "c": "adbc"}, "customText": "ab cd adbc"},
        {"label": "a, a → aa（碰巧一致：正错同 true）", "input": {"a": "a", "b": "a", "c": "aa"}, "customText": "a a aa"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
