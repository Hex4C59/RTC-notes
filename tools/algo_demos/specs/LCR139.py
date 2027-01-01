from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR139.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "badge", "color": "blue", "text": "read（当前扫描下标）"},
    {"type": "badge", "color": "orange", "text": "oddCount（下一位奇数落点）"},
    {"type": "fill", "color": "green", "text": "已确认位于左侧的奇数区 [0, oddCount)"},
    {"type": "fill", "color": "purple", "text": "本步发生交换的格"},
]

GENERATOR_JS = r"""
const a = input.nums.slice();
const frames = [];

const makeRow = (oddCount, read, swapped = []) => ({
  label: 'actions',
  cells: a.map((v, i) => {
    let cls = '';
    if (swapped.includes(i)) cls = 'written';
    else if (i < oddCount) cls = 'answer';
    else if (i === read) cls = 'active';
    else if (read >= 0 && i < read) cls = 'dim';
    return { v, cls };
  }),
  pointers: [
    ...(oddCount >= 0 && oddCount <= a.length ? [{ idx: oddCount, label: `oddCount=${oddCount}`, pos: 'bottom', color: 'orange' }] : []),
    ...(read >= 0 && read < a.length ? [{ idx: read, label: `read=${read}`, pos: 'top', color: 'blue' }] : []),
  ],
  boxes: oddCount > 0 ? [{ from: 0, to: oddCount - 1, label: '奇数区', color: 'green', style: 'dashed' }] : [],
});

frames.push({
  rows: [makeRow(0, a.length ? 0 : -1)],
  line: 7,
  vars: { n: a.length, oddCount: 0 },
  caption: '维护不变量：区间 [0, oddCount) 全是奇数，[oddCount, read) 全是偶数',
  title: `开始重排数组 [${a.join(', ')}]`,
  text: '快指针 `read` 从左向右扫一遍；每遇到奇数，就与 `oddCount` 位置交换，然后让 `oddCount` 右移一格。'
});

let oddCount = 0;
for (let read = 0; read < a.length; read++) {
  const val = a[read];
  const isOdd = val % 2 !== 0;
  frames.push({
    rows: [makeRow(oddCount, read)],
    line: 9,
    vars: { read, oddCount, 'actions[read]': val, '奇偶': isOdd ? '奇数' : '偶数' },
    caption: `检查 actions[${read}] = ${val}：${isOdd ? '是奇数，准备换到 oddCount=' + oddCount : '是偶数，跳过不交换'}`,
    title: `检查下标 ${read}（值 ${val}）`,
    text: isOdd
      ? `\`${val} % 2 != 0\` 成立，需要把它交换到奇数区末尾下标 \`${oddCount}\`。`
      : `\`${val}\` 是偶数，留在 \`[oddCount, read]\` 偶数区即可，\`oddCount\` 不动。`
  });

  if (isOdd) {
    const prev = a[oddCount];
    a[oddCount] = a[read];
    a[read] = prev;
    const swapped = oddCount === read ? [read] : [oddCount, read];
    const oldOdd = oddCount;
    oddCount++;
    frames.push({
      rows: [makeRow(oddCount, read, swapped)],
      lines: [10, 11],
      vars: { read, swap: `${oldOdd} ↔ ${read}`, oddCount },
      caption: oldOdd === read
        ? `oddCount 与 read 重合，原地自交换 ${val}，oddCount 增至 ${oddCount}`
        : `交换下标 ${oldOdd}（原 ${prev}）与 ${read}（原 ${val}），oddCount 增至 ${oddCount}`,
      title: `奇数归位：oddCount ${oldOdd} → ${oddCount}`,
      text: `交换后区间 \`[0, ${oddCount})\` 全是奇数，原本的 \`${prev}\` 被挤到偶数区右侧。`
    });
  }
}

frames.push({
  rows: [makeRow(oddCount, -1)],
  line: 14,
  vars: { oddCount, evenStart: oddCount, result: `[${a.join(', ')}]` },
  caption: `扫描结束：前 ${oddCount} 个全为奇数，后 ${a.length - oddCount} 个全为偶数`,
  title: '结束：奇偶分区完成',
  text: `结果 \`[${a.join(', ')}]\`。全程一次遍历原地交换，时间 **O(n)**、额外空间 **O(1)**（不保证相对顺序稳定）。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const raw = String(text).trim();
if (!raw) return { nums: [] };
const nums = raw.split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length > 10 || nums.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 0~10 个整数（空格或逗号分隔），如：1 2 3 4 5');
}
return { nums };
"""

SPEC = {
    "id": "LCR139",
    "title": "LCR139 训练计划 I（奇偶分区双指针）",
    "code": CODE,
    "input_label": "选数组：",
    "custom_placeholder": "空格分隔整数（0~10 个），如：1 2 3 4 5",
    "legend": LEGEND,
    "cases": [
        {"label": "混合 [1,2,3,4,5]", "input": {"nums": [1, 2, 3, 4, 5]}, "customText": "1 2 3 4 5"},
        {"label": "偶前奇后 [2,4,1,3]", "input": {"nums": [2, 4, 1, 3]}, "customText": "2 4 1 3"},
        {"label": "含负数与 0 [0,-3,2,-1]", "input": {"nums": [0, -3, 2, -1]}, "customText": "0 -3 2 -1"},
        {"label": "空数组 []", "input": {"nums": []}, "customText": ""},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
