from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/41.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "if (nums[home] == nums[index]) break;",
    "if (home == index) break;"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "index：当前外层位置"},
    {"type": "badge", "color": "purple", "text": "home = nums[index] − 1（值应在的家）"},
    {"type": "outline", "color": "blue", "text": "蓝实线圈：当前值 nums[index]"},
    {"type": "outline", "color": "purple", "text": "紫实线圈：目标位置 home"},
    {"type": "fill", "color": "green", "text": "第二趟已核对正确（nums[i] == i+1）的前缀"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "index"},
    {"type": "badge", "color": "purple", "text": "home"},
    {"type": "fill", "color": "rose", "text": "错法用 if (home == index) 防自交换，重复值会死循环"},
    {"type": "fill", "color": "green", "text": "已对齐位置"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入 1~6 个整数，例如 3 4 -1 1');
const nums = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 1 || nums.length > 6) throw new Error('为控制动画帧数，请输入 1~6 个整数');
if (nums.some(v => !Number.isInteger(v) || v < -100 || v > 100000)) throw new Error('请输入 -100~100000 之间的整数');
return { nums };
"""

GENERATOR_JS = r"""
const arr = input.nums.slice();
const n = arr.length;
const buggy = modeKey === 'buggy';
const frames = [];

const s = new Set(input.nums);
let brute = 1;
while (s.has(brute)) brute++;

const makeRows = (index, home = null, opt = {}) => {
  const cells = arr.map((v, i) => {
    let cls = '';
    if (opt.secondPass && i < opt.passDone) cls = 'answer';
    if (opt.badCell === i) cls = 'warn';
    return { v, cls };
  });
  if (opt.ringIndex && index >= 0 && index < n) cells[index].ring = 'blue-solid';
  if (home !== null && home >= 0 && home < n) cells[home].ring = 'purple-solid';
  const ptrs = [];
  if (index >= 0 && index < n) ptrs.push({ idx: index, label: `index=${index}`, pos: 'top', color: 'blue' });
  if (home !== null && home >= 0 && home < n) ptrs.push({ idx: home, label: `home=${home}`, pos: 'bottom', color: 'purple' });
  return [{ label: 'nums', cells, pointers: ptrs, boxes: [] }];
};

frames.push({
  rows: makeRows(-1),
  line: 7,
  vars: { n, 答案范围: `1..${n + 1}` },
  caption: `n = ${n}：原地置换让数值 x 回到下标 x − 1，再从左往右找第一个对不上的位置`,
  title: '原地哈希：让每个正整数 x 坐到第 x−1 格',
  text: `不在 1~n 范围内的数（如 0、负数、大于 n 的数）不可能是最小缺失正数，放在原位不用管。范围内且在家的数不重复交换（用 nums[home] == nums[index] 判断已经有这个值在位），既保证线性时间 O(n)，又防止两份相同值互相换到死循环。` + (buggy ? '错法把防重条件改成了 home == index！' : ''),
  tone: 'info'
});

let infinite = false;
let finalAnswer = null;
let answerLine = 16;

outer:
for (let index = 0; index < n; index++) {
  const seenStates = new Set();
  let innerSteps = 0;
  let innerTouched = false;
  while (arr[index] >= 1 && arr[index] <= n) {
    const stateKey = `${index}|${arr.join(',')}`;
    if (seenStates.has(stateKey) || innerSteps > 4 * n + 12) {
      infinite = true;
      const home = arr[index] - 1;
      frames.push({
        rows: makeRows(index, home, { badCell: buggy ? index : -1 }),
        line: 11,
        vars: { index, home, 'nums[index]': arr[index], 'nums[home]': arr[home], 状态重复: '是' },
        caption: `死循环检测：下标 ${index} 与 home=${home} 之间无限互换，同样的状态（下标 ${index}，值 ${arr[index]}）反复出现！ · 答案JSON："死循环"`,
        title: '真实 C++ 会死循环：两个相同值永远互换不完',
        text: `错法第 11 行写的是 if (home == index) break;。当 index = ${index}、nums[${index}] = ${arr[index]} 时，home = ${home} ≠ index = ${index}，所以错法不 break；但目标格 home = ${home} 里装的值也是 ${arr[home]}，两个相等的数交换后数组完全没变（nums = [${arr.join(',')}]），回到 while 条件又原样再换一次——在真实 C++ 里这里会无限执行永不返回！正确版第 11 行判断 nums[home] == nums[index]（两格数值相等），在第一次到这里时就直接 break 了。`,
        tone: 'warn'
      });
      break outer;
    }
    seenStates.add(stateKey);
    innerSteps++;
    innerTouched = true;

    const home = arr[index] - 1;
    const val = arr[index];
    const homeVal = arr[home];

    if (buggy) {
      const shouldBreakMain = homeVal === val;
      const shouldBreakBuggy = home === index;
      if (shouldBreakBuggy) {
        frames.push({
          rows: makeRows(index, home, { ringIndex: true }),
          line: 11,
          vars: { index, home, 'home==index': true },
          caption: `错法 if (home == ${index}) 成立（home == index），break 离开内层 while`,
          title: `index = ${index}：值 ${val} 恰好在自家，home == index 成立退出`,
          text: `此时 home = ${home} 恰好等于 index，错法也退出内层循环。问题出在「不在自己格子、但目标格子已经有相同值」的情况。`,
          tone: 'info'
        });
        break;
      }
      const differInEffect = (shouldBreakMain !== shouldBreakBuggy);
      frames.push({
        rows: makeRows(index, home, { ringIndex: true, hl: [index, home] }),
        lines: [10, 11],
        vars: { index, home, 'nums[index]': val, 'nums[home]': homeVal },
        caption: `值 ${val} 想到下标 home = ${home}：错法判 home(${home}) == index(${index}) → false，不 break（正确版 nums[home]==nums[index] → ${shouldBreakMain}）`,
        title: differInEffect
          ? `错法第 11 行放行了一次多余交换：两格装的都是 ${val}！`
          : `错法准备把 nums[${index}] = ${val} 和 home = ${home} 交换`,
        text: differInEffect
          ? `目标格 nums[${home}] 里已经有一个 ${val} 了！正确版判断 nums[home] == nums[index]（${homeVal} == ${val}）为真，本来要 break；错法只判了下标 home(${home}) == index(${index}) 不相等，于是把两份 ${val} 对调——交换完数组根本没变化，接着又回到同一个位置继续换！`
          : `数值 ${val} 在 1~${n} 范围内，目标位置是第 ${home} 格。交换后下标 ${home} 就放上了值 ${val}。`,
        tone: differInEffect ? 'warn' : 'info'
      });
      const tmp = arr[index]; arr[index] = arr[home]; arr[home] = tmp;
      frames.push({
        rows: makeRows(index, home, { ringIndex: true }),
        line: 12,
        vars: { index, home, '交换后nums[index]': arr[index] },
        caption: `std::swap 后 nums = [${arr.join(',')}]，重新检查 nums[index] = ${arr[index]}`,
        title: `交换下标 ${index} 和 ${home}，继续内层 while`,
        text: `交换完不要直接跳到 index+1：当前格 nums[${index}] 新换来了值 ${arr[index]}，它可能也需要搬家（或者仍是同一个值在原地打转）。`,
        tone: differInEffect ? 'warn' : 'info'
      });
    } else {
      const condOk = arr[home] === arr[index];
      frames.push({
        rows: makeRows(index, home, { ringIndex: true }),
        lines: [10, 11],
        vars: { index, home, 'nums[index]': val, 'nums[home]': homeVal },
        caption: `home = ${val} − 1 = ${home}；判断 nums[home]==nums[index]：${homeVal} == ${val} → ${condOk}`,
        title: condOk ? `第 11 行成立：下标 ${home} 已经有值 ${val} 了，停止交换` : `第 11 行不成立：${val} 应该送到第 ${home} 格`,
        text: condOk
          ? (home === index
            ? `home = ${home} 就是 index 自己（自交换），值已经在正确位置，break 跳出内层循环去看下一个 index。`
            : `虽然 home = ${home} ≠ index = ${index}，但目标格 nums[${home}] 里已经装着 ${homeVal}，和第 ${index} 格的值 ${val} 相等。两份 ${val} 只需要留一个在位置 ${home}，所以直接 break 退出内层循环！`)
          : `nums[${home}] = ${homeVal} 和当前值 ${val} 不同，执行交换让 ${val} 坐到位置 ${home}。`,
        tone: 'info'
      });
      if (condOk) break;
      arr[index] = arr[home];
      arr[home] = val;
      frames.push({
        rows: makeRows(index, home, { ringIndex: true }),
        line: 12,
        vars: { index, home, 交换后: '[' + arr.join(',') + ']' },
        caption: `交换后 nums[${home}] = ${val} 到位；新换来的 nums[${index}] = ${arr[index]} 继续检查`,
        title: `值 ${val} 已归位到 nums[${home}]`,
        text: arr[index] >= 1 && arr[index] <= n
          ? `换到第 ${index} 格的 ${arr[index]} 也在 1~${n} 内，内层 while 条件仍成立，马上继续给它找家。`
          : `换到第 ${index} 格的 ${arr[index]} 不在 1~${n} 范围内，内层 while 第 9 行条件不成立，离开内层循环，index 加 1。`,
        tone: 'info'
      });
    }
  }

  if (!infinite && !innerTouched) {
    frames.push({
      rows: makeRows(index, null),
      line: 9,
      vars: { index, 'nums[index]': arr[index] },
      caption: `nums[${index}] = ${arr[index]} 不在 1..${n} 内（或边界外），第 9 行 while 条件为 false，内层一次都不进`,
      title: `位置 index = ${index}：值 ${arr[index]} 不在 ${1}~${n}，原地跳过`,
      text: `内层循环第 9 行要求 1 <= nums[index] <= ${n}。当前值 ${arr[index]} 不满足这个范围（负数、0 或大于 n 的数都不是缺失正数的候选位置值），所以直接不动它，外层 index 前进到 ${index + 1}。`,
      tone: 'info'
    });
  }
  // 内层 while 自然退出（范围不满足）或上面 break 跳出内层 while，随后外层 for 执行 ++index
}

if (!infinite) {
  frames.push({
    rows: [{ label: 'nums', cells: arr.map(v => ({ v, cls: '' })), pointers: [], boxes: [] }],
    line: 15,
    vars: { n },
    caption: `第一趟原地置换结束，nums = [${arr.join(',')}]，开始第二趟从左往右核对 nums[index] == index + 1`,
    title: '第一趟结束：进入第二趟扫描找第一个错位',
    text: `经过内层循环的「送回家」，凡是属于 1..${n} 且数组里存在的正整数都已经坐到对应位置上了。现在从 index = 0 开始查哪一格不等于 index + 1。`,
    tone: 'info'
  });
  for (let index = 0; index < n; index++) {
    const mismatch = arr[index] !== index + 1;
    frames.push({
      rows: makeRows(index, null, { secondPass: true, passDone: index, badCell: mismatch ? index : -1 }),
      line: 16,
      vars: { index, 'nums[index]': arr[index], 期望: index + 1 },
      caption: `第二趟检查 nums[${index}] = ${arr[index]} ${mismatch ? '≠' : '=='} ${index + 1}${mismatch ? ` → 第 ${index + 1} 就是缺失的最小正整数！` : '，位置正确'}`,
      title: mismatch ? `找到答案：第 ${index} 格不是 ${index + 1}，而是 ${arr[index]}` : `位置 ${index} 对齐：nums[${index}] = ${arr[index]}`,
      text: mismatch
        ? `因为 1 到 ${index} 都已经稳稳坐在下标 0 到 ${index - 1} 上，而第 ${index} 格装的却不是 ${index + 1}，说明整数 ${index + 1} 在数组里根本不存在，它就是要找的缺失的第一个正数。`
        : `nums[${index}] = ${arr[index]} 恰好等于下标加一，说明值 ${index + 1} 存在，继续检查下一格。`,
      tone: mismatch ? (buggy ? (index + 1 !== brute ? 'warn' : 'info') : 'success') : 'info'
    });
    if (mismatch) {
      finalAnswer = index + 1;
      answerLine = 16;
      break;
    }
  }
  if (finalAnswer === null) {
    finalAnswer = n + 1;
    answerLine = 18;
    frames.push({
      rows: [{
        label: 'nums',
        cells: arr.map(v => ({ v, cls: 'answer' })),
        pointers: [],
        boxes: []
      }],
      line: 18,
      vars: { n, 返回值: n + 1 },
      caption: `所有 n = ${n} 个位置都满足 nums[i] = i + 1，1..${n} 全在，返回 n + 1 = ${n + 1} · 答案JSON：${n + 1}`,
      title: `1 到 ${n} 全齐了：最小缺失正数是 ${n + 1}`,
      text: `数组已经变成 1..${n} 的原地排列，所以第一个没出现的正数只能是 ${n + 1}。时间 O(n)，原地交换只用了几个下标变量，额外空间 O(1)。`,
      tone: buggy ? (finalAnswer === brute ? 'info' : 'warn') : 'success'
    });
  } else {
    const lastF = frames[frames.length - 1];
    lastF.caption += ` · 答案JSON：${finalAnswer}`;
    lastF.tone = !buggy ? 'success' : (finalAnswer !== brute ? 'warn' : 'info');
    if (buggy) {
      if (finalAnswer !== brute) {
        lastF.title = `错法返回 ${finalAnswer}，正确应为 ${brute}`;
        lastF.text += ` 注意错法最终结果与正确结果不同：正确答案应为 ${brute}。`;
      } else {
        lastF.title = `错法碰巧也返回 ${finalAnswer}`;
        lastF.text += ` 本例错法最终返回 ${finalAnswer} 与正确结果碰巧一致（没有触发死循环或错位）。想看笔记点名的错法请切到「错法典型 [1,1]」。`;
      }
    }
  }
} else {
  // 死循环末帧：保证 caption 末尾精确带 答案JSON："死循环"
  frames[frames.length - 1].caption = `错法陷入死循环：交换两个相同值导致 while 永不退出，函数永不返回 · 答案JSON："死循环"`;
}

if (buggy && !infinite) {
  const lastF = frames[frames.length - 1];
  lastF.vars['正确答案'] = brute;
  if (finalAnswer !== brute) {
    lastF.tone = 'warn';
    lastF.title = `错法返回 ${finalAnswer}，正确答案应为 ${brute}`;
    lastF.caption = `错法返回 ${finalAnswer}，正确答案应为 ${brute} · 答案JSON：${finalAnswer}`;
    lastF.text = `对比正确结果：最小缺失正数应为 ${brute}，错法因为内层判断失误给出了 ${finalAnswer}。`;
  } else {
    lastF.tone = 'info';
    lastF.title = `错法碰巧也返回 ${finalAnswer}`;
    lastF.caption = `错法返回 ${finalAnswer}，与正确结果碰巧一致 · 答案JSON：${finalAnswer}`;
    lastF.text = `本例错法最终返回 ${finalAnswer} 与正确答案碰巧一致（虽然中途判断依据和交换顺序与正确版不同，最终恰好落到了同一个数字）。想看笔记点名的死循环请切到「错法典型 [1,1]」或「重复 3 [3,3,3]」。`;
  }
}
return frames;
"""

SPEC = {
    "id": "41",
    "title": "力扣 41 缺失的第一个正数（原地置换 + 查错位）",
    "input_label": "选数组：",
    "mode_label": "写法对比：",
    "custom_placeholder": "1~6 个整数，如 3 4 -1 1",
    "modes": [
        {"key": "main", "label": "与提交版一致（判 nums[home] == nums[index]）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只判 home == index 防自交换", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方示例 [3,4,-1,1]", "input": {"nums": [3, 4, -1, 1]}, "customText": "3 4 -1 1"},
        {"label": "错法典型 [1,1]（笔记死循环例）", "input": {"nums": [1, 1]}, "customText": "1 1"},
        {"label": "含零单元素 [0]", "input": {"nums": [0]}, "customText": "0"},
        {"label": "连续在位 [1,2,3]", "input": {"nums": [1, 2, 3]}, "customText": "1 2 3"},
        {"label": "重复 3 [3,3,3]", "input": {"nums": [3, 3, 3]}, "customText": "3 3 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
