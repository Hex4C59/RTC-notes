from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/71.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    'if (name.empty() || name == ".") continue;',
    "if (name.empty() || name[0] == '.') continue;",
    1,
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：当前正用 getline 切出的目录段（∅ 表示空段，如 // 或结尾 / 产生的空段）"},
    {"type": "fill", "color": "green", "text": "绿底格：刚入栈的普通目录名；蓝框格为当前目录栈栈顶，灰底段为已处理过的段"},
    {"type": "dashed", "color": "blue", "text": "蓝虚线框：本轮在目录栈中处理的段位置（上方目录栈只存有效目录名，空段与单点直接跳过）"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "rose", "text": "红底段：以点 . 开头但其实是合法目录名或 .. 回退的段，被错法 name[0] == '.' 一刀切跳过"},
    {"type": "fill", "color": "orange", "text": "橙底格：当前切出的段；蓝框格为错法目录栈当前栈顶"},
    {"type": "fill", "color": "green", "text": "绿底格：错法正常入栈的普通目录名（注意 .. 在错法里不会执行弹栈）"},
]

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const path = input;
const segs = path.split('/');
const parts = [];

// 独立暴力参考解：逐段栈模拟标准定义
const refParts = [];
for (const s of segs) {
  if (s === '' || s === '.') continue;
  if (s === '..') { if (refParts.length) refParts.pop(); }
  else refParts.push(s);
}
const refAns = refParts.length ? '/' + refParts.join('/') : '/';

const frames = [];
const wrongSkipped = new Set(); // 被错法误跳过的非空非单点段下标
const dispSeg = (s) => (s.length > 6 ? s.slice(0, 5) + '…' : s);

const makeRows = (curIdx, row1Hi, poppedIdx) => {
  const cells0 = segs.map((s, i) => {
    let cls = i < curIdx ? 'dim' : '';
    if (i === curIdx) cls = 'compare';
    if (wrongSkipped.has(i)) cls = i === curIdx ? 'warn' : (buggy ? 'warn' : 'dim');
    return { v: s === '' ? '∅' : s, text: s === '' ? '∅' : dispSeg(s), cls };
  });
  const p0 = (curIdx >= 0 && curIdx < cells0.length)
    ? [{ idx: curIdx, label: '段', color: 'blue' }] : [];
  const cells1 = parts.map((p, i) => {
    let cls = i === parts.length - 1 ? 'active' : '';
    if (row1Hi && i === parts.length - 1) cls = 'answer';
    return { v: p, text: dispSeg(p), cls };
  });
  const p1 = parts.length ? [{ idx: parts.length - 1, label: '顶', color: 'green' }] : [];
  return [
    { label: '切段', cells: cells0, pointers: p0, boxes: (curIdx >= 0 && curIdx < segs.length) ? [{ from: curIdx, to: curIdx, color: 'blue', style: 'dashed' }] : [] },
    { label: '目录栈', cells: cells1, pointers: p1, boxes: [] },
  ];
};

frames.push({
  rows: makeRows(-1, false, -1),
  lines: [7, 8, 9, 10, 11],
  vars: { 输入路径: path, 段数: segs.length, 当前栈大小: 0 },
  caption: `按 / 切出 ${segs.length} 段，初始 parts 为空（表示根目录 /）`,
  title: '先把路径按斜杠切成完整段，不直接在整个字符串上做替换',
  text: `路径 ${path} 共有 ${segs.length} 个切分位置（首尾斜杠会产生空段，连续斜杠也会产生空段）。下方「目录栈」对应代码里的 parts，栈底在左、栈顶在右。`,
});

for (let i = 0; i < segs.length; i++) {
  const name = segs[i];
  if (name === '' || (!buggy && name === '.') || (buggy && name[0] === '.')) {
    const isWrongSkip = buggy && name !== '' && name !== '.';
    if (isWrongSkip) wrongSkipped.add(i);
    let text, title, lns = [12];
    if (name === '') {
      text = `切出的段是空串（来自连续斜杠或末尾斜杠），name.empty() 为真，执行 continue，目录栈不变。`;
      title = `第 ${i} 段是空段：直接跳过`;
    } else if (name === '.') {
      text = buggy
        ? `段是单点 "."：本来就该跳过，错法 name[0] == '.' 把它跳过了，结果与正解碰巧一致（问题出在双点 .. 和多字母点开头段上）。`
        : `name 是 "."，表示当前目录，不进入也不退出，执行 continue，目录栈仍是 [${parts.join(', ')}]。`;
      title = buggy ? '单点 . 被错法跳过（这步恰好该跳）' : '单点 . 表示当前目录：直接跳过';
    } else if (isWrongSkip) {
      lns = [12];
      title = `错法把 "${name}" 当成单点跳过了！`;
      if (name === '..') {
        text = `正解第 13 行先判断 name == ".." 应该弹栈回退一级；错法第 12 行用 name[0] == '.' 先把它拦下 continue，目录栈 [${parts.join(', ')}] 一层都没退。上方段格已标红。`;
      } else {
        text = `"${name}" 是合法的普通目录名（题面允许名字以点开头），正解会把它入栈；错法第 12 行只看首字符是不是 '.' 就 continue，把整层目录丢了。上方段格已标红。`;
      }
    }
    frames.push({
      rows: makeRows(i, false, -1),
      lines: lns,
      vars: { 当前段: name === '' ? '(空)' : name, 栈大小: parts.length, parts: parts.join('/') || '(空)' },
      caption: `跳过段 "${name === '' ? '∅' : name}" · 目录栈 [${parts.join(', ')}]`,
      title, text,
      tone: isWrongSkip ? 'warn' : 'info',
    });
  } else if (name === '..') {
    const beforeTop = parts[parts.length - 1];
    const popped = parts.length > 0;
    if (popped) parts.pop();
    frames.push({
      rows: makeRows(i, false, -1),
      lines: popped ? [13, 14] : [13],
      vars: { 当前段: '..', 是否弹栈: popped ? '是' : '否（根目录挡住的）', 栈大小: parts.length, parts: parts.join('/') || '(空)' },
      caption: popped ? `.. 回退：弹出栈顶 ${beforeTop}，剩 [${parts.join(', ')}]` : `.. 在根目录上：parts 为空不弹栈，仍停在 /`,
      title: popped ? `双点 .. 弹掉栈顶目录 ${beforeTop}` : '双点 .. 已经在根目录：不能再往上退',
      text: popped
        ? `parts 非空，执行 parts.pop() 撤销最近进入且尚未退出的目录 ${beforeTop}，现在目录栈为 [${parts.join(', ') || '空'}]。`
        : `name == ".." 但 parts 为空（if (!parts.empty()) 为假），什么也不弹，避免越过根目录。`,
    });
  } else {
    parts.push(name);
    frames.push({
      rows: makeRows(i, true, -1),
      lines: [15, 16],
      vars: { 当前段: name, 栈大小: parts.length, parts: parts.join('/') },
      caption: `普通目录名 "${name}" 入栈 → parts = [${parts.join(', ')}]`,
      title: `普通目录名 "${name}" 压入目录栈`,
      text: `它既不是空段也不是 "." 或 ".."（首字符是点的非特殊名字在正解里同样走这个 else 分支），push_back 到 parts 末尾。`,
    });
  }
}

const ans = parts.length ? '/' + parts.join('/') : '/';
const same = ans === refAns;
frames.push({
  rows: makeRows(segs.length, false, -1),
  lines: parts.length ? [19, 21, 22, 23, 25] : [19],
  vars: { 最终栈: parts.join(', ') || '(空)', 返回值: ans, 正确答案: refAns },
  caption: `拼接完成返回 ${ans} · 答案JSON：${JSON.stringify(ans)}`,
  title: mainOrBuggyTitle(),
  text: mainOrBuggyText(),
  tone: same ? 'success' : 'warn',
});

function mainOrBuggyTitle() {
  if (!buggy) return `正解输出 ${ans}（与逐段独立模拟一致）`;
  return same ? `错法这次碰巧也得到 ${ans}` : `错法返回 ${ans}，正确结果应为 ${refAns}`;
}
function mainOrBuggyText() {
  if (!buggy) {
    return parts.length
      ? `parts 非空，循环每个目录名前面补一个 '/' 拼成 ${ans}（只有根目录才单独返回 "/"，其余结尾不带斜杠）。`
      : `parts 为空说明没有保留下任何目录（全被回退或本来就只有根），第 19 行直接返回 "/"。`;
  }
  return same
    ? `这个输入里没有触发 name[0] == '.' 误判（没有 .. 也没有多字母点开头的段），所以结果与正解一致。换一个含 /../ 或 /.../ 的路径对比看看。`
    : `错法第 12 行 if (name.empty() || name[0] == '.') continue; 把所有以点开头的段一刀切跳过，导致上方标红的段没有发挥应有作用。`;
}

return frames;
"""

PARSE_JS = r"""
const s = text.trim();
if (!s) throw new Error('路径不能为空');
if (!s.startsWith('/')) throw new Error('路径必须以斜杠 / 开头');
if (s.length > 80) throw new Error('路径长度请控制在 80 个字符以内');
if (!/^\/[A-Za-z0-9._\/]*$/.test(s)) throw new Error('路径只能包含字母、数字、点 .、下划线 _ 和斜杠 /');
const segs = s.split('/');
if (segs.length > 20) throw new Error('切分段数不能超过 20 段');
for (const seg of segs) {
  if (seg.length > 8) throw new Error('单个目录段长度请控制在 8 个字符以内，方便看清格子');
}
return s;
"""

SPEC = {
    "id": "71",
    "title": "力扣 71 简化路径（按斜杠切段 + 目录栈）",
    "modes": [
        {"key": "main", "label": "与提交版一致：只精确跳过 \".\"，\"..\" 弹栈", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：name[0] == '.' 把所有点开头段全跳过", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "input_label": "选路径：",
    "custom_placeholder": "自定义绝对路径（如 /a//b/.././c/ 或 /.../.a//，最长 80 字符）",
    "cases": [
        {"label": "点名陷阱 /.../.a//（正 /.../.a 错 /）", "input": "/.../.a//", "customText": "/.../.a//"},
        {"label": "手算例 /a//b/.././c/（正 /a/c 错 /a/b/c）", "input": "/a//b/.././c/", "customText": "/a//b/.././c/"},
        {"label": "变式 /a/.../b/../../d/（正 /a/d 错 /a/b/d）", "input": "/a/.../b/../../d/", "customText": "/a/.../b/../../d/"},
        {"label": "根目录 /（正 / 错碰巧 /）", "input": "/", "customText": "/"},
        {"label": "根上回退 /../../z（正 /z 错碰巧 /z）", "input": "/../../z", "customText": "/../../z"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
