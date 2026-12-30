#!/usr/bin/env python3
"""Local, read-only study service for the RTC Obsidian vault."""
from __future__ import annotations

import json
import mimetypes
import posixpath
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "tools" / "study-web"
WEB_DIST = WEB_DIR / "dist"
DEMO_DIR = ROOT / "lessons" / "algo-demos"
ROUTE_FILE = ROOT / "00-知识地图" / "学习路线" / "阅读路线.json"
PROGRESS_FILE = ROOT / "00-知识地图" / "学习路线" / "我的 RTC 学习进度.md"
CODE_DIR = Path("E:/Cache/CppPractice")
HOST, PORT = "127.0.0.1", 8765
PUBLIC_ROOTS = (
    "00-知识地图", "01-基础", "02-会话与连接", "03-媒体传输", "04-编解码与媒体",
    "05-网络质量", "06-服务端", "07-客户端", "08-测试与排障", "10-课程",
    "11-工程实验", "12-验证记录",
)
PRIVATE_PARTS = {"learning-records", ".agents", ".git", "node_modules"}
PRIVATE_FILES = {"00-知识地图/学习路线/我的 RTC 学习进度.md"}


def normalize(path: str) -> str:
    return path.replace("\\", "/").lstrip("/")


def is_public(rel: str) -> bool:
    parts = Path(rel).parts
    norm = normalize(rel)
    return (
        bool(parts)
        and parts[0] in PUBLIC_ROOTS
        and not any(p in PRIVATE_PARTS for p in parts)
        and norm not in PRIVATE_FILES
    )


def read_frontmatter(text: str):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    meta = {}
    for line in text[3:end].strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip("[]").strip("'\"")
    return meta, text[end + 4:].lstrip("\n")


def title_of(rel: str, body: str) -> str:
    for line in body.splitlines():
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if match:
            return re.sub(r"[`*_]", "", match.group(1)).strip()
    return Path(rel).stem


def clean_inline(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", lambda m: Path(m.group(1).removesuffix(".md")).name, text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[!\w+\]", "", text)
    text = re.sub(r"^\s*(?:>+\s*|#+\s*)", "", text)
    text = re.sub(r"~~", "", text)
    text = text.replace("`", "")
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def snippet_of(body: str) -> str:
    teaching = re.search(r"^## 大白话解释[^\n]*\s*$([\s\S]*?)(?=^## |\Z)", body, re.MULTILINE)
    scope = teaching.group(1) if teaching else body
    in_code = False
    result = []
    for raw in scope.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line or line.startswith("#") or line.startswith("|"):
            continue
        cleaned = clean_inline(line)
        if not cleaned:
            continue
        result.append(cleaned)
        if len(" ".join(result)) >= 100:
            break
    return " ".join(result)[:120]


def classify(rel: str, meta: dict) -> str:
    if rel.startswith("10-课程/力扣与手撕算法"):
        return "algorithm"
    if rel.startswith("11-工程实验"):
        return "experiment"
    if rel.startswith("00-知识地图"):
        return "map"
    if rel.startswith("10-课程/专题讲义"):
        return "lesson"
    if meta.get("type") == "concept" or re.match(r"0[1-8]-", rel):
        return "concept"
    return "course"


def load_route():
    try:
        return json.loads(ROUTE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def collect_documents():
    documents = []
    for root_name in PUBLIC_ROOTS:
        root = ROOT / root_name
        if not root.exists():
            continue
        for path in root.rglob("*.md"):
            rel = path.relative_to(ROOT).as_posix()
            if not is_public(rel):
                continue
            try:
                raw = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            meta, body = read_frontmatter(raw)
            documents.append({
                "path": rel, "title": title_of(rel, body), "section": Path(rel).parts[0],
                "kind": classify(rel, meta), "type": meta.get("type", ""),
                "status": meta.get("status", ""), "snippet": snippet_of(body),
            })
    return sorted(documents, key=lambda x: (x["section"], x["title"], x["path"]))


def build_catalog():
    route = load_route()
    docs = collect_documents()
    by_path = {item["path"]: item for item in docs}

    def entries(paths):
        return [by_path[p] for p in paths or [] if p in by_path]

    topics = []
    for topic in route.get("topics", []):
        topics.append({
            "id": topic.get("id", ""), "title": topic.get("title", ""),
            "overview": topic.get("overview", ""), "lesson": topic.get("lesson", ""),
            "concepts": entries(topic.get("concepts", [])),
            "experiments": entries(topic.get("experiments", [])),
            "knowledge_points": topic.get("knowledge_points", 0),
        })
    language_topics = []
    for lt in route.get("language_topics", []):
        modules = [{
            "title": m.get("title", ""), "goal": m.get("goal", ""),
            "items": entries(m.get("items", [])),
        } for m in lt.get("modules", [])]
        all_items = {d["path"] for m in modules for d in m["items"]}
        lesson_items = {p for p in all_items if p.startswith("10-课程/语言语法专题/")}
        language_topics.append({
            "id": lt.get("id", ""), "lang": lt.get("lang", ""),
            "title": lt.get("title", ""), "subtitle": lt.get("subtitle", ""),
            "description": lt.get("description", ""), "tags": lt.get("tags", []),
            "overview": lt.get("overview", ""), "starter": lt.get("starter", ""),
            "modules": modules,
            "experiments": entries(lt.get("experiments", [])),
            "references": entries(lt.get("references", [])),
            "lesson_count": len(lesson_items),
            "note_count": len(all_items),
        })
    algorithm_cfg = route.get("algorithm_training", {})
    algorithm_docs = [item for item in docs if item["kind"] == "algorithm"]
    review_groups = []
    for group in route.get("review_library", []):
        review_groups.append({
            "id": group.get("id", ""),
            "title": group.get("title", ""),
            "description": group.get("description", ""),
            "entry": by_path.get(group.get("entry", "")),
            "items": entries(group.get("items", [])),
        })
    return {
        "title": "RTC 实时通信知识库学习台", "documents": docs,
        "beginner_route": entries(route.get("beginner_route", [])),
        "first_concepts": entries(route.get("first_concepts", [])),
        "concept_order": entries(route.get("concept_order", [])), "topics": topics,
        "language_topics": language_topics,
        "experiment_groups": [{
            "title": group.get("title", ""), "prerequisites": group.get("prerequisites", ""),
            "items": entries(group.get("items", [])),
        } for group in route.get("experiment_groups", [])],
        "review_library": review_groups,
        "algorithm": {
            "entry": by_path.get(algorithm_cfg.get("entry", "")),
            "official_routes": entries(algorithm_cfg.get("official_routes", [])),
            "practice_routes": entries(algorithm_cfg.get("practice_routes", [])),
            "engineering": entries(algorithm_cfg.get("engineering", [])),
            "categories": algorithm_cfg.get("categories", []), "documents": algorithm_docs,
        },
        "counts": {
            "all": len(docs), "concept": sum(x["kind"] == "concept" for x in docs),
            "lesson": sum(x["kind"] == "lesson" for x in docs),
            "experiment": sum(x["kind"] == "experiment" for x in docs),
            "algorithm": len(algorithm_docs),
        },
    }


CATALOG = build_catalog()
BY_PATH = {item["path"]: item for item in CATALOG["documents"]}


def refresh_catalog():
    global CATALOG, BY_PATH
    CATALOG = build_catalog()
    BY_PATH = {item["path"]: item for item in CATALOG["documents"]}


def resolve_doc_path(rel: str):
    rel = normalize(rel).removesuffix(".md")
    if rel + ".md" in BY_PATH:
        return rel + ".md"
    for candidate in BY_PATH:
        if candidate.endswith("/" + rel.split("/")[-1] + ".md"):
            return candidate
    return rel + ".md"


def parse_problem_route(rel: str):
    path = ROOT / rel
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    items = []
    seen = set()
    group = ""
    pattern = re.compile(r"^\d+\.\s+\[\[(10-课程/力扣与手撕算法/逐题练习/[^\]|]+)\|([^\]]+)\]\]")
    for raw in text.splitlines():
        head = re.match(r"^##\s+(.+?)\s*$", raw)
        if head:
            group = head.group(1)
            continue
        m = pattern.match(raw.strip())
        if not m:
            continue
        doc_rel = resolve_doc_path(m.group(1))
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


def parse_local_progress():
    solved_map = {}
    stages = []
    plan_rows = []
    intro_completed = 0
    experiments_done = 0
    next_lc_id = ""
    next_text = ""
    syntax_summary = ""
    stage01_summary = ""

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
                row = re.match(r"^\|\s*(\d{2})\s+([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", line)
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
                sm = re.match(r"^-\s*(\d{1,4})\s+([^\n（(:：]+?)\s*(?:（(\d{4}-\d{2}-\d{2})\s*通过）|[:：][^\n]*?自述已学会)", line)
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
                        "has_code": code_file.exists(),
                    }

    intro_total = sum(
        1 for p in CATALOG.get("beginner_route", [])
        if re.match(r"^\d{2}\s+", posixpath.basename(p.get("path", "")))
    )

    def annotate(items):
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
        "route150": annotate(parse_problem_route("10-课程/力扣与手撕算法/面试经典 150 题完整学习路线.md")),
        "hot100": annotate(parse_problem_route("10-课程/力扣与手撕算法/Hot 100 完整学习路线.md")),
        "next_lc_id": next_lc_id,
        "next_text": next_text,
        "syntax_summary": syntax_summary,
        "stage01_summary": stage01_summary,
    }


def document_payload(rel: str):
    rel = normalize(rel)
    if rel not in BY_PATH or not is_public(rel):
        return None
    raw = (ROOT / rel).read_text(encoding="utf-8")
    meta, body = read_frontmatter(raw)
    beginner = CATALOG.get("beginner_route", [])
    chain = beginner if rel in {x["path"] for x in beginner} else CATALOG.get("concept_order", [])
    paths = [x["path"] for x in chain]
    try:
        index = paths.index(rel)
    except ValueError:
        index = -1
    demo_id = None
    m_demo = re.match(r"^0*(\d+)(?:\s|$)", Path(rel).stem)
    if m_demo:
        cand = str(int(m_demo.group(1)))
        if (DEMO_DIR / f"{cand}.html").is_file():
            demo_id = cand
    return {
        "path": rel, "title": title_of(rel, body), "meta": meta, "content": body,
        "previous": chain[index - 1] if index > 0 else None,
        "next": chain[index + 1] if 0 <= index < len(chain) - 1 else None,
        "demo_id": demo_id,
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "RTCStudy/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[study] " + (fmt % args) + "\n")

    def send_bytes(self, data: bytes, content_type: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload, status: int = 200):
        self.send_bytes(json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        if path == "/api/catalog":
            self.send_json(CATALOG)
            return
        if path == "/api/refresh":
            refresh_catalog()
            self.send_json({"ok": True, "count": len(CATALOG["documents"])})
            return
        if path == "/api/document":
            query = parse_qs(parsed.query)
            payload = document_payload(query.get("path", [""])[0])
            if payload is None:
                self.send_json({"error": "document not found"}, 404)
            else:
                self.send_json(payload)
            return
        if path == "/api/progress":
            self.send_json(parse_local_progress())
            return
        if path == "/api/code":
            query = parse_qs(parsed.query)
            pid = query.get("id", [""])[0]
            code_file = CODE_DIR / f"{pid}.cpp" if pid.isdigit() else None
            if code_file and code_file.exists():
                self.send_json({"code": code_file.read_text(encoding="utf-8", errors="replace"), "path": str(code_file)})
            else:
                self.send_json({"error": "code not found"}, 404)
            return
        if path == "/asset":
            query = parse_qs(parsed.query)
            rel = query.get("path", [""])[0].replace("\\", "/")
            suffix = Path(rel).suffix.lower()
            allowed = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp"}
            try:
                target = (ROOT / rel).resolve()
                target.relative_to(ROOT.resolve())
            except ValueError:
                self.send_bytes(b"forbidden", "text/plain; charset=utf-8", 403)
                return
            if suffix in allowed and target.is_file():
                ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
                self.send_bytes(target.read_bytes(), ctype)
            else:
                self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
            return
        if path.startswith("/lessons/algo-demos/"):
            fname = path.removeprefix("/lessons/algo-demos/")
            if re.fullmatch(r"[A-Za-z0-9_-]+\.html", fname):
                target = (DEMO_DIR / fname).resolve()
                try:
                    target.relative_to(DEMO_DIR.resolve())
                except ValueError:
                    target = None
                if target and target.is_file():
                    self.send_bytes(target.read_bytes(), "text/html; charset=utf-8")
                    return
            self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
            return
        if path in ("/", "/index.html"):
            index = WEB_DIST / "index.html"
            if not index.exists():
                index = WEB_DIR / "index.html"
            self.send_bytes(index.read_bytes(), "text/html; charset=utf-8")
            return
        if path.startswith("/assets/"):
            asset = WEB_DIST / path.lstrip("/")
            try:
                asset.relative_to(WEB_DIST)
                data = asset.read_bytes()
            except (ValueError, OSError):
                self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
                return
            ctype = mimetypes.guess_type(str(asset))[0] or "application/octet-stream"
            if asset.suffix == ".js":
                ctype = "text/javascript; charset=utf-8"
            elif asset.suffix == ".css":
                ctype = "text/css; charset=utf-8"
            self.send_bytes(data, ctype)
            return
        if path.startswith("/static/"):
            asset = WEB_DIR / path.removeprefix("/static/")
            try:
                asset.relative_to(WEB_DIR)
                data = asset.read_bytes()
            except (ValueError, OSError):
                self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)
                return
            content_type = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8"}.get(asset.suffix, "text/plain; charset=utf-8")
            self.send_bytes(data, content_type)
            return
        self.send_bytes(b"not found", "text/plain; charset=utf-8", 404)


class StudyHTTPServer(ThreadingHTTPServer):
    # Windows 默认开启端口复用会让新旧实例同时监听同一端口、轮流接客；关闭以便重复启动时明确报错。
    allow_reuse_address = False


def main():
    server = StudyHTTPServer((HOST, PORT), Handler)
    print(f"RTC 学习台已启动: http://{HOST}:{PORT}/")
    print(f"知识库: {ROOT}")
    print("按 Ctrl+C 停止服务")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
