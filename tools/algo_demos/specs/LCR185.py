from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR185.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "上一轮旧总和 counts[sum]"},
    {"type": "fill", "color": "orange", "text": "本轮累加后的路线数 next"},
    {"type": "fill", "color": "green", "text": "最终概率（counts[sum] / 6^num）"},
]

GENERATOR_JS = r"""
const num = input.num;
let counts = new Array(6 * num + 1).fill(0);
counts[0] = 1;
let outcomes = 1;
const frames = [];

const sliceRow = (arr, start, end, clsFn, prefix) => {
  const cells = [];
  for (let s = start; s <= end; s++) {
    cells.push({
      v: arr[s],
      text: `${s}:${arr[s]}`,
      hideIndex: true,
      cls: clsFn(s, arr[s])
    });
  }
  return { label: prefix, cells };
};

frames.push({
  rows: [sliceRow(counts, 0, 0, () => 'active', 'counts')],
  lines: [6, 7, 8],
  vars: { num, dice: 0, outcomes: 1 },
  caption: '初始状态：掷 0 枚骰子得到总和 0 的路线数为 1（counts[0] = 1）',
  title: `初始化 DP 表（num = ${num}）`,
  text: '格子里显示 `点数和:路线数`。每多掷 1 枚骰子，就用旧表每个总和加上面值 `1..6` 去累加新表 `next`。'
});

for (let dice = 1; dice <= num; dice++) {
  const next = new Array(6 * num + 1).fill(0);
  const oldLo = dice - 1, oldHi = 6 * (dice - 1);
  if (dice <= 2) {
    // 前 2 枚展示旧总和逐项向 +1..+6 贡献
    for (let sum = oldLo; sum <= oldHi; sum++) {
      for (let face = 1; face <= 6; face++) {
        next[sum + face] += counts[sum];
      }
      frames.push({
        rows: [
          sliceRow(counts, oldLo, oldHi, s => s === sum ? 'active' : 'dim', 'counts'),
          sliceRow(next, dice, Math.min(6 * dice, 18), (s, v) => (s >= sum + 1 && s <= sum + 6) ? 'compare' : (v > 0 ? '' : 'placeholder'), 'next')
        ],
        lines: [11, 12, 13],
        vars: { dice, sum, [`counts[${sum}]`]: counts[sum], '贡献范围': `${sum + 1}..${sum + 6}` },
        caption: `第 ${dice} 枚：旧总和 ${sum}（${counts[sum]} 条路线）分别加 1..6，更新 next[${sum + 1}..${sum + 6}]`,
        title: `dice=${dice}：从 sum=${sum} 扩展`,
        text: `\`counts[${sum}] = ${counts[sum]}\` 加上骰面 \`1~6\` 后，给 \`next[${sum + 1}]\` 到 \`next[${sum + 6}]\` 各加 \`${counts[sum]}\`。`
      });
    }
  } else {
    for (let sum = oldLo; sum <= oldHi; sum++) {
      for (let face = 1; face <= 6; face++) next[sum + face] += counts[sum];
    }
  }
  counts = next;
  outcomes *= 6;
  const shownHi = Math.min(6 * dice, num === 4 ? 24 : 18);
  frames.push({
    rows: [sliceRow(counts, dice, shownHi, (s, v) => v > 0 ? 'compare' : 'placeholder', 'counts')],
    lines: [16, 17],
    vars: { dice, outcomes, '范围': `${dice}..${6 * dice}`, '最高频次': Math.max(...counts) },
    caption: `完成第 ${dice} 枚：counts.swap(next)，总路线数 outcomes = 6^${dice} = ${outcomes}`,
    title: `第 ${dice} 枚汇总完成（outcomes=${outcomes}）`,
    text: `当前总和范围 \`${dice}..${6 * dice}\` 共 \`${5 * dice + 1}\` 个取值，频次呈中间高、两端低的对称分布。`
  });
}

const probCells = [];
for (let sum = num; sum <= 6 * num; sum++) {
  const p = (counts[sum] / outcomes).toFixed(4).replace(/\.?0+$/, '');
  probCells.push({
    v: p,
    text: `${sum}:${p}`,
    hideIndex: true,
    cls: 'answer'
  });
}
// 避免单行太宽，拆成最多 10 格一行
const probRows = [];
for (let i = 0; i < probCells.length; i += 10) {
  probRows.push({ label: i === 0 ? 'prob' : '', cells: probCells.slice(i, i + 10) });
}
const midSum = Math.floor((7 * num) / 2);
frames.push({
  rows: probRows,
  lines: [20, 21, 23],
  vars: { num, outcomes, '长度': 5 * num + 1, [`示例 P(${midSum})`]: (counts[midSum] / outcomes).toFixed(5) },
  caption: `统一除以 outcomes = ${outcomes}，返回 ${5 * num + 1} 个概率（总和 ≈ 1）`,
  title: `结束：得到 ${num} 枚骰子的概率分布`,
  text: `每个总和的路线数除以 \`6^${num} = ${outcomes}\` 即为概率，最中间的总和 \`${midSum}\` 出现概率最高（\`${counts[midSum]}/${outcomes}\`）。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const num = Number(String(text).trim());
if (!Number.isInteger(num) || num < 1 || num > 4) {
  throw new Error('为便于表格展示，请输入 1~4 的整数 num，如：2');
}
return { num };
"""

SPEC = {
    "id": "LCR185",
    "title": "LCR 185 统计结果概率（滚动数组 DP）",
    "code": CODE,
    "input_label": "选骰子数：",
    "custom_placeholder": "1~4 的整数 num，如：2",
    "legend": LEGEND,
    "cases": [
        {"label": "num = 2（手算经典）", "input": {"num": 2}, "customText": "2"},
        {"label": "num = 1（边界单骰）", "input": {"num": 1}, "customText": "1"},
        {"label": "num = 3（示例 1）", "input": {"num": 3}, "customText": "3"},
        {"label": "num = 4（四骰分布）", "input": {"num": 4}, "customText": "4"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
