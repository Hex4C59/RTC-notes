#!/usr/bin/env python3
"""把算法动画 spec 构建成可离线播放的单文件 HTML。

用法（在知识库根目录执行）：
    python -X utf8 tools/algo_demos/build.py --all
    python -X utf8 tools/algo_demos/build.py tools/algo_demos/specs/26.py
    python -X utf8 tools/algo_demos/build.py --all --check   # 只校验不写出
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TEMPLATE_PATH = HERE / "player_template.html"
OUT_DIR = ROOT / "lessons" / "algo-demos"

NODE_RUNNER = r"""
const payload = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const generateFrames = new Function('input', 'modeKey', payload.generatorBody);
const parseCustom = payload.parseBody === null ? null : new Function('text', payload.parseBody);

function normalizeFrame(f) {
  if (!f || typeof f !== 'object') throw new Error('frame 不是对象');
  const out = Object.assign({}, f);
  if (!out.rows) {
    out.rows = [{
      label: f.arrayLabel || '',
      cells: f.array || [],
      pointers: f.pointers || [],
      boxes: f.boxes || []
    }];
  }
  if (!Array.isArray(out.rows) || !out.rows.length) throw new Error('rows 为空');
  out.rows = out.rows.map((r, ri) => {
    const rawCells = r.cells || [];
    const cells = rawCells.map(c => {
      if (c !== null && typeof c === 'object') {
        return Object.assign({ cls: '', ring: '' }, c);
      }
      return { v: c, cls: '', ring: '' };
    });
    const pointers = (r.pointers || []).map(p => Object.assign({ pos: 'top', color: 'blue' }, p));
    const maxPtrIdx = pointers.reduce((m, p) => Math.max(m, Number(p.idx)), -1);
    const maxCols = Math.max(cells.length, maxPtrIdx + 1);
    // 若指针指到数组末尾之后的“下一格”（如 end = s.size()），补占位格，方便看到指针位置
    while (cells.length < maxCols) cells.push({ v: '·', cls: 'placeholder', ring: '', synthetic: true });
    const boxes = (r.boxes || []).map(b => Object.assign({ color: 'green', style: 'dashed' }, b));
    for (const p of pointers) {
      if (!Number.isInteger(p.idx) || p.idx < 0 || p.idx >= cells.length) {
        throw new Error(`行 ${ri} 指针下标越界: ${JSON.stringify(p)}`);
      }
      if (!p.label) throw new Error(`行 ${ri} 指针缺少 label`);
    }
    for (const b of boxes) {
      if (!Number.isInteger(b.from) || !Number.isInteger(b.to) || b.from < 0 || b.from > b.to || b.to >= cells.length) {
        throw new Error(`行 ${ri} 区间框越界: ${JSON.stringify(b)}`);
      }
    }
    return { label: r.label || '', cells, pointers, boxes };
  });
  const lines = f.lines || (typeof f.line === 'number' && f.line > 0 ? [f.line] : []);
  const vars = f.vars ? (Array.isArray(f.vars) ? f.vars.map(v => ({ name: String(v.name), value: v.value })) : Object.keys(f.vars).map(k => ({ name: k, value: f.vars[k] }))) : [];
  let graph = null;
  if (f.graph) {
    const nodes = f.graph.nodes || [];
    if (!Array.isArray(nodes) || !nodes.length) throw new Error('graph.nodes 为空');
    const ids = new Set();
    nodes.forEach(nd => {
      if (!nd || typeof nd.id !== 'string') throw new Error('graph 节点缺少 id');
      if (!Number.isFinite(nd.x) || !Number.isFinite(nd.y)) throw new Error(`graph 节点 ${nd.id} 缺少 x/y 坐标`);
      if (ids.has(nd.id)) throw new Error(`graph 节点 id 重复: ${nd.id}`);
      ids.add(nd.id);
    });
    (f.graph.edges || []).forEach(e => {
      if (!ids.has(e.from)) throw new Error(`graph 边起点不存在: ${e.from}`);
      if (e.to !== null && e.to !== undefined && !ids.has(e.to)) throw new Error(`graph 边终点不存在: ${e.to}`);
    });
    graph = { width: f.graph.width || 680, height: f.graph.height || 220, nodes, edges: f.graph.edges || [] };
  }
  return {
    rows: out.rows, lines, vars,
    caption: f.caption || '', title: f.title || '', text: f.text || '', tone: f.tone || 'info',
    graph
  };
}

const precomputed = {};
const modeLineCounts = {};
for (const m of payload.modes) {
  precomputed[m.key] = [];
  modeLineCounts[m.key] = m.code.replace(/\r/g, '').trimEnd().split('\n').length;
}
const stepSummary = {};

payload.modes.forEach((m, mi) => {
  payload.cases.forEach((c, ci) => {
    let raw;
    try { raw = generateFrames(c.input, m.key); }
    catch (e) { throw new Error(`生成器抛错 mode=${m.key} case=${c.label}: ${e.message}`); }
    if (!Array.isArray(raw) || raw.length < 2) {
      throw new Error(`步骤数过少 mode=${m.key} case=${c.label} count=${raw ? raw.length : 'N/A'}`);
    }
    const norm = raw.map((f, fi) => {
      try { return normalizeFrame(f); }
      catch (e) { throw new Error(`第 ${fi + 1} 帧格式错误 (mode=${m.key} case=${c.label}): ${e.message}`); }
    });
    const maxLine = modeLineCounts[m.key];
    norm.forEach((f, fi) => {
      for (const ln of f.lines) {
        if (!Number.isInteger(ln) || ln < 1 || ln > maxLine) {
          throw new Error(`第 ${fi + 1} 帧代码行号越界 line=${ln}（代码共 ${maxLine} 行）`);
        }
      }
      if (!f.title && !f.text) throw new Error(`第 ${fi + 1} 帧缺少讲解文字 title/text`);
    });
    precomputed[m.key].push(norm);
    stepSummary[`${m.key}/${c.label}`] = norm.length;
  });
});

// 用 customText 做自定义输入解析器的冒烟测试（Python 侧解析结果与 Node 一致）
const customSamples = [];
if (parseCustom) {
  payload.cases.forEach(c => {
    if (typeof c.customText === 'string') {
      try {
        const parsed = parseCustom(c.customText);
        if (parsed === null || parsed === undefined) throw new Error('parseCustom 返回空');
        for (const m of payload.modes) {
          const raw = generateFrames(parsed, m.key);
          if (!Array.isArray(raw) || !raw.length) throw new Error('自定义输入生成步骤为空');
          raw.forEach(f => normalizeFrame(f));
        }
        customSamples.push({ text: c.customText, ok: true });
      } catch (e) {
        throw new Error(`自定义输入测试失败 "${c.customText}": ${e.message}`);
      }
    }
  });
}

process.stdout.write(JSON.stringify({ precomputed, stepSummary, customSamples }));
"""


def load_spec(path: Path) -> dict:
    spec = importlib.util.spec_from_file_location(f"algo_demo_spec_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载 spec: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "SPEC") or not isinstance(mod.SPEC, dict):
        raise RuntimeError(f"{path} 必须导出字典 SPEC")
    return dict(mod.SPEC)


def js_literal(value) -> str:
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def prepare_payload(raw: dict, spec_path: Path) -> dict:
    pid = str(raw.get("id", "")).strip()
    if not pid or not pid.isalnum():
        raise RuntimeError(f"{spec_path} 的 SPEC['id'] 必须是非空字母数字（力扣题号如 '26'）")
    if not raw.get("title"):
        raise RuntimeError(f"{spec_path} 缺少 SPEC['title']")
    cases = raw.get("cases") or []
    if not cases:
        raise RuntimeError(f"{spec_path} 的 SPEC['cases'] 不能为空")

    modes = raw.get("modes")
    if not modes:
        modes = [{
            "key": "main",
            "label": raw.get("mode_label", ""),
            "code": raw.get("code", ""),
            "legend": raw.get("legend", []),
        }]
    for m in modes:
        if not m.get("code"):
            raise RuntimeError(f"{spec_path} 的 mode {m.get('key')} 缺少 code")
        m.setdefault("label", m.get("key"))
        m.setdefault("legend", raw.get("legend", []))

    generator_body = raw.get("generator_js", "").strip()
    if not generator_body:
        raise RuntimeError(f"{spec_path} 缺少 SPEC['generator_js']（函数体：input, modeKey -> frames[]）")
    parse_body = raw.get("parse_js")
    if parse_body is not None:
        parse_body = parse_body.strip() or None

    default_mode = raw.get("default_mode") or modes[0]["key"]
    if default_mode not in {m["key"] for m in modes}:
        raise RuntimeError(f"default_mode={default_mode} 不在 modes 中")

    node_in = {
        "generatorBody": generator_body,
        "parseBody": parse_body,
        "modes": [{"key": m["key"], "code": m["code"]} for m in modes],
        "cases": cases,
    }
    node_bin = shutil.which("node")
    if not node_bin:
        raise RuntimeError("未找到 node 命令；构建动画需要先安装 Node.js")
    proc = subprocess.run(
        [node_bin, "-e", NODE_RUNNER],
        input=json.dumps(node_in, ensure_ascii=False),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout).strip().splitlines()
        hits = [l.strip() for l in err if "Error" in l]
        detail = "\n".join(hits[:8] or err[:10])
        raise RuntimeError(f"{spec_path.name} 帧生成/校验失败：\n{detail}")

    res = json.loads(proc.stdout)
    payload = {
        "id": pid,
        "title": raw["title"],
        "inputLabel": raw.get("input_label", "选数组："),
        "modeLabel": raw.get("mode_label", "写法对比："),
        "customPlaceholder": raw.get("custom_placeholder", "自定义输入"),
        "modes": [{k: m[k] for k in ("key", "label", "code", "legend")} for m in modes],
        "defaultMode": default_mode,
        "cases": [{"label": c["label"], "input": c["input"]} for c in cases],
        "precomputed": res["precomputed"],
    }
    return {
        "pid": pid,
        "payload": payload,
        "generator_body": generator_body,
        "parse_body": parse_body,
        "step_summary": res["stepSummary"],
    }


def render_html(built: dict, template: str) -> str:
    html = template.replace("__DEMO_TITLE__", js_literal(built["payload"]["title"])[1:-1])
    html = html.replace("__DEMO_DATA_JSON__", js_literal(built["payload"]))
    html = html.replace("__GENERATOR_BODY_JSON__", js_literal(built["generator_body"]))
    parse_json = "null" if built["parse_body"] is None else js_literal(built["parse_body"])
    html = html.replace("__PARSE_BODY_JSON__", parse_json)
    return html


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specs", nargs="*", type=Path, help="spec .py 文件路径")
    parser.add_argument("--all", action="store_true", help="构建 specs/ 下全部 spec")
    parser.add_argument("--check", action="store_true", help="只校验，不写出 HTML")
    args = parser.parse_args()

    paths = list(args.specs)
    if args.all or not paths:
        paths = sorted((HERE / "specs").glob("*.py"))
    if not paths:
        print("没有找到 spec 文件", file=sys.stderr)
        return 1

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = 0
    for path in paths:
        path = path.resolve()
        try:
            built = prepare_payload(load_spec(path), path)
            out_file = OUT_DIR / f"{built['pid']}.html"
            if not args.check:
                out_file.write_text(render_html(built, template), encoding="utf-8")
            steps = ", ".join(f"{k}:{v}" for k, v in list(built["step_summary"].items())[:4])
            action = "checked" if args.check else f"wrote {out_file.relative_to(ROOT).as_posix()}"
            print(f"[OK] {path.name} -> {action} ({steps})")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"[FAIL] {path.name}: {exc}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
