from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/151.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("for (int stop = 0; stop <= write; ++stop)", "for (int stop = 0; stop < write; ++stop)")
assert "stop < write" in CODE_BUGGY and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "read 指针：正在读的原串位置"},
    {"type": "badge", "color": "orange", "text": "write 指针：下一个要写入的位置"},
    {"type": "fill", "color": "green", "text": "绿底格：已整理好的单词或已反转还原的词"},
    {"type": "fill", "color": "orange", "text": "橙框/橙底：正在反转的区间 [start, stop)"},
]
LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "read 指针"},
    {"type": "badge", "color": "orange", "text": "write 指针"},
    {"type": "fill", "color": "rose", "text": "红框/红底：错法漏掉没有反转的最后一个词"},
]

GENERATOR_JS = r"""
const orig = String(input);
let arr = orig.split('');
const n = arr.length;
const buggy = modeKey === 'buggy';
const frames = [];

const cellsView = (opt = {}) => arr.map((ch, idx) => {
  let cls = opt.baseCls || '';
  if (opt.readPos !== undefined && idx < opt.readPos && !opt.clsFn) cls = cls || 'dim';
  if (opt.clsFn) cls = opt.clsFn(idx, ch);
  return { v: ch, cls, ring: '' };
});

const ptrView = (readP, writeP) => {
  const p = [];
  if (readP !== null && readP !== undefined && readP <= n) p.push({ idx: readP, label: `read=${readP}`, pos: 'top', color: 'blue' });
  if (writeP !== null && writeP !== undefined && writeP <= arr.length) p.push({ idx: writeP, label: `write=${writeP}`, pos: 'bottom', color: 'orange' });
  return p;
};

const showS = a => '"' + a.map(c => c.v === ' ' ? '␣' : c.v).join('') + '"';

frames.push({
  array: cellsView(), arrayLabel: 's',
  pointers: ptrView(0, 0),
  lines: [8, 9, 10],
  vars: { n: n, read: 0, write: 0 },
  caption: `原串 s 长 n = ${n}（空格显示为 ␣），read = 0，write = 0；目标：压缩多余空格并把单词顺序倒过来（原地）`,
  title: '原地算法三步走：压缩单词 → 整体反转 → 逐词反转回来',
  text: '只用一个字符串 s 就能完成反转单词：第一步把所有单词紧凑地搬到前面（单词之间只留 1 个空格），resize 裁掉尾巴；第二步整体 reverse 把单词顺序整个倒过来（但每个单词内部字母也倒过来了）；第三步把每个单词单独 reverse 一次，字母就恢复正序了。',
  tone: 'info'
});

let read = 0;
let write = 0;
let innerLoopTurns = 0;
while (read < n) {
  innerLoopTurns++;
  let skipped = 0;
  while (read < n && orig[read] === ' ') {
    read++;
    skipped++;
  }
  if (skipped > 0) {
    frames.push({
      array: cellsView({ readPos: read, clsFn: (idx) => idx < write ? 'answer' : (idx < read ? 'dim' : '') }),
      arrayLabel: 's',
      pointers: ptrView(read, write),
      lines: [12, 13],
      vars: { read: read, write: write, 跳过空格数: skipped },
      caption: `第 12–13 行 while 跳过 ${skipped} 个空格，read 前进到 ${read}（绿底 [0, ${write}) 是已压缩好的内容）`,
      title: skipped > 1 ? `连续空格只留位置：一次跳过 ${skipped} 格` : '跳过单词之间的空格',
      text: `空格不急着写进结果：先让 read 一口气越过所有连续空格，只有确认后面还有单词（read < n）时才在单词前面补 1 个空格。这样开头空格和多余中间空格都被自然消掉了。`,
      tone: 'info'
    });
  }

  if (read === n) {
    frames.push({
      array: cellsView({ clsFn: idx => idx < write ? 'answer' : 'dim' }),
      arrayLabel: 's',
      pointers: ptrView(read, write),
      line: 14,
      vars: { read: read, write: write },
      caption: `第 14 行 read(${read}) == n(${n})：后面全是空格（或已到末尾），break 结束压缩循环`,
      title: '后面没有更多单词了，压缩结束',
      text: `如果原串末尾有空格，read 跳过它们后会正好等于 n，这里 break 防止把多余空格再写进去。`,
      tone: 'info'
    });
    break;
  }

  if (write > 0) {
    arr[write] = ' ';
    write++;
    frames.push({
      array: cellsView({ clsFn: idx => idx < write ? (idx === write - 1 ? 'written' : 'answer') : 'dim' }),
      arrayLabel: 's',
      pointers: ptrView(read, write),
      line: 15,
      vars: { read: read, write: write },
      caption: `write(${write - 1}) > 0：在第 ${write - 1} 格补 1 个分隔空格 s[write++] = ' '，write 变为 ${write}`,
      title: '两个单词之间手动补 1 个空格',
      text: '这不是第一个单词（write > 0），所以在新单词写入前放一个空格，保证压缩后的单词之间恰好只隔 1 个空格。',
      tone: 'info'
    });
  }

  let wordStartW = write;
  while (read < n && orig[read] !== ' ') {
    const beforeW = write;
    arr[write] = orig[read];
    write++;
    read++;
    frames.push({
      array: cellsView({ clsFn: idx => (idx >= wordStartW && idx < write) ? 'answer' : (idx < write ? 'answer' : (idx < read ? 'dim' : '')) }),
      arrayLabel: 's',
      pointers: ptrView(read, write),
      lines: [16, 17, 18, 19],
      boxes: write > wordStartW ? [{ from: wordStartW, to: write - 1, color: 'green', style: 'solid' }] : [],
      vars: { read: read, write: write, 当前写入字符: `'${orig[read - 1]}'` },
      caption: `复制字母 s[${read - 1}] = '${orig[read - 1]}' → s[${beforeW}]，read 与 write 各加 1（write ≤ read 所以不会覆盖还没读的字符）`,
      title: `搬运单词字母 '${orig[read - 1]}' 到第 ${beforeW} 格`,
      text: `write 永远不大于 read，所以往 s[write] 写字符只会覆盖已经读过的位置（或原地不动），绝不会破坏还没读的 s[read]。`,
      tone: 'info'
    });
  }
}

const preResize = arr.slice();
arr = arr.slice(0, write);
frames.push({
  array: arr.map(ch => ({ v: ch, cls: 'answer' })),
  arrayLabel: 's',
  line: 22,
  boxes: write > 0 ? [{ from: 0, to: write - 1, color: 'green', style: 'solid', label: `resize 后长度 ${write}` }] : [],
  vars: { write: write, 原长度n: n },
  caption: `第 22 行 s.resize(write = ${write})：把长度从 ${n} 裁到 ${write}，s = ${showS(arr)}`,
  title: `压缩完成：裁掉尾部 ${n - write} 个多余位置`,
  text: `现在 s 里只剩干净的单词序列，每个单词之间恰好 1 个空格，首尾都没有空格。`,
  tone: 'info'
});

arr.reverse();
frames.push({
  array: arr.map(ch => ({ v: ch, cls: 'compare' })),
  arrayLabel: 's',
  line: 23,
  boxes: write > 0 ? [{ from: 0, to: write - 1, color: 'orange', style: 'dashed', label: '整体 reverse' }] : [],
  vars: { 整体反转后: showS(arr) },
  caption: `第 23 行 std::reverse(s.begin(), s.end())：整体反转 → ${showS(arr)}`,
  title: '整体反转：单词顺序倒过来了，但每个单词内部字母也倒了',
  text: `比如 "${orig}" 整体反转后，最后一个单词跑到了最前面，但它的字母顺序也反了过来。接下来只要把每一个单词单独再 reverse 一次，字母就能复原。`,
  tone: 'info'
});

let start = 0;
const doneRanges = [];
for (let stop = 0; stop <= (buggy ? write - 1 : write); stop++) {
  const isEnd = stop === write || arr[stop] === ' ';
  if (isEnd) {
    frames.push({
      array: arr.map((ch, idx) => {
        let cls = doneRanges.some(r => idx >= r[0] && idx < r[1]) ? 'answer' : '';
        if (idx >= start && idx < stop) cls = 'compare';
        return { v: ch, cls };
      }),
      arrayLabel: 's',
      line: 26,
      pointers: [{ idx: stop, label: `stop=${stop}`, pos: 'top', color: 'blue' }, { idx: start, label: `start=${start}`, pos: 'bottom', color: 'green' }],
      boxes: stop > start ? [{ from: start, to: stop - 1, color: 'orange', style: 'solid', label: '待翻转单词' }] : [],
      vars: { start: start, stop: stop, 触发条件: stop === write ? 'stop == write' : `s[${stop}] == ' '` },
      caption: `第 26 行命中边界（${stop === write ? `stop == write = ${write}` : `s[${stop}] 是空格`}）：找到第 ${start} 到 ${stop - 1} 格的完整单词`,
      title: `圈出一个完整单词 [${start}, ${stop})`,
      text: `遇到空格或者走到 write 末尾，说明 [start, stop) 正好是一个单词（左闭右开，不含 stop 那一格）。马上调用 reverse 把它翻回来。`,
      tone: 'info'
    });

    const beforePart = arr.slice(start, stop).join('');
    for (let l = start, r = stop - 1; l < r; l++, r--) {
      const tmp = arr[l]; arr[l] = arr[r]; arr[r] = tmp;
    }
    const afterPart = arr.slice(start, stop).join('');
    doneRanges.push([start, stop]);
    frames.push({
      array: arr.map((ch, idx) => {
        const inCur = idx >= start && idx < stop;
        const inDone = doneRanges.some(r => idx >= r[0] && idx < r[1]) && !inCur;
        return { v: ch, cls: inCur ? 'answer' : (inDone ? 'answer' : 'dim') };
      }),
      arrayLabel: 's',
      line: 27,
      boxes: stop > start ? [{ from: start, to: stop - 1, color: 'green', style: 'solid', label: '已复原' }] : [],
      vars: { start: start, stop: stop, 翻转前: beforePart, 翻转后: afterPart },
      caption: `第 27 行 reverse(start, stop)：${beforePart || '∅'} → ${afterPart || '∅'}，随后 start = ${stop + 1}`,
      title: `单词 "${beforePart}" 翻回 "${afterPart}"`,
      text: `只翻转 [start, stop) 这一段，其它位置一个字符都不动。下一轮 stop 加 1，start 也推进到 ${stop + 1}。`,
      tone: 'info'
    });
    start = stop + 1;
  }
}

const refReverseWords = str => str.trim().split(/ +/).filter(Boolean).reverse().join(' ');
const refAns = refReverseWords(orig);
const viewArr = arr.length ? arr : ['·'];

if (start < write) {
  // 错法漏掉了 [start, write) 这段最后一个词（或唯一单词）
  const lastWordWrong = arr.slice(start, write).join('');
  const lastWordShould = lastWordWrong.split('').reverse().join('');
  frames.push({
    array: viewArr.map((ch, idx) => ({ v: ch, cls: (idx >= start && idx < write) ? 'warn' : 'answer' })),
    arrayLabel: 's',
    line: 25,
    boxes: write > start ? [{ from: start, to: write - 1, color: 'rose', style: 'solid', label: '漏翻的最后一个词' }] : [],
    vars: { 循环结束stop: write, start: start, 错法返回: `"${arr.join('')}"`, 正确返回: `"${refAns}"` },
    caption: `错法循环条件 stop < write：stop 到 ${write} 就退出，start = ${start} 后面的最后一段 [${start}, ${write}) 从未翻转，最终错误返回 "${arr.join('')}" · 答案JSON：${JSON.stringify(arr.join(''))}`,
    title: `错法返回 "${arr.join('')}"：最后一个词没有翻回来！`,
    text: `错法把第 25 行写成了 stop < write，导致 stop 永远到不了 write，第 26 行的 stop == write 分支一次也不会触发。落在最后一段区间 [${start}, ${write}) 里的最后一个单词（"${lastWordWrong}"）就被漏掉了，还是倒着的（本应是 "${lastWordShould}"）。本例正确答案应为 "${refAns}"。`,
    tone: 'warn'
  });
} else {
  frames.push({
    array: viewArr.map(ch => ({ v: ch, cls: 'answer' })),
    arrayLabel: 's',
    line: 31,
    boxes: write > 0 ? [{ from: 0, to: write - 1, color: 'green', style: 'solid', label: '完成' }] : [],
    vars: { 返回值: showS(arr) },
    caption: `每个单词都翻转复原完毕，第 31 行返回 "${arr.join('')}" · 答案JSON：${JSON.stringify(arr.join(''))}`,
    title: `完成：返回 "${arr.join('')}"`,
    text: buggy
      ? '本例错法虽然循环条件少了一次 stop == write，但最后一个未被单独翻转的部分恰好不受影响（例如最后一个词只有 1 个字母，翻转前后不变），所以最终结果碰巧与正确解一致。'
      : '压缩去掉了首尾和多余空格，整体反转调换了单词顺序，逐词反转恢复了每个单词内部的字母顺序，三步全部完成。',
    tone: buggy ? 'info' : 'success'
  });
}
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (!s.length) throw new Error('请输入非空字符串（首尾和中间可以有空格）');
if (s.length > 22) throw new Error('最多演示 22 个字符，方便看清每一步');
if (/[\n\r\t]/.test(s)) throw new Error('只支持单行普通空格字符，不支持换行或制表符');
if (!/^[A-Za-z0-9 ]+$/.test(s)) throw new Error('按题面只支持英文大小写字母、数字和普通空格');
return s;
"""

SPEC = {
    "id": "151",
    "title": "力扣 151 反转字符串中的单词（原地压缩 + 两次反转）",
    "input_label": "选句子：",
    "mode_label": "写法对比：",
    "custom_placeholder": "原字符串（保留空格），如 '  ab  cd '",
    "modes": [
        {"key": "main", "label": "与提交版一致：stop <= write", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：stop < write（漏最后一个词）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记点名 '  red  bus 7 '（错法 7 bus der）", "input": "  red  bus 7 ", "customText": "  red  bus 7 "},
        {"label": "反例 ab cd（正确 cd ab，错法 cd ba）", "input": "ab cd", "customText": "ab cd"},
        {"label": "官方例 the sky is blue", "input": "the sky is blue", "customText": "the sky is blue"},
        {"label": "单个多字单词 hello（错法 olleh）", "input": "hello", "customText": "hello"},
        {"label": "碰巧一致 a b（末词只 1 字母）", "input": "a b", "customText": "a b"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
