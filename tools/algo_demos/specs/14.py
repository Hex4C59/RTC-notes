from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/14.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace("first.substr(0, col)", "first.substr(0, col + 1)")
assert "first.substr(0, col + 1)" in CODE_BUGGY and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "badge", "color": "blue", "text": "蓝底格：首行参照字符 first[col]"},
    {"type": "fill", "color": "green", "text": "绿底格：已通过本列比较的字符"},
    {"type": "fill", "color": "rose", "text": "红底格：长度不足或字符不同的失败位置"},
]
LEGEND_BUGGY = [
    {"type": "badge", "color": "blue", "text": "蓝底格：首行参照字符 first[col]"},
    {"type": "fill", "color": "green", "text": "绿底格：已通过本列比较的字符"},
    {"type": "fill", "color": "rose", "text": "红底格：失败位置（错法多把首行这一格也截进去）"},
]

GENERATOR_JS = r"""
const strs = input.slice();
const nRow = strs.length;
const first = strs[0];
const buggy = modeKey === 'buggy';
const frames = [];

const makeRows = (col, rowFocus, passRows, failRow = -1, allPass = false) => {
  return strs.map((w, r) => {
    const cells = w.split('').map((ch, c) => {
      let cls = '';
      let ring = '';
      if (col !== null && c === col) {
        if (allPass || r === 0 || r <= passRows) {
          if (r === 0) { cls = 'active'; ring = 'blue-solid'; }
          else cls = 'answer';
        }
        if (r === rowFocus && failRow !== r) cls = 'compare';
      }
      if (r === failRow && c === col) { cls = 'warn'; ring = 'rose-solid'; }
      return { v: ch, cls, ring };
    });
    return {
      label: `strs[${r}]`,
      cells,
      pointers: (r === 0 && col !== null && col < first.length)
        ? [{ idx: col, label: `col=${col}`, pos: 'top', color: 'blue' }]
        : [],
      boxes: []
    };
  });
};

frames.push({
  rows: makeRows(null, -1, 0),
  line: 8,
  vars: { '行数 strs.size()': nRow, first: first },
  caption: `first 取首行 strs[0] = "${first}"（长度 ${first.length}），把它当作候选前缀逐列核对`,
  title: `以第一行 "${first}" 作为参照列基准`,
  text: '不需要先找最短行：直接从 col = 0 开始按列扫。只要所有其余行在第 col 列都有字符、且都等于 first[col]，这一列就能留在答案里。',
  tone: 'info'
});

let doneFull = true;
for (let col = 0; col < first.length; col++) {
  frames.push({
    rows: makeRows(col, -1, 0),
    line: 9,
    vars: { col: col, 'first[col]': first[col], 通过行数: 1 },
    caption: `外层 for：col = ${col} < first.size() = ${first.length}，本列参照字符是 '${first[col]}'`,
    title: `第 ${col} 列：看所有行在 col=${col} 处是否都是 '${first[col]}'`,
    text: `蓝框圈出的就是首行第 ${col} 列的字符 '${first[col]}'。接下来 row 从 1 开始逐行核对第 ${col} 列。`,
    tone: 'info'
  });

  let passRows = 0;
  for (let row = 1; row < nRow; row++) {
    const lenR = strs[row].length;
    const tooShort = col >= lenR;
    const diffChar = !tooShort && strs[row][col] !== first[col];
    const fail = tooShort || diffChar;
    const reason = tooShort
      ? `strs[${row}] = "${strs[row]}" 长度只有 ${lenR}，下标 ${col} 已经超出它的末尾（col >= strs[${row}].size() 成立）`
      : (diffChar
        ? `strs[${row}][${col}] = '${strs[row][col]}'，而首行 first[${col}] = '${first[col]}'，两者不相等`
        : `strs[${row}][${col}] = '${strs[row][col]}' 等于 first[${col}]，且该列存在`);

    frames.push({
      rows: makeRows(col, row, passRows, fail ? row : -1),
      line: 11,
      vars: { col: col, row: row, 'strs[row]长度': lenR, 条件成立: fail },
      caption: `第 11 行判断：${reason} → ${fail ? '进入 return' : '条件不成立，本行通过'}`,
      title: fail ? `第 ${row} 行核对失败：这一列不能算公共前缀` : `第 ${row} 行通过：第 ${col} 列都是 '${first[col]}'`,
      text: fail
        ? `第 11 行条件为真，马上执行第 12 行 return。注意：一旦在这一行 return，后面的行根本不会再比较，因为失败列及右边的列都已经不可能是公共前缀了。`
        : `条件 col >= strs[row].size() || strs[row][col] != first[col] 的两半都为假，继续内层 for 比较下一行。`,
      tone: fail ? 'warn' : 'info'
    });

    if (fail) {
      const ret = buggy ? first.slice(0, col + 1) : first.slice(0, col);
      const mainRet = first.slice(0, col);
      const extraCh = first[col];
      const finalRows = makeRows(col, -1, passRows, row);
      finalRows[0].label = `first.substr(0, ${buggy ? col + 1 : col}) = "${ret}"`;
      frames.push({
        rows: finalRows,
        line: 12,
        vars: { col: col, 返回值: `"${ret}"`, ...(buggy ? { 正确答案: `"${mainRet}"` } : {}) },
        caption: (buggy
          ? `错法 return first.substr(0, ${col} + 1) = "${ret}"，比正确结果多截了首行第 ${col} 列的 '${extraCh}'`
          : `返回 first.substr(0, ${col}) = "${ret}"（substr 第 2 个参数是长度，不是下标）`) + ` · 答案JSON：${JSON.stringify(ret)}`,
        title: buggy ? `错法返回 "${ret}"（多带了失败列的 '${extraCh}'）` : `返回前 ${col} 个字符：${ret === '' ? '空串 ""' : '"' + ret + '"'}`,
        text: buggy
          ? `substr(0, col + 1) 截取的是下标 0..${col} 共 ${col + 1} 个字符，多出来的下标 ${col} 正是刚才核对失败的那一格！首行里它虽然是 '${extraCh}'，但其他行在这一列已经对不上了。正确写法是 first.substr(0, col)，长度就是已经通过的前 ${col} 列（下标 0..${col - 1}）。正确答案应为 "${mainRet}"。`
          : `已经通过核对的列是第 0 到第 ${col - 1} 列，共 ${col} 个字符，所以长度参数写 ${col}，正好截到下标 ${col - 1} 为止；下标 ${col} 这一列因核对失败被排除在外。`,
        tone: buggy ? 'warn' : 'success'
      });
      return frames;
    }
    passRows++;
  }
}

frames.push({
  rows: makeRows(first.length - 1, -1, nRow - 1, -1, true).map(r => ({
    label: r.label, cells: r.cells.map(c => ({ v: c.v, cls: 'answer', ring: '' })), pointers: [], boxes: []
  })),
  line: 16,
  vars: { 返回值: `"${first}"` },
  caption: `外层 for 完整结束：first 的每一列都在所有行中通过核对，执行第 16 行 return first = "${first}" · 答案JSON：${JSON.stringify(first)}`,
  title: `全部列都通过：返回 "${first}"`,
  text: first.length === 0
    ? '首行本身是空串，外层 for 一次都不执行（0 < 0 为假），直接返回空串。'
    : `首行 ${first.length} 个字符的每一列在所有 ${nRow} 行中都存在且相等，因此整个首行就是最长公共前缀。` + (buggy ? '本例错法没有走到第 12 行 substr，而是和正确版一样走到第 16 行 return first，所以碰巧一致。' : ''),
  tone: buggy ? 'info' : 'success'
});
return frames;
"""

PARSE_JS = r"""
if (text === '') return [''];
const parts = String(text).split('|');
if (parts.length > 6) throw new Error('最多演示 6 个单词，请用 | 分隔');
for (const w of parts) {
  if (!/^[A-Za-z]{0,10}$/.test(w)) throw new Error(`单词 “${w}” 不合法：只能包含最多 10 个英文字母（空串可直接留空）`);
}
return parts;
"""

SPEC = {
    "id": "14",
    "title": "力扣 14 最长公共前缀（按列纵向扫描）",
    "input_label": "选单词列表：",
    "mode_label": "写法对比：",
    "custom_placeholder": "用 | 分隔各单词，如 flower|flow|flight",
    "modes": [
        {"key": "main", "label": "与提交版一致：substr(0, col)", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：substr(0, col + 1)", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方例 flower|flow|flight（错法多截 o）", "input": ["flower", "flow", "flight"], "customText": "flower|flow|flight"},
        {"label": "笔记点名 tap|tag|tan（错法 tag）", "input": ["tap", "tag", "tan"], "customText": "tap|tag|tan"},
        {"label": "首列就不同 a|b（正确空串，错法 a）", "input": ["a", "b"], "customText": "a|b"},
        {"label": "短行先用完 be|b（正确 b，错法 be）", "input": ["be", "b"], "customText": "be|b"},
        {"label": "碰巧一致：只有一个词 aa", "input": ["aa"], "customText": "aa"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
