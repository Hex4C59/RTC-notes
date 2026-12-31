from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/30.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "for (int offset = 0; offset < width; ++offset)",
    "for (int offset = 0; offset < 1; ++offset)"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "offset < 1" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前对齐词边界的连续词段 [left, right+width)"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮刚读入的整张词卡（width 个字符）"},
    {"type": "fill", "color": "green", "text": "绿底格：used == count 时达标的整组词段"},
    {"type": "fill", "color": "slate", "text": "灰底格：已移出窗口或尚未读到的位置"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：只从 offset = 0 切出的词段"},
    {"type": "fill", "color": "orange", "text": "橙底格：本轮刚读入的整张词卡（width 个字符）"},
    {"type": "fill", "color": "slate", "text": "灰底格：不在 offset = 0 分词段内的位置"},
]

GENERATOR_JS = r"""
const s = input.s;
const words = input.words.slice();
const width = words[0].length;
const count = words.length;
const n = s.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：枚举所有起点按 width 切词，与词卡多重集排序比对
const sortedWordsKey = arr => arr.slice().sort().join('|');
const targetKey = sortedWordsKey(words);
const bruteSet = new Set();
for (let i = 0; i + width * count <= n; i++) {
  const seg = [];
  for (let k = 0; k < count; k++) seg.push(s.slice(i + k * width, i + (k + 1) * width));
  if (sortedWordsKey(seg) === targetKey) bruteSet.add(i);
}

const need = new Map();
for (const w of words) need.set(w, (need.get(w) || 0) + 1);

const mapDesc = mp => {
  const parts = [];
  for (const [k, v] of need.entries()) {
    const hv = mp.get(k) || 0;
    parts.push(`${k}:${hv}/${v}`);
  }
  return parts.join('  ');
};

const buildRows = (opt = {}) => {
  const { left, right } = opt;
  const wordEnd = right !== undefined ? right + width - 1 : undefined;
  const boxes = [];
  if (left !== undefined && right !== undefined && (right + width - left) > 0 && opt.used > 0 && left <= n - 1) {
    boxes.push({ from: left, to: Math.min(wordEnd, n - 1), color: 'blue', style: 'dashed' });
  }
  const cells = s.split('').map((ch, k) => {
    let cls = '';
    if (opt.curStart !== undefined && k >= opt.curStart && k < opt.curStart + width) {
      cls = opt.curBad ? 'warn' : 'compare';
    } else if (opt.skipRange && k >= opt.skipRange[0] && k < opt.skipRange[1]) {
      cls = 'dim';
    } else if (left !== undefined && right !== undefined && opt.used > 0 && k >= left && k <= wordEnd) {
      cls = opt.hit ? 'answer' : '';
    } else if (left !== undefined && k < left) {
      cls = 'dim';
    }
    return { v: ch, cls };
  });
  return [{ label: 's', cells, pointers: [], boxes }];
};

const ans = [];
frames.push({
  rows: buildRows({}),
  vars: { width, count, n, need表: mapDesc(new Map()) },
  line: 17,
  caption: `每张词卡长 ${width}，共 ${count} 张卡，串联子串总长恒为 ${width * count}（need 格式「词:已有/需求」）`,
  title: '按词长切卡，先登记每种词卡需要几张',
  text: `所有词卡一样长（${width} 个字符），所以不能按单字符滑动，而要按宽度 ${width} 一格整卡读入。若起点不在 0，切分线就会错开，因此正解要分别从 offset = 0 到 ${width - 1} 各跑一遍。`,
  tone: 'info'
});

if (width * count > n) {
  const got = [];
  frames.push({
    rows: buildRows({}),
    vars: { 返回结果: '[]' },
    line: 13,
    caption: `所需总长 ${width * count} > 原文长 ${n}，直接返回空数组 · 答案JSON：[]`,
    title: '原文太短，放不下所有词卡',
    text: `总卡长 width × count = ${width} × ${count} = ${width * count}，超过 s 的长度 ${n}，不可能拼出任何串联子串，第 13 行直接 return {}。`,
    tone: 'info'
  });
  return frames;
}

const offsetsToRun = buggy ? [0] : Array.from({ length: width }, (_, i) => i);
for (const offset of offsetsToRun) {
  const have = new Map();
  let left = offset, used = 0;

  frames.push({
    rows: buildRows({ left: offset, used: 0 }),
    vars: { offset, left, used, have表: mapDesc(have), answer: JSON.stringify(ans) },
    line: 19,
    caption: `开始偏移 offset = ${offset} 的一轮（只从除以 ${width} 余数为 ${offset} 的起点切词）`,
    title: `开启余数分组：offset = ${offset}`,
    text: `本轮从字符下标 ${offset} 开始每 ${width} 格切一个词，所有起点下标都满足「下标 ≡ ${offset} (mod ${width})」。have 表和 used、left 在本轮内独立重置。`,
    tone: 'info'
  });

  for (let right = offset; right + width <= n; right += width) {
    const current = s.slice(right, right + width);
    if (!need.has(current)) {
      const oldLeft = left, oldUsed = used;
      have.clear();
      used = 0;
      left = right + width;
      frames.push({
        rows: buildRows({ left, right, used, curStart: right, skipRange: [oldLeft, left] }),
        vars: { offset, left, used, right, 读到: current },
        lines: [25, 26, 27, 28, 29],
        caption: `读到未知词 "${current}"，窗口在下一词位置 [${left}, ${left}) 重新为空`,
        title: `词 "${current}" 不在词卡里：整段清空`,
        text: `任何包含 "${current}" 的连续片段都不可能由给定词卡拼成，所以连它前面的旧词段一起放弃：have 清空、used 从 ${oldUsed} 归 0、left 从 ${oldLeft} 直接跳到当前词末尾 ${right + width}。`,
        tone: 'info'
      });
      continue;
    }

    have.set(current, (have.get(current) || 0) + 1);
    used++;
    const afterAddUsed = used, afterAddLeft = left;
    const over = have.get(current) > need.get(current);
    frames.push({
      rows: buildRows({ left, right, used, curStart: right, curBad: false }),
      vars: { offset, left, used, right, 读到: current, 该词计数: `${have.get(current)}/${need.get(current)}` },
      lines: [31, 32, 33],
      caption: `加入 "${current}" 后 used = ${used}，它在窗口内已用 ${have.get(current)} 份（上限 ${need.get(current)}）`,
      title: `加入词卡 "${current}"` + (over ? `：数量超配额了` : '：配额内可用'),
      text: `have["${current}"] 加 1 后为 ${have.get(current)}，need 允许 ${need.get(current)} 张，used 变为 ${used}。` +
        (over
          ? `出现超量！注意超量的是 current 这一种，但窗口是连续片段，不能只删中间的重复词，必须从左边 left(${left}) 起逐个整词移走，直到 current 不再超量。`
          : `没有超量，不需要收缩左端（left 保持 ${left}）。`),
      tone: over ? 'info' : 'info'
    });

    while (have.get(current) > need.get(current)) {
      const first = s.slice(left, left + width);
      have.set(first, (have.get(first) || 0) - 1);
      used--;
      const removedFrom = left;
      left += width;
      frames.push({
        rows: buildRows({ left, right, used, skipRange: [removedFrom, left] }),
        vars: { left, used, 移走首词: first },
        lines: [33, 34, 35, 36, 37, 38],
        caption: `从左边移走 "${first}"（下标 ${removedFrom}），left 移到 ${left}，used = ${used}`,
        title: `收缩：移走窗口首词 "${first}"`,
        text: `左端词是 "${first}"，它的 have 减 1、used 减 1（当前 used=${used}），left 右移 ${width} 格到 ${left}。现在 have["${current}"] = ${have.get(current)}，需求 ${need.get(current)}，${have.get(current) > need.get(current) ? '仍超量，继续从左边移' : '已不超量，停止收缩'}。`,
        tone: 'info'
      });
    }

    const hit = used === count;
    if (hit) ans.push(left);
    frames.push({
      rows: buildRows({ left, right, used, hit }),
      vars: { left, used, count, answer: JSON.stringify(ans) },
      line: 39,
      caption: hit ? `used == count == ${count}，收下起点 ${left}` : `used = ${used} 不等于卡数 ${count}，暂未达到整组长度`,
      title: hit ? `收下起点 ${left}` : `检查 used == count：${used} != ${count}，跳过`,
      text: hit
        ? `循环结束后每种词都没有超配额（have ≤ need），而 used 总词数又等于全部卡数 ${count}，两边相等迫使每种词数量都刚好等于 need！所以 [${left}, ${right + width}) 这段 "${s.slice(left, right + width)}" 就是合法的串联子串。`
        : `当前满足配额的连续后缀共有 ${used} 个词，而词卡总共 ${count} 张，长度还不够；保留这段后缀等后续词加入（不像未知词那样清空）。`,
      tone: hit ? 'success' : 'info'
    });
  }
}

const got = ans.slice();
const gotSorted = got.slice().sort((a, b) => a - b);
const refSorted = Array.from(bruteSet).sort((a, b) => a - b);
const sameSet = JSON.stringify(gotSorted) === JSON.stringify(refSorted);

frames.push({
  rows: buildRows({}),
  vars: { 返回结果: JSON.stringify(got), 正确答案: JSON.stringify(refSorted) },
  line: 42,
  caption: `全部偏移分组处理完（顺序不影响判定）· 答案JSON：${JSON.stringify(got)}`,
  title: buggy
    ? (sameSet ? `错法碰巧找全答案：${JSON.stringify(got)}` : `错法只切 offset=0，漏掉合法起点！`)
    : `全部偏移扫描完成，共找到 ${got.length} 个起点`,
  text: buggy
    ? (sameSet
        ? `本题所有合法起点恰好都是词长 ${width} 的整数倍（余数 0），所以只跑 offset=0 碰巧没漏。换成 xabcdcdab 或 aaaaaa 就会漏掉非 0 余数的起点。`
        : `错法把 offset 循环上限从 width 改成 1，只检查了余数为 0 的分词线。起点余数为 1..${width - 1} 的合法片段从第一条分词线看会被拆成乱七八糟的非词片段而全部漏掉。正确起点集合是 [${refSorted.join(',')}]（正解按偏移顺序输出 ${JSON.stringify(got)} 以外的其余位置也可能以不同顺序给出，集合一致即可）。`)
    : `所有起点按除以词长 width 的余数分成 ${width} 组，每组内的分词边界互相对齐、滑动不重叠地推进，合起来覆盖全部 0..n-1 的起点，所以不会漏解。本题答案集合为 {${refSorted.join(',')}}（力扣允许任意顺序返回）。`,
  tone: buggy && !sameSet ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const parts = text.split('|').map(x => x.trim());
if (parts.length !== 2 || !parts[1]) throw new Error('请按 “s | 词1 词2” 格式输入，例如 xabcdcdab | ab cd');
const s = parts[0];
const words = parts[1].split(/\s+/).filter(Boolean);
if (!/^[a-z]+$/.test(s)) throw new Error('s 只能包含小写英文字母');
if (!words.length || words.length > 4) throw new Error('词卡数量需为 1~4 个');
if (!words.every(w => /^[a-z]+$/.test(w))) throw new Error('每个词卡只能包含小写英文字母');
if (!words.every(w => w.length === words[0].length)) throw new Error('所有词卡必须等长（题面要求）');
if (words[0].length > 4 || s.length > 24) throw new Error('长度超限：词长最多 4，s 最多 24 字符');
return { s, words };
"""

SPEC = {
    "id": "30",
    "title": "力扣 30 串联所有单词的子串（按余数分组整词滑动）",
    "mode_label": "写法对比：",
    "input_label": "选原文和词卡：",
    "custom_placeholder": "自定义如 xabcdcdab | ab cd（词卡 1~4 个且等长，词长≤4）",
    "modes": [
        {"key": "main", "label": "与提交版一致：offset 从 0 试到词长-1", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只从 offset=0 切词", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 xabcdcdab（正 [1,5] 错 []）", "input": {"s": "xabcdcdab", "words": ["ab", "cd"]}, "customText": "xabcdcdab | ab cd"},
        {"label": "跨偏移重叠 aaaaaa（正 [0,2,1] 错 [0,2]）", "input": {"s": "aaaaaa", "words": ["aa", "aa"]}, "customText": "aaaaaa | aa aa"},
        {"label": "官方例1（正 [0,9] 错碰巧 [0,9]）", "input": {"s": "barfoothefoobarman", "words": ["foo", "bar"]}, "customText": "barfoothefoobarman | foo bar"},
        {"label": "单词宽1 a 找 a（正 [0] 错 [0]）", "input": {"s": "a", "words": ["a"]}, "customText": "a | a"},
        {"label": "总长超原文 a 找 aa（正 []）", "input": {"s": "a", "words": ["aa"]}, "customText": "a | aa"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
