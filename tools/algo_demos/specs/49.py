from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/49.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("groups[index.at(key)].push_back(word);", "groups[index.at(key)].push_back(key);")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "push_back(key);" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮正在处理的单词 word"},
    {"type": "fill", "color": "green", "text": "绿底格：已追加进对应组的原始单词（保留原拼写）"},
    {"type": "badge", "color": "blue", "text": "蓝实线圈：当前查到的 index[key] 组号或新组"},
]
LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：原卡片上的单词 word"},
    {"type": "fill", "color": "rose", "text": "红底格：错法塞进组里的「排序后标签 key」（原词丢失了！）"},
    {"type": "fill", "color": "green", "text": "绿底格：key 与原词恰好相同所以没看出差别的格子"},
]

GENERATOR_JS = r"""
const strs = input.slice();
const n = strs.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立参考解：用独立计数签名建分组（与提交版排序标签不同实现）
const refGroups = () => {
  const sigOf = w => {
    const cnt = Array(26).fill(0);
    for (const ch of w) cnt[ch.charCodeAt(0) - 97]++;
    return cnt.join(',');
  };
  const order = [];
  const groups = [];
  for (const w of strs) {
    const s = sigOf(w);
    if (!order.includes(s)) { order.push(s); groups.push([]); }
    groups[order.indexOf(s)].push(w);
  }
  return groups;
};
const correctAns = refGroups();

const indexMap = new Map(); // key -> group index
const groups = [];          // 每组内放入的字符串

const disp = w => (w === '' ? '␣' : w);

const buildRows = (opt = {}) => {
  const curI = opt.curI;
  const sCells = strs.map((w, i) => {
    let cls = '';
    if (i === curI) cls = 'compare';
    else if (curI !== undefined && i < curI) cls = 'answer';
    else if (opt.allDone) cls = 'dim';
    return { v: disp(w), cls, ring: '' };
  });

  const entries = Array.from(indexMap.entries());
  const idxCells = entries.length
    ? entries.map(([k, gi]) => ({
        v: `${k || '␣'}→${gi}`,
        text: `${k || '␣'}→${gi}`,
        cls: k === opt.hiKey ? (opt.hiKeyKind || 'compare') : '',
        ring: k === opt.hiKey ? 'blue-solid' : '',
        hideIndex: true
      }))
    : [{ v: '空表', cls: 'placeholder', hideIndex: true }];

  const rows = [
    { label: 'strs', cells: sCells, pointers: (curI !== undefined && curI < n) ? [{ idx: curI, label: `i=${curI}`, pos: 'top', color: 'blue' }] : [], boxes: [] },
    { label: 'index', cells: idxCells, pointers: [], boxes: [] }
  ];

  groups.forEach((g, gi) => {
    let cells;
    if (!g.length) {
      cells = [{ v: '(空组)', cls: 'placeholder', hideIndex: true }];
    } else {
      cells = g.map((item, j) => {
        const isNew = opt.justGroup === gi && j === g.length - 1;
        return {
          v: disp(item),
          cls: isNew ? (opt.newKind || 'answer') : 'answer',
          ring: (isNew && opt.newKind === 'warn') ? 'rose-solid' : '',
          hideIndex: true
        };
      });
    }
    rows.push({
      label: `groups[${gi}]`,
      cells,
      pointers: [],
      boxes: []
    });
  });

  return rows;
};

frames.push({
  rows: buildRows({}),
  line: 10,
  lines: [10, 11],
  vars: { 卡片总数: n },
  caption: 'index 表存「排序后的字母标签 key → 组号」，groups 存每个组里的卡片',
  title: '标签 key 只用来找组号，不能代替原词放进组里',
  text: '`key` 是单词排序后的结果（例如 `bat` 的标签是 `abt`），它是用来把异位词归到同一类的索引；`word` 才是卡片本身。错法最后把标签当成卡片放进了组里。'
});

for (let i = 0; i < n; i++) {
  const word = strs[i];
  const key = word.split('').sort().join('');

  // 帧 A：排序得到 key，查 index
  const existed = indexMap.has(key);
  frames.push({
    rows: buildRows({ curI: i, hiKey: existed ? key : undefined, hiKeyKind: 'compare' }),
    lines: existed ? [13, 14, 15] : [13, 14],
    vars: { i, word: word || '空串', key: key || '空标签', 'index 里已有': existed ? `组 ${indexMap.get(key)}` : '没有' },
    caption: `第 13–14 行把 "${word || '空串'}" 排序得到 key = "${key}"，index 表中${existed ? `已有该 key → 组号 ${indexMap.get(key)}` : '还没有该 key'}`,
    title: `排序标签：${word || '空串'} → key "${key}"`,
    text: `把 ${word || '空串'} 的字母从小到大排好得到 "${key}"。异位词的字母多重集合相同，排完序必然得到完全一样的字符串。`
  });

  if (!existed) {
    const gi = groups.length;
    indexMap.set(key, gi);
    groups.push([]);
    frames.push({
      rows: buildRows({ curI: i, hiKey: key, hiKeyKind: 'written' }),
      lines: [15, 16, 17],
      vars: { key: key || '空标签', 新组号: gi, 当前组数: groups.length },
      caption: `第 15–17 行 index 没有 key "${key}"：登记 index["${key}"] = ${gi}，并新建第 ${gi} 组 groups[${gi}]`,
      title: `新标签建组：分配到组号 ${gi}`,
      text: `index["${key}"] 记录的是组号 ${gi}（也就是 groups 数组里的下标），不是把字符串塞进 unordered_map 后靠哈希值排序。这样下面 groups 的输出顺序就是各组第一次出现的先后顺序。`
    });
  }

  // 追加进组
  const gi = indexMap.get(key);
  const putVal = buggy ? key : word;
  groups[gi].push(putVal);
  const sameText = putVal === word;

  frames.push({
    rows: buildRows({ curI: i, justGroup: gi, newKind: (!buggy || sameText) ? 'answer' : 'warn', hiKey: key, hiKeyKind: 'compare' }),
    line: 19,
    tone: (!buggy || sameText) ? 'info' : 'warn',
    vars: { word: word || '空串', key: key || '空标签', '实际 push 进去的': putVal || '空串', 组号: gi },
    caption: buggy
      ? (sameText
          ? `第 19 行错法 push 的是 key："${key}" 恰好与原词相同，看不出差别`
          : `第 19 行错法 push_back(key)：把标签 "${key}" 塞进了 groups[${gi}]，原词 "${word}" 丢了！`)
      : `第 19 行 groups[${gi}].push_back(word)：把原词 "${word}" 追加进第 ${gi} 组`,
    title: buggy
      ? (sameText ? `标签碰巧等于原词："${word}"` : `错法放错了对象：放进 "${key}" 而不是 "${word}"！`)
      : `把原词 "${word}" 放进第 ${gi} 组`,
    text: buggy
      ? (sameText
          ? `因为单词 "${word}" 本身就是按字母序排列的（或者排序后不变），key 和 word 一模一样，所以这次 push key 没有造成可见错误。`
          : `红底格里显示的是排序后的标签 "${key}"，而原卡上的单词是 "${word}"（上方 strs 第 ${i} 格橙底格）。标签是用来查组号的索引，替换掉原词后原来的拼写就丢了。`)
      : `注意 push_back 的参数是循环变量 word（原词），不是 key。所以组内保留的是卡片原本的拼写与顺序。`
  });
}

// 第 21 行 return groups
const lastSame = JSON.stringify(groups) === JSON.stringify(correctAns);
frames.push({
  rows: buildRows({ allDone: true }),
  line: 21,
  tone: buggy && !lastSame ? 'warn' : 'success',
  vars: { 分组数: groups.length, 返回值JSON: JSON.stringify(groups) },
  caption: `第 21 行 return groups，共 ${groups.length} 组 · 答案JSON：` + JSON.stringify(groups),
  title: `返回全部 ${groups.length} 个分组`,
  text: buggy
    ? (lastSame
        ? '本例错法返回的分组内容与正确结果完全一致：因为每个出现的词恰好都是排序后不变的词（或所有变形碰巧一样），push key 没有暴露差异。'
        : `错法把标签当成了组里的成员（红底格），例如原词 "${strs.find((w, i) => w !== w.split('').sort().join(''))}" 这样的词被替换成了排序后的字符串。上面 caption 末尾的 答案JSON 是错法真实返回的二维数组，正确结果应为 ${JSON.stringify(correctAns)}（按本代码确定的组顺序）。`)
    : `所有卡片都按排序标签归入了对应的组，重复单词也按出现次数保留在组内。返回值（按组号顺序）为 ${JSON.stringify(groups)}。`
});

return frames;
"""

PARSE_JS = r"""
const raw = String(text).replace(/，/g, ',');
// 用逗号分隔，空段表示空串 ""，与题面 0 <= strs[i].length 对齐
const parts = raw.trim() === '' ? [''] : raw.split(',').map(s => s.trim());
if (parts.length < 1 || parts.length > 8) throw new Error('请输入 1~8 个单词，用逗号分隔，例如 tea,bat,eat');
if (parts.some(w => w.length > 8)) throw new Error('每个单词最多 8 个字母，方便看清分组过程');
if (parts.some(w => !/^[a-z]*$/.test(w))) throw new Error('按题面每个单词只能包含小写英文字母（空段代表空串）');
return parts;
"""

SPEC = {
    "id": "49",
    "title": "力扣 49 字母异位词分组（排序标签做键 + 原词入组）",
    "input_label": "选单词卡序列：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义如 tea,bat,eat,tab,tea（逗号分隔）",
    "modes": [
        {"key": "main", "label": "与提交版一致：push_back(word)", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：push_back(key)", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "笔记点名只有 ba（正 [ba]，错 [ab]）", "input": ["ba"], "customText": "ba"},
        {"label": "自测 tea,bat,eat,tab,tea（含重复）", "input": ["tea", "bat", "eat", "tab", "tea"], "customText": "tea,bat,eat,tab,tea"},
        {"label": "官方例 6 词分组", "input": ["eat", "tea", "tan", "ate", "nat", "bat"], "customText": "eat,tea,tan,ate,nat,bat"},
        {"label": "有序词碰巧一致 a,aa,aa", "input": ["a", "aa", "aa"], "customText": "a,aa,aa"},
        {"label": "末词被换标签 ab,ab,ba", "input": ["ab", "ab", "ba"], "customText": "ab,ab,ba"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
