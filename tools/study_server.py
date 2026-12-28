#!/usr/bin/env python3
"""Local, read-only study service for the RTC Obsidian vault."""
from __future__ import annotations

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "tools" / "study-web"
ROUTE_FILE = ROOT / "00-知识地图" / "学习路线" / "阅读路线.json"
HOST, PORT = "127.0.0.1", 8765
PUBLIC_ROOTS = (
    "00-知识地图", "01-基础", "02-会话与连接", "03-媒体传输", "04-编解码与媒体",
    "05-网络质量", "06-服务端", "07-客户端", "08-测试与排障", "10-课程",
    "11-工程实验", "12-验证记录",
)
PRIVATE_PARTS = {"learning-records", ".agents", ".git", "node_modules"}


def normalize(path: str) -> str:
    return path.replace("\\", "/").lstrip("/")


def is_public(rel: str) -> bool:
    parts = Path(rel).parts
    return bool(parts) and parts[0] in PUBLIC_ROOTS and not any(p in PRIVATE_PARTS for p in parts)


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


def snippet_of(body: str) -> str:
    teaching = re.search(r"^## 大白话解释\s*$([\s\S]*?)(?=^## |\Z)", body, re.MULTILINE)
    if teaching:
        body = teaching.group(1)
    result = []
    for line in body.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("```"):
            continue
        line = re.sub(r"\[!\w+\]", "", line)
        line = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"[*_>`]", "", line)
        if line:
            result.append(line)
        if len(" ".join(result)) >= 180:
            break
    return " ".join(result)[:220]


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
    return {
        "path": rel, "title": title_of(rel, body), "meta": meta, "content": body,
        "previous": chain[index - 1] if index > 0 else None,
        "next": chain[index + 1] if 0 <= index < len(chain) - 1 else None,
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

    def do_GET(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        if path == "/api/catalog":
            data = json.dumps(CATALOG, ensure_ascii=False).encode("utf-8")
            self.send_bytes(data, "application/json; charset=utf-8")
            return
        if path == "/api/document":
            query = parse_qs(parsed.query)
            payload = document_payload(query.get("path", [""])[0])
            if payload is None:
                self.send_bytes(b'{"error":"document not found"}', "application/json; charset=utf-8", 404)
            else:
                self.send_bytes(json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            return
        if path in ("/", "/index.html"):
            self.send_bytes((WEB_DIR / "index.html").read_bytes(), "text/html; charset=utf-8")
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


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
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
