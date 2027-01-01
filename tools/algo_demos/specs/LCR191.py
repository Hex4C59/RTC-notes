from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR191.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "正向扫描：写入左侧乘积 prefix"},
    {"type": "fill", "color": "green", "text": "反向扫描：乘上右侧乘积 suffix 得最终答案"},
]

GENERATOR_JS = r"""
const a = input.arrayA.slice();
const n = a.length;
const res = new Array(n).fill(1);
const frames = [];

frames.push({
  rows: [
    { label: 'arrayA', cells: a.map(v => ({ v })) },
    { label: 'result', cells: res.map(v => ({ v })) }
  ],
  lines: [6, 7],
  vars: { n, prefix: 1 },
  caption: '初始化 result 全为 1；每个位置答案 = 左侧所有数乘积 × 右侧所有数乘积',
  title: '初始化 result 与 prefix = 1',
  text: '不用除法，天然避免数组中出现 `0` 时的除零问题。空乘积规定为 `1`。'
});

let prefix = 1;
for (let i = 0; i < n; i++) {
  const usedPrefix = prefix;
  res[i] = usedPrefix;
  prefix *= a[i];
  frames.push({
    rows: [
      {
        label: 'arrayA',
        cells: a.map((v, k) => ({ v, cls: k === i ? 'active' : (k < i ? 'dim' : '') })),
        pointers: [{ idx: i, label: `i=${i}`, pos: 'top', color: 'blue' }]
      },
      {
        label: 'result',
        cells: res.map((v, k) => ({ v, cls: k <= i ? 'active' : '' }))
      }
    ],
    lines: [9, 10],
    vars: { i, 'arrayA[i]': a[i], '写入 result[i]': usedPrefix, '更新后 prefix': prefix },
    caption: `正向第 ${i} 格：先写 result[${i}] = ${usedPrefix}，再把 arrayA[${i}]=${a[i]} 乘进 prefix → ${prefix}`,
    title: `正向写入 result[${i}] = ${usedPrefix}`,
    text: `\`result[${i}]\` 只存 \`i\` **严格左边**的乘积 \`${usedPrefix}\`，不包含 \`arrayA[${i}]\` 自己。`
  });
}

let suffix = 1;
frames.push({
  rows: [
    { label: 'arrayA', cells: a.map(v => ({ v })) },
    { label: 'result', cells: res.map(v => ({ v, cls: 'active' })) }
  ],
  line: 12,
  vars: { suffix: 1 },
  caption: '正向完成！开始从右向左维护 suffix = 1，把右侧乘积补乘进 result',
  title: '准备反向扫描：suffix = 1',
  text: `现在 \`result\` 中存好了每个位置的左乘积 \`[${res.join(', ')}]\`。`
});

for (let i = n; i > 0; i--) {
  const idx = i - 1;
  const oldVal = res[idx];
  const usedSuffix = suffix;
  res[idx] = oldVal * usedSuffix;
  suffix *= a[idx];
  frames.push({
    rows: [
      {
        label: 'arrayA',
        cells: a.map((v, k) => ({ v, cls: k === idx ? 'compare' : (k > idx ? 'dim' : '') })),
        pointers: [{ idx, label: `index=${idx}`, pos: 'top', color: 'green' }]
      },
      {
        label: 'result',
        cells: res.map((v, k) => ({ v, cls: k >= idx ? 'answer' : 'active' }))
      }
    ],
    lines: [14, 15, 16],
    vars: { index: idx, '原左乘积': oldVal, 'suffix': usedSuffix, '新 result': res[idx], '更新后 suffix': suffix },
    caption: `反向第 ${idx} 格：result[${idx}] = ${oldVal} × ${usedSuffix} = ${res[idx]}；suffix 更新为 ${suffix}`,
    title: `反向补乘 result[${idx}] = ${res[idx]}`,
    text: `将左乘积 \`${oldVal}\` 乘上严格右侧的乘积 \`${usedSuffix}\` 得到最终答案 \`${res[idx]}\`，然后才把 \`arrayA[${idx}] = ${a[idx]}\` 乘进 \`suffix\`。`
  });
}

frames.push({
  rows: [
    { label: 'arrayA', cells: a.map(v => ({ v, cls: 'dim' })) },
    { label: 'result', cells: res.map(v => ({ v, cls: 'answer' })) }
  ],
  line: 18,
  vars: { '返回': `[${res.join(', ')}]` },
  caption: `返回 [${res.join(', ')}]（两次扫描，时间 O(n)，额外空间 O(1)）`,
  title: `结束：返回 [${res.join(', ')}]`,
  text: '不含除法，遇到 1 个或 2 个 `0` 都能直接给出正确结果。',
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const nums = String(text).trim().split(/[\s,，]+/).filter(Boolean).map(Number);
if (nums.length < 2 || nums.length > 8 || nums.some(x => !Number.isInteger(x) || Math.abs(x) > 20)) {
  throw new Error('请输入 2~8 个绝对值不超过 20 的整数，如：2 4 6 8 10');
}
return { arrayA: nums };
"""

SPEC = {
    "id": "LCR191",
    "title": "LCR 191 按规则计算统计结果（前缀 × 后缀乘积）",
    "code": CODE,
    "input_label": "选数组：",
    "custom_placeholder": "2~8 个整数，如：2 4 6 8 10",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 [2,4,6,8,10]", "input": {"arrayA": [2, 4, 6, 8, 10]}, "customText": "2 4 6 8 10"},
        {"label": "讲解例 [2,4,6,8]", "input": {"arrayA": [2, 4, 6, 8]}, "customText": "2 4 6 8"},
        {"label": "含 1 个 0 [2,0,4]", "input": {"arrayA": [2, 0, 4]}, "customText": "2 0 4"},
        {"label": "含 2 个 0 [0,0,3]", "input": {"arrayA": [0, 0, 3]}, "customText": "0 0 3"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
