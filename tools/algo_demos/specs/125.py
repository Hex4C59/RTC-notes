from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/125.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("std::isalnum", "std::isalpha")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "left（待检查的最左下标）"},
    {"type": "badge", "color": "green", "text": "right（待检查的最右下标）"},
    {"type": "fill", "color": "orange", "text": "橙底格（本轮两端取出的字符）"},
    {"type": "fill", "color": "green", "text": "绿底格（已配对一致的字符）"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "left"},
    {"type": "badge", "color": "green", "text": "right"},
    {"type": "fill", "color": "orange", "text": "橙底格（错法正在检查的字符）"},
    {"type": "dashed", "color": "rose", "text": "红虚线格（被错法误删的数字）"},
]

GENERATOR_JS = r"""
const s = String(input);
const n = s.length;
const buggy = modeKey === 'buggy';
const isKeep = ch => buggy ? /[A-Za-z]/.test(ch) : /[A-Za-z0-9]/.test(ch);
const toLow = ch => ch.toLowerCase();
const correctIsPal = () => {
  const f = s.toLowerCase().replace(/[^a-z0-9]/g, '');
  return f === f.split('').reverse().join('');
};
const correctAns = correctIsPal();

const dimSet = new Set();
const pairSet = new Set();
const frames = [];

const cellsView = (extraMap) => s.split('').map((ch, idx) => {
  if (extraMap && extraMap[idx]) return Object.assign({ v: ch }, extraMap[idx]);
  if (pairSet.has(idx)) return { v: ch, cls: 'answer' };
  if (dimSet.has(idx)) return { v: ch, cls: 'dim' };
  return { v: ch };
});

const makeBoxes = (l, r, label) => l < r
  ? [{ from: l, to: r, color: 'purple', style: 'dashed', label: label || '' }]
  : [];

frames.push({
  array: cellsView(), arrayLabel: 's',
  pointers: [
    { idx: 0, label: `left=0`, pos: 'top', color: 'blue' },
    { idx: n - 1, label: `right=${n - 1}`, pos: 'bottom', color: 'green' }
  ],
  boxes: makeBoxes(0, n - 1, '未检查区间'),
  lines: [8, 9, 10],
  vars: { left: 0, right: n - 1, 长度: n },
  caption: `s 长度 n = ${n}，初始区间是闭区间 [0, ${n - 1}]；循环条件是 left < right`,
  title: '左右指针分别放到首尾两格',
  text: `先记住规则：只保留「字母或数字」${buggy ? '（错法只保留字母 isalpha，数字也会被删掉）' : '（isalnum，数字也算）'}，比较时忽略大小写。只要 ` + '`left < right`' + ` 就继续检查，每次处理完一对后区间会向中间缩小。`
});

let left = 0, right = n - 1, ans = true, returnedEarly = false;
let guard = 0;
while (left < right && guard++ < 80) {
  const front = s[left], back = s[right];
  const frontOk = isKeep(front), backOk = isKeep(back);

  if (!frontOk) {
    const oldL = left;
    left++;
    dimSet.add(oldL);
    frames.push({
      array: cellsView().map((c, i) => i === oldL && buggy ? Object.assign({}, c, { ring: 'orange-dashed' }) : c),
      arrayLabel: 's',
      pointers: [
        { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
        { idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' }
      ],
      boxes: makeBoxes(left, right),
      lines: [13, 14],
      vars: { left: left, right: right, front: `'${front}'` },
      caption: `左端 s[${oldL}] = '${front === ' ' ? '空格' : front}' 不需要保留，跳过它；右端不动`,
      title: `左端 '${front === ' ' ? '空格' : front}' 被跳过：++left`,
      text: `s[left] 是 '${front === ' ' ? '空格' : front}'，` + '`!isalnum(front)`' + (buggy ? '（这里是错法的 `!isalpha(front)`）' : '') + ` 为真。只让 left 从 ${oldL} 走到 ${left}，right 仍停在 ${right}，右端字符留到下一轮再用。`
    });
  } else if (!backOk) {
    const oldR = right;
    right--;
    dimSet.add(oldR);
    frames.push({
      array: cellsView(), arrayLabel: 's',
      pointers: [
        { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
        { idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' }
      ],
      boxes: makeBoxes(left, right),
      lines: [15, 16],
      vars: { left: left, right: right, back: `'${back}'` },
      caption: `左端保留，右端 s[${oldR}] = '${back === ' ' ? '空格' : back}' 被跳过，--right`,
      title: `右端 '${back === ' ' ? '空格' : back}' 被跳过：--right`,
      text: `左端 '${front === ' ' ? '空格' : front}' 是有效字符先留着；else if 判断右端 '${back === ' ' ? '空格' : back}' 无效，所以只让 right 从 ${oldR} 退到 ${right}。注意这里不会两端一起跳。`
    });
  } else {
    const same = toLow(front) === toLow(back);
    if (!same) {
      ans = false;
      returnedEarly = true;
      frames.push({
        array: cellsView({ [left]: { v: front, cls: 'compare' }, [right]: { v: back, cls: 'compare' } }),
        arrayLabel: 's',
        pointers: [
          { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
          { idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' }
        ],
        line: 18,
        vars: { left: left, right: right, front: toLow(front), back: toLow(back) },
        caption: `tolower('${front}')='${toLow(front)}' 与 tolower('${back}')='${toLow(back)}' 不相等`,
        title: `两端不同（'${front}' 与 '${back}'）：返回 false`,
        text: `两端都是有效字符，统一转小写后得到 '${toLow(front)}' 和 '${toLow(back)}'，两者不同。外面这一对已经矛盾，里面怎么排列都无法变成回文，立即 return false。`,
        tone: 'info'
      });
      break;
    }
    pairSet.add(left);
    pairSet.add(right);
    const oldL = left, oldR = right;
    left++;
    right--;
    frames.push({
      array: cellsView(), arrayLabel: 's',
      pointers: left <= right ? [
        { idx: left, label: `left=${left}`, pos: 'top', color: 'blue' },
        { idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' }
      ] : [],
      boxes: makeBoxes(left, right),
      lines: [18, 19, 20],
      vars: { left: left, right: right, 已配对字符: `'${toLow(front)}'` },
      caption: `'${front}' 与 '${back}' 转小写后都是 '${toLow(front)}'，配对成功，两端各向内走一步`,
      title: `'${front}' == '${back}'（忽略大小写）：这一对通过`,
      text: `两个字符都有效且小写相等，line 18 不返回。接着执行 ++left（${oldL}→${left}）和 --right（${oldR}→${right}），把这对字符涂绿表示已确认一致。`
    });
  }
}

if (!returnedEarly) {
  // 循环自然结束（left >= right），代码走到 line 23 返回 true
  const crossed = left > right;
  const ptrs = [];
  if (left < n) ptrs.push({ idx: left, label: `left=${left}`, pos: 'top', color: 'blue' });
  if (right >= 0) ptrs.push({ idx: right, label: `right=${right}`, pos: 'bottom', color: 'green' });
  frames.push({
    array: s.split('').map((ch, i) => pairSet.has(i) ? { v: ch, cls: 'answer' } : (dimSet.has(i) ? { v: ch, cls: 'dim' } : { v: ch, cls: 'answer' })),
    arrayLabel: 's',
    pointers: ptrs,
    line: 23,
    vars: { left: left, right: right, 结果: 'true' },
    caption: crossed ? `left = ${left} 超过 right = ${right}，全部配对完毕` : `left == right = ${left}，中间最多只剩一个字符（自己和自己相等）`,
    title: '循环结束：返回 true',
    text: `循环条件 left < right 不再成立。${dimSet.size > 0 ? '灰底格子是跳过或已配对过的字符，' : ''}绿底格子是配对一致（或单在中间）的字符。过滤后的串正读反读相同，走到 return true。`,
    tone: 'success'
  });
}

const buggyResult = returnedEarly ? false : true;
if (buggy && buggyResult !== correctAns) {
  const keptStr = s.split('').filter(isKeep).map(toLow).join('');
  const fullStr = s.toLowerCase().replace(/[^a-z0-9]/g, '');
  frames[frames.length - 1] = {
    array: s.split('').map((ch, i) => {
      if (!isKeep(ch)) return { v: ch, cls: 'dim' };
      return { v: ch, cls: 'compare' };
    }),
    arrayLabel: 's',
    line: buggyResult ? 23 : 18,
    vars: { 错法结果: String(buggyResult), 正确答案: String(correctAns) },
    caption: `错法只留字母后得到 "${keptStr}"；题意保留字母和数字应为 "${fullStr}"`,
    title: `错法结果：返回 ${buggyResult}，正确答案应为 ${correctAns}`,
    text: `s = "${s}"。按题意（isalnum）数字也要保留，过滤并转小写后是 "${fullStr}"，所以正确答案是 ${correctAns}。错法改用 isalpha 后只保留 "${keptStr}"，把数字也删掉了，因此误判为 ${buggyResult}。`,
    tone: 'warn'
  };
}
return frames;
"""

PARSE_JS = r"""
let s = text;
if (s.length >= 2 && s[0] === '"' && s[s.length - 1] === '"') {
  s = s.slice(1, -1);
}
if (!s.length) throw new Error('请输入至少 1 个字符（可以输入空格或标点）');
if (s.length > 30) throw new Error('最多演示 30 个字符，方便看清每一步');
if (/\n|\r/.test(s)) throw new Error('只支持单行字符串');
return s;
"""

SPEC = {
    "id": "125",
    "title": "力扣 125 验证回文串（相向双指针）",
    "input_label": "选字符串：",
    "mode_label": "写法对比：",
    "custom_placeholder": "自定义字符串（可含空格和标点），如 0P",
    "modes": [
        {"key": "main", "label": "与提交版一致（isalnum 保留数字）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：isalpha 删掉数字", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "示例1 Panama", "input": "A man, a plan, a canal: Panama", "customText": "A man, a plan, a canal: Panama"},
        {"label": "示例2 race a car", "input": "race a car", "customText": "race a car"},
        {"label": "手算例 \" A,2a!\"", "input": " A,2a!", "customText": " A,2a!"},
        {"label": "示例3 纯空格", "input": " ", "customText": " "},
        {"label": "错法典型 \"0P\"", "input": "0P", "customText": "0P"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
