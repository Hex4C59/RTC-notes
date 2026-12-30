from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/169.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("if (value == candidate) {", "else if (value == candidate) {")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "index（当前读到的下标）"},
    {"type": "fill", "color": "orange", "text": "本轮读到的数 value"},
    {"type": "fill", "color": "blue", "text": "当前候选数 candidate"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "index（当前读到的下标）"},
    {"type": "fill", "color": "orange", "text": "本轮读到的数 value（else if 跳过计数）"},
    {"type": "fill", "color": "rose", "text": "balance 异常或错法误选的候选数"},
]

GENERATOR_JS = r"""
const nums = input.nums;
const n = nums.length;
const buggy = modeKey === 'buggy';
const L = (m, b) => buggy ? b : m;

const bruteMajority = () => {
  for (const x of nums) {
    let c = 0;
    for (const y of nums) if (y === x) c++;
    if (c > n / 2) return x;
  }
  return null;
};
const correctAns = bruteMajority();

let candidate = 0, balance = 0;
const frames = [];

frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v })), pointers: [{ idx: 0, label: 'i=0', pos: 'top', color: 'blue' }], boxes: [] },
    { label: '候选', cells: [], pointers: [], boxes: [] }
  ],
  lines: [7, 8],
  vars: { candidate: 0, balance: 0 },
  caption: '候选数 candidate = 0，票数余量 balance = 0（平衡为 0 表示前面配对抵消完了）',
  title: '初始化 candidate = 0，balance = 0',
  text: '把两个不同的数想象成互相抵消一票。多数元素出现次数超过一半，所以无论怎么两两配对抵消，最后剩下的候选一定是它。`balance` 记录当前候选数还没被抵消的净票数。'
});

for (let i = 0; i < n; i++) {
  const value = nums[i];
  const beforeBal = balance;
  const prevCand = candidate;
  const reset = beforeBal === 0;
  if (reset) candidate = value;

  const cells1 = nums.map((v, j) => ({ v, cls: j === i ? 'compare' : (j < i ? 'dim' : '') }));
  if (reset) {
    frames.push({
      rows: [
        { label: 'nums', cells: cells1, pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
        { label: '候选', cells: [{ v: candidate, cls: 'active' }], pointers: [], boxes: [] }
      ],
      lines: [10, 11],
      vars: { value, candidate, balance, 动作: buggy ? '只换候选，跳过 ++' : '换候选' },
      caption: `balance 为 0：候选换成 nums[${i}] = ${value}`,
      title: buggy ? `balance=0 选 ${value} 当候选，但 else if 跳过了自增` : `余量清零，选 ${value} 当新候选`,
      text: buggy
        ? `第 10 行 \`balance == 0\` 成立，执行第 11 行把 candidate 改成 ${value}。错法把第 13 行写成了 \`else if\`，所以第 10–12 行执行完后直接跳过了后面的计数分支，balance 仍是 ${balance}，下一轮又会重选候选。`
        : `前面未抵消的票数刚好用完（balance = 0），第 10 行成立，第 11 行令 \`candidate = ${value}\`。接下来看当前这个 value 是否等于 candidate。`,
      tone: buggy ? 'warn' : 'info'
    });
  } else {
    frames.push({
      rows: [
        { label: 'nums', cells: cells1, pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
        { label: '候选', cells: [{ v: candidate, cls: 'active' }], pointers: [], boxes: [] }
      ],
      line: 10,
      vars: { value, candidate, balance: beforeBal },
      caption: `balance = ${beforeBal} ≠ 0，保留当前候选 ${candidate}`,
      title: '余量不为 0：不更换候选',
      text: `第 10 行 \`balance == 0\` 不成立，跳过第 11 行，继续用候选数 ${candidate} 来核对当前读到的 ${value}。`
    });
  }

  const doCount = !buggy || !reset;
  if (doCount) {
    const same = value === candidate;
    if (same) balance++; else balance--;
    const badNeg = buggy && balance < 0;
    frames.push({
      rows: [
        { label: 'nums', cells: cells1.map((c, j) => j === i ? { v: value, cls: badNeg ? 'warn' : (same ? 'compare' : 'dim') } : c), pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }], boxes: [] },
        { label: '候选', cells: [{ v: candidate, cls: badNeg ? 'warn' : 'active' }], pointers: [], boxes: [] }
      ],
      lines: same ? [13, 14] : [13, 16],
      vars: { value, candidate, balance },
      caption: same ? `${value} == 候选 ${candidate}：balance 加 1 → ${balance}` : `${value} ≠ 候选 ${candidate}：balance 减 1 → ${balance}`,
      title: same ? `同票：++balance（现为 ${balance}）` : `异票抵消：--balance（现为 ${balance}）`,
      text: badNeg
        ? `错法里 balance 变成了 ${balance}（负数）。一旦 balance 为负，后面第 10 行 \`balance == 0\` 很难再回到 0，候选数和余量的对应关系彻底乱掉。`
        : (same
          ? `当前值 ${value} 与候选数相同，第 14 行 \`++balance\` 把净票数加 1。`
          : `当前值 ${value} 与候选数不同，第 16 行 \`--balance\` 拿一个候选数抵消掉它。`),
      tone: badNeg ? 'warn' : 'info'
    });
  }
}

const wrong = buggy && candidate !== correctAns;
frames.push({
  rows: [
    { label: 'nums', cells: nums.map(v => ({ v: v, cls: v === candidate ? 'answer' : 'dim' })), pointers: [], boxes: [] },
    { label: '候选', cells: [{ v: candidate, cls: wrong ? 'warn' : 'answer' }], pointers: [], boxes: [] }
  ],
  line: 19,
  vars: wrong ? { candidate, 错法结果: candidate, 正确答案: correctAns } : { candidate, balance, 正确答案: correctAns },
  caption: `循环结束，返回 candidate = ${candidate}`,
  title: wrong ? `错法结果：返回 ${candidate}，正确答案应为 ${correctAns}` : (buggy ? `本例返回 candidate = ${candidate}（碰巧答对）` : `返回 candidate = ${candidate}`),
  text: wrong
    ? `错法因为 \`else if\` 让 balance 长时间停在 0，每次都把候选改成刚读到的数（相当于追着最后一个数跑），最终返回 ${candidate}。本题真正的多数元素是 ${correctAns}。`
    : (buggy
      ? `这个数组碰巧是错法也能答对的少数情况（错法最后停在了 ${candidate}，恰好就是多数元素），结论碰巧正确不代表逻辑对。切到「错法典型 [2,2,1,2,3,2,1]」就能看到它返回 1 而正确答案是 2。`
      : `所有元素处理完，最后保留的候选数是 ${candidate}，在出现次数超过 ⌊n/2⌋ 的前提下它就是多数元素。`),
  tone: wrong ? 'warn' : (buggy ? 'info' : 'success')
});
return frames;
"""

PARSE_JS = r"""
const parts = text.trim().split(/\s+/).filter(Boolean);
if (!parts.length) throw new Error('请输入非空整数数组');
if (parts.length > 20) throw new Error('最多演示 20 个元素');
const nums = parts.map(Number);
if (nums.some(x => !Number.isFinite(x) || !Number.isInteger(x))) throw new Error('数组元素必须是整数');
return { nums: nums };
"""

SPEC = {
    "id": "169",
    "title": "力扣 169 多数元素（Boyer-Moore 投票消去）",
    "modes": [
        {"key": "main", "label": "与提交版一致（投票消去）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "常见错法：第二个 if 写成 else if", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "input_label": "选数组：",
    "custom_placeholder": "格式: 整数数组（保证有众数），如 2 2 1 1 1 2 2",
    "cases": [
        {"label": "示例1 [3,2,3]", "input": {"nums": [3, 2, 3]}, "customText": "3 2 3"},
        {"label": "示例2 [2,2,1,1,1,2,2]", "input": {"nums": [2, 2, 1, 1, 1, 2, 2]}, "customText": "2 2 1 1 1 2 2"},
        {"label": "手算 [3,1,2,2,3,2,2]", "input": {"nums": [3, 1, 2, 2, 3, 2, 2]}, "customText": "3 1 2 2 3 2 2"},
        {"label": "错法典型 [2,2,1,2,3,2,1]", "input": {"nums": [2, 2, 1, 2, 3, 2, 1]}, "customText": "2 2 1 2 3 2 1"},
        {"label": "全相同 [4,4,4]", "input": {"nums": [4, 4, 4]}, "customText": "4 4 4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
