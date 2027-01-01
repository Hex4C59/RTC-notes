from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR167.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "dashed", "color": "green", "text": "当前无重复窗口 [left, right]"},
    {"type": "fill", "color": "orange", "text": "新进入且产生重复的字符"},
    {"type": "badge", "color": "blue", "text": "right（右端扩展）"},
    {"type": "badge", "color": "rose", "text": "left（左端收缩）"},
]

GENERATOR_JS = r"""
const s = input.s;
const n = s.length;
const count = new Map();
let left = 0, best = 0;
let bestL = 0, bestR = -1;
const frames = [];

const makeRow = (rightIdx, dupChar, done) => {
  if (n === 0) {
    return { label: 'arr', cells: [], pointers: [], boxes: [] };
  }
  const boxes = [];
  if (done && bestR >= bestL) {
    boxes.push({ from: bestL, to: bestR, color: 'green', style: 'solid', label: `最长=${best}` });
  } else if (!done && rightIdx >= left && rightIdx < n) {
    boxes.push({ from: left, to: rightIdx, color: dupChar ? 'orange' : 'green', style: 'dashed', label: `len=${rightIdx - left + 1}` });
  }
  const ptrs = [];
  if (!done && left <= n) ptrs.push({ idx: left, label: `L=${left}`, pos: 'bottom', color: 'rose' });
  if (!done && rightIdx >= 0 && rightIdx < n) ptrs.push({ idx: rightIdx, label: `R=${rightIdx}`, pos: 'top', color: 'blue' });
  return {
    label: 'arr',
    cells: s.split('').map((ch, k) => ({
      v: ch,
      cls: done
        ? (k >= bestL && k <= bestR ? 'answer' : 'dim')
        : (dupChar && ch === dupChar && k >= left && k <= rightIdx ? 'compare' : (k >= left && k <= rightIdx ? 'answer' : (k < left ? 'dim' : ''))),
    })),
    pointers: ptrs,
    boxes,
  };
};

if (n === 0) {
  frames.push({
    rows: [makeRow(-1, null, false)],
    lines: [8, 9, 10],
    vars: { left: 0, best: 0, len: 0 },
    caption: '输入为空串，for 循环一次也不执行',
    title: '初始化：空串 arr = ""',
    text: '`arr.size() == 0`，初始化 `best = 0` 后直接跳过循环。',
  });
  frames.push({
    rows: [makeRow(-1, null, true)],
    line: 21,
    vars: { 返回: 0 },
    caption: '返回 best = 0',
    title: '结束：最长无重复子串长度为 0',
    text: '空串没有任何字符，答案为 `0`。',
    tone: 'success',
  });
  return frames;
}

frames.push({
  rows: [makeRow(-1, null, false)],
  lines: [8, 9, 10],
  vars: { left: 0, best: 0 },
  caption: '滑动窗口维护 [left, right] 内每个字符出现次数不超过 1',
  title: `初始化：arr = "${s}"，left = 0，best = 0`,
  text: '每次右扩一格，只检查新进来的字符 `incoming` 是否出现超过 1 次；超过就不断右移 `left` 直到恢复无重复。',
});

for (let right = 0; right < n; right++) {
  const ch = s[right];
  count.set(ch, (count.get(ch) || 0) + 1);
  const dup = count.get(ch) > 1;
  frames.push({
    rows: [makeRow(right, dup ? ch : null, false)],
    lines: [11, 12, 13],
    vars: { left, right, incoming: `'${ch}'`, [`count['${ch}']`]: count.get(ch), best },
    caption: dup
      ? `加入 '${ch}' 后 count = ${count.get(ch)} > 1，需要收缩左端！`
      : `加入 '${ch}' 后无重复`,
    title: `右扩 right=${right}（'${ch}'）${dup ? '：出现重复！' : ''}`,
    text: dup
      ? `窗口内已有 \`'${ch}'\`，进入 \`while (count[incoming] > 1)\` 逐个移除左端字符。`
      : `\`count['${ch}'] = 1\`，窗口内仍无重复字符。`,
  });

  while (count.get(ch) > 1) {
    const out = s[left];
    count.set(out, count.get(out) - 1);
    const oldL = left;
    left++;
    frames.push({
      rows: [makeRow(right, count.get(ch) > 1 ? ch : null, false)],
      lines: [15, 16, 17],
      vars: { left, right, outgoing: `'${out}'`, [`count['${ch}']`]: count.get(ch), best },
      caption: `移除 arr[${oldL}]='${out}'，left 移到 ${left}`,
      title: `左缩：移出 '${out}'`,
      text: `执行 \`--count['${out}']\` 并 \`++left\`。${count.get(ch) > 1 ? `\`'${ch}'\` 仍有 ${count.get(ch)} 个，继续收缩。` : `\`'${ch}'\` 次数降回 1，窗口恢复合法！`}`,
    });
  }

  const curLen = right - left + 1;
  if (curLen > best) {
    best = curLen;
    bestL = left;
    bestR = right;
  }
  frames.push({
    rows: [makeRow(right, null, false)],
    line: 19,
    vars: { left, right, 窗口长度: curLen, best },
    caption: `合法窗口 "${s.slice(left, right + 1)}" 长度 = ${curLen}，best = ${best}`,
    title: `更新 best = ${best}`,
    text: `当前窗口 \`[${left}, ${right}]\` 长度 \`${right} - ${left} + 1 = ${curLen}\`。`,
  });
}

frames.push({
  rows: [makeRow(n, null, true)],
  line: 21,
  vars: { best, 示例子串: `"${s.slice(bestL, bestR + 1)}"` },
  caption: `最长无重复连续招式 "${s.slice(bestL, bestR + 1)}"，长度 = ${best}`,
  title: `结束：返回 best = ${best}`,
  text: '每个字符最多被 `right` 和 `left` 各扫一次，时间复杂度 O(n)，空间复杂度 O(1)（256 格定长计数数组）。',
  tone: 'success',
});
return frames;
"""

PARSE_JS = r"""
const s = String(text);
if (s.length > 14) throw new Error('字符串长度请不超过 14 个字符');
return { s };
"""

SPEC = {
    "id": "LCR167",
    "title": "LCR 167 招式拆解 I（无重复最长子串 · 滑动窗口）",
    "code": CODE,
    "input_label": "选动作串：",
    "custom_placeholder": "任意字符串（0~14 个字符），如：pwwkew",
    "legend": LEGEND,
    "cases": [
        {"label": "示例1 dbascDdad → 6", "input": {"s": "dbascDdad"}, "customText": "dbascDdad"},
        {"label": "示例2 KKK → 1", "input": {"s": "KKK"}, "customText": "KKK"},
        {"label": "示例3 pwwkew → 3", "input": {"s": "pwwkew"}, "customText": "pwwkew"},
        {"label": "空串 \"\" → 0", "input": {"s": ""}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
