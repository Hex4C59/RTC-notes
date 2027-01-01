# -*- coding: utf-8 -*-
"""力扣 50 —— 动画 spec（第 22 组：整数表示与数值边界 / Pow(x, n)）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE_MAIN = (ROOT / "labs/algorithms/leetcode-cpp/submit/50.hpp").read_text(encoding="utf-8").strip()
CODE_BUGGY = CODE_MAIN.replace(
    "        long long exponent = n;",
    "        long long exponent = -n; // 错法：先在 int 里算 -n 再转 long long，n=INT_MIN 会溢出"
)
assert CODE_BUGGY != CODE_MAIN and CODE_BUGGY.count("\n") == CODE_MAIN.count("\n")

LEGEND_MAIN = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮指数最低位（exponent % 2 == 1 时把当前 factor 乘进 result）"},
    {"type": "fill", "color": "blue", "text": "蓝底格：当前 factor（每轮平方，或在 0.5~1.5 附近用 offset 公式更新）"},
    {"type": "fill", "color": "green", "text": "绿底格：已经累乘进 result 的因子 / 最终返回结果"},
]

LEGEND_BUGGY = [
    {"type": "fill", "color": "orange", "text": "橙底格：本轮指数最低位"},
    {"type": "fill", "color": "rose", "text": "红底格：错法在第 4 行写成 long long exponent = -n，负指数没有取倒数、正指数反而被取倒数"},
]

PARSE_JS = r"""
const raw = String(text || '').trim();
if (!raw) throw new Error('请输入底数和指数，用 | 或空格隔开，例如 2 | -5');
const parts = raw.replace(/,/g, ' ').split(/[|\s]+/).filter(Boolean);
if (parts.length !== 2) throw new Error('请按「x | n」格式输入底数和指数，例如 2 | -5');
const xStr = parts[0], nStr = parts[1];
if (!/^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$/.test(xStr)) throw new Error(`底数 "${xStr}" 不是合法小数`);
if (!/^[+-]?\d+$/.test(nStr)) throw new Error('指数 n 需为 int32 范围内的整数');
const x = Number(xStr);
const n = Number(nStr);
if (!Number.isFinite(x) || Math.abs(x) > 100) throw new Error('底数 x 需为 -100 ~ 100 内的有限小数（题面约束）');
if (!Number.isSafeInteger(n) || n < -2147483648 || n > 2147483647) throw new Error('指数 n 需为 int32 范围（-2147483648 ~ 2147483647）的整数');
if (x === 0 && n <= 0) throw new Error('0 的 0 次幂或负次幂无定义，请换非零底数或正整数指数');
// 防止结果溢出成 Infinity，演示只接受结果有限的输入
const probe = Math.pow(x, n);
if (!Number.isFinite(probe) || Math.abs(probe) > 1e100) throw new Error('该输入的结果超出可演示范围（非有限或大于 1e100），请选小一些的指数或底数');
return { x, n };
"""

GENERATOR_JS = r"""
const buggy = modeKey === 'buggy';
const xIn = input.x;
const nIn = input.n;
const frames = [];

// 独立参考：V8 内置高精度 Math.pow（fdlibm 实现，误差通常在 1 ulp 内），与下方的逐位平方模拟相互独立
function refPow(x, n) {
  return Math.pow(x, n);
}
const ref = refPow(xIn, nIn);
const fmtD = v => {
  if (!Number.isFinite(v)) return String(v);
  if (v === 0) return '0';
  const a = Math.abs(v);
  if (a >= 1e6 || a < 1e-4) return v.toExponential(3).replace('e', 'e');
  return String(Number(v.toPrecision(6)));
};

const expBin = e => {
  let u = Math.abs(e);
  if (u === 0) return '0';
  return u.toString(2);
};

function makeRows(opt) {
  const eStr = opt.expStr || expBin(opt.exponent ?? 0);
  const eCells = eStr.split('').map((ch, idx) => {
    let cls = '';
    if (opt.expHlIdx === idx) cls = 'compare';
    else if (opt.expDoneUpTo !== undefined && idx >= opt.expDoneUpTo) cls = 'dim';
    return { v: ch, cls, hideIndex: true };
  });
  const rows = [
    { label: '指数位', cells: eCells, pointers: [], boxes: [] },
  ];
  const factorVals = (opt.factorVals || []).slice(-6);
  const resVals = (opt.resVals || []).slice(-6);
  rows.push({
    label: '因子',
    cells: factorVals.length ? factorVals.map((v, idx) => ({ v, cls: idx === factorVals.length - 1 ? 'active' : 'written' })) : [{ v: '·', cls: 'placeholder' }],
    pointers: [],
    boxes: [],
  });
  rows.push({
    label: '结果',
    cells: resVals.length ? resVals.map((v, idx) => ({ v, cls: idx === resVals.length - 1 ? 'answer' : 'written' })) : [{ v: '·', cls: 'placeholder' }],
    pointers: [],
    boxes: [],
  });
  return rows;
}

function pushF(opt) {
  frames.push({
    rows: opt.rows || makeRows(opt),
    lines: opt.lines,
    vars: opt.vars,
    caption: opt.caption,
    title: opt.title,
    text: opt.text,
    tone: opt.tone || 'info',
  });
}

// 精确模拟 C++ 函数（C++ double 与 JS number 都是 IEEE-754 双精度）
function simulate(xIn, nIn, isBuggy) {
  const log = [];
  // C++: long long exponent = n; 或错法 long long exponent = -n;（-n 在 int 中计算，按 32 位补码回绕）
  let exponent = isBuggy ? ((-nIn) | 0) : nIn;
  const negative = xIn < 0 && (nIn % 2 !== 0);
  let factor = xIn < 0 ? -xIn : xIn;
  let offset = factor - 1.0;
  if (exponent < 0) {
    offset = -offset / factor;
    factor = 1.0 / factor;
    exponent = -exponent;
  }
  const factorVals = [fmtD(factor)];
  let result = 1.0;
  const resVals = [fmtD(result)];
  let round = 0;
  let bin = expBin(exponent);
  let hl = bin.length - 1; // 最低位索引
  while (exponent > 0 && round < 40) {
    round++;
    const odd = exponent % 2 === 1;
    const usedOffset = factor >= 0.5 && factor <= 1.5;
    const factorBefore = factor;
    const resultBefore = result;
    const expBefore = exponent;
    if (odd) result *= factor;
    exponent = Math.floor(exponent / 2);
    const expStrAfter = expBin(exponent);
    // 对应原代码：先右移指数（丢弃最低位），若已为 0 直接 break 不再平方
    let squaredByOffset = false;
    if (exponent !== 0) {
      if (factor >= 0.5 && factor <= 1.5) {
        offset = offset * (2.0 + offset);
        factor = 1.0 + offset;
        squaredByOffset = true;
      } else {
        factor *= factor;
      }
    }
    log.push({
      round, expBefore, odd, resultBefore, result, factorBefore, factor, squaredByOffset,
      expAfter: exponent, usedOffset, expStrBefore: expBin(expBefore), expStrAfter,
    });
    if (exponent !== 0) {
      factorVals.push(fmtD(factor));
      resVals.push(fmtD(result));
    }
  }
  const ans = negative ? -result : result;
  return { ans, negative, log, factorVals, resVals, initialExponent: isBuggy ? ((-nIn) | 0) : nIn, finalExponent: exponent };
}

// 初始化帧
const initExp = buggy ? ((-nIn) | 0) : nIn;
pushF({
  exponent: initExp, expStr: expBin(initExp),
  lines: [4, 5, 6, 7],
  vars: {
    x: xIn, n: nIn,
    exponent: buggy ? `${initExp}（错法：long long exponent = -n，先在 int 中取负）` : initExp,
    negative: xIn < 0 && (nIn % 2 !== 0) ? 'true（负底数且奇数次幂）' : 'false',
    factor: fmtD(Math.abs(xIn)),
    offset: fmtD(Math.abs(xIn) - 1),
  },
  caption: buggy
    ? `错法第 4 行：long long exponent = -n = ${initExp}（n=${nIn} 先在 int 中取负；n=INT_MIN 时 -n 溢出是未定义行为，典型表现为回绕成自身仍为负）`
    : `第 4–7 行：long long exponent = ${nIn}（先转 64 位，避免 -n 在 int 内溢出）；factor = ${fmtD(Math.abs(xIn))}，negative = ${xIn < 0 && (nIn % 2 !== 0)}`,
  title: '初始化：把指数存进 long long，先取底数绝对值并记下符号',
  text: '先把 int 的 n 存进 long long exponent（范围能容纳 2147483648），后面取负 exponent = -exponent 才不会溢出。底数取绝对值、用 negative 记录负底数且奇数次幂的符号，最后统一补符号。',
  tone: buggy ? 'warn' : 'info',
});

// 负指数转换帧
if (initExp < 0) {
  const factorAbs = Math.abs(xIn);
  const offsetAfter = -((factorAbs - 1.0)) / factorAbs;
  const factorInv = 1.0 / factorAbs;
  pushF({
    exponent: -initExp, expStr: expBin(-initExp),
    lines: [8, 9, 10, 11, 12],
    factorVals: [fmtD(factorInv)], resVals: ['1'],
    vars: {
      'exponent < 0': true,
      offset: `${fmtD(offsetAfter)}（-offset / factor）`,
      factor: `1.0 / ${fmtD(factorAbs)} = ${fmtD(factorInv)}`,
      exponent: `-(${initExp}) = ${-initExp}`,
    },
    caption: buggy
      ? `错法 exponent = ${initExp} < 0 成立：虽然底数被取倒数，但 n=${nIn} 本来是正/负关系已被第 4 行弄反`
      : `第 8–12 行：exponent = ${initExp} < 0，取倒数 factor = 1.0 / ${fmtD(factorAbs)} = ${fmtD(factorInv)}，offset 同步更新，exponent = -exponent = ${-initExp}`,
    title: '负指数处理：底数取倒数，指数变正',
    text: `x 的负 n 次幂等于 (1/x) 的 |n| 次幂。把 factor 换成倒数、exponent 取绝对值后，后面的快速幂循环只需处理正指数。offset 也按 (1/x - 1) 同步改为 -offset / factor，保持 factor = 1 + offset 的关系，供接近 1 时的精度保护使用。`,
    tone: 'info',
  });
}

// 模拟并输出每一轮
const sim = simulate(xIn, nIn, buggy);
let frameCount = 0;
for (const step of sim.log) {
  const eBefore = step.expStrBefore;
  const hlIdx = eBefore.length - 1;
  const isNearOne = step.factorBefore >= 0.5 && step.factorBefore <= 1.5;
  pushF({
    exponent: step.expBefore, expStr: eBefore, expHlIdx: hlIdx,
    factorVals: sim.factorVals.slice(0, Math.min(sim.factorVals.length, step.round)),
    resVals: sim.resVals.slice(0, Math.min(sim.resVals.length, step.round + 1)),
    lines: [14, 15, 16, 17],
    vars: {
      轮次: step.round,
      exponent: `${step.expBefore}（二进制 ${eBefore}）`,
      'exponent % 2': `${step.expBefore % 2}（${step.odd ? '奇数，乘入当前 factor' : '偶数，不乘'}）`,
      factor: fmtD(step.factorBefore),
      result: `${fmtD(step.resultBefore)}${step.odd ? ` * ${fmtD(step.factorBefore)} = ${fmtD(step.result)}` : ' 不变'}`,
      平方方式: step.expAfter === 0 ? '指数已为 0，break 不再平方' : (step.squaredByOffset ? '近 1：用 offset 公式 (1+d)^2-1 = d*(2+d)' : '直接 factor *= factor'),
    },
    caption: step.expAfter === 0 && !step.odd && step.result === step.resultBefore
      ? `第 ${step.round} 轮：exponent=${step.expBefore} 为奇数，result *= factor = ${fmtD(step.result)}；指数减半为 0，break`
      : `第 ${step.round} 轮：exponent=${step.expBefore}（最低位 ${step.expBefore % 2}）${step.odd ? `，result *= factor → ${fmtD(step.result)}` : '，result 保持 ' + fmtD(step.result)}；指数减半为 ${step.expAfter}${step.expAfter === 0 ? '，break' : `，factor 平方为 ${fmtD(step.factor)}`}`,
    title: `第 ${step.round} 轮：指数 ${step.expBefore} → ${step.expAfter}，${step.odd ? '乘入当前 factor' : '跳过乘法'}`,
    text: step.squaredByOffset
      ? `factor = ${fmtD(step.factorBefore)} 在 0.5~1.5 附近：直接 factor * factor 会把 double 的舍入误差平方放大（指数可达 2^31 时反复平方三十多次）。改用 offset 记录 d = factor - 1，用 d * (2 + d) 更新小偏移量，再由 factor = 1 + offset 重建，显著减小累积误差。`
      : (step.expAfter === 0
        ? '指数减半后变成 0，说明没有更高的二进制位要处理了，break 提前退出，不再做无用的平方。'
        : '指数为奇数时把当前 factor 乘进 result；指数减半后，下一轮处理 factor 的平方（对应二进制指数的下一位权重翻倍）。'),
    tone: 'info',
  });
  frameCount++;
  if (frameCount > 80) break;
}

// 最终结果
const ans = sim.ans;
const tol = 1e-8 * Math.max(1, Math.abs(ref));
const ok = Number.isFinite(ans) && Math.abs(ans - ref) <= tol;
const wrong = !ok;
pushF({
  exponent: sim.finalExponent, expStr: expBin(sim.finalExponent),
  factorVals: sim.factorVals, resVals: sim.resVals,
  lines: [26],
  vars: {
    返回: fmtD(ans),
    'Math.pow参考': fmtD(ref),
    符号negative: sim.negative ? 'true（最后取负）' : 'false',
    是否在容差内: ok ? '是' : '否',
  },
  caption: (buggy
    ? (wrong ? `错法返回 ${fmtD(ans)}，参考值 ${fmtD(ref)}（超出 1e-8×max(1,|ref|) 容差）` : `错法碰巧返回 ${fmtD(ans)}，与参考值一致`)
    : `返回 ${sim.negative ? '-' : ''}result = ${fmtD(ans)}（参考值 ${fmtD(ref)}）`) + ` · 答案JSON：${JSON.stringify(ans)}`,
  title: buggy
    ? (wrong ? `错法返回 ${fmtD(ans)} ≠ 参考值 ${fmtD(ref)}` : `错法碰巧得到 ${fmtD(ans)}`)
    : `返回 ${fmtD(ans)}${sim.negative ? '（负底数奇数次幂，最后取负）' : ''}`,
  text: buggy
    ? (wrong
      ? `错法把第 4 行写成 long long exponent = -n：先在 int 里对 n 取负再赋给 long long。对普通负数 n=${nIn}，-n 变成正数 ${initExp}，跳过了「取倒数」的负指数分支，算成了 x^|n|；而 n = -2147483648 时 -n 超出 int 范围是有符号溢出（未定义行为）。正确做法是先把 n 存进 long long 再取反。`
      : `本例碰巧一致（例如 |x|=1 时任意次幂都是 ±1，或 n=0）。换成 x=2、n=-5 可看到错法算成 2^5 而不是 2^-5。`)
    : `快速幂把指数拆成二进制：每一位为 1 就乘入当前 factor，每轮把 factor 平方、指数减半，最多 32 轮。负指数先把底数取倒数、指数放宽到 long long 后取正；接近 1 的底数用 offset 小偏移量更新平方，避免反复平方放大舍入误差。`,
  tone: !buggy ? (ok ? 'success' : 'warn') : (wrong ? 'warn' : 'info'),
});
return frames;
"""

SPEC = {
    "id": "50",
    "title": "力扣 50 Pow(x, n)（快速幂、负指数与接近 1 的精度保护）",
    "input_label": "选底数与指数：",
    "mode_label": "写法对比：",
    "custom_placeholder": "如 2 | -5 或 2 -5（|x|<=100，n 为 int32 整数）",
    "modes": [
        {"key": "main", "label": "与提交版一致：long long exponent = n，再安全取负", "code": CODE_MAIN, "legend": LEGEND_MAIN},
        {"key": "buggy", "label": "笔记错法：long long exponent = -n（先在 int 取负）", "code": CODE_BUGGY, "legend": LEGEND_BUGGY},
    ],
    "default_mode": "main",
    "cases": [
        {"label": "官方示例 2^-5（正 0.03125 错 32）", "input": {"x": 2, "n": -5}, "customText": "2 | -5"},
        {"label": "正指数 2^10（正 1024 错 0.0009765625）", "input": {"x": 2, "n": 10}, "customText": "2 | 10"},
        {"label": "负底数奇数 -2^3（正 -8 错 -0.125）", "input": {"x": -2, "n": 3}, "customText": "-2 | 3"},
        {"label": "负底数偶数 -2^-4（正 0.0625 错 16）", "input": {"x": -2, "n": -4}, "customText": "-2 | -4"},
        {"label": "指数 0 3^0（碰巧一致）", "input": {"x": 3, "n": 0}, "customText": "3 | 0"},
        {"label": "近 1 大指数 0.9999999964…^-2147483648（正错同 ~2277.745，主模式展示 offset 精度保护）", "input": {"x": 0.99999999640000004, "n": -2147483648}, "customText": "0.99999999640000004 | -2147483648"},
        {"label": "底数 1 指数最小 int（碰巧一致）", "input": {"x": 1, "n": -2147483648}, "customText": "1 | -2147483648"},
    ],
    "generator_js": GENERATOR_JS,
    "parse_js": PARSE_JS,
}
