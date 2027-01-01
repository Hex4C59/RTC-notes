from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = (ROOT / "labs/algorithms/leetcode-cpp/submit/LCR189.hpp").read_text(encoding="utf-8").strip()

LEGEND = [
    {"type": "fill", "color": "blue", "text": "向下递归展开（继续调用 target - 1）"},
    {"type": "fill", "color": "orange", "text": "target == 0 触发 && 短路，不再递归"},
    {"type": "fill", "color": "green", "text": "回溯累加完成并向上返回的结果"},
]

GENERATOR_JS = r"""
const n = input.target;
const frames = [];

const buildGraph = (levels, phase, activeIdx) => {
  const count = levels.length;
  const maxW = 580;
  const stepX = count > 1 ? Math.min(82, Math.floor((maxW - 80) / (count - 1))) : 0;
  const startX = Math.round(maxW / 2 - ((count - 1) * stepX) / 2);
  const nodes = [];
  const edges = [];
  levels.forEach((lv, i) => {
    let cls = '';
    const badges = [];
    if (lv.val === 0 && (phase === 'base' || i === activeIdx)) {
      cls = 'compare';
      badges.push({ text: '短路停止', color: 'orange' });
    } else if (lv.done) {
      cls = 'answer';
      if (i === activeIdx) badges.push({ text: `返回 ${lv.ret}`, color: 'green' });
    } else if (i === activeIdx) {
      cls = 'active';
      badges.push({ text: `调用 f(${lv.val})`, color: 'blue' });
    } else {
      cls = 'active';
    }
    nodes.push({
      id: 'c' + i,
      x: startX + i * stepX,
      y: 115,
      w: 58,
      h: 46,
      label: `f(${lv.val})`,
      sub: lv.done ? `=${lv.ret}` : '待返回',
      cls,
      badges
    });
    if (i > 0) {
      edges.push({
        from: lv.done && phase === 'up' ? 'c' + i : 'c' + (i - 1),
        to: lv.done && phase === 'up' ? 'c' + (i - 1) : 'c' + i,
        color: lv.done && phase === 'up' ? 'green' : 'blue',
        width: 1.8
      });
    }
  });
  return { width: maxW, height: 215, nodes, edges };
};

const levels = [];
for (let k = n; k >= 0; k--) {
  levels.push({ val: k, done: false, ret: null });
  if (k === 0) {
    levels[levels.length - 1].done = true;
    levels[levels.length - 1].ret = 0;
    frames.push({
      graph: buildGraph(levels, 'base', levels.length - 1),
      lines: [4, 5],
      vars: { target: 0, '短路条件': '0 && (...) → 假', '返回': 0 },
      caption: 'target == 0：逻辑与 && 左侧为假，右侧递归不再执行，直接返回 0',
      title: '触底短路：f(0) 返回 0',
      text: '利用短路求值 `target && (...)` 替代 `if (target == 0)`，阻止继续向负数递归。',
      tone: 'warn'
    });
  } else {
    frames.push({
      graph: buildGraph(levels, 'down', levels.length - 1),
      line: 4,
      vars: { target: k, '表达式': `${k} && (${k} += f(${k - 1}))` },
      caption: `target=${k} 非零 → 执行右侧递归调用 f(${k - 1})`,
      title: `向下递归：f(${k}) 调用 f(${k - 1})`,
      text: `\`${k}\` 为真，继续计算 \`mechanicalAccumulator(${k - 1})\`，当前栈帧等待子调用返回值。`
    });
  }
}

for (let i = levels.length - 2; i >= 0; i--) {
  const childRet = levels[i + 1].ret;
  const k = levels[i].val;
  levels[i].ret = k + childRet;
  levels[i].done = true;
  frames.push({
    graph: buildGraph(levels, 'up', i),
    lines: [4, 5],
    vars: { target: k, '子调用返回': childRet, '累加后': levels[i].ret },
    caption: `回溯：target = ${k} + ${childRet} = ${levels[i].ret}，返回 ${levels[i].ret}`,
    title: `回溯返回：f(${k}) = ${levels[i].ret}`,
    text: `\`f(${k - 1})\` 返回 \`${childRet}\`，当前层执行 \`target += ${childRet}\` 得到 \`${levels[i].ret}\` 并向上返回。`,
    tone: i === 0 ? 'success' : 'info'
  });
}

frames.push({
  graph: buildGraph(levels, 'up', 0),
  line: 5,
  vars: { target: n, '返回总和': levels[0].ret, '校验 n*(n+1)/2': (n * (n + 1)) / 2 },
  caption: `返回 1 + 2 + ... + ${n} = ${levels[0].ret}`,
  title: `结束：返回 ${levels[0].ret}`,
  text: `全程只用了加法、递归与短路 \`&&\`，没有使用乘除、\`if\` 或循环。时间 O(n)，递归栈空间 O(n)。`,
  tone: 'success'
});
return frames;
"""

PARSE_JS = r"""
const target = Number(String(text).trim());
if (!Number.isInteger(target) || target < 0 || target > 8) {
  throw new Error('为便于展示完整调用栈，请输入 0~8 的整数 target，如：5');
}
return { target };
"""

SPEC = {
    "id": "LCR189",
    "title": "LCR 189 设计机械累加器（短路递归）",
    "code": CODE,
    "input_label": "选 target：",
    "custom_placeholder": "0~8 的整数，如：5",
    "legend": LEGEND,
    "cases": [
        {"label": "示例 1 (target=5 → 15)", "input": {"target": 5}, "customText": "5"},
        {"label": "示例 2 (target=7 → 28)", "input": {"target": 7}, "customText": "7"},
        {"label": "边界 (target=1 → 1)", "input": {"target": 1}, "customText": "1"},
        {"label": "边界短路 (target=0 → 0)", "input": {"target": 0}, "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
