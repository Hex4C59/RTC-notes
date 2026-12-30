from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/274.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "if (papers >= h) return h;",
    "if (counts[h] >= h) return h;"
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "正在计数 / 检查的论文位置"},
    {"type": "badge", "color": "orange", "text": "当前档 h（counts 数组下标 0..n）"},
    {"type": "fill", "color": "orange", "text": "当前 h 档的桶"},
    {"type": "fill", "color": "green", "text": "命中条件：至少 h 篇引用次数 ≥ h"},
]

LEGEND_BUGGY = [
    {"type": "badge", "color": "orange", "text": "当前档 h"},
    {"type": "fill", "color": "orange", "text": "错法只看这一档 counts[h]"},
    {"type": "fill", "color": "rose", "text": "错法因漏加更高档而误判"},
    {"type": "fill", "color": "green", "text": "正确判断条件"},
]

PARSE_JS = r"""
const t = String(text).replace(/[\[\]]/g, '').trim();
if (!t) throw new Error('请输入至少一篇论文的引用次数，例如 3 0 6 1 5');
const citations = t.split(/[\s,，]+/).filter(Boolean).map(Number);
if (citations.length < 1 || citations.length > 8) throw new Error('请输入 1~8 篇论文的引用次数');
if (citations.some(v => !Number.isInteger(v) || v < 0 || v > 10000)) throw new Error('引用次数需为 0~10000 的整数');
return { citations };
"""

GENERATOR_JS = r"""
const cit = input.citations.slice();
const n = cit.length;
const counts = new Array(n + 1).fill(0);
const buggy = modeKey === 'buggy';
const frames = [];
let papers = 0;

const bruteH = () => {
  for (let h = n; h >= 0; h--) {
    let cnt = 0;
    for (const c of cit) if (c >= h) cnt++;
    if (cnt >= h) return h;
  }
  return 0;
};
const expectedH = bruteH();

const buildRows = (opt = {}) => {
  const r1 = cit.map((v, i) => ({
    v,
    cls: opt.citIdx === i ? 'active' : (opt.pass2 ? 'dim' : '')
  }));
  const p1 = opt.citIdx !== undefined && opt.citIdx !== null
    ? [{ idx: opt.citIdx, label: `引文=${opt.citIdx}`, pos: 'top', color: 'blue' }]
    : [];

  const r2 = counts.map((c, h) => {
    let cls = '';
    if (opt.doneFrom !== undefined && h > opt.doneFrom) cls = 'dim';
    if (opt.hlH === h) cls = opt.hlCls || 'compare';
    return { v: c, cls };
  });
  const p2 = [];
  if (opt.hlH !== undefined && opt.hlH !== null) {
    p2.push({ idx: opt.hlH, label: `h=${opt.hlH}`, pos: 'top', color: buggy && opt.badH ? 'orange' : 'orange' });
  }
  return [
    { label: '论文引用', cells: r1, pointers: p1, boxes: [] },
    { label: 'counts桶', cells: r2, pointers: p2, boxes: [] }
  ];
};

frames.push({
  rows: buildRows({ hlH: null }),
  line: 8,
  vars: { n, 桶下标范围: `0..${n}` },
  caption: `建 n + 1 = ${n + 1} 个计数桶，下标 0 到 ${n}（第 0 号桶只记录引用 0 次的论文，判断时只用 h = 1..${n}）`,
  title: '按引用次数分桶，桶下标就是候选 h',
  text: `核心观察：论文只有 n = ${n} 篇，所以 H 指数不可能超过 ${n}。引用次数达到 n 的论文在「至少 n 篇引用 ≥ n」这件事上完全等价，因此第 10 行用 std::min(value, n) 把它们全部并入第 n = ${n} 号桶。`,
  tone: 'info'
});

for (let i = 0; i < n; i++) {
  const v = cit[i];
  const b = Math.min(v, n);
  counts[b]++;
  frames.push({
    rows: buildRows({ citIdx: i, hlH: b, hlCls: 'active' }),
    line: 10,
    vars: { value: v, 'min(value,n)': b, 'counts[b]': counts[b] },
    caption: `第 ${i} 篇引用 value = ${v}：${v > n ? `${v} > n=${n}，封顶归入` : `归入`}第 ${b} 号桶，counts[${b}] = ${counts[b]}`,
    title: `给引用 ${v} 的论文投一票：counts[${b}] 变为 ${counts[b]}`,
    text: v > n ? `value = ${v} 超过 n = ${n}，std::min(${v}, ${n}) = ${n}，所以票投给第 ${n} 号桶而不是越界的下标 ${v}。` : `counts[${b}] 加 1 后表示引用次数恰好等于 ${b} 的论文有 ${counts[b]} 篇。`,
    tone: 'info'
  });
}

frames.push({
  rows: buildRows({ pass2: true }),
  line: 12,
  vars: { papers: 0, n },
  caption: `counts 统计完成：[${counts.join(', ')}]（下标 0..${n}），papers = 0，准备从 h = n 往 1 倒序累加`,
  title: '开始从高往低累计：papers 记录「引用 ≥ h」的论文总数',
  text: `引用次数 ≥ h 的论文总数 = counts[h] + counts[h+1] + … + counts[n]。所以从高往低一路把 counts[h] 加进 papers，每步 papers 恰好就是当前 h 的合格论文数。` + (buggy ? '错法下一趟忘了累加 papers，只看本档。' : ''),
  tone: 'info'
});

let found = -1;
for (let h = n; h >= 1; h--) {
  papers += counts[h];
  frames.push({
    rows: buildRows({ pass2: true, doneFrom: h, hlH: h, hlCls: 'active' }),
    line: 14,
    vars: { h, 'counts[h]': counts[h], papers },
    caption: `第 14 行累加：papers += counts[${h}]（+${counts[h]}）→ papers = ${papers}，表示引用 ≥ ${h} 的论文共有 ${papers} 篇`,
    title: `h = ${h}：把本档 ${counts[h]} 篇加进累计，得到 ${papers} 篇`,
    text: `严格大于 ${h} 的各档在上一轮已经加进 papers 了，本轮再加上恰好等于 ${h} 次的 ${counts[h]} 篇，因此 papers = ${papers} 就是「引用次数 ≥ ${h}」的论文总数。` + (buggy ? '错法虽然代码面板里也有第 14 行，但第 15 行根本不看 papers。' : ''),
    tone: 'info'
  });

  const condMain = papers >= h;
  const condBuggy = counts[h] >= h;
  const cond = buggy ? condBuggy : condMain;
  const hitWrong = buggy && cond !== condMain;

  if (cond) {
    found = h;
    frames.push({
      rows: buildRows({ pass2: true, doneFrom: h, hlH: h, hlCls: hitWrong ? 'warn' : 'answer' }),
      line: 15,
      vars: { h, 'counts[h]': counts[h], papers, 正确答案: expectedH },
      caption: buggy
        ? `错法判断 counts[${h}](${counts[h]}) >= ${h} → ${condBuggy}${hitWrong ? '（误判！papers 明明只有 ' + papers + '）' : ''}，return h = ${h} · 答案JSON：${JSON.stringify(h)}`
        : `papers(${papers}) >= h(${h}) 成立，第 15 行 return h = ${h} · 答案JSON：${JSON.stringify(h)}`,
      title: hitWrong ? `错法误判：只看单档就返回了 h = ${h}` : `第 15 行条件成立：返回 h = ${h}`,
      text: !buggy
        ? `papers = ${papers} ≥ h = ${h}，说明有至少 ${h} 篇论文引用次数都不少于 ${h}。又因为 h 是从 ${n} 往下找的第一个满足条件的值，更大的 h 已经验证不成立，所以这就是最大 H 指数。`
        : (hitWrong
          ? `错法把 if 写成 counts[h] >= h，丢掉了比 ${h} 档更高的累计部分（第 ${h} 档本身只有 ${counts[h]} 篇，但加上更高档后共有 ${papers} 篇）。这里返回了 ${h}，而正确答案应为 ${expectedH}。`
          : `本档 counts[${h}] = ${counts[h]} ≥ ${h}，错法这里返回 ${h}（与正确答案 ${expectedH} 一致，属碰巧未触发分歧）。`),
      tone: !buggy ? 'success' : (hitWrong ? 'warn' : (JSON.stringify(h) !== JSON.stringify(expectedH) ? 'warn' : 'info'))
    });
    if (buggy && h !== expectedH) {
      frames[frames.length - 1].tone = 'warn';
      frames[frames.length - 1].caption = `错法返回 ${h}（正确应为 ${expectedH}） · 答案JSON：${JSON.stringify(h)}`;
    }
    break;
  } else {
    frames.push({
      rows: buildRows({ pass2: true, doneFrom: h, hlH: h, hlCls: hitWrong ? 'warn' : '' }),
      line: 15,
      vars: { h, 'counts[h]': counts[h], papers },
      caption: buggy
        ? `错法看 counts[${h}](${counts[h]}) < ${h} 不成立，继续往下${papers >= h ? `（漏掉了 papers = ${papers} ≥ ${h} 本该在这里停下！）` : ''}`
        : `papers(${papers}) < h(${h})，${h} 篇高引论文凑不够，继续往下一档`,
      title: hitWrong ? `错法漏判：${h} 档明明凑够了，却被跳过！` : `第 15 行条件不成立，h 减 1`,
      text: hitWrong
        ? `正确标准下引用 ≥ ${h} 的论文共有 papers = ${papers} 篇（已满足 ≥ ${h}），正确版会在这里返回 h = ${h}；错法只看本档 counts[${h}] = ${counts[h]} < ${h}，把更高档累加来的贡献全漏掉了，继续往下走。`
        : (buggy ? `本档 ${counts[h]} 篇不足 ${h} 篇。` : `当前累计只有 ${papers} 篇论文引用 ≥ ${h}，不足 ${h} 篇，所以候选 h 必须调小。`),
      tone: hitWrong ? 'warn' : 'info'
    });
  }
}

if (found === -1) {
  frames.push({
    rows: buildRows({ pass2: true, hlH: null }),
    line: 17,
    vars: { papers, 循环结果: '未 return' },
    caption: `h 降到 0 仍未触发 if（h 从 ${n} 到 1 都不满足），循环结束执行第 17 行 return 0 · 答案JSON：0`,
    title: '所有档位都不够：返回 0',
    text: `0 表示不存在 h ≥ 1 使得至少 h 篇论文引用次数 ≥ h（比如所有论文引用次数都是 0）。`,
    tone: buggy && expectedH !== 0 ? 'warn' : (buggy ? 'info' : 'success')
  });
}

// 统一修正 buggy 末帧（若上面循环中因条件碰巧返回了别的值或漏判后返回）的 tone 与文案一致性
const last = frames[frames.length - 1];
if (buggy) {
  const m = last.caption.match(/答案JSON：(-?\d+)$/);
  const bOut = m ? Number(m[1]) : 0;
  const diff = bOut !== expectedH;
  last.tone = diff ? 'warn' : 'info';
  last.vars['正确答案h'] = expectedH;
  if (diff) {
    last.caption = `错法最终返回 ${bOut}，正确答案是 ${expectedH} · 答案JSON：${bOut}`;
    if (last.title.indexOf('错法') === -1) last.title = `错法返回 ${bOut} ≠ 正确 ${expectedH}`;
    if (last.text.indexOf(String(expectedH)) === -1) {
      last.text = `错法只看单档 counts[h] 而不累计更高档的论文，导致返回值偏差：错法返回 ${bOut}，正确应为 ${expectedH}。`;
    }
  } else {
    last.caption = last.caption.split(' · 答案JSON')[0] + `（错法与正确结果碰巧一致，均为 ${bOut}） · 答案JSON：${bOut}`;
    last.title = `错法碰巧返回正确结果 h = ${bOut}`;
    last.text = `本例错法返回值 ${bOut} 与正确答案碰巧一致。原因是本例第一次满足条件的档位恰好本档 counts[h] 自身也够数，或高次合并后刚好重合。想看明显分歧请点「错法典型 [2,3,0]」或官方示例。`;
  }
}
return frames;
"""

SPEC = {
    "id": "274",
    "title": "力扣 274 H 指数（计数桶 + 从大到小累计）",
    "input_label": "选引用次数：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 3 0 6 1 5（引用次数）",
    "modes": [
        {"key": "main", "label": "与提交版一致（累加 papers 判断）", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：只判 counts[h] >= h 不累加", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方示例 [3,0,6,1,5]", "input": {"citations": [3, 0, 6, 1, 5]}, "customText": "3 0 6 1 5"},
        {"label": "错法典型 [2,3,0]（笔记点名）", "input": {"citations": [2, 3, 0]}, "customText": "2 3 0"},
        {"label": "超 n 合并 [100,100,100]", "input": {"citations": [100, 100, 100]}, "customText": "100 100 100"},
        {"label": "恰好边界 [2,2]", "input": {"citations": [2, 2]}, "customText": "2 2"},
        {"label": "全零 [0]", "input": {"citations": [0]}, "customText": "0"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
