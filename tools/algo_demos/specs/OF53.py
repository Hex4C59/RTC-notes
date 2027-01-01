# 展示版代码与 labs/algorithms/leetcode-cpp/submit/OF53.hpp 等价（拆行便于逐行高亮；不改动 submit 原文件）
CODE = """\
#include <vector>
class Solution {
public:
    int findDuplicate(std::vector<int>& numbers) {
        for (int i = 0; i < (int)numbers.size(); ++i) {
            while (numbers[i] != i) {
                int j = numbers[i];
                if (j < 0 || j >= (int)numbers.size()) return -1;
                if (numbers[j] == j) return j;
                std::swap(numbers[i], numbers[j]);
            }
        }
        return -1;
    }
};"""

LEGEND = [
    {"type": "badge", "color": "blue", "text": "i（当前检查位置）"},
    {"type": "badge", "color": "orange", "text": "j = numbers[i]（它应归位的下标）"},
    {"type": "fill", "color": "green", "text": "已归位（numbers[k] == k）"},
    {"type": "fill", "color": "rose", "text": "冲突！发现重复值或越界"},
]

GENERATOR_JS = r"""
const arr = input.nums.slice();
const n = arr.length;
const frames = [];

const makeCells = (i, j, dupIdx) =>
  arr.map((v, k) => {
    if (k === dupIdx) return { v, cls: 'warn' };
    if (k === i || k === j) return { v, cls: 'compare' };
    if (v === k) return { v, cls: 'answer' };
    return { v, cls: '' };
  });

frames.push({
  array: makeCells(-1, -1, -1),
  arrayLabel: 'nums',
  line: 5,
  vars: { n },
  caption: `值域 0..${n - 1}，尝试把每个值 v 放回下标 v 处；撞到同值即找到重复`,
  title: '原地归位法（抽屉原理）',
  text: '如果没有重复，排完后一定满足 `numbers[k] == k`。交换时如果发现目标槽位 `numbers[j]` 已经是 `j`，说明出现了重复数字！'
});

for (let i = 0; i < n; i++) {
  while (arr[i] !== i) {
    const j = arr[i];
    if (j < 0 || j >= n) {
      frames.push({
        array: makeCells(i, -1, i),
        arrayLabel: 'nums',
        pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }],
        line: 8,
        vars: { i, j, ret: -1 },
        caption: `值 j=${j} 越出 [0, ${n - 1}]，返回 -1`,
        title: `边界：发现越界值 ${j} → 返回 -1`,
        text: '第 8 行守卫避免数组越界访问，返回 `-1`。',
        tone: 'warn'
      });
      return frames;
    }
    if (arr[j] === j) {
      frames.push({
        array: makeCells(-1, -1, j),
        arrayLabel: 'nums',
        pointers: [
          { idx: i, label: `i=${i}`, pos: 'top', color: 'blue' },
          { idx: j, label: `j=${j}`, pos: 'bottom', color: 'orange' }
        ],
        line: 9,
        vars: { i, j, 'nums[i]': arr[i], 'nums[j]': arr[j], ret: j },
        caption: `想把 ${j} 归位到下标 ${j}，但那里已经是 ${j} → 找到重复值 ${j}！`,
        title: `结束：发现重复数字 ${j}`,
        text: `第 9 行命中 \`numbers[${j}] == ${j}\`，说明 \`${j}\` 至少出现两次。全程原地交换，时间 O(n)、空间 O(1)。`,
        tone: 'success'
      });
      return frames;
    }
    const oldJ = arr[j];
    const tmp = arr[i]; arr[i] = arr[j]; arr[j] = tmp;
    frames.push({
      array: makeCells(i, j, -1),
      arrayLabel: 'nums',
      pointers: [
        { idx: i, label: `i=${i}`, pos: 'top', color: 'blue' },
        { idx: j, label: `j=${j}`, pos: 'bottom', color: 'orange' }
      ],
      line: 10,
      vars: { i, j, swapped: `${j} ↔ ${oldJ}` },
      caption: `交换 nums[${i}] 与 nums[${j}]：把 ${j} 放回下标 ${j}，把 ${oldJ} 换到 i=${i}`,
      title: `交换归位：${j} 回到下标 ${j}`,
      text: `每次交换都让**至少一个**数字归位（\`numbers[${j}] = ${j}\`），因此总交换次数不超过 \`n\`。`
    });
  }
  frames.push({
    array: makeCells(i, -1, -1),
    arrayLabel: 'nums',
    pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }],
    line: 6,
    vars: { i, 'nums[i]': arr[i] },
    caption: `下标 ${i} 已就位（nums[${i}] == ${i}），前进 i`,
    title: `i=${i} 已归位，继续`,
    text: `当前 \`numbers[${i}] == ${i}\`，跳过 while 循环检查下一格。`
  });
}

frames.push({
  array: makeCells(-1, -1, -1),
  arrayLabel: 'nums',
  line: 13,
  vars: { ret: -1 },
  caption: '全部归位且未发生冲突，没有重复数字 → 返回 -1',
  title: '结束：无重复数字（-1）',
  text: '所有位置均满足 `numbers[k] == k`。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const arr = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (!arr.length || arr.length > 10 || arr.some(x => !Number.isInteger(x))) {
  throw new Error('请输入 1~10 个整数，如：2 3 1 0 2 5 3');
}
return { nums: arr };
"""

SPEC = {
    "id": "OF53",
    "title": "OF53 数组中重复的数字（原地交换归位）",
    "code": CODE,
    "input_label": "选数组：",
    "custom_placeholder": "空格分隔整数（1~10 个），如：2 3 1 0 2 5 3",
    "legend": LEGEND,
    "cases": [
        {"label": "经典 [2,3,1,0,2,5,3]", "input": {"nums": [2, 3, 1, 0, 2, 5, 3]}, "customText": "2 3 1 0 2 5 3"},
        {"label": "立刻碰撞 [1,1,0]", "input": {"nums": [1, 1, 0]}, "customText": "1 1 0"},
        {"label": "无重复 [0,1,2,3] → -1", "input": {"nums": [0, 1, 2, 3]}, "customText": "0 1 2 3"},
        {"label": "越界守卫 [0,5,1] → -1", "input": {"nums": [0, 5, 1]}, "customText": "0 5 1"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
