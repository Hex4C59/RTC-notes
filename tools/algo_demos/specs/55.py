from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/55.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (i > farthest) return false;", "// buggy: skip reachability check")
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "skip reachability check" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：当前最远可达范围 [0, farthest]"},
    {"type": "badge", "color": "blue", "text": "蓝徽章 i：当前正在扫描并尝试用它扩展范围的下标"},
    {"type": "fill", "color": "green", "text": "绿底格：已确认可达或目标格"},
]

LEGEND_BUGGY = [
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：错法算出的 farthest 范围（可能包含实际到不了的格子）"},
    {"type": "fill", "color": "rose", "text": "红底格：i > farthest（根本跳不到这一格），错法却拿它继续更新范围"},
]

GENERATOR_JS = r"""
const nums = input.slice();
const n = nums.length;
const goal = n - 1;
const buggy = modeKey === 'buggy';
let farthest = 0;
const frames = [];

// 独立 BFS 可达性参考解
const reach = Array(n).fill(false);
reach[0] = true;
const q = [0];
while (q.length) {
  const cur = q.shift();
  for (let j = cur + 1; j <= Math.min(n - 1, cur + nums[cur]); j++) {
    if (!reach[j]) { reach[j] = true; q.push(j); }
  }
}
const brute = reach[goal];

const buildRows = (opt = {}) => {
  const { i, badIdx, resultKind } = opt;
  const endBox = Math.max(0, Math.min(goal, farthest));
  const boxes = farthest >= 0 ? [{ from: 0, to: endBox, color: 'blue', style: 'dashed', label: 'farthest=' + farthest }] : [];
  const pointers = [];
  if (i !== undefined && i >= 0 && i < n) pointers.push({ idx: i, label: 'i', pos: 'top', color: 'blue' });
  if (i > farthest && i !== undefined && i < n) pointers.push({ idx: Math.max(0, Math.min(goal, farthest)), label: '最远', pos: 'bottom', color: 'orange' });
  const cells = nums.map((v, k) => {
    let cls = '';
    if (k === badIdx) cls = 'warn';
    else if (resultKind === 'fail' && k >= Math.max(0, i || 0)) cls = 'dim';
    else if (k === goal && resultKind === 'ok') cls = 'answer';
    else if (k <= farthest && k < n) cls = 'answer';
    return { v, cls };
  });
  return [{ label: 'nums', cells, pointers, boxes }];
};

frames.push({
  rows: buildRows({}),
  vars: { n, goal, farthest },
  lines: [8],
  caption: `初始化：goal = ${goal}（最后一格下标），farthest = 0（起点本身）`,
  title: '维护最远可达下标 farthest',
  text: '只要扫描位置 i 本身可达（i <= farthest），就能利用这一格的跳跃步数 nums[i] 去延伸最远可达范围。若 i 落到 farthest 右边，说明中间断了，立即失败。',
  tone: 'info'
});

for (let i = 0; i <= goal; i++) {
  const unreachable = i > farthest;
  if (unreachable && !buggy) {
    frames.push({
      rows: buildRows({ i, badIdx: i, resultKind: 'fail' }),
      vars: { i, farthest, goal, 比较: `${i} > ${farthest}` },
      lines: [9, 10],
      caption: `i(${i}) > farthest(${farthest})：下标 ${i} 从起点根本跳不到，立即 return false`,
      title: `第 ${i} 格不可达，返回 false`,
      text: `前面所有出发点能覆盖的最远距离只有 ${farthest}，扫描到第 ${i} 格时它超出了可达边界，说明无法抵达终点 ${goal}。`,
      tone: 'warn'
    });
    frames.push({
      rows: buildRows({ badIdx: i, resultKind: 'fail' }),
      vars: { 返回结果: false, 正确答案: brute },
      lines: [10],
      caption: `返回 false · 答案JSON：${JSON.stringify(false)}`,
      title: '不可达即返回 false（主模式终止）',
      text: '一旦 i 超过 farthest，后面格子更不可能被用到，直接结束函数。',
      tone: 'success'
    });
    return frames;
  }

  if (unreachable && buggy) {
    frames.push({
      rows: buildRows({ i, badIdx: i }),
      vars: { i, farthest, 警告: `i=${i} 跳不到` },
      lines: [9, 10],
      caption: `i(${i}) > farthest(${farthest})：这一格根本跳不到！错法第 10 行是注释，不拦截继续往下走`,
      title: `错法把不可达的第 ${i} 格当成可起跳点`,
      text: `正确代码在 i > farthest 时会立刻 return false。错法删掉了这个检查，让不可达格子也能用它的 nums[i] 虚增最远范围——这正是「借不可达格的步数过关」。`,
      tone: 'warn'
    });
  }

  const oldFar = farthest;
  farthest = Math.max(farthest, i + nums[i]);
  const improved = farthest > oldFar;
  frames.push({
    rows: buildRows({ i, badIdx: unreachable && buggy ? i : undefined }),
    vars: { i, 跳跃上限: i + nums[i], farthest, goal, 本格可达: i <= oldFar ? '是' : '否(错法误用)' },
    lines: unreachable && buggy ? [10, 11] : [11],
    caption: `i = ${i}，i + nums[i] = ${i} + ${nums[i]} = ${i + nums[i]}，farthest = max(${oldFar}, ${i + nums[i]}) = ${farthest}`,
    title: unreachable && buggy
      ? `错法借用不可达格 nums[${i}]=${nums[i]}，把 farthest 推到 ${farthest}`
      : (improved ? `farthest 扩展到 ${farthest}` : `farthest 保持 ${farthest}（本格跳得不够远）`),
    text: unreachable && buggy
      ? `格子 ${i} 本身在 farthest(${oldFar}) 之外，正常根本站不到这里；错法却让它的步数参与了 max 计算。`
      : `当前站在可达格 ${i}，从它出发最多能跳到 ${i + nums[i]}，与之前最远可达位置 ${oldFar} 比较取较大者。`,
    tone: unreachable && buggy ? 'warn' : 'info'
  });

  if (farthest >= goal) {
    frames.push({
      rows: buildRows({ i, resultKind: 'ok' }),
      vars: { farthest, goal },
      lines: [12, 13],
      caption: `farthest(${farthest}) >= goal(${goal})，终点已被覆盖，立即 return true`,
      title: `已能到达终点 ${goal}，返回 true`,
      text: '不需要真的把每一步落地位置模拟出来，只要最远可达边界覆盖了最后一格，就说明存在一条到达终点的跳跃路线。',
      tone: 'success'
    });
    frames.push({
      rows: buildRows({ i, resultKind: 'ok' }),
      vars: { 返回结果: true, 正确答案: brute },
      lines: [12, 13],
      caption: `返回 true · 答案JSON：${JSON.stringify(true)}`,
      title: '返回 true',
      text: '终点下标被可达范围覆盖，说明能够从第 0 格跳到最后一格。',
      tone: buggy && brute !== true ? 'warn' : 'success'
    });
    return frames;
  }
}

const buggyRet = false;
const same = buggyRet === brute;
frames.push({
  rows: buildRows({}),
  vars: { farthest, goal, 返回结果: buggyRet },
  lines: [15],
  caption: `循环走完所有 i <= ${goal} 仍没让 farthest >= goal，执行末尾 return false · 答案JSON：${JSON.stringify(buggyRet)}`,
  title: `循环未覆盖终点，返回 false`,
  text: same
    ? '本例正/错两模式都未能把最远范围推进到终点，结果一致（或主模式判断为不可达）。'
    : `循环结束 farthest = ${farthest} < goal = ${goal}，返回 false。独立 BFS 可达性检查为 ${brute ? '可达' : '不可达'}。`,
  tone: buggy && !same ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const arr = text.trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.some(x => !Number.isInteger(x))) throw new Error('请输入非负整数，如 2 0 1 0 4');
if (arr.length < 1 || arr.length > 12) throw new Error('数组长度需在 1~12 之间');
if (arr.some(x => x < 0 || x > 20)) throw new Error('跳跃步数需在 0~20 之间');
return arr;
"""

SPEC = {
    "id": "55",
    "title": "力扣 55 跳跃游戏（最远可达范围）",
    "mode_label": "写法对比：",
    "input_label": "选跳跃数组：",
    "custom_placeholder": "自定义如 2 0 1 0 4（1~12 个非负整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：i > farthest 立即返回 false", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：删掉 i > farthest 可达性检查", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算 [2,0,1,0,4]（正 false 错 true）", "input": [2, 0, 1, 0, 4], "customText": "2 0 1 0 4"},
        {"label": "起点受阻 [0,2]（正 false 错 true）", "input": [0, 2], "customText": "0 2"},
        {"label": "跨零可达 [2,0,2,0,1]（正 true）", "input": [2, 0, 2, 0, 1], "customText": "2 0 2 0 1"},
        {"label": "起点就是终点 [0]（正 true 错 true）", "input": [0], "customText": "0"},
        {"label": "中途断层 [3,0,0,0,1]（正 false 错 true）", "input": [3, 0, 0, 0, 1], "customText": "3 0 0 0 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
