from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/452.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    """        int arrows = 1;
        int position = points[0][1];
        for (const auto& balloon : points) {
            if (balloon[0] > position) {
                ++arrows;
                position = balloon[1];
            }
        }
        return arrows;""",
    """        int arrows = 1;
        int position = points[0][1];
        for (const auto& balloon : points) {
            if (balloon[0] > position) {
                ++arrows;
            }
            position = std::max(position, balloon[1]);
        }
        return arrows;"""
)
assert CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")
assert "position = std::max(position, balloon[1]);" in CODE_BUGGY

LEGEND_MAIN = [
    {"type": "fill", "color": "green", "text": "绿竖线：已经射出的箭所在的横坐标（每支箭的箭位都在对应气球右端点）"},
    {"type": "fill", "color": "orange", "text": "橙底横条：当前遍历到的气球；橙竖线为代码里的 position"},
    {"type": "fill", "color": "blue", "text": "蓝底横条：尚未轮到判断的气球（灰色为已检查过的气球）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "green", "text": "绿竖线：实际射出的箭的位置（真正的命中位置只有这些）"},
    {"type": "fill", "color": "rose", "text": "红底横条：没被任何一支已射出的箭覆盖、却被错法 position 跳过去的气球"},
    {"type": "fill", "color": "orange", "text": "橙竖线：错法不断向右扩的 position（并非真实箭位）"},
]

GENERATOR_JS = r"""
// 与 C++ std::sort（只比较 a[1] < b[1]，n<=16 时 libstdc++ 用稳定插入排序）及 JS 稳定 sort 保持一致：同右端保持原输入顺序
const sorted = input.map(p => p.slice()).sort((a, b) => a[1] - b[1]);
const n = sorted.length;
const buggy = modeKey === 'buggy';
const frames = [];

// 独立暴力参考解：最优箭位总可取在气球右端点（n<=10，子集枚举至多 2^10=1024 组），求最少覆盖箭数
const candPos = Array.from(new Set(sorted.map(p => p[1]))).sort((a, b) => a - b);
let bruteAns = n;
for (let mask = 1; mask < (1 << candPos.length); mask++) {
  const cnt = (mask.toString(2).match(/1/g) || []).length;
  if (cnt >= bruteAns) continue;
  const ok = sorted.every(([l, r]) => candPos.some((pos, idx) => ((mask >> idx) & 1) && pos >= l && pos <= r));
  if (ok) bruteAns = cnt;
}

let arrows = 1;
let position = sorted[0][1];
let shots = [position];
let cur = -1;
let checkedUpTo = 0;

const buildGraph = (opt = {}) => {
  const minV = Math.min(...sorted.map(p => p[0])) - 1;
  const maxV = Math.max(...sorted.map(p => p[1])) + 1;
  const span = Math.max(1, maxV - minV);
  const W = 680;
  const leftPad = 45, rightPad = 45;
  const unitW = (W - leftPad - rightPad) / span;
  const px = v => leftPad + (v - minV) * unitW;
  const topY = 74, rowGap = 46;
  const H = topY + n * rowGap + 20;
  const nodes = [], edges = [];

  // 先画已射出的箭（绿色细竖线）
  shots.forEach((sPos, si) => {
    nodes.push({
      id: 'shot' + si,
      x: px(sPos), y: topY + (n - 1) * rowGap / 2,
      w: 2, h: n * rowGap - 12, rx: 0,
      label: '', cls: 'answer',
      badges: (si === shots.length - 1 && (opt.showShotBadge !== false))
        ? [{ text: '箭位 ' + sPos, color: 'green', pos: 'top' }] : []
    });
  });

  // position 竖线（与最新箭位不重合时画橙色，帮助看出错法 position 跑远了）
  if (position !== shots[shots.length - 1]) {
    nodes.push({
      id: 'posLine',
      x: px(position), y: topY + (n - 1) * rowGap / 2,
      w: 2, h: n * rowGap - 12, rx: 0,
      label: '', cls: 'compare',
      badges: [{ text: 'position=' + position, color: 'orange', pos: 'bottom' }]
    });
  }

  sorted.forEach(([l, r], k) => {
    const x1 = px(l), x2 = px(r);
    const w = Math.max(14, x2 - x1);
    let cls = '';
    if (k === cur) cls = 'compare';
    else if (k < checkedUpTo) cls = 'dim';
    const badges = [];
    if (k === 0) badges.push({ text: '已排序', color: 'blue', pos: 'top' });
    nodes.push({
      id: 'b' + k,
      x: (x1 + x2) / 2,
      y: topY + k * rowGap,
      w, h: 28, rx: 4,
      label: `[${l},${r}]`,
      fontSize: 11.5,
      cls,
      badges
    });
  });
  return { width: W, height: H, nodes, edges };
};

const buildHitRow = (opt = {}) => {
  const cells = sorted.map(([l, r], k) => {
    const arrowIdx = shots.findIndex(s => s >= l && s <= r);
    if (arrowIdx >= 0) return { v: '箭' + (arrowIdx + 1), cls: 'answer' };
    if (opt.showMiss && k < checkedUpTo && (k !== cur || opt.missCur)) return { v: '未中!', cls: 'warn' };
    return { v: '待查', cls: 'placeholder' };
  });
  return [{ label: '箭覆盖', cells, pointers: [], boxes: [] }];
};

const buildFramesRow = (missCur = false) => buildHitRow({ showMiss: true, missCur });

frames.push({
  graph: buildGraph({}),
  rows: buildFramesRow(),
  vars: { n, 说明: '已按右端点 a[1] < b[1] 排序' },
  lines: [8, 9],
  caption: `先把 ${n} 个气球按右端点从小到大排序，顺序变为 ${sorted.map(p => '[' + p[0] + ',' + p[1] + ']').join(' ')}`,
  title: '按右端点升序排列气球',
  text: '越早结束（右端点越小）的气球越应该优先射掉。把箭射在第一个气球的右端点，不会减少能同时射中的其他气球数量（贪心右移论证）。',
  tone: 'info'
});

frames.push({
  graph: buildGraph({ cur: 0 }),
  rows: buildFramesRow(),
  vars: { arrows, position, 初始箭位: sorted[0][1] },
  lines: [10, 11],
  caption: `初始化：arrows = 1，position = points[0][1] = ${position}（第 1 支箭先放在排序后第一个气球的右端点）`,
  title: `第 1 支箭射在横坐标 ${position}`,
  text: `绿竖线表示已经射出的箭的位置。只要后续气球的左端点 balloon[0] <= position 且右端点 >= position（右端点已排序保证），这支箭就能同时射穿它。`,
  tone: 'info'
});

for (let k = 0; k < n; k++) {
  cur = k;
  const balloon = sorted[k];
  const needNew = balloon[0] > position;
  checkedUpTo = k + 1;

  if (needNew) {
    const prevShotsCount = arrows;
    arrows++;
    frames.push({
      graph: buildGraph({ cur: k }),
      rows: buildFramesRow(),
      vars: { 当前气球: `[${balloon[0]},${balloon[1]}]`, 左端: balloon[0], 当前position: position, 比较: `${balloon[0]} > ${position}` },
      lines: [12, 13, 14],
      caption: `气球 [${balloon[0]}, ${balloon[1]}] 的左端点 ${balloon[0]} > position(${position})：旧箭射不到它，arrows 加 1 变为 ${arrows}`,
      title: `遇到旧箭打不到的气球：需要第 ${arrows} 支箭`,
      text: `它的左端点都在当前箭位右边，说明它和之前被第一支箭覆盖的范围不相交，必须新射一支箭。`,
      tone: 'info'
    });
    if (!buggy) {
      position = balloon[1];
      shots.push(position);
      frames.push({
        graph: buildGraph({ cur: k }),
        rows: buildFramesRow(),
        vars: { arrows, 新箭位position: position },
        lines: [15, 16],
        caption: `把新箭位更新到当前气球右端点：position = balloon[1] = ${position}（新增一条绿竖线）`,
        title: `position 更新为 ${position}`,
        text: `把这支新箭放在当前气球的右端点 ${position}：既射中了当前气球，又尽可能向右靠，为后面尚未处理的气球留出最大命中范围。`,
        tone: 'success'
      });
    } else {
      // buggy L15 是 } 关闭 if，不更新 position 到 balloon[1]，L16 统一做 max
      frames.push({
        graph: buildGraph({ cur: k }),
        rows: buildFramesRow(),
        vars: { arrows, 代码position: position },
        lines: [13, 14, 15],
        caption: `错法在 if 内只执行了 ++arrows，本帧 position 仍是 ${position}（尚未更新为 ${balloon[1]}）`,
        title: 'if 分支结束（错法 L15 仅为右花括号）',
        text: '错法把 position 更新移到了 if 外面，所以刚才只加了箭数，还没有把 position 推到新箭应该射的右端点。',
        tone: 'info'
      });
      const oldPos = position;
      position = Math.max(position, balloon[1]);
      shots.push(balloon[1]);
      frames.push({
        graph: buildGraph({ cur: k }),
        rows: buildFramesRow(),
        vars: { 旧position: oldPos, 新position: position, 气球右端: balloon[1] },
        lines: [16, 17],
        caption: `错法在 if 外执行 position = max(${oldPos}, ${balloon[1]}) = ${position}（橙竖线位置）`,
        title: `错法把 position 直接推到 ${position}，而非新箭实际位置`,
        text: `注意区分两条线：绿竖线是刚射出的真实新箭的位置（${balloon[1]}），橙线才是代码里的 position（${position}）。接下来「balloon[0] <= position」会把一些其实不在新箭射程内的气球当成已覆盖而跳过！`,
        tone: 'warn'
      });
    }
  } else {
    const lastShot = shots[shots.length - 1];
    const trulyCovered = balloon[0] <= lastShot && lastShot <= balloon[1];
    frames.push({
      graph: buildGraph({ cur: k }),
      rows: buildFramesRow(!trulyCovered),
      vars: { 当前气球: `[${balloon[0]},${balloon[1]}]`, 代码position: position, 最近真实箭位: lastShot, 是否真被射中: trulyCovered ? '是' : '否' },
      lines: buggy ? [12, 13, 15, 16, 17] : [12, 13, 16, 17],
      caption: `balloon[0] = ${balloon[0]} <= position(${position})，不新射箭` + (buggy ? '' : `（绿箭位 ${position} 在 [${balloon[0]},${balloon[1]}] 内，确实命中）`),
      title: needNew ? '' : (trulyCovered ? `当前绿箭位 ${position} 就能射中 [${balloon[0]}, ${balloon[1]}]` : `错法漏射：橙 position(${position}) 盖住它，但真实箭位 ${lastShot} 打不到它！`),
      text: trulyCovered
        ? `代码的 position 就是最近射出的箭位 ${position}，而 ${balloon[0]} <= ${position} <= ${balloon[1]}，这个闭区间包含箭的位置，无需多射箭。`
        : `错法让 position 提前跨过了它的左端点（position=${position} 看似在它内部），但最近一次实际射出的箭在横坐标 ${lastShot}，小于它的左端点 ${balloon[0]}。下方「箭覆盖」行红格显示它其实没被任何箭射中！`,
      tone: trulyCovered ? 'info' : 'warn'
    });
    if (buggy && position !== balloon[1]) {
      const oldPos = position;
      position = Math.max(position, balloon[1]);
      if (position !== oldPos) {
        frames.push({
          graph: buildGraph({ cur: k }),
          rows: buildFramesRow(),
          vars: { 旧position: oldPos, 新position: position },
          lines: [16, 17],
          caption: `错法又把 position 从 ${oldPos} 推到 ${position}（无新箭射出，position 继续右移）`,
          title: `错法 position 继续膨胀到 ${position}`,
          text: `position 每往右膨胀一次，后面更多气球就会被「balloon[0] > position」这个条件误判为已经被覆盖，从而让返回的箭数偏少。`,
          tone: 'warn'
        });
      }
    }
  }
}

// 检查是否还有 position 未同步（主模式恒同步）
const finalShots = shots.slice();
const missed = sorted.filter(([l, r]) => !finalShots.some(s => s >= l && s <= r));
const bruteInt = bruteAns;
const same = arrows === bruteInt;
frames.push({
  graph: buildGraph({ showShotBadge: true }),
  rows: buildFramesRow(),
  vars: { 返回arrows: arrows, 实际箭数: finalShots.length, 漏射气球数: missed.length, 正确答案: bruteInt },
  lines: [18],
  caption: `循环结束返回 arrows = ${arrows} · 答案JSON：${JSON.stringify(arrows)}`,
  title: buggy
    ? (same ? `错法本例碰巧返回正确箭数 ${arrows}` : `错法只返回 ${arrows} 支箭，但已有 ${missed.length} 个气球没被射中！`)
    : `返回最少箭数 ${arrows}`,
  text: buggy
    ? (same
        ? `本例中虽然错法的 position 曾在个别步骤向右多推了一点，但后续触发新箭的位置恰好让箭数与正确值 ${bruteInt} 相同。看「连成一段」或「笔记手算」预设可看到明显少算箭数、漏射气球的情况。`
        : `错法用「相交就合并区间、最后返回合并块数」的思路处理射箭：当气球区间像铁索一样首尾相连（如 [1,4][3,5][5,7]），把它们并成一段只需 1 个数代表，但第 1 段右端和第 3 段左端可能没有公共点，一支箭无法同时穿过两端。本例返回 ${arrows}，而独立暴力枚举最少需要 ${bruteInt} 支。`)
    : `每次遇到没被现有箭覆盖的气球，就把新箭放在它的右端点。由于按右端点排序，这样放置的箭一定也能覆盖当前这个最早结束的气球，不会比任何其他最优方案更差，因此最终箭数 ${arrows} 就是最少箭数。`,
  tone: buggy && !same ? 'warn' : 'success'
});

return frames;
"""

PARSE_JS = r"""
const segs = text.split(/[;；|\n]+/).map(s => s.trim()).filter(Boolean);
if (!segs.length) throw new Error('请输入至少 1 个气球区间，格式如 1 3; 3 6; 5 8');
if (segs.length > 10) throw new Error('气球最多 10 个，便于在图上排布');
const points = segs.map(seg => {
  const t = seg.split(/[\s,，]+/).filter(Boolean).map(Number);
  if (t.length !== 2 || t.some(x => !Number.isInteger(x))) throw new Error('每个气球需写成 “左 右”，如 1 3');
  if (t[0] > t[1]) throw new Error(`气球左端不能大于右端：[${t[0]}, ${t[1]}]`);
  if (t[0] < -1000 || t[1] > 1000) throw new Error('坐标请控制在 -1000~1000 之间，便于绘图');
  return [t[0], t[1]];
});
return points;
"""

SPEC = {
    "id": "452",
    "title": "力扣 452 用最少数量的箭引爆气球（右端点贪心）",
    "mode_label": "写法对比：",
    "input_label": "选气球区间：",
    "custom_placeholder": "自定义如 1 3; 3 6; 5 8; 7 9（分号隔开，最多 10 个）",
    "modes": [
        {"key": "main", "label": "与提交版一致：新箭放在当前右端点", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：position 在 if 外无条件右扩", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "cases": [
        {"label": "笔记手算（正 2 错 1）", "input": [[5,8],[1,3],[3,6],[7,9]], "customText": "5 8; 1 3; 3 6; 7 9"},
        {"label": "连成一段反例（正 2 错 1）", "input": [[1,4],[3,5],[5,7]], "customText": "1 4; 3 5; 5 7"},
        {"label": "连锁吞并 [1,3][2,5][4,6][8,9]（正 3 错 2）", "input": [[1,3],[2,5],[4,6],[8,9]], "customText": "1 3; 2 5; 4 6; 8 9"},
        {"label": "端点重合 [1,2][2,3]（正 1 错 1）", "input": [[1,2],[2,3]], "customText": "1 2; 2 3"},
        {"label": "长段包短段（正 2 错碰巧 2）", "input": [[1,10],[2,3],[5,6]], "customText": "1 10; 2 3; 5 6"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
