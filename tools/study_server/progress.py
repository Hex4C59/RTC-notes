"""Local progress parser (reads gitignored progress note only on localhost)."""
from __future__ import annotations

import posixpath
import re
from typing import Any

from .catalog import clean_inline, get_catalog_snapshot, resolve_doc_path
from .config import CODE_DIR, PROGRESS_FILE, ROOT


def parse_problem_route(rel: str, by_path: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    path = ROOT / rel
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    group = ""
    pattern = re.compile(r"^\d+\.\s+\[\[(10-课程/岗位与面试/力扣与手撕算法/逐题练习/[^\]|]+)\|([^\]]+)\]\]")
    for raw in text.splitlines():
        head = re.match(r"^##\s+(.+?)\s*$", raw)
        if head:
            group = head.group(1)
            continue
        m = pattern.match(raw.strip())
        if not m:
            continue
        doc_rel = resolve_doc_path(m.group(1), by_path)
        label = m.group(2).strip()
        num_match = re.match(r"^(\d+)\s+(.*)$", label)
        pid = num_match.group(1) if num_match else m.group(1).split("/")[-1][:4].lstrip("0")
        title = num_match.group(2) if num_match else label
        if pid in seen:
            continue
        seen.add(pid)
        items.append({
            "order": len(items) + 1,
            "id": pid,
            "title": title,
            "label": label,
            "group": group,
            "path": doc_rel,
        })
    return items


def parse_local_progress() -> dict[str, Any]:
    catalog, by_path = get_catalog_snapshot()
    solved_map: dict[str, dict[str, Any]] = {}
    stages: list[dict[str, str]] = []
    plan_rows: list[dict[str, Any]] = []
    intro_completed = 0
    experiments_done = 0
    next_lc_id = ""
    next_text = ""
    syntax_summary = ""
    code_dir_exists = CODE_DIR.exists()

    if PROGRESS_FILE.exists():
        text = PROGRESS_FILE.read_text(encoding="utf-8")
        m = re.search(r"已完成\s*(\d+)\s*节入门课", text)
        intro_completed = int(m.group(1)) if m else 0
        m = re.search(r"个人实验\s*(\d+)\s*次", text)
        experiments_done = int(m.group(1)) if m else 0
        m = re.search(r"已完成语法补充[：:]\s*(.+)", text)
        syntax_summary = clean_inline(m.group(1)) if m else ""
        m = re.search(r"下次继续[：:]\s*(.+)", text)
        if m:
            full_next = clean_inline(m.group(1))
            next_text = re.split(r"[（(]", full_next)[0].strip()
            num = re.search(r"力扣\s*(\d+)", m.group(1))
            if num:
                next_lc_id = num.group(1)

        section = ""
        subsection = ""
        current_date = ""
        for raw in text.splitlines():
            line = raw.strip()
            h2 = re.match(r"^##\s+(.+)$", line)
            if h2:
                section = h2.group(1)
                subsection = ""
            h3 = re.match(r"^###\s+(.+)$", line)
            if h3:
                subsection = h3.group(1)
                dm = re.match(r"^(\d{4}-\d{2}-\d{2})", subsection)
                if dm:
                    current_date = dm.group(1)
            if section.startswith("阶段记录"):
                row = re.match(
                    r"^\|\s*(\d{2})\s+([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|",
                    line,
                )
                if row and row.group(1) != "---" and not row.group(1).startswith(":"):
                    stages.append({
                        "id": row.group(1),
                        "name": row.group(2).strip(),
                        "reading": clean_inline(row.group(3)),
                        "review": clean_inline(row.group(4))[:80],
                        "lab": clean_inline(row.group(5)),
                        "next": clean_inline(row.group(6)),
                    })
            if subsection.startswith("两周") or section.startswith("两周"):
                row = re.match(r"^\|\s*(\d{1,2})\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", line)
                if row:
                    algo_text = clean_inline(row.group(4))
                    algo_ids = [str(int(x)) for x in re.findall(r"\d+", row.group(4))]
                    plan_rows.append({
                        "day": int(row.group(1)),
                        "theory": clean_inline(row.group(2)),
                        "lab": clean_inline(row.group(3)),
                        "algo_text": algo_text,
                        "algo_ids": algo_ids,
                    })
            if line.startswith("- "):
                sm = re.match(
                    r"^-\s*(\d{1,4})\s+([^\n（(:：]+?)\s*(?:（(\d{4}-\d{2}-\d{2})\s*通过）|[:：][^\n]*?自述已学会)",
                    line,
                )
                if sm:
                    pid = str(int(sm.group(1)))
                    title = sm.group(2).strip()
                    date = sm.group(3) or current_date
                    code_file = CODE_DIR / f"{pid}.cpp"
                    solved_map[pid] = {
                        "id": pid,
                        "title": title,
                        "date": date,
                        "code_path": str(code_file),
                        "has_code": code_dir_exists and code_file.is_file(),
                    }

    intro_total = sum(
        1 for p in catalog.get("beginner_route", [])
        if re.match(r"^\d{2}\s+", posixpath.basename(p.get("path", "")))
    )

    def annotate(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out = []
        for item in items:
            entry = dict(item)
            entry["solved"] = item["id"] in solved_map
            entry["next"] = item["id"] == next_lc_id
            out.append(entry)
        return out

    return {
        "available": PROGRESS_FILE.exists(),
        "intro_completed": intro_completed,
        "intro_total": intro_total or 14,
        "experiments_done": experiments_done,
        "stages": stages,
        "plan_rows": plan_rows,
        "solved": sorted(solved_map.values(), key=lambda x: (x["date"], int(x["id"]))),
        "solved_ids": list(solved_map.keys()),
        "route150": annotate(parse_problem_route("10-课程/岗位与面试/力扣与手撕算法/面试经典 150 题完整学习路线.md", by_path)),
        "hot100": annotate(parse_problem_route("10-课程/岗位与面试/力扣与手撕算法/Hot 100 完整学习路线.md", by_path)),
        "next_lc_id": next_lc_id,
        "next_text": next_text,
        "syntax_summary": syntax_summary,
    }
